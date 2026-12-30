from itertools import permutations,combinations
from math import factorial
N=9
Q=(0,8)
K={(i,i+1) for i in range(8)}
T=set(combinations(range(N),2))
bits={q:bytearray(factorial(N)//8) for q in T}
for i,w in enumerate(permutations(range(N))):
 b,r=divmod(i,8)
 for j,k in T:
  if w[j]<w[k]:bits[j,k][b] |= 1<<r
bits={q:int.from_bytes(a,'little') for q,a in bits.items()}
def mc(S):
 c=(1<<factorial(N))-1
 for s in S:c &= bits[s]
 return c
def implied(S,t):
 c=mc(S)
 return c&bits[t]==c
assert implied(K,Q) and all(not implied(K-{f},Q) for f in K)
print('Orders',factorial(N),'support',len(K))
for V in (T,K|{(0,i) for i in range(1,N)},K|{Q}):
 def depth(k):
  A=K.copy()
  for t in range(1,10):
   B=A.copy()
   for S in combinations(A,min(len(A),k)):
    c=mc(S)
    B.update(u for u in V-A if c&bits[u]==c)
   if Q in B:return t
   if A==B:return float('inf')
   A=B
 print(len(V),depth(1),depth(2),next(k for k in range(1,9) if depth(k)<float('inf')))
