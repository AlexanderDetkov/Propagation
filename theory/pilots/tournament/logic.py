"""Exact propagation depth in a round-robin tournament of any size (every pair plays once, no draws).

Atomic facts: 'i beat j' and 'i won exactly w matches'. K_{t+1} = every fact entailed by at most k facts of K_t.
Feasibility of a partial table with some exact win totals is an orientation problem. It is feasible iff for every set X of
players with known totals, (undecided matches inside X) <= (wins X still needs) <= (undecided matches touching X).
test.py checks this against enumeration of all tables (brute.py).
Clues are true facts of one table, so every derivable fact is a true fact of that table.
"""
from itertools import combinations
INF=99
def feasible(n,beats,totals):
 """beats: list of (i,j). totals: dict player->wins."""
 und=[((1<<n)-1)&~(1<<i) for i in range(n)];won=[0]*n;seen=set()
 for i,j in beats:
  if (j,i) in seen:return False
  if (i,j) in seen:continue
  seen.add((i,j));und[i]&=~(1<<j);und[j]&=~(1<<i);won[i]+=1
 P=list(totals)
 acc=[(0,0,0,0)]  # mask, need, inside, degree sum
 for p in P:
  need=totals[p]-won[p];deg=und[p].bit_count()
  if need<0 or need>deg:return False
  for m,r,e,d in acc[:]:
   e2=e+(und[p]&m).bit_count();r2=r+need;d2=d+deg
   if r2<e2 or r2>d2-e2:return False
   acc.append((m|1<<p,r2,e2,d2))
 return True
class Table:
 """facts are indices into self.facts (true facts only); fact sets are bitmasks"""
 def __init__(s,n,beats,k=3):
  s.n,s.k=n,k;s.beats=sorted(beats);score=[sum(i==p for i,_ in beats) for p in range(n)];s.score=score
  s.facts=[('beat',i,j) for i,j in s.beats]+[('wins',i,score[i]) for i in range(n)]
  s.m=len(s.facts);s.nb=len(s.beats);s.rules=[];by=[[] for _ in range(s.m)]
  # A match can only be settled by premises that include the total of one of its players: otherwise it can be flipped freely.
  # A match result only matters next to such a total. A total needs n-1 premises touching the player, so none when k<n-1.
  assert k<n-1 or n<=6
  if k>=n-1 or n<=5:sets=[S for r in range(1,k+1) for S in combinations(range(s.m),r)];ends=lambda S:range(s.m)
  else:
   sets=[]
   for t in range(1,k+1):
    for P in combinations(range(n),t):
     near=[i for i,(a,b) in enumerate(s.beats) if a in P or b in P]
     for r in range(0,k-t+1):sets+=[M+tuple(s.nb+p for p in P) for M in combinations(near,r)]
   sets.sort(key=len);ends=lambda S:[i for i,(a,b) in enumerate(s.beats) if s.nb+a in S or s.nb+b in S]
  for S in sets:
   p=sum(1<<f for f in S)
   for c in ends(S):
    if p>>c&1 or any(q&p==q for q in by[c]):continue
    if s.entails(p,c):by[c].append(p)
  s.by=by;s.rules=[(p,1<<c) for c in range(s.m) for p in by[c]]
 def entails(s,A,c):
  b=[];t={}
  for i in range(s.nb):
   if A>>i&1:b.append(s.beats[i])
  for p in range(s.n):
   if A>>(s.nb+p)&1:t[p]=s.score[p]
  if c<s.nb:
   i,j=s.beats[c];return not feasible(s.n,b+[(j,i)],t)
  p=c-s.nb
  if p in t:return True
  return not any(0<=w<s.n and feasible(s.n,b,{**t,p:w}) for w in (s.score[p]-1,s.score[p]+1))   # possible totals form an interval
 def rounds(s,A):
  seq=[A]
  while True:
   A=seq[-1];B=A
   for p,c in s.rules:
    if p&A==p:B|=c
   if B==A:return seq
   seq.append(B)
 def depth(s,A,q):return next((t for t,B in enumerate(s.rounds(A)) if B>>q&1),INF)
 def steps(s,A,q,limit=10):
  """fewest facts written (target included) in any serial proof with at most k premises per line"""
  if A>>q&1:return 0
  seq=s.rounds(A);end=seq[-1]
  if not end>>q&1:return INF
  lev={f:next(t for t,B in enumerate(seq) if B>>f&1) for f in range(s.m) if end>>f&1}
  opts={f:sorted({p&~A for p in s.by[f] if p&~end==0},key=lambda x:x.bit_count()) for f in lev if lev[f]}
  for f in opts:opts[f]=[p for p in opts[f] if not any(o!=p and o&p==o for o in opts[f])]
  def ok(D):
   have=A;todo=D
   while todo:
    new=0;t=todo
    while t:
     b=t&-t;t^=b;f=b.bit_length()-1
     if any(p&~have==0 for p in opts[f]):new|=b
    if not new:return False
    have|=new;todo&=~new
   return True
  def search(D,todo,L):
   if D.bit_count()>L:return False
   if not todo:return ok(D)
   f=max((i for i in lev if todo>>i&1),key=lev.get)
   return any(search(D|p,(todo&~(1<<f))|(p&~D),L) for p in opts[f])
  return next((L for L in range(lev[q],limit+1) if search(1<<q,1<<q,L)),INF)
