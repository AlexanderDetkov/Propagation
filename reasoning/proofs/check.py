from shape import *
def evidence(row):
 t=row['t'];x=base[t];seq=coords(t);a,b=sorted([seq[x[k]] for k in ['first','second']]);d=x['depth']
 raw=row['trace']
 tokens=list(re.finditer(r'(?<![A-Za-z0-9])E(\d{1,3})(?!\d)',raw))
 q=[seq.get('E%02d'%int(z[1]),-999) for z in tokens]
 def reach(gap):
  edges={(i,i+1) for i in range(a,b)}
  for j,y in enumerate(q):
   if not a<=y<=b:continue
   for u in q[max(0,j-gap):j]:
    lo,hi=sorted((u,y))
    if lo<a or hi>b or (lo==a and hi==b) or hi-lo<=1:continue
    if any((lo,v) in edges and (v,hi) in edges for v in range(lo+1,hi)):edges.add((lo,hi))
  return int(b-a==1 or any((a,v) in edges and (v,b) in edges for v in range(a+1,b))),len(edges)-(b-a)
 runs=ranges(q)
 # Also consider repeated endpoints in separate links.
 q2=[k for i,k in enumerate(q) if not i or k!=q[i-1]]
 def run_test(v):
  rr=ranges(v)
  def covers(i,j):return min(v[i],v[j])<=a and max(v[i],v[j])>=b
  return int(any(covers(i,j) for i,j in rr)),int(any(j-i>=63 and -999 not in v[i:j+1] for i,j in rr)),max([j-i for i,j in rr]+[0])
 path,all64,maxspan=run_test(q)
 path2,all642,maxspan2=run_test(q2)
 seen=set()
 for i in range(len(q)-1):
  if abs(q[i]-q[i+1])==1:seen.add(min(q[i],q[i+1]))
 one,valid=reach(1)
 return dict(trial=t,depth=d,dist=b-a,correct=int(row['answer']==x['gold']),answer=row['answer'],gold=x['gold'],stop=row['finish'],tokens=row['reasoning'],mentions=len(q),binary=one,valid=valid,binary2=reach(2)[0],binary4=reach(4)[0],path=path,full=all64,maxspan=maxspan,chain=path2,full2=all642,longest=maxspan2,links=sum(j in seen for j in range(a,b)),links_all=int(all(j in seen for j in range(a,b))),queried=int(a in q and b in q))
def rows():
 return [evidence(r) for r in map(json.loads,open('traces.jsonl'))]
if __name__=='__main__':
 rs=rows()
 keys='correct path full chain full2 links_all binary binary2 binary4 queried'.split()
 print(keys)
 for d in [[i] for i in range(7)]+[range(2,7),range(3,7)]:
  g=[r for r in rs if r['depth'] in d]
  if g:print(d,len(g),[sum(r[k] for r in g) for k in keys],st.median(r['valid'] for r in g),st.median(r['longest'] for r in g))
 print('missing',[(r['trial'],r['correct'],r['mentions'],r['links'],r['longest']) for r in rs if r['depth']>=2 and not r['chain']][:50])
