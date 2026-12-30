"""where is each value first stated (any notation: 'x = a+b = 7', 'x=7', 'x7', 'x (7)', 'a+b=7' right after 'x')? does it come after its inputs? writes traces.json"""
import json,re,collections,statistics as st
from stats import *
from gen import values
D=json.load(open('items.json'));X={x['id']:x for x in D['items']}
def where(x,t):
 v=values(x);pos={}
 for e in x['eqs']:
  n,z=e[0],v[e[0]];best=None
  for m in re.finditer(rf'\b{n}(?=\b|\d)',t):
   s=re.split(r'[\n;,]|\.(?!\d)|=>|->|→',t[m.end():m.end()+160])[0]            # rest of the clause
   k=re.match(rf'\s*(?:=|:|is|\()?\s*{z}(?!\d|\s*[-+−])',s) or re.match(rf'[^\n]*?=\s*{z}(?!\d|\s*[-+−])',s)
   if k:best=m.end()+k.end();break
  pos[n]=best
 return pos
if __name__=='__main__':
 H=load(f'high.{M}.jsonl');rows=[];ex=[];c=collections.Counter()
 for r in H:
  x=X[r['id']];p=where(x,r['trace']);g={n for n,_ in x['given']};ok=n=0
  for e in x['eqs']:
   if p[e[0]] is None:c['not stated: asked one' if e[0]==x['target'] else 'not stated: other']+=1;ex.append((r['id'],'missing',e[:4],values(x)[e[0]]));continue
   I=[i for i in(e[1],e[3]) if i not in g]
   if any(p[i] is None for i in I):c['input not found']+=1;continue
   after=all(p[i]<=p[e[0]] for i in I);c['in order' if after else 'out of order']+=1
   if not after:ex.append((r['id'],'order',e[:4],None))
  o=sorted((q for q in p.values() if q is not None));rows.append(dict(id=r['id'],size=x['size'],height=x['height'],family=x['family'],tokens=r['tokens'],stated=len(o)))
 json.dump(rows,open('traces.json','w'));T=sum(c.values());print(dict(c),'of',T);print('in order among checkable:',f"{c['in order']/(c['in order']+c['out of order']):.2%}")
 for q in ex[:5]:print('  ',q)
 for i in [q[0] for q in ex if q[1]=='order'][:2]:
  r=next(r for r in H if r['id']==i);print('-----',i,[q[2] for q in ex if q[0]==i]);print(r['trace'][-600:])
