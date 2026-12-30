"""checks: text solves to the stated answer, matching, every line needed, depth straight from the definition (k=3 and k=2), guessing baselines"""
import json,re,sys,random,collections
from itertools import combinations
from gen import lines,values,HEIGHTS
D=json.load(open('items.json'));X=D['items'];P=10**9+7
def solve(L):
 v={};E=[]
 for l in L:
  m=re.fullmatch(r'(\w+) = (\d+)',l)
  if m:v[m[1]]=int(m[2])
  else:E.append(re.fullmatch(r'(\w+) = (\w+) ([+-]) (\w+)',l).groups())
 while E:
  n=[e for e in E if e[1] in v and e[3] in v];assert n
  for t,a,o,b in n:v[t]=v[a]+(v[b] if o=='+' else -v[b])
  E=[e for e in E if e not in n]
 return v
def reduce(rows):
 piv={}
 for r in rows:
  r=dict(r)
  while r:
   c=min(r)
   if c not in piv:
    i=pow(r[c],P-2,P);piv[c]={k:v*i%P for k,v in r.items()};break
   f=r[c];r={k:z for k in set(r)|set(piv[c]) if (z:=(r.get(k,0)-f*piv[c].get(k,0))%P)}
 return piv
def inspan(piv,r):
 r=dict(r)
 while r:
  c=min(r)
  if c not in piv:return False
  f=r[c];r={k:z for k in set(r)|set(piv[c]) if (z:=(r.get(k,0)-f*piv[c].get(k,0))%P)}
 return True
def vecs(x):return [{n:1} for n,_ in x['given']],[{n:1,a:P-1,b:(P-1 if o=='+' else 1)} for n,a,o,b,_ in x['eqs']]
def depth(x,k):
 G,E=vecs(x);names=[n for n,*_ in x['given']]+[e[0] for e in x['eqs']];known={n for n,_ in x['given']};t=0
 while x['target'] not in known:
  F=E+[{n:1} for n in known];new=set()
  for S in combinations(F,k):
   seen={c for r in S for c in r}
   piv=reduce(S);new|={n for n in seen-known if n not in new and inspan(piv,{n:1})}
  t+=1
  if not new:return float('inf')
  known|=new
 return t
bad=0;rng=random.Random(5)
for x in X:
 v=solve(lines(x));assert v[x['target']]==x['gold'] and v==values(x) and len(v)==2*x['size']+1 and all(1<=z<=20 for z in v.values()) and max(e[4] for e in x['eqs'])==x['height']
 for l in('sorted','reversed'):assert sorted(lines(x,l))==sorted(lines(x)) and solve(lines(x,l))==v
 G,E=vecs(x);A=G+E
 for i in range(len(A)):assert not inspan(reduce(A[:i]+A[i+1:]),{x['target']:1})
print('text, ranges, heights, every line needed: ok for',len(X))
fam=collections.defaultdict(list)
for x in X:fam[x['size'],x['family']].append(x)
assert all(len({(json.dumps(x['given']),x['target'],x['gold'],x['minus'],tuple(x['perm']),len(x['eqs'])) for x in g})==1 for g in fam.values());print('matched within families: ok')
for s in D['shots'].values():
 for y in s:assert solve(lines(y))[y['target']]==y['gold']
pick=[x for x in X if x['size']<=7 and x['family']<5]+[x for x in X if x['size']==15 and x['family']<1]
for x in pick:assert depth(x,3)==x['height'],x['id'];assert depth(x,2)==float('inf')
print('definition: depth at k=3 equals height, infinite at k=2: ok for',len(pick))
print('size height  answer=commonest  addall  copy-a-given  best guess from last equation+its given number  mean value  minus')
for d,H in HEIGHTS.items():
 for h in H:
  g=[x for x in X if x['size']==d and x['height']==h];c=collections.Counter(x['gold'] for x in g);b=collections.defaultdict(collections.Counter)
  for x in g:
   n,a,o,r,_=x['eqs'][-1];v=dict(map(tuple,x['given']));b[(v.get(a),o,v.get(r))][x['gold']]+=1
  vs=[z for x in g for n,z in values(x).items() if n in {e[0] for e in x['eqs']}]
  print(f"{d:3} {h:3}  {c.most_common(1)[0][1]/len(g):.0%}  {sum(sum(v for _,v in x['given'])==x['gold'] for x in g)/len(g):.0%}  {sum(x['gold'] in [v for _,v in x['given']] for x in g)/len(g):.0%}  in-sample {sum(q.most_common(1)[0][1] for q in b.values())/len(g):.0%}  {sum(vs)/len(vs):.1f}  {sum(x['minus'] for x in g)/len(g):.1f}")
