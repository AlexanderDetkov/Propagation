"""order of written conclusions in reasoning traces: a conclusion is a clause 'name = ... = number' whose last part is a bare number"""
import json,re,collections,statistics as st
from stats import *
from gen import values
D=json.load(open('items.json'));X={x['id']:x for x in D['items']}
def parse(x,t):
 eq={e[0]:e for e in x['eqs']};v=values(x);known={n for n,_ in x['given']};seen=[];bad=[];early=[]
 for c in re.split(r'[\n;,]|=>|->|→|\.(?!\d)|\bso\b|\bthen\b|\band\b',re.sub(r'\([^()]*\)','',t.replace('*','').replace('−','-'))):
  c=re.sub(r'\s+(final|answer|only|total).*$','',c.strip(),flags=re.I);m=re.search(r'(\w+)\s*[=:]\s*(?:[^=]*=\s*)*(-?\d+)\s*$',c)
  if not m or m[1] not in eq or m[1] in seen:continue
  n,z=m[1],int(m[2]);e=eq[n];seen.append(n)
  if z!=v[n]:bad.append((n,z,c))
  if not(e[1] in known and e[3] in known):early.append((n,c))
  known.add(n)
 return seen,bad,early
if __name__=='__main__':
 H=load(f'high.{M}.jsonl');A=B=C=N=0;part=collections.Counter();back=0;ex=[]
 for r in H:
  x=X[r['id']];s,b,e=parse(x,r['trace']);miss={q[0] for q in x['eqs']}-set(s);part['all' if not miss else 'all but the asked one' if miss=={x['target']} else 'some missing']+=1
  N+=len(s);B+=len(b);C+=len(e);ex+=[(r['id'],)+q for q in b+e];last=[i for i,q in enumerate(s)]
 print('traces',len(H),dict(part));print('conclusions',N,'wrong value',B,'before its inputs were stated',C);[print('  ',q) for q in ex[:14]]
