"""Independent text parser and difference-constraint solver. No model calls."""
import json,re,math
from collections import Counter,defaultdict
inf=math.inf
def canon(s):return s[0].lower()+s[1:] if s.startswith('The ') else s
def parse(s):
 # Output (x,y,l,u) for l <= year[y]-year[x] <= u, allowing infinite bounds.
 a=re.fullmatch(r'(.+?) occurred in (\d{4})\.',s)
 if a:return ('0',canon(a[1]),int(a[2]),int(a[2]))
 a=re.fullmatch(r'(.+?) occurred in the same year as (.+)\.',s)
 if a:return (canon(a[2]),canon(a[1]),0,0)
 a=re.fullmatch(r'(.+?) and (.+?) occurred at most (\d+) years apart\.',s)
 if a:return (a[1],a[2],-int(a[3]),int(a[3]))
 a=re.fullmatch(r'(.+?) occurred (?:exactly (\d+) years )?(after|before) (.+)\.',s);assert a,s
 lo,hi=(int(a[2]),)*2 if a[2] else (1,inf)
 if a[3]=='before':lo,hi=-hi,-lo
 return canon(a[4]),canon(a[1]),lo,hi
def bounds(F,x,y):
 # Bellman-Ford distances on directed upper bounds, including reverse lower bounds.
 E=[];V={x,y}
 for u,v,l,h in F:
  V|={u,v}
  if h<inf:E.append((u,v,h))
  if l>-inf:E.append((v,u,-l))
 def solve(source):
  d=dict.fromkeys(V,0 if source is None else inf)
  if source is not None:d[source]=0
  for _ in V:
   any_change=False
   for u,v,c in E:
    if d[v]>d[u]+c:d[v]=d[u]+c;any_change=True
   if not any_change:return d
  raise ValueError('inconsistent constraints')
 solve(None)
 return -solve(y)[x],solve(x)[y]
def distance(F,x,y):
 # Parallel closure of the undirected input graph.
 r={x};t=0
 while y not in r:
  old=r.copy()
  for u,v,*_ in F:
   if u in old:r.add(v)
   if v in old:r.add(u)
  if r==old:return inf
  t+=1
 return t
