import csv,collections,statistics as st,sys,random,json,math,re
from experiment import tasks,design,root,model
def verify(r):
 lines=r['prompt'].splitlines()
 assert len(lines)==11
 expr=dict(s.split(' = ') for s in lines[1:-1])
 t=re.search('value of (.)',lines[-1])[1]
 assert len(expr)==9 and sum(s.isdigit() for s in expr.values())==6
 def walk(k):
  s=expr[k]
  if s.isdigit():return int(s),0,{k},set()
  x,y=s.split(' + ')
  v,d,p,q=walk(x)
  w,e,u,z=walk(y)
  assert not (p&u or q&z)
  return v+w,1+max(d,e),p|u,q|z|{k}
 ans,h,leaves,ops=walk(t)
 assert (len(ops),h)==design[r['case']] and len(leaves)==len(ops)+1
 assert ans==r['gold'] and r['ok']==(str(ans)==r['answer'])
 assert r['finish'] in ('stop','length') and r['reasoning']==0 and r['input']==76 and r['model']==model
 return (tuple(expr),{k:s for k,s in expr.items() if s.isdigit()},t,ans)
def summarize(R,strict=True):
 print('records',len(R))
 rows=collections.defaultdict(dict)
 for r in R:
  assert r['case'] not in rows[r['family']]
  rows[r['family']][r['case']]=r
 if strict:assert len(rows)==512 and len(R)==2048
 groups=[]
 for i,g in sorted(rows.items()):
  if len(g)!=4:continue
  check=[verify(g[k]) for k in design]
  assert all(x==check[0] for x in check)
  assert all(all(g[x['case']][k]==v for k,v in x.items()) for x in tasks(i))
  groups.append([g[k]['ok'] for k in design])
 print('families',len(groups))
 for k,v in zip(design,zip(*groups)):
  p=st.mean(v);print(k,sum(v),len(v),round(100*p,2))
 for a,b in [(1,2),(2,3),(1,3)]:
  ds=[g[a]-g[b] for g in groups]
  m=100*st.mean(ds); err=196*st.stdev(ds)/math.sqrt(len(ds))
  print(list(design)[a],'-',list(design)[b],round(m,2),round(m-err,2),round(m+err,2),collections.Counter(ds))
 # Leave one family out and estimate each bin probability from the other families.
 for k,cells in [('depth',[[0],[1,2],[3]]),('size',[[0],[1],[2,3]]),('both',[[0],[1],[2],[3]])]:
  loss=[]
  for C in cells:
   hits=sum(g[j] for g in groups for j in C)
   for g in groups:
    pred=(hits-sum(g[j] for j in C))/((len(groups)-1)*len(C))
    loss.extend([(g[j]-pred)**2 for j in C])
  print(k,st.mean(loss))
 if strict:
  with (root/'Direct-complexity.csv').open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(R[0]));w.writeheader();w.writerows(sorted(R,key=lambda r:(r['family'],list(design).index(r['case']))))
 return groups
if __name__=='__main__':summarize([json.loads(s) for s in (root/'direct.jsonl').read_text().splitlines()],len(sys.argv)==1)
