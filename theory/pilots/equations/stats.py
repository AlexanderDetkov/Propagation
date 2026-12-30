"""tables with family-level bootstrap intervals. python3 stats.py"""
import json,collections,random,re,statistics as st
M='deepseek-v4p1-flash-1214';load=lambda p:[json.loads(l) for l in open(p)];rng=random.Random(0)
def ci(g,f=lambda r:r['ok'],B=1000):
 by=collections.defaultdict(list)
 for r in g:by[r['family']].append(f(r))
 F=[(sum(v),len(v)) for v in by.values()];b=sorted(sum(a for a,_ in s)/sum(n for _,n in s) for s in(rng.choices(F,k=len(F)) for _ in range(B)));return sum(a for a,_ in F)/sum(n for _,n in F),b[int(.025*B)],b[int(.975*B)]
P=lambda t:f'{t[0]:.0%} [{t[1]:.0%},{t[2]:.0%}]'
def paired(R,d,h1,h2,f=lambda r:r['ok']):
 A={r['family']:f(r) for r in R if r['size']==d and r['height']==h1};B={r['family']:f(r) for r in R if r['size']==d and r['height']==h2};return ci([dict(family=k,z=A[k]-B[k]) for k in A if k in B],lambda r:r['z'])
if __name__=='__main__':
 for c in('direct','shots','sorted','reversed'):
  R=load(f'{c}.{M}.jsonl');print('\n'+c,len(R));print('  by size:','  '.join(f"{d}: {P(ci([r for r in R if r['size']==d]))}" for d in(1,2,3,4,5,7,15)));print('  tree minus line:','  '.join(f"{d}: {P(paired(R,d,a,b))}" for d,a,b in((3,2,3),(4,3,4),(5,3,5),(7,3,7),(15,4,15))))
  q=[dict(family=(d,k),z=v) for d,a,b in((3,2,3),(4,3,4),(5,3,5)) for k,v in((k,x-y) for k,x,y in((f,next(iter([r['ok'] for r in R if (r['size'],r['height'],r['family'])==(d,a,f)]),None),next(iter([r['ok'] for r in R if (r['size'],r['height'],r['family'])==(d,b,f)]),None)) for f in range(240)) if x is not None and y is not None)];print('  pooled sizes 3-5:',P(ci(q,lambda r:r['z'])))
 R=load('filled.jsonl');print('\nlong lists, r equations left')
 for d in(7,15):print('  list of',2*d+1,'lines:','  '.join(f"r={k}: {P(ci([r for r in R if r['size']==d and r['left']==k]))}" for k in(1,2,3,4,5)));print('     shallow/deep','  '.join(f"r={k}: {'/'.join(f'''{ci([r for r in R if r['size']==d and r['left']==k and r['deep']==z])[0]:.0%}''' for z in(False,True))}" for k in(3,4,5)))
 S={r['id']:r for r in load(f'shots.{M}.jsonl')};R=load('nudge.jsonl');print('\nchange one number: moved exactly right | moved right way minus wrong way | answer changed at all')
 for r in R:
  m=r['answer']-S[r['base']]['answer'];r['exact']=int(m==r['want']);r['way']=(m*r['want']>0)-(m*r['want']<0);r['moved']=int(m!=0)
 for d,h in((3,2),(3,3),(5,3),(5,5),(7,3),(7,7)):
  for k in range(1,8):
   g=[r for r in R if (r['size'],r['height'],r['dist'])==(d,h,k)]
   if g:print(f"  size {d} height {h} distance {k} n={len(g):3}: {P(ci(g,lambda r:r['exact']))} | {ci(g,lambda r:r['way'])[0]:+.2f} [{ci(g,lambda r:r['way'])[1]:+.2f},{ci(g,lambda r:r['way'])[2]:+.2f}] | {ci(g,lambda r:r['moved'])[0]:.0%}")
