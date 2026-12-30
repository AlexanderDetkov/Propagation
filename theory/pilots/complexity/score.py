import numpy as np,csv
from measures import *
from collections import Counter,defaultdict
def write(name,rs):
 with (root/name).open('w',newline='') as f:
  w=csv.DictWriter(f,list(rs[0]));w.writeheader();w.writerows(rs)
def check(r):
 lines=r['prompt'].splitlines()
 ids=dict(s.split(' = ') for s in lines[1:-1])
 assert len(ids)==9 and len([x for x in ids.values() if x.isdigit()])==5
 target=lines[-1].split('of ')[-1][0];calls=set()
 def walk(x):
  if ids[x].isdigit():return int(ids[x]),0,{x}
  assert x not in calls;calls.add(x)
  a,b=ids[x].split(' + ');u,d,A=walk(a);v,e,B=walk(b)
  return u+v,1+max(d,e),A|B
 a,d,l=walk(target)
 assert (a,d,len(l),len(calls),len(calls|l))==(r['gold'],r['depth'],r['inputs'],r['size'],r['support'])
 assert r['reasoning']==0 and r['finish']=='stop' and r['ok']==(int(r['answer'])==a)
def load():
 P=[dict(pattern=j,expression=s,size=props(s)[0],depth=props(s)[1],inputs=props(s)[2],support=sum(props(s)[::2]),**get(s)) for j,s in enumerate(patterns)]
 R=[]; Y=[]
 cases={(r['family'],r['pattern']):r for i in range(100) for r in generate(i)}
 for m in models:
  rows=sorted(map(json.loads,(root/(m+'.jsonl')).read_text().splitlines()),key=lambda r:(r['family'],r['pattern']))
  assert len(rows)==1500 and len({r['input'] for r in rows})==1
  for j,r in enumerate(rows):
   x=cases[divmod(j,15)]
   assert all(r[k]==v for k,v in x.items()) and r['model'].endswith('/'+models[m])
   check(r)
   R.append(dict(name=m,**r))
  Y.append([r['ok'] for r in rows])
 Y=np.array(Y).reshape(3,100,15)
 for j,p in enumerate(P):
  for m,y in zip(models,Y): p[m]=int(y[:,j].sum())
 write('Complexity-trials.csv',R);write('Complexity-patterns.csv',P)
 return P,Y
def metric(P,n):
 return np.array([tuple(p[k] for k in n.split('+')) for p in P])
def fit(Y,X,unseen=False):
 # X groups patterns by the proposed complexity. Estimate the success rate of each group.
 losses=np.zeros_like(Y,dtype=float)
 for j,x in enumerate(X):
  group=(X==x).all(axis=1)
  if unseen:group[j]=False
  if not group.any():losses[:,:,j]=np.nan;continue
  fam=Y[:,:,group].sum(axis=2)
  pred=(fam.sum(axis=1)[:,None]-fam)/(99*group.sum())
  losses[:,:,j]=(pred-Y[:,:,j])**2
 return losses
def scores(P,Y):
 rng=np.random.default_rng(5673)
 B=rng.integers(0,100,(5000,100))
 simple=['S3','D3','support','inputs','S3+D3','S3+support','S3+D3+support']
 sweep=[u+str(k)for k in range(4,9)for u in 'SD']
 out=[]
 for scope in ['main','all','new_pattern']:
  start=0 if scope=='all' else 1
  Q=P[start:];Z=Y[:,:,start:]
  names=['constant']+simple+sweep if scope!='new_pattern' else ['constant']+simple[:4]
  X={n:(metric(Q,n)if n!='constant' else np.zeros((len(Q),1))) for n in names}
  losses={n:fit(Z,x,scope=='new_pattern') for n,x in X.items()}
  keep=np.isfinite(np.stack(list(losses.values()))).all(axis=(0,1,2))
  print(scope,'patterns',np.where(keep)[0]+start)
  base=losses['constant'][:,:,keep].mean(axis=(1,2));ref=losses['S3'][:,:,keep].mean(axis=2)
  for n,l in losses.items():
   l=l[:,:,keep].mean(axis=2);m=l.mean(axis=1)
   # Bootstrap families, refitting every prediction for resampled sets of 100 families.
   out.append(dict(scope=scope,measure=n,**{model:round(v,7) for model,v in zip(models,m)},mean=round(m.mean(),7)))
   print(n,*[round(v,5)for v in m],round(m.mean(),5))
  if scope=='main':
   trials=Z[:,B,:].astype(float)
   est={}
   for n in ['D3','S3','support','S3+D3+support','S4','D4']:
    err=0
    for x in set(map(tuple,X[n])):
     group=(X[n]==x).all(axis=1)
     sums=trials[:,:,:,group].sum(axis=3)
     pred=(sums.sum(axis=2,keepdims=True)-sums)/(99*group.sum())
     err=err+(group.sum()*pred**2-2*pred*sums+sums).sum(axis=2)
    est[n]=err/(len(Q)*100)
   for n in ['D3','support','S3+D3+support','S4','D4']:
    d=est[n]-est['S3'];print(n,'minus S3, 95% intervals',np.round(np.quantile(np.vstack([d,d.mean(axis=0)]),[.025,.975],axis=1).T,5))
 write('Complexity-scores.csv',out)
if __name__=='__main__':
 P,Y=load()
 for p in P:print(*[p[x] for x in ['pattern','size','depth','support',*models]])
 scores(P,Y)
