from score import *
from collections import defaultdict
@functools.lru_cache(None)
def exhaustive(s):
 # Check support through all possible assignments, including those where
 # some original equations are violated. Choose all leaves red (translation
 # by a solution is a bijection between solution and difference spaces).
 size,d,u=props(s)
 allvars='abcde'[:u]+'UVWX'[:size]
 bad=set()
 for cols in it.product(range(3),repeat=len(allvars)):
  if cols[-1]==0:continue
  values=dict(zip(allvars,cols));mask=sum((cols[i]==0)<<i for i in range(u))
  for j,(a,b) in enumerate(s.split()):
   ok=(values[a]+values[b]+values['UVWX'[j]])%3==0
   mask+=int(ok)<<(u+j)
  bad.add(mask)
 return min(bin(m).count('1') for m in range(1<<(u+size)) if all(m&q!=m for q in bad))
def audit():
 for s in patterns:assert exhaustive(s)==get(s)['support']
 assert all(get(s)['S3']==get(s)['D3']==1 and get(s)['support']==3 for s in patterns[:2])
 groups=defaultdict(list)
 for r in csv.DictReader(open('Color-trials.csv')):
  groups[r['stage'],r['name'],r['pattern'],r.get('hint','')].append(r)
 for key,g in groups.items():
  assert len(g)==100 and Counter(r['gold']for r in g)==dict(red=34,blue=33,green=33)
 def vec(stage,m,j,hint=''):
  return np.array([int(r['ok'])for r in sorted(groups[stage,m,str(j),hint],key=lambda r:int(r['family']))])
 A,B,C,D=[np.stack([vec(stage,m,j,h)for m in models]) for stage,j,h in [('examples',0,''),('examples',1,''),('hidden',1,'0'),('hidden',1,'1')]]
 for m in models:
  print(m,'original by written count',[(a,round(100*np.mean([vec('base',m,j) for j,s in enumerate(patterns) if props(s)[0]==a]),1))for a in range(1,5)])
 for g in [A,B,C,D]:
  print(g.sum(axis=1),g.mean())
 rng=np.random.default_rng(222)
 ids=rng.integers(0,100,(20000,100))
 for delta in [A-B,D-C]:
  print('paired pp and bootstrap interval',100*delta.mean(),np.quantile(100*delta.mean(axis=0)[ids].mean(axis=1),[.025,.975]))
 A2,B2=[np.stack([vec('paired',m,j)for m in models]) for j in [0,1]]
 print('matched demos',A2.sum(axis=1),B2.sum(axis=1))
 for delta in [A2-B2,B2-B]:
  print('paired pp and bootstrap interval',100*delta.mean(),np.quantile(100*delta.mean(axis=0)[ids].mean(axis=1),[.025,.975]))
 print('main accuracy',np.mean([vec('base',m,j) for m in models for j in range(1,15)]))
 print('ordinary two-operation non-repeated compared with cancellation')
 contrast(B,np.stack([vec('examples',m,2) for m in models]))
if __name__=='__main__':audit()
