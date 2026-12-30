"""how separable are depth, number of equations and support here? existing data only"""
import json,collections,math,random,statistics as st,numpy as np
from stats import *
D=json.load(open('items.json'))['items']
# A. depth if ANY combined equation may be an intermediate fact (F2 bit vectors, exact, up to 7 equations)
def wht(x):
 x=x.astype(float);h=1
 while h<len(x):x=x.reshape(-1,2,h);x=np.stack([x[:,0]+x[:,1],x[:,0]-x[:,1]],1).reshape(-1);h*=2
 return x
def rich(x,k):
 N=[n for n,_ in x['given']]+[e[0] for e in x['eqs']];b={n:1<<i for i,n in enumerate(N)};c=1<<len(N);v={n:q%2 for n,q in x['given']}
 for n,a,_,d,_ in x['eqs']:v[n]=v[a]^v[d]
 A=np.zeros(2*c,bool);A[0]=1
 for n,_ in x['given']:A[b[n]|c*v[n]]=1
 for n,a,_,d,_ in x['eqs']:A[b[n]^b[a]^b[d]]=1
 q=b[x['target']]|c*v[x['target']];t=0
 while not A[q]:s=A.sum();A=wht(wht(A)**k)/len(A)>.5;t+=1
 return t
T=collections.defaultdict(set)
for x in D:
 if x['size']<=7 and x['family']<3:T[x['size'],x['height']].add((rich(x,2),rich(x,3)))
print('A. equations/depth(values only): depth with merged equations at k=2,k=3');print('  ',{f'{a}/{b}':sorted(v) for (a,b),v in sorted(T.items())})
F=lambda n,k:math.ceil(math.log(2*n+1)/math.log(k)-1e-9);print('   formula ceil(log_k support):',all(v=={(F(a,2),F(a,3))} for (a,b),v in T.items()))
# B. held-out error: mean accuracy per level of each candidate, leaving families out
P={'values depth':lambda r:r['height'],'merged depth k=2':lambda r:F(r['size'],2),'merged depth k=3':lambda r:F(r['size'],3),'equations (=support)':lambda r:r['size'],'equations and depth':lambda r:(r['size'],r['height']),'constant':lambda r:0}
print('B. held-out squared error, 2-7 equations, 10 family folds, each size weighted equally')
for c in('direct','shots','sorted0','sorted'):
 R=[r for r in load(f'{c}.{M}.jsonl') if 2<=r['size']<=7];n=collections.Counter(r['size'] for r in R);o={}
 for k,f in P.items():
  e=w=0
  for i in range(10):
   g=collections.defaultdict(lambda:[0,0])
   for r in R:
    if r['family']%10!=i:g[f(r)][0]+=r['ok']/n[r['size']];g[f(r)][1]+=1/n[r['size']]
   for r in R:
    if r['family']%10==i:q=g[f(r)];e+=(r['ok']-q[0]/q[1])**2/n[r['size']];w+=1/n[r['size']]
  o[k]=e/w
 print(f'   {c:8}','  '.join(f'{k} {v:.4f}' for k,v in o.items()))
# C. independent errors? p from 2 equations, p^n afterwards (guessing floor 10%)
print('C. observed vs constant per-equation reliability fitted at 2 equations')
for c in('direct','shots','sorted'):
 R=load(f'{c}.{M}.jsonl');a={d:st.mean(r['ok'] for r in R if r['size']==d) for d in(1,2,3,4,5,7)};p=((a[2]-.1)/.9)**.5;print(f'   {c:8} p={p:.2f}',{d:f'{a[d]:.0%} vs {.1+.9*p**d:.0%}' for d in(2,3,4,5,7)})
# D. where was there room for depth to show?
print('D. deepest minus shallowest where accuracy is above 20%')
for c in('direct','shots','sorted0','sorted','reversed0','reversed'):
 R=load(f'{c}.{M}.jsonl');print(f'   {c:9}','  '.join(f"{d} eq (depth {a} vs {b}, acc {m:.0%}): tree-line {t[0]:+.0%} [{t[1]:+.0%},{t[2]:+.0%}]" for d,a,b in((3,2,3),(4,3,4),(5,3,5)) if (m:=st.mean(r['ok'] for r in R if r['size']==d))>.2 and (t:=paired(R,d,a,b))))
