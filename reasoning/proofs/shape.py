from sample import *
from collections import Counter
def coords(t):
 pairs=re.findall(r'(E\d+) < (E\d+)',base[t]['prompt'])
 m=dict(pairs);o=list(set(m)-set(m.values()))
 for i in range(63):o.append(m[o[-1]])
 return {a:i for i,a in enumerate(o)}
def shape(r):
 t=r['t'];seq=coords(t);a,b=[seq[base[t][k]] for k in ['first','second']]
 raw=r['trace']; tok=list(re.finditer(r'\bE\d{1,3}\b',raw));q=[seq.get(z[0],-999) for z in tok]
 edges=[(i,raw[x.end():y.start()].strip(),q[i+1]-q[i]) for i,(x,y) in enumerate(zip(tok,tok[1:]))]
 print(t,'query',a,b,'n',len(q),'adj delimiters',Counter(k for _,k,d in edges if abs(d)==1 and len(k)<=6).most_common(5),'nonadj',[(i,q[i],q[i+1]) for i,k,d in edges if abs(d)>1 and k in ['<','>','→','->','before','after']][:8])
 print('runs',[(i,q[i],j,q[j]) for i,j in ranges(q) if j-i>=3][:6])
def ranges(q):
 runs=[];start=0
 for j in range(1,len(q)):
  if abs(q[j]-q[j-1])!=1 or j-start>=2 and q[j]==q[j-2]:
   runs.append((start,j-1));start=j-1 if abs(q[j]-q[j-1])==1 else j
 if q:runs.append((start,len(q)-1))
 return runs
if __name__=='__main__':
 for r in list(map(json.loads,open('traces.jsonl')))[:14]:shape(r)
