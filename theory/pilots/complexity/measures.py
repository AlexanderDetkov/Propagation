"""Exact semantic arity, allowing any previously derived named value as a premise.
The independent observed facts form a linear basis. Each value has a vector in
that basis. It is entailed iff it is in the span of the premise vectors.
"""
from run import *
from fractions import Fraction as F
def intersection(rows):
 n=len(rows)
 M=[list(map(F,r)) for r in rows]
 for j in range(n):
  ix=next((i for i in range(j,n) if M[i][j]),None)
  if ix is None:return
  M[ix],M[j]=M[j],M[ix]; M[j]=[v/M[j][j] for v in M[j]]
  for i in range(n):
   if i!=j and M[i][j]:M[i]=[a-M[i][j]*b for a,b in zip(M[i],M[j])]
 return [r[-1] for r in M]
def arity(v,known):
 # Each nonzero multiplier costs one previously derived premise. Every
 # nonzero residual coefficient costs one original fact. An optimum occurs
 # at the intersection of independent zero-residual or zero-coefficient planes.
 n=len(known)
 if not n:return sum(bool(x) for x in v)
 rows=list(zip(*known,v))+[tuple(int(i==j) for j in range(n))+(0,) for i in range(n)]
 best=len(v)
 for eq in it.combinations([r for r in rows if any(r[:-1])],n):
  x=intersection(eq)
  if x is not None:
   best=min(best,sum(sum(a*b for a,b in zip(r,x))!=r[-1] for r in rows))
 return best
def get(s):
 size,d,u=props(s)
 vec={x:[int(i==j)for j in range(size+u)]for i,x in enumerate('abcde'[:u])}
 L=[]
 for i,(x,y) in enumerate(s.split()):
  v=[a+b for a,b in zip(vec[x],vec[y])];v[u+i]=1
  vec['UVWX'[i]]=v;L.append(v)
 support=sum(bool(x)for x in L[-1]);assert support==size+u
 full=(1<<size)-1;target=1<<(size-1)
 cost={}
 for mask in range(target):
  cost[mask]={j:arity(v,[w for z,w in enumerate(L) if mask>>z&1]) for j,v in enumerate(L) if not mask>>j&1}
 out={}
 for k in range(2,10):
  nxt={m:[j for j,v in J.items() if v<=k] for m,J in cost.items()}
  depth=0;m=0
  while not m&target and nxt[m]:
   depth+=1;m+=sum(1<<j for j in nxt[m])
  best=[99]*(full+1);best[0]=0
  for state in range(target):
   for j in nxt[state]:
    z=state+(1<<j);best[z]=min(best[z],best[state]+1)
  if k==2:assert m==0;continue
  assert m&target,(s,k,m,cost,nxt,L)
  out['D'+str(k)]=depth;out['S'+str(k)]=min(best[target:])
 assert out['D3']==d and out['S3']==size
 return out
if __name__=='__main__':
 for j,s in enumerate(patterns):print(j,props(s),list(get(s).values()))
