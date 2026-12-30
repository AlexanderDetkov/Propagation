from anchors import *
modes=base+['interior','endpoints','path_reverse','other_reverse','other_random','fixed_digits_reverse','fixed_digits_random']
import numpy as np,csv,collections
def write(name,R):
 with (root/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(R[0]));w.writeheader();w.writerows(R)
def audit(x):
 text=x['prompt'].splitlines()
 L=text[1:-1];assert len(L)==24
 rhs=dict(line.split(' = ')for line in L)
 assert len(rhs)==24 and len(set(rhs.values()))==24 and set('1234')<=set(rhs.values())
 target=text[-1].split('value of ')[1][0];steps=[]
 n=target
 while n in rhs:
  j=L.index(n+' = '+rhs[n]);assert j not in steps;steps.append(j);n=rhs[n]
 assert n==x['gold'] and len(steps)==x['depth']+1 and steps[::-1]==x['path_pos']
 assert x['ok']==(x['answer']==n) and x['reasoning']==0 and x['finish']=='stop' and x['answer']in '1234'
 assert len(text)==26
def load():
 R=[];A=np.full((3,80,10,6),-1)
 for i,m in enumerate(models):
  z=[r for tag in ('','-inner','-ends','-background','-anchors')for r in map(json.loads,(root/(m+tag+'.jsonl')).read_text().splitlines())]
  assert len(z)==80*27 and len(set(x['input'] for x in z))==1
  rows={(x['family'],x['mode'],x['depth']):x for x in z};assert len(rows)==len(z)
  for f in range(80):
   ref=list(generate(f))
   for x in ref+list(control(f))+list(ends(f))+list(background(f))+list(anchors(f)):
    d=x['depth'];mode=x['mode'];j=modes.index(mode)
    r=rows[f,mode,d]
    assert all(r[k]==v for k,v in x.items()) and r['model'].endswith('/'+models[m])
    audit(r)
    lines=r['prompt'].splitlines()
    orig=ref[d]['prompt'].splitlines()
    assert sorted(lines[1:-1])==sorted(orig[1:-1]) and lines[-1]==orig[-1]
    p=r['path_pos'];b=sum(a>c for a,c in zip(p,p[1:]))
    if mode=='interior':
     q=ref[d]['path_pos']
     assert p[0]==q[0] and p[-1]==q[-1] and p[1:-1]==q[1:-1][::-1]
     assert all(u==v for idx,(u,v) in enumerate(zip(lines,orig)) if idx-1 not in q[1:-1])
    if j>=6:
     assert d==5 and p==ref[5]['path_pos'] and all(lines[h+1]==orig[h+1] for h in p)
    if j>=8:
     assert all(lines[idx]==v for idx,v in enumerate(orig) if v[-1].isdigit())
    if 4<=j<=5:
     q=ref[d]['path_pos']
     assert d==5 and p[0]==q[-1] and p[-1]==q[0] and p[1:-1]==(q[1:-1] if j==4 else q[1:-1][::-1])
     assert all(u==v for idx,(u,v) in enumerate(zip(lines,orig)) if idx-1 not in q)
    if mode=='forward':assert b==0
    if mode=='reverse':assert b==d
    A[i,f,j,d]=r['ok']
    R.append(dict(name=m,**r,backward=b,source_pos=p[0],query_pos=p[-1]))
  print(m,'prompt tokens',z[0]['input'])
 for m in models:
  for j,mode in enumerate(modes):
   for d in range(5 if j>=4 else 3 if j==3 else 0,6):
    assert set(collections.Counter(x['gold'] for x in R if x['name']==m and x['mode']==mode and x['depth']==d).values())=={20}
 write('Copy-trials.csv',R)
 return A,R
def score(R):
 out=[]
 for m in models:
  Z=[r for r in R if r['mode'] in base and r['name']==m and r['depth']>0]
  for name,cols in [('constant',[]),('depth',['depth']),('order',['mode']),('backward links',['backward']),('depth + backward links',['depth','backward']),('depth + order',['depth','mode'])]:
   errors=[]
   for i in range(10):
    means=collections.defaultdict(list)
    key=lambda r:tuple(r[c] for c in cols)
    test=lambda r:r['family']//8==i
    for r in Z:
     if not test(r):means[key(r)].append(r['ok'])
    for r in Z:
     if test(r):errors.append((st.mean(means[key(r)])-r['ok'])**2)
   out.append(dict(model=m,predictor=name,brier=round(st.mean(errors),7)))
 print('Brier scores',out);write('Copy-scores.csv',out)
def details(A):
 out=[]
 for j,mode in enumerate(modes):
  for d in range(5 if j>=4 else 3 if j==3 else 0,6):
   a=A[:,:,j,d]
   assert (a>=0).all()
   out.append(dict(mode=mode,links=d,**{m:v for m,v in zip(models,a.sum(axis=1))},correct=int(a.sum()),trials=240,accuracy=a.mean()))
   print(mode,d,a.sum(axis=1),round(a.mean()*100,1))
 write('Copy-summary.csv',out)
 rng=np.random.default_rng(55418)
 ids=rng.integers(0,80,(20000,80))
 for start in [3,5]:
  for j in ([1,2,3] if start==3 else [1,2,3,4,5]):
   delta=(A[:,:,0,start:]-A[:,:,j,start:]).mean(axis=2)
   Z=np.vstack([delta,delta.mean(axis=0)])*100
   print('forward minus', modes[j],'from d',start,'through 5, pp [estimate, lower, upper]',np.round(np.column_stack((Z.mean(axis=1),np.quantile(Z[:,ids].mean(axis=2),[.025,.975],axis=1).T)),1))
 # Endpoint and interior effects averaged over the other intervention.
 f,r,mid,ends_only,both=[A[:,:,j,5].astype(float) for j in [0,2,3,4,5]]
 other,rand=A[:,:,6,5],A[:,:,7,5]
 for k,delta in [('fixed digit locations reversing other links',f-A[:,:,8,5]),('fixed digit locations shuffling other links',f-A[:,:,9,5]),('forward path changing other chains to reverse',f-other),('forward path changing other chains to random',f-rand),('averaged other chains',(f-other+both-r)/2),('averaged target chain',(f-both+other-r)/2),('ends', (f+mid-ends_only-both)/2),('middle',(f+ends_only-mid-both)/2),('distractors',both-r)]:
  Z=np.vstack([delta,delta.mean(axis=0)])*100
  print('Effect of reversing '+k+' (cost in pp)',np.round(np.column_stack((Z.mean(axis=1),np.quantile(Z[:,ids].mean(axis=2),[.025,.975],axis=1).T)),1))
if __name__=='__main__':
 A,R=load()
 details(A);score(R)
