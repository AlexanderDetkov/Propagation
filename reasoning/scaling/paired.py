from analyze import *
from flip import reverse_queries
F=load('high_flip')
def compare():
 assert len(F)==100 and len({(r['world'],r['n']) for r in F})==100
 P=[r for r in H if r['gap']==24]+F
 fp=[]
 for r in F:
  w,n=r['world'],r['n']
  expected=reverse_queries(w-1)[w-1,n,24]
  assert all(r[k]==v for k,v in expected.items() if k!='prompt')
  assert r['input']==6*n+66 and r['model']==model and r['correct']==(r['answer']==r['gold'])
  fp.append(expected)
 with (root/'flip-prompts.jsonl').open('w') as f:
  for r in sorted(fp,key=lambda r:(r['world'],r['n'])):f.write(json.dumps(r)+'\n')
 out=[]
 for n in sizes:
  rows=[r for r in P if r['n']==n]
  pairs=[]
  for w in range(1,21):
   y,z=sorted([r for r in rows if r['world']==w],key=lambda r:r['gold'],reverse=True)
   assert (y['gold'],z['gold'])==('Y','N') and y['first']==z['second'] and y['second']==z['first']
   pairs.append((y['reasoning'],z['reasoning']))
  a,b=map(st.median,zip(*pairs))
  out.append(dict(n=n,yes=a,no=b,ratio_of_medians=b/a,median_pair_ratio=st.median(b/a for a,b in pairs),longer_no=sum(b>a for a,b in pairs),correct=sum(r['correct'] for r in rows),capped=sum(r['finish']=='length' for r in rows)))
  for label in 'YN':
   s=[r['span'] for r in rows if r['world']>=13 and r['gold']==label]
   print(n,label,sorted(s))
  print(out[-1])
 write('Scaling-paired.csv',out)
 write('Scaling-direction.csv',[dict(n=n,depth=d,gold=k,**summary(g)) for (n,d,k),g in sorted(group(H,lambda r:(r['n'],r['depth'],r['gold'])).items())])
 write('Scaling-trials.csv',sorted([dict(stage='sweep',**r) for r in D+H]+[dict(stage='reversal',**r) for r in F],key=lambda r:(r['stage'],r['effort'],r['n'],r['gap'],r['world'])))
 return out
if __name__=='__main__':compare()
