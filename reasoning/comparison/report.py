from analyze import *
from swap import new
import itertools
ind,ex,cmp=map(load,['indexed','extract','compare'])
methods=dict(direct=base,guided=g,replay=r,indexed=ind,extracted=cmp,high=h,oracle=o,only=only)
def outcomes(t):
 x=base[t]; seq=trueorder(t); order=l[t[:2]+'-0']['order']
 assert x['gold']==('Y' if seq.index(x['first'])<seq.index(x['second']) else 'N')
 assert abs(seq.index(x['first'])-seq.index(x['second']))==x['distance']
 assert x['depth']==math.ceil(math.log2(x['distance']))
 out={k:x[k] for k in ('trial','world','depth','distance','first','second','gold')}
 for k,d in methods.items():
  v=d[t]
  assert v['model']==model
  if k!='high':assert v.get('reasoning',v.get('reasoning_tokens'))==0
  out[k+'_answer']=v['answer'];out[k+'_correct']=correct(t,v['answer'])
 out.update(high_reasoning_tokens=h[t]['reasoning'],high_finish=h[t]['finish'],guided_finish=g[t]['finish'],guided_exact=int(seq==g[t]['order']),timeline_exact=int(seq==order),external_readout=pos(t,order),retrieved_positions=ex[t]['answer'],true_positions=' '.join(str(seq.index(x[q])+1) for q in ['first','second']))
 return out
def write(name,rows):
 with open(root/name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader();w.writerows(rows)
def summary():
 assert len(base)==224 and all(set(d)==set(base) for d in methods.values())
 assert len(l)==32 and len(swap)==64 and len(ex)==224
 assert all(a['reasoning']==0 for seq in l.values() for a in seq['calls'])
 rows=[outcomes(t) for t in sorted(base)]
 write('DeepSeek-reasoning.csv',rows)
 for d in list(range(7))+['All','Deep','Exact']:
  part=[row for row in rows if d=='All' or d==row['depth'] or d=='Deep' and row['depth']>=3 or d=='Exact' and row['timeline_exact']]
  print(d,len(part),{k:sum(row[k+'_correct'] for row in part) for k in methods},'ranks exact',sum(row['true_positions']==row['retrieved_positions'] for row in part))
 print(Counter((row['timeline_exact'],row['true_positions']==row['retrieved_positions'],row['extracted_correct']) for row in rows))
 contrasts=[]
 for t,x in sorted(base.items()):
  if x['depth']!=5:continue
  p,rad,n=new(t)
  a,b=swap[t+'/none'],swap[t+'/high']
  assert a['prompt']==b['prompt']==p
  contrasts.append(dict(trial=t,radius=rad,changed_facts=n,gold=x['gold'],swapped_gold={'Y':'N','N':'Y'}[x['gold']],direct=x['answer'],swapped_direct=a['answer'],high=h[t]['answer'],swapped_high=b['answer'],prompt=x['prompt'],swapped_prompt=p))
 write('swaps.csv',contrasts)
 for m in ['direct','high']:
  print(m,Counter((v[m]==v['gold'],v['swapped_'+m]==v['swapped_gold']) for v in contrasts))
 print('median high', [st.median(h[t]['reasoning'] for t in base if base[t]['depth']==d) for d in range(7)])
 print('outputs',[(k,Counter(j['answer'] for j in v.values())) for k,v in methods.items()])
if __name__=='__main__':summary()
