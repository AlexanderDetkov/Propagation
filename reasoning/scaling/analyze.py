from stats import *
import csv,itertools
from collections import defaultdict
D,H=load('none'),load('high')+load('high_extra')
def group(a,key):
 out=defaultdict(list)
 for r in a:out[key(r)].append(r)
 return out
def summary(a):
 n=len(a)
 return dict(count=n,correct=sum(r['correct'] for r in a),accuracy=sum(r['correct'] for r in a)/n,prompt=st.median(x['input'] for x in a),median=st.median(x['reasoning'] for x in a),mean=st.mean(x['reasoning'] for x in a),q25=st.quantiles([x['reasoning'] for x in a],method='inclusive')[0] if n>1 else None,q75=st.quantiles([x['reasoning'] for x in a],method='inclusive')[2] if n>1 else None,capped=sum(x['finish']=='length' for x in a))
def cv(a,start):
 a=[r for r in a if r['depth']>=start]
 fs=dict(depth=lambda r:r['depth'], gap=lambda r:r['gap'],relative_depth=lambda r:r['depth']-int(math.log2(r['n'])),constant=lambda r:0)
 SE={k:[] for k in fs}
 for n in sizes:
  for b in range(6):
   train=[r for r in a if r['n']!=n and (r['world']-1)//4!=b]
   test=[r for r in a if r['n']==n and (r['world']-1)//4==b]
   mu={k:{i:st.mean(row['correct'] for row in g) for i,g in group(train,f).items()} for k,f in fs.items()}
   for r in test:
    if all(f(r) in mu[k] for k,f in fs.items()):
     for k,f in fs.items():SE[k].append((mu[k][f(r)]-r['correct'])**2)
 return {k:(len(lst),round(st.mean(lst),6)) for k,lst in SE.items()}
def write(file,rows):
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with open(root/file,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def outputs():
 for a in [D,H]:
  print(a[0]['effort'],len(a),Counter(r['answer'] for r in a).most_common(6),Counter(r['finish'] for r in a))
  for n in sizes:
   g=[r for r in a if r['n']==n]
   print(n,sum(r['correct'] for r in g),len(g),' '.join(f"{d}:{sum(r['correct'] for r in rr)}/{len(rr)}({st.median(r['reasoning'] for r in rr):.0f})" for d,rr in sorted(group(g,lambda r:r['depth']).items())))
  print('by depth',[(d,sum(y['correct'] for y in g),len(g)) for d,g in sorted(group(a,lambda r:r['depth']).items())])
 print('CV0',cv(D,0),'CV1',cv(D,1))
 print('Coverage at depths 3–5, full,query,tests,median longest fraction')
 for n in sizes:
  c=[r for r in H if 'full' in r and r['n']==n and 3<=r['depth']<=5]
  if c:print(n,sum(r['full'] for r in c),sum(r['covers'] for r in c),len(c),st.median(r['span']/(n-1) for r in c))
 print('by gap direct',[(gap,sum(r['correct'] for r in rr),len(rr)) for gap,rr in sorted(group(D,lambda r:r['gap']).items())])
 print('cap',[(r['n'],r['gap'],r['reasoning'],r['finish']) for r in H if not r['correct']][:20])
if __name__=='__main__':outputs()
