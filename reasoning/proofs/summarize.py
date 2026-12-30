from verify import *
import random
def extra(z):
 t=z['trial'];w=coords(t)
 a,b=sorted([w[base[t][k]] for k in ['first','second']])
 steps=[(w[x],w[y]) for x,y in re.findall(r'(E\d\d)\s*<\s*(E\d\d)',z['certificate'])]
 edges={(i,i+1) for i in range(63)};jump=[]
 for ix,(x,y) in enumerate(steps):
  if x>=y:continue
  dist={x:0}
  for i in range(x+1,y+1):
   dist[i]=1+min(dist[j] for j in range(x,i) if (j,i) in edges)
  if dist[y]>2:jump.append((ix,dist[y]))
  edges.add((x,y))
 z['only_final_jump']=int(len(jump)==1 and jump[0][0]==len(steps)-1 and steps[-1]==(a,b))
 z['max_local_depth']=max([math.ceil(math.log2(n)) for i,n in jump]+[1 if steps else 0])
 z['certificate_type']='valid' if z['strict'] else ('only final jump' if z['only_final_jump'] else 'other')
 return z
def main():
 tr=rows();cr=list(map(extra,results()))
 assert len(tr)==len(set(r['trial'] for r in tr))==224
 assert len(cr)==len(set((r['trial'],r['condition']) for r in cr))==128
 for d in [3,4]:
  for mode in ['open','rule']:
   rr=[i for i in cr if i['depth']==d and i['condition']==mode]
   print(mode,d,Counter(i['certificate_type'] for i in rr),Counter(i['max_local_depth'] for i in rr))
   assert len(rr)==32
 write('Proof-certificates.csv',sorted(cr,key=lambda i:(i['trial'],i['condition'])))
 write('Trace-statistics.csv',sorted(tr,key=lambda i:i['trial']))
 rr=[r for r in tr if r['depth']>=3 and r['correct']]
 print('correct deep',len(rr),{k:sum(r[k] for r in rr) for k in ['chain','path','full2','full','binary','binary2','links_all']})
 for mode in ['open','rule']:
  rr=[i for i in cr if i['condition']==mode]
  print(mode,Counter((i['strict'],i['only_final_jump']) for i in rr),Counter((i['depth'],i['tree_depth']) for i in rr),sum(i['tree_depth']==i['dist']-1 for i in []))
  print('serial',sum(i['strict'] and i['tree_depth']==base[i['trial']]['distance']-1 for i in rr))
  print('min',sum(i['strict'] and i['tree_depth']==i['depth'] for i in rr))
  print('strict items sham',sum(verify(i['trial'],'\n'.join(i['certificate'].splitlines()[-2::-1]+i['certificate'].splitlines()[-1:]))['strict'] for i in rr if i['strict']))
 print('pairs',Counter((next(i['strict'] for i in cr if i['condition']=='open' and i['trial']==t),next(i['strict'] for i in cr if i['condition']=='rule' and i['trial']==t)) for t in set(i['trial'] for i in cr)))
if __name__=='__main__':main()
