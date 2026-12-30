from paired import *
from position import shifted
import csv
def check():
 a=[r for r in H+F if r['n']==512 and r['gap']==24 and r['gold']=='N']
 pos=[]
 for t in [12,475]:
  rows=load('high_tail'+str(t))
  assert len(rows)==20 and len({x['world'] for x in rows})==20
  for r in rows:
   w=r['world']-1
   p=shifted(w,t)[w,512,24]
   assert all(r[k]==v for k,v in p.items() if k!='prompt')
   old=generate(w)[w,512,24]['prompt'].splitlines()
   new=p['prompt'].splitlines()
   assert len(old)==len(new) and sum(u!=v for u,v in zip(old[1:-1],new[1:-1]))==1
   e=dict(re.findall(r'^(E\d+) < (E\d+)$',p['prompt'],re.M))
   names=list(set(e)-set(e.values()))
   for i in range(511):names.append(e[names[-1]])
   assert len(set(names))==512 and names[511-t]==r['first'] and names[511-t-24]==r['second']
   assert r['input']==3138 and r['model']==model and r['correct']==(r['answer']=='N')
   pos.append(p)
  a+=rows
 with (root/'position-prompts.jsonl').open('w') as f:
  for r in sorted(pos,key=lambda r:(r['world'],r['tail'])):f.write(json.dumps(r)+'\n')
 out=[]
 for t in [12,None,475]:
  b=[r for r in a if r.get('tail')==t]
  print(t,sorted(r['reasoning'] for r in b),sorted(r['span'] for r in b if 'span' in r),summary(b))
  out.append(dict(tail=t or 'center',**summary(b)))
 pairs=[tuple(x['reasoning'] for x in sorted(g,key=lambda r:r.get('tail',245))) for w,g in sorted(group(a,lambda r:r['world']).items())]
 print(pairs)
 print('ordered',sum(x<y<z for x,y,z in pairs),'far>near',sum(z>x for x,y,z in pairs))
 write('Scaling-position.csv',out)
 trials=[dict(stage='sweep',**r) for r in D+H]+[dict(stage='reversal',**r) for r in F]+[dict(stage='position',**r) for r in a if 'tail' in r]
 assert len(trials)==2340
 write('Scaling-trials.csv',sorted(trials,key=lambda r:(r['stage'],r['effort'],r['n'],r['gap'],r['world'],r.get('tail',0))))
 return pairs
if __name__=='__main__':check()
