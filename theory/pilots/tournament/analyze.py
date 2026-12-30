import json,collections,statistics as st,random,math,csv
from logic import *
from run import model
LAB=['0','1','2n','2w','3n','3w','4n','4w','5','inf','und']
I={i['id']:i for i in json.load(open('items.json'))}
def load(c):
 R=[json.loads(l) for l in open(c+'.jsonl')]
 assert len({(r['id'],r['order']) for r in R})==len(R) and all(r['model']==model for r in R)
 for r in R:r.update({k:I[r['id']][k] for k in('family','label','depth','steps','stratum','h','width','derivable','derived_before','posterior','winner_first')});r['ok']=int(r['result']=='gold')
 return R
D,H=load('direct'),load('high')
def ci(rows,f=lambda g:st.mean(x['ok'] for x in g),B=2000,seed=0):
 """95% interval resampling whole families"""
 by=collections.defaultdict(list)
 for r in rows:by[r['family']].append(r)
 k=list(by);R=random.Random(seed);v=sorted(f([x for c in R.choices(k,k=len(k)) for x in by[c]]) for _ in range(B));return v[int(.025*B)],v[int(.975*B)]
def ols(X,y):
 """least squares with intercept; returns coefficients, R2"""
 X=[[1]+list(x) for x in X];n=len(X[0]);A=[[sum(r[i]*r[j] for r in X) for j in range(n)]+[sum(r[i]*t for r,t in zip(X,y))] for i in range(n)]
 for i in range(n):
  p=max(range(i,n),key=lambda r:abs(A[r][i]));A[i],A[p]=A[p],A[i]
  for r in range(n):
   if r!=i:
    m=A[r][i]/A[i][i];A[r]=[a-m*b for a,b in zip(A[r],A[i])]
 b=[A[i][n]/A[i][i] for i in range(n)];my=st.mean(y);return b,1-sum((t-sum(c*x for c,x in zip(b,r)))**2 for r,t in zip(X,y))/sum((t-my)**2 for t in y)
if __name__=='__main__':
 print('direct',len(D),'high',len(H),'finish',collections.Counter(r['finish'] for r in H),'invalid',sum(r['result']=='invalid' for r in D+H))
 print('label  direct acc [95% CI]      upset/equal/fav     guess right/wrong | high acc  capped  median tokens [IQR]')
 for l in LAB:
  d=[r for r in D if r['label']==l];h=[r for r in H if r['label']==l];a,b=ci(d);t=sorted(r['reasoning'] for r in h);q=st.quantiles(t,n=4)
  m=lambda g:f"{st.mean(x['ok'] for x in g):.2f}" if g else ' -- '
  print(f"{l:4} n={len(d):3} {m(d)} [{a:.2f},{b:.2f}]   "+'/'.join(m([r for r in d if r['stratum']==z]) for z in('upset','equal','favourite'))+'      '+'/'.join(m([r for r in d if r['h']==z]) for z in(1.,0.))+f"       | {sum(r['ok'] for r in h)}/{len(h)}  {sum(r['finish']=='length' for r in h)}  {st.median(t):.0f} [{q[0]:.0f},{q[2]:.0f}]")
 deep=[r for r in D if r['label'] in LAB[2:10]];print('direct, all derived depth>=2 and inf:',round(st.mean(r['ok'] for r in deep),3),[round(x,3) for x in ci(deep)])
 print('chooses first-named, direct',round(st.mean(r['ok']==(r['winner_first']==(r['order']=='given')) for r in D if r['label']!='0'),3))
 F=[r for r in H if r['depth'] and r['finish']=='stop'];y=[r['reasoning'] for r in F];ly=[math.log(v) for v in y]
 print('\nreasoning tokens, depths 1-5, n',len(F))
 for nm,f in dict(depth=lambda r:[r['depth']],steps=lambda r:[r['steps']],derived_before=lambda r:[r['derived_before']],derivable=lambda r:[r['derivable']],depth_steps=lambda r:[r['depth'],r['steps']],all4=lambda r:[r['depth'],r['steps'],r['derived_before'],r['derivable']]).items():
  b,r2=ols([f(r) for r in F],y);_,l2=ols([f(r) for r in F],ly);print(f'  {nm:15} R2 {r2:.3f} (log tokens {l2:.3f}) coef',[round(x,1) for x in b])
 by=collections.defaultdict(dict)
 for r in H:by[r['label']][r['family']]=r['reasoning']
 print('paired within family: median difference in tokens, how many of 48 cost more')
 for a,b,w in (('2n','2w','same depth, 1 more step'),('3n','3w','same depth, 2+ more steps'),('4n','4w','same depth, 2+ more steps'),('2w','3n','same steps (3), 1 deeper'),('1','2n',''),('2n','3n',''),('3n','4n','')):
  d=[by[b][f]-by[a][f] for f in by[a]];print(f'  {a}->{b} {w}: {st.median(d):+.0f}, {sum(x>0 for x in d)}/{len(d)}')
 with open('Tournament-trials.csv','w',newline='') as f:
  K=['id','family','stratum','label','depth','steps','width','derivable','derived_before','h','posterior','winner_first'];w=csv.writer(f);w.writerow(['condition','order']+K+['result','answer','finish','reasoning_tokens','input_tokens'])
  for c,R in(('direct',D),('high',H)):
   for r in sorted(R,key=lambda r:(r['id'],r['order'])):w.writerow([c,r['order']]+[r.get(k) for k in K]+[r['result'],r['answer'],r['finish'],r['reasoning'],r['input']])
