import json,re,collections,statistics as st,numpy as np
from stats import *
from gen import values
D=json.load(open('items.json'));X={x['id']:x for x in D['items']}
R=load('filled.jsonl');print('A. filled: shallow minus deep')
for r in(3,4,5):
 for d in(7,15,None):
  a={(q['size'],q['family'],q['deep']):q['ok'] for q in R if q['left']==r and d in(None,q['size'])};g=[dict(family=(s,f),z=a[s,f,False]-v) for (s,f,z),v in a.items() if z];print(f'  r={r} list {d}: {P(ci(g,lambda q:q["z"]))}',end='')
 print()
print('B. same depth 3, more equations / same equations, more depth')
for c in('shots','sorted','reversed'):
 T=load(f'{c}.{M}.jsonl');f=lambda s,h:f"{ci([r for r in T if (r['size'],r['height'])==(s,h)])[0]:.0%}";print(f"  {c:9} depth 3 with 3,4,5,7 equations: {f(3,3)} {f(4,3)} {f(5,3)} {f(7,3)} | 5 equations depth 3,4,5: {f(5,3)} {f(5,4)} {f(5,5)} | 4 eq: {f(4,3)} {f(4,4)}")
print('   logistic fit sizes 3-5, change in log-odds per unit [95% family bootstrap]')
def logit(A,y):
 b=np.zeros(A.shape[1])
 for _ in range(12):p=1/(1+np.exp(-A@b));b+=np.linalg.solve((A*(p*(1-p))[:,None]).T@A+1e-6*np.eye(len(b)),A.T@(y-p))
 return b
rg=np.random.default_rng(0)
for c in('shots','sorted','reversed'):
 T=[r for r in load(f'{c}.{M}.jsonl') if 3<=r['size']<=5];fam=collections.defaultdict(list)
 for r in T:fam[r['size'],r['family']].append((1,r['size'],r['height'],r['ok']))
 F=list(fam.values());z=lambda F:logit(*(lambda a:(a[:,:3],a[:,3]))(np.array([q for g in F for q in g],float)));b=z(F);B=np.array([z([F[i] for i in rg.integers(0,len(F),len(F))]) for _ in range(200)]);lo,hi=np.percentile(B,[2.5,97.5],0);print(f'   {c:9} per equation {b[1]:+.2f} [{lo[1]:+.2f},{hi[1]:+.2f}]   per depth {b[2]:+.2f} [{lo[2]:+.2f},{hi[2]:+.2f}]')
print('C. size 4 height 3 by shape (shots): wide at the top vs wide at the bottom')
for c in('shots','sorted','reversed'):
 T=load(f'{c}.{M}.jsonl');g=collections.defaultdict(list)
 for r in T:
  if (r['size'],r['height'])==(4,3):e=X[r['id']]['eqs'];n={q[0] for q in e};g['top' if e[-1][1] in n and e[-1][3] in n else 'bottom'].append(r)
 print('  ',c,{k:P(ci(v)) for k,v in g.items()})
print('D. nudge by whether the number enters the answer with + or -; way score');S={r['id']:r for r in load(f'shots.{M}.jsonl')};N=load('nudge.jsonl')
for r in N:
 x=X[r['base']];i=int(r['id'].rsplit('-',1)[1]);n=x['given'][i][0];par={c:e for e in x['eqs'] for c in(e[1],e[3])};s=1;t=n
 while t in par:e=par[t];s*=-1 if e[2]=='-' and e[3]==t else 1;t=e[0]
 r['sign']=s;m=r['answer']-S[r['base']]['answer'];r['way']=(m*r['want']>0)-(m*r['want']<0)
for d,h in((3,2),(3,3),(5,3),(5,5),(7,3),(7,7)):
 for s in(1,-1):print(f'  size {d} height {h} sign {s:+}: '+'  '.join(f"d{k}:{st.mean(q):+.2f}({len(q)})" for k in range(1,8) if (q:=[r['way'] for r in N if (r['size'],r['height'],r['dist'],r['sign'])==(d,h,k,s)])))
print('   mean over all inputs: '+'  '.join(f"{d}/{h}:{st.mean(r['way'] for r in N if (r['size'],r['height'])==(d,h)):+.2f}" for d,h in((3,2),(3,3),(5,3),(5,5),(7,3),(7,7))))
print('E. reasoning traces');H=load(f'high.{M}.jsonl');rows=[]
for r in H:
 x=X[r['id']];v=values(x);eq={e[0]:e for e in x['eqs']};known=dict(map(tuple,x['given']));first={};bad=early=multi=0
 for l in re.split(r'[\n;.,]',r['trace']):
  hit=[(m[1],int(m[2])) for m in re.finditer(r'(\w+)\s*=[^=\n]*?(?:=[^=\n]*?)*=\s*(-?\d+)\b',l) if m[1] in eq]+[(m[1],int(m[2])) for m in re.finditer(r'\b(\w+)\s*=\s*(-?\d+)\s*$',l) if m[1] in eq]
  for n,z in hit:
   if n in first:continue
   first[n]=z;early+=not(eq[n][1] in known and eq[n][3] in known);bad+=z!=v[n];known[n]=v[n]
 rows.append(dict(size=x['size'],height=x['height'],found=len(first),bad=bad,early=early,tokens=r['tokens'],family=r['family'],id=r['id']))
full=[q for q in rows if q['found']==q['size']];print('  every equation solved visibly in',len(full),'of',len(rows),'| values wrong',sum(q['bad'] for q in full),'| stated before inputs',sum(q['early'] for q in full),'of',sum(q['size'] for q in full),'| missing by size',collections.Counter(q['size'] for q in rows if q['found']<q['size']))
json.dump(rows,open('traces.json','w'));print('  tokens, tree minus line',{d:tuple(round(z) for z in ci([dict(family=q['family'],z=q['tokens']-w['tokens']) for q in rows for w in rows if q['size']==w['size']==d and q['height']==a and w['height']==b and q['family']==w['family']],lambda q:q['z'])) for d,a,b in((3,2,3),(4,3,4),(5,3,5),(7,3,7),(15,4,15))})
A=np.array([(1,q['size'],q['height']) for q in rows],float);y=np.array([q['tokens'] for q in rows],float)
for nm,c in(('size only',[0,1]),('depth only',[0,2]),('both',[0,1,2])):b,*_=np.linalg.lstsq(A[:,c],y,rcond=None);print(f'  tokens ~ {nm}: {np.round(b,1)} R2 {1-((y-A[:,c]@b)**2).sum()/((y-y.mean())**2).sum():.2f}')
q=next(q for q in rows if q['found']<q['size']) if len(full)<len(rows) else None
if q:print(q,'\n',next(r for r in H if r['id']==q['id'])['trace'][-700:])
