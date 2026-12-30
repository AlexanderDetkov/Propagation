from analyze import *
import hashlib
def check():
 assert (len(D),len(H))==(1200,1000)
 prompts={}
 for w in range(24):
  m=generate(w)
  for k,v in m.items():
   p=v['prompt']; pairs=re.findall(r'^(E\d+) < (E\d+)$',p,re.M)
   links=dict(pairs)
   order=list(set(links)-set(links.values()))
   assert len(order)==1 and len(pairs)==len(links)==v['n']-1
   for _ in range(len(links)):order.append(links[order[-1]])
   assert len(order)==len(set(order))==v['n']
   i,j=map(order.index,[v['first'],v['second']])
   assert 0<min(i,j) and max(i,j)<v['n']-1 and abs(i-j)==v['gap'] and v['gold']==('Y' if i<j else 'N')
   assert math.ceil(math.log2(abs(i-j)))==v['depth']
   a,n,g=k
   if (a,n//2,g) in m:
    older=m[(a,n//2,g)]['prompt'].splitlines()
    assert older[-1]==p.splitlines()[-1]
    rest=set(older[1:-1])
    assert [line for line in p.splitlines() if line in rest]==older[1:-1]
   prompts[k]=v
 for arr,cond,M in [(H,'high',20),(D,'none',24)]:
  cells=group(arr,lambda r:(r['n'],r['gap']))
  assert len(cells)==50
  for key,rr in cells.items():
   assert len(rr)==M and len({x['world'] for x in rr})==M and sum(x['gold']=='Y' for x in rr)==M//2
  for r in arr:
   orig=prompts[r['world']-1,r['n'],r['gap']]
   assert all(r[k]==v for k,v in orig.items() if k!='prompt')
   assert r['correct']==(r['answer']==r['gold']) and r['model']==model and r['effort']==cond
   assert r['input']==6*r['n']+(66 if cond=='high' else 40)
   if cond=='none':assert r['reasoning']==0
   if 'span' in r:assert 0<=r['span']<r['n'] and r['mentions']>0
 print('All checks passed.')
 write('Scaling-trials.csv',sorted(D+H,key=lambda r:(r['effort'],r['n'],r['gap'],r['world'])))
 for key in ['depth','gap']:
  out=[]
  for (m,n,k),g in sorted(group(D+H,lambda r:(r['effort'],r['n'],r[key])).items()):
   out.append(dict(effort=m,n=n,**{key:k},**summary(g)))
  write('Scaling-by-'+key+'.csv',out)
 with (root/'prompts.jsonl').open('w') as f:
  for key,x in sorted(prompts.items()):f.write(json.dumps(x)+'\n')
if __name__=='__main__':check()
