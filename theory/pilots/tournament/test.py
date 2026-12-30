"""compare the feasibility-based logic with enumeration of every table, on random tables and clue sets"""
import random,sys
import brute
from logic import *
def main(n,k,tables,sets,seed):
 sp=brute.Space(n);rng=random.Random(seed);c=st=0
 for _ in range(tables):
  w=rng.randrange(sp.W);B=brute.Table(sp,w,k);T=Table(n,[f[1:] for f in B.facts if f[0]=='beat'],k)
  to=[T.facts.index(f) for f in B.facts];mp=lambda A:sum(1<<to[i] for i in range(B.m) if A>>i&1)
  for _ in range(sets):
   A=sum(1<<f for f in rng.sample(range(B.m),rng.randint(2,n+2)))
   assert [mp(x) for x in B.rounds(A)]==T.rounds(mp(A));c+=1
   for q in range(B.m):assert B.entails(A,q)==T.entails(mp(A),to[q])
   q=rng.randrange(B.m)
   if 0<B.depth(A,q)<INF and n<=6:assert B.steps(A,q)==T.steps(mp(A),to[q]);st+=1
 print(f'n={n} k={k}: {c} clue sets, all closures and entailments agree; {st} minimum proof lengths agree')
main(*map(int,sys.argv[1:]))
