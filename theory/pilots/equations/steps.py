"""one-fact-per-call runs: what goes wrong first, choosing or calculating?"""
import json,collections,statistics as st
from stats import *
D=json.load(open('items.json'));X={x['id']:x for x in D['items']}
for c in('iterate','iterate8','guided'):
 R=[r for r in load(f'{c}.{M}.jsonl') if r['family']<48];print(c,len(R),'by size',{d:P(ci([r for r in R if r['size']==d])) for d in(2,3,4,5,7,15)})
 print('   7 equations by depth 3..7:',[f"{st.mean(r['ok'] for r in R if (r['size'],r['height'])==(7,h)):.0%}" for h in range(3,8)],'tree minus line',P(paired(R,7,3,7)))
 for d in(3,5,7,15):
  F=collections.Counter();pick=[];calc=[];jump=ch=0
  for r in R:
   if r['size']!=d:continue
   x=X[r['id']];eq={e[0]:e for e in x['eqs']};known={n for n,_ in x['given']};first=None
   for s in r['log']:
    e=eq[s['name']];un=[q for q in x['eqs'] if q[0] not in known];rd=[q for q in un if q[1] in known and q[3] in known]
    if len(un)>1 and first is None:pick.append((s['ready'],len(rd)/len(un)))
    if s['ready'] and first is None:calc.append(s['local'])
    if first is None:
     if not s['ready'] and not s['true']:first='chose too early'+(' (the asked one)' if s['name']==x['target'] else '')
     elif s['ready'] and not s['local']:first='miscalculated'
    known.add(s['name'])
   if not r['ok']:F[first]+=1
  print(f"   {d:2} eq: picks a solvable one {st.mean(a for a,_ in pick):.1%} (random {st.mean(b for _,b in pick):.0%}); calculates right {st.mean(calc):.1%}; first mistake in failures {dict(F)}")
