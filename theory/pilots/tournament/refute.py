"""assume the loser won, then only complete rows. how many rounds until some row is impossible?"""
import json,collections
from logic import INF
def refute(it,assume=True):
 b=[tuple(x) for x in it['true']];P=sorted({p for x in b for p in x});tot={p:sum(x[0]==p for x in b) for p in P}
 won={(b[m][0],b[m][1]) for m in it['shown']}
 if assume:won|={(it['other'],it['gold'])}
 for t in range(1,30):
  new=set()
  for p in P:
   w=sum(x[0]==p for x in won);op=[o for o in P if o!=p and (p,o) not in won and (o,p) not in won]
   if w>tot[p] or w+len(op)<tot[p]:return t
   if w==tot[p]:new|={(o,p) for o in op}
   elif w+len(op)==tot[p]:new|={(p,o) for o in op}
  if any((y,x) in new for x,y in new):return t
  if not new:return INF
  won|=new
 return INF
if __name__=='__main__':
 g=collections.defaultdict(collections.Counter)
 for i in json.load(open('items.json')):
  r=refute(i);assert i['label']!='und' or r==INF
  assert refute(i,False)==INF
  g[i['label']][r if r<INF else 'none']+=1
 for l,c in g.items():print(l,'rounds to contradiction',sorted(c.items(),key=str))
 from analyze import H,I,ols,st
 F=[r for r in H if r['finish']=='stop' and r['label'] not in('0','und') and refute(I[r['id']])<INF]
 for r in F:r['ref']=refute(I[r['id']])
 for n in sorted({r['ref'] for r in F}):v=[r['reasoning'] for r in F if r['ref']==n];print('refutation rounds',n,'n',len(v),'median tokens',st.median(v))
 G=[r for r in F if r['depth']];y=[r['reasoning'] for r in G]
 for nm,f in(('depth',lambda r:[r['depth']]),('refutation rounds',lambda r:[r['ref']]),('both',lambda r:[r['depth'],r['ref']])):b,r2=ols([f(r) for r in G],y);print(nm,'R2',round(r2,3),[round(x) for x in b],len(G))
