"""every condition without worked examples next to its 8-example version"""
import json,collections,statistics as st
from stats import *
D=json.load(open('items.json'));X={x['id']:x for x in D['items']};S=(1,2,3,4,5,7,15)
print('accuracy by equations',S)
def L(n):return [r for r in load(f'{n}.{M}.jsonl') if not n.startswith(('iter','guid')) or r['family']<48]
for t,a,b in(('no reasoning, shuffled','direct','shots'),('no reasoning, solving order','sorted0','sorted'),('no reasoning, reverse order','reversed0','reversed'),('one value per call, model picks','iterate','iterate8'),('one value per call, step picked','guided0','guided')):
 for n,c in(('none',a),('8',b)):
  R=L(c);print(f"  {t:32} examples {n:4}",'  '.join(P(ci([r for r in R if r['size']==d])) for d in S))
print('\ntree minus line, sizes 3 4 5 7 15; then log-odds per equation / per depth (sizes 3-5)')
from more_fit import fit
for c in('direct','sorted0','reversed0'):
 R=L(c);print(f'  {c:10}','  '.join(P(paired(R,d,h,k)) for d,h,k in((3,2,3),(4,3,4),(5,3,5),(7,3,7),(15,4,15))),fit(R));f=lambda s,h:f"{ci([r for r in R if (r['size'],r['height'])==(s,h)])[0]:.0%}";print('             depth 3 with 3,4,5 equations',f(3,3),f(4,3),f(5,3),'| 5 equations at depth 3,4,5',f(5,3),f(5,4),f(5,5))
for c in('iterate','guided0'):print(f'  {c:10} 7 equations tree minus line',P(paired(L(c),7,3,7)),' 5:',P(paired(L(c),5,3,5)),' 3:',P(paired(L(c),3,2,3)))
R=load('filled0.jsonl');print('\nlong lists without examples');[print('  list of',2*d+1,'lines:','  '.join(f"r={k}: {P(ci([r for r in R if r['size']==d and r['left']==k]))}" for k in(1,2,3,4,5))) for d in(7,15)]
B={r['id']:r for r in L('direct')};N=load('nudge0.jsonl')
for r in N:m=r['answer']-B[r['base']]['answer'];r['way']=(m*r['want']>0)-(m*r['want']<0)
print('\nchanged number, right way minus wrong way');[print(f'  size {d} height {h}:','  '.join(f"d{k}: {t[0]:+.2f} [{t[1]:+.2f},{t[2]:+.2f}]" for k in range(1,8) if (g:=[r for r in N if (r['size'],r['height'],r['dist'])==(d,h,k)]) and (t:=ci(g,lambda r:r['way'])))) for d,h in((3,2),(3,3),(5,3),(5,5),(7,3),(7,7))]
print('\nstep level: choosing and calculating, up to the first mistake; what a miscalculated value was')
for c in('iterate','guided0'):
 for d in(2,3,5,7,15):
  pick=[];calc=[];W=collections.Counter()
  for r in L(c):
   if r['size']!=d:continue
   x=X[r['id']];eq={e[0]:e for e in x['eqs']};k=dict(map(tuple,x['given']));t={**k};ok=True
   from gen import values
   v=values(x)
   for s in r['log']:
    e=eq[s['name']];un=[q for q in x['eqs'] if q[0] not in k]
    if ok and len(un)>1:pick.append(s['ready'])
    if ok and s['ready']:
     calc.append(s['local'])
     if not s['local']:p,q=k[e[1]],k[e[3]];z=s['value'];W['wrong sign' if z in(p+q,p-q,q-p) else 'copied one input' if z in(p,q) else 'value of another quantity' if z in v.values() else 'other']+=1
    if ok and not s['true']:ok=False
    k[s['name']]=s['value']
  print(f"  {c:8} {d:2} eq: picks a solvable one {st.mean(pick):.0%}, calculates right {st.mean(calc):.1%} {dict(W)}")
