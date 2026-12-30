"""Exact propagation depth in a round-robin tournament (every pair plays once, no draws).

Worlds: all 2^C(n,2) result tables. Atomic facts: 'i beat j' and 'i won exactly w matches'.
K_{t+1} = every fact entailed by at most k facts of K_t. Entailment is checked over all worlds, not by hand-written rules.
Clues come from one true table, so everything derivable is among that table's C(n,2)+n true facts. Working inside them is exact.
"""
from itertools import combinations
INF=99
class Space:
 def __init__(s,n):
  s.n=n;s.pairs=list(combinations(range(n),2));s.W=1<<len(s.pairs)
  s.names=[('beat',i,j) for i in range(n) for j in range(n) if i!=j]+[('wins',i,w) for i in range(n) for w in range(n)]
  bits={f:bytearray(s.W//8) for f in s.names}
  for w in range(s.W):
   b,r=w>>3,1<<(w&7)
   for f in s.truth(w):bits[f][b]|=r
  s.bits={f:int.from_bytes(b,'little') for f,b in bits.items()};s.all=(1<<s.W)-1
 def truth(s,w):
  score=[0]*s.n;out=[]
  for p,(i,j) in enumerate(s.pairs):
   if not w>>p&1:i,j=j,i
   score[i]+=1;out.append(('beat',i,j))
  return out+[('wins',i,score[i]) for i in range(s.n)]
class Table:
 """one true result table; facts are indices into self.facts, sets of facts are bitmasks"""
 def __init__(s,space,w,k=3):
  s.sp,s.w,s.k=space,w,k;s.facts=space.truth(w);s.m=len(s.facts);s.b=[space.bits[f] for f in s.facts]
  s.cl=[]
  for r in range(1,k+1):
   for S in combinations(range(s.m),r):
    c=space.all
    for f in S:c&=s.b[f]
    s.cl.append((sum(1<<f for f in S),sum(1<<i for i,x in enumerate(s.b) if c&x==c)))
  # keep only informative inferences
  s.rules=[(p,c&~p) for p,c in s.cl if c&~p]
 def entails(s,A,q):
  c=s.sp.all
  for f in range(s.m):
   if A>>f&1:c&=s.b[f]
  return c&s.b[q]==c
 def step(s,A):
  out=A
  for p,c in s.rules:
   if p&A==p:out|=c
  return out
 def rounds(s,A):
  seq=[A]
  while (B:=s.step(seq[-1]))!=seq[-1]:seq.append(B)
  return seq
 def depth(s,A,q):return next((t for t,B in enumerate(s.rounds(A)) if B>>q&1),INF)
 def steps(s,A,q,limit=7):
  """fewest facts written down (target included) in any serial proof with at most k premises per line"""
  seen={A};front=[A]
  for L in range(1,limit+1):
   nxt=[]
   for B in front:
    new=s.step(B)&~B
    if new>>q&1:return L
    while new:
     b=new&-new;new^=b
     if B|b not in seen:seen.add(B|b);nxt.append(B|b)
   front=nxt
  return INF
 def minimal(s,q,lo,hi):
  """all clue sets of lo..hi true facts that entail q with every clue essential"""
  pool=[i for i in range(s.m) if i!=q];Q=s.b[q];out=[]
  def rec(start,S,c,masks):
   for a in range(start,len(pool)):
    x=s.b[pool[a]];c2=c&x
    m2=[m&x for m in masks]+[c]
    if any(m==c2 for m in m2):continue
    T=S+(pool[a],)
    if c2&Q==c2:
     if len(T)>=lo and all(m&Q!=m for m in m2):out.append(T)
    elif len(T)<hi:rec(a+1,T,c2,m2)
  rec(0,(),s.sp.all,[])
  return out
