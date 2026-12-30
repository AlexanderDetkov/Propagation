from measures import *
from hidden import hidden,example_set
import csv,numpy as np
from collections import Counter
def write(name,rs):
 with (root/name).open('w',newline='') as f:
  w=csv.DictWriter(f,list(dict.fromkeys(k for r in rs for k in r)));w.writeheader();w.writerows(rs)
def verify(r):
 text=r['prompt'].split('Facts in random order:\n')[1].splitlines()
 target=text[-1].split(' is ')[1][0]
 eqs=dict(line.split(' = ') for line in text[:-1]);known={k:v for k,v in eqs.items() if v in colors}
 def mix(a,b):return a if a==b else (set(colors)-{a,b}).pop()
 for col in colors if 'omitted' in r else [None]:
  v=known.copy()
  if col:v[r['omitted']]=col
  def calc(t):
   if t not in v:
    a,b=eqs[t].split(' * ');v[t]=mix(calc(a),calc(b))
   return v[t]
  assert calc(target)==r['gold']
  for l in eqs:calc(l)
  assert len(v)==9
 assert r['ok']==(r['answer']==r['gold']) and r['finish']=='stop' and r['reasoning']==0 and r['answer']in colors
def data():
 P=[dict(pattern=j,structure=s,written_size=props(s)[0],written_depth=props(s)[1],inputs=props(s)[2],**get(s)) for j,s in enumerate(patterns)]
 cases={(i,x['pattern']):x for i in range(100)for x in generate(i)}
 groups={};trials=[]
 for stage,pre,indices in [('base','',range(15)),('examples','demos-',[0,1,2,4,7]),('hidden','hidden-',[0,1]),('paired','paired-',[0,1])]:
  arr=[]
  for m in models:
   rows=list(map(json.loads,(root/(pre+m+'.jsonl')).read_text().splitlines()))
   assert len(rows)==len(indices)*100
   key='hint' if stage=='hidden' else 'pattern'
   R={(r['family'],r[key]):r for r in rows}
   for i in range(100):
    for j in indices:
     r=R[i,j];x=hidden(i,j)if stage=='hidden'else cases[i,j]
     assert all(r[k]==z for k,z in x.items()) and r['model'].endswith('/'+models[m])
     verify(r);trials.append(dict(stage=stage,name=m,**r,**get(patterns[r['pattern']])))
   print(stage,m,len(rows),Counter(r['answer']for r in rows),sum(r['ok']for r in rows),Counter(r['input']for r in rows))
   arr.append([[R[i,j]['ok'] for j in indices] for i in range(100)])
  groups[stage]=np.array(arr)
 for j,p in enumerate(P):
  for m,a in zip(models,groups['base']):p[m]=int(a[:,j].sum())
 write('Color-patterns.csv',P);write('Color-trials.csv',trials)
 (root/'examples.json').write_text(json.dumps(example_set(),indent=2))
 import matched
 (root/"paired-examples.json").write_text(json.dumps(matched.example_set(),indent=2))
 return P,groups
def metrics(P,Y):
 out=[]
 for scope,js in [('main',list(range(1,15))),('all',list(range(15))),('no_shortcuts',[i for i in range(1,15) if P[i]['S3']==P[i]['written_size']])]:
  Z=Y[:,:,js];Q=[P[j] for j in js]
  for k in ['constant','S3','D3','support','written_size','written_depth','inputs','structure']+[u+str(i) for i in range(4,9)for u in 'SD']:
   costs=[]
   for j,q in enumerate(Q):
    g=[t for t,r in enumerate(Q) if k=='constant'or q[k]==r[k]]
    v=Z[:,:,g].sum(axis=2)
    prob=(v.sum(axis=1,keepdims=True)-v)/(99*len(g))
    costs.append((prob-Z[:,:,j])**2)
   losses=np.stack(costs).mean(axis=(0,2))
   out.append(dict(scope=scope,measure=k,**dict(zip(models,losses)),mean=losses.mean()))
   if scope=='main':print(k,np.round(losses,5),round(losses.mean(),5))
 write('Color-scores.csv',out)
def contrast(a,b):
 d=a-b;m=d.mean(axis=1);inter=1.96*d.std(axis=1,ddof=1)/10
 print('effect [points, lower, upper]',np.round(100*np.stack([m,m-inter,m+inter],axis=1),1))
if __name__=='__main__':
 P,G=data();Y=G['base'];H=G['hidden'];E=G['examples']
 for p in P:print(*[p[k] for k in ['pattern','S3','D3','support',*models]])
 print('multistep by written formula',Y[:,:,1:].mean(axis=(1,2)))
 print('one mix with examples, cancellation, two distinct, fork and chain',E.sum(axis=1))
 print('hidden, hint',H.sum(axis=1))
 print('examples on one mix');contrast(E[:,:,0],Y[:,:,0])
 print('one mix minus cancellation with examples');contrast(E[:,:,0],E[:,:,1])
 print('hint on missing input');contrast(H[:,:,1],H[:,:,0])
 print('fork minus chain');contrast(E[:,:,3],E[:,:,4])
 metrics(P,Y)
