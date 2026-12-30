"""Matched equation puzzles. n+1 given numbers, n equations (each quantity = sum or difference of two others), arranged as binary trees of height h.
Within a family and size, every height shares the given numbers, their names, the target's name, the answer, the number of minus signs and the line layout.
All values stay in 1..20 so single steps are easy everywhere. python3 gen.py -> items.json"""
import json,random,functools
from collections import defaultdict
HEIGHTS={1:[1],2:[2],3:[2,3],4:[3,4],5:[3,4,5],7:[3,4,5,6,7],15:[4,6,8,11,15]};FAMILIES=lambda d:240 if 2<=d<=5 else 96;TOP=20
NOUNS='apple river stone cloud table chair bread house light water paper glass horse tiger eagle grass sugar lemon bridge candle garden window basket button bottle pencil hammer ladder mirror pillow rocket saddle tunnel violin wagon anchor blanket castle desert engine forest guitar island jacket kettle lantern magnet needle orange pepper ribbon shovel ticket valley wallet carpet dragon feather helmet jungle'.split()
low=lambda d:d.bit_length()                       # least height of a binary tree with d internal nodes
@functools.lru_cache(None)
def splits(d,h):                                   # (left size, left height, right size, right height) giving height exactly h
 return [(l,a,d-1-l,b) for l in range(d) for a in range(low(l),l+1) for b in range(low(d-1-l),d-l) if max(a,b)==h-1]
def shape(rng,d,h):
 if d==0:return None
 l,a,r,b=rng.choice(splits(d,h));return (shape(rng,l,a),shape(rng,r,b))
def fill(rng,s,leaves):
 """attach given numbers and signs bottom up; returns (value, minus count, tree) or None"""
 if s is None:i=leaves.pop();return i[1],0,i[0]
 L=fill(rng,s[0],leaves);R=L and fill(rng,s[1],leaves)
 if not R:return None
 if rng.random()<.5:L,R=R,L
 x,y=L[0],R[0];o=(['+'] if x+y<=TOP else [])+(['-'] if x!=y else [])
 if not o:return None
 op=rng.choice(o)
 if op=='-' and x<y:L,R=R,L;x,y=y,x
 return (x+y if op=='+' else x-y),L[1]+R[1]+(op=='-'),(op,L[2],R[2])
def equations(t,names,target):
 """list of (name, left, op, right), premises first, plus the height of each"""
 out=[];pool=list(names)
 def go(t,top):
  if isinstance(t,str):return t,0
  (a,x),(b,y)=go(t[1],0),go(t[2],0);n=target if top else pool.pop();out.append((n,a,t[0],b,1+max(x,y)));return n,1+max(x,y)
 go(t,1);return out
def family(rng,d,heights,tries=400):
 while 1:
  nm=rng.sample(NOUNS,2*d+1);leaves=[(nm[i],rng.randint(1,9)) for i in range(d+1)];mid=nm[d+1:2*d];target=nm[2*d];by=[]
  for h in heights:
   g=defaultdict(list)
   for _ in range(tries):
    lv=leaves[:];rng.shuffle(lv);r=fill(rng,shape(rng,d,h),lv)
    if r:g[r[:2]].append(r[2])
   by.append(g)
  keys=sorted(set.intersection(*(set(g) for g in by)))
  keys=[k for k in keys if d==1 or d//3<=k[1]<=d-d//3]
  if not keys:continue
  a=rng.choice(sorted({k[0] for k in keys}));k=rng.choice([k for k in keys if k[0]==a]);perm=rng.sample(range(2*d+1),2*d+1)
  return {h:dict(size=d,height=h,given=leaves,eqs=equations(rng.choice(g[k]),rng.sample(mid,len(mid)),target),target=target,gold=k[0],minus=k[1],perm=perm) for h,g in zip(heights,by)}
def lines(x,layout='random'):
 G=[f'{n} = {v}' for n,v in x['given']];E=[f'{n} = {a} {o} {b}' for n,a,o,b,_ in x['eqs']]
 if layout=='sorted':return G+E                    # every equation comes after the ones it uses
 if layout=='reversed':return (G+E)[::-1]
 L=G+E;return [L[i] for i in x['perm']]
def values(x):
 v=dict(map(tuple,x['given']))
 for n,a,o,b,_ in x['eqs']:v[n]=v[a]+v[b] if o=='+' else v[a]-v[b]
 return v
def build():
 out=[]
 for d,H in HEIGHTS.items():
  for f in range(FAMILIES(d)):
   rng=random.Random(f'equations-{d}-{f}');F=family(rng,d,H)
   shots=[];hs=(H*8)[:8] if len(H)<=3 else rng.sample(H,len(H))+rng.sample(H,8-len(H))
   for j,h in enumerate(rng.sample(hs,8)):shots.append(family(rng,d,[h],60)[h])
   for h,x in F.items():out.append(dict(id=f'{d}-{h}-{f}',family=f,**x));out[-1]['shots']=f'{d}-{f}'
   SH[f'{d}-{f}']=shots
 return out
SH={}
if __name__=='__main__':
 X=build();json.dump(dict(items=X,shots=SH),open('items.json','w'));print(len(X))
 for h in(3,7):
  x=next(x for x in X if x['id']==f'7-{h}-0');print(h,x['gold'],x['minus'],[e[:4] for e in x['eqs']])
