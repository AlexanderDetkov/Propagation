"""Run 4 matched direct questions per family, randomized across families and conditions."""
from fire import *
import string
design={'one':(1,1),'two':(2,2),'fork':(3,2),'chain':(3,3)}
def tasks(i):
 rng=random.Random(871052+i)
 names=rng.sample(string.ascii_uppercase,9)
 a,b,c,d,e,f,u,v,t=names
 while True:
  w,x,y,z=rng.sample(range(1,21),4)
  nums=[w,x,y,z,w+x,y+z]
  if len(set(nums))==6:break
 order=rng.sample(names,9)
 swap=[rng.randrange(2) for _ in range(3)]
 for case,pair in [('one',(e,f)),('two',(u,f)),('fork',(u,v)),('chain',(v,d))]:
  edges={u:(a,b),v:((u,c) if case=='chain' else (c,d)),t:pair}
  expr=dict(zip(names[:6],map(str,nums)))
  for j,(k,terms) in enumerate(edges.items()):
   expr[k]=' + '.join(terms[::-1] if swap[j] else terms)
  prompt='Each letter has a value. The equations are shuffled.\n'+'\n'.join(f'{k} = {expr[k]}' for k in order)+f'\nWhat is the value of {t}? Answer with only the number.'
  size,depth=design[case]
  yield dict(family=i,case=case,additions=size,depth=depth,gold=w+x+y+z,prompt=prompt)
def submit(r):
 z=ask(r['prompt'],effort='none',limit=6)
 return dict(**r,**z,ok=int(z['answer']==str(r['gold'])))
if __name__=='__main__':
 hi=int(sys.argv[1])
 out=root/'direct.jsonl'
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(r['family'],r['case']) for r in rows}
 todo=[r for i in range(hi) for r in tasks(i) if (i,r['case']) not in done]
 random.Random(23421).shuffle(todo)
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(20) as pool:
  js=[pool.submit(submit,r) for r in todo]
  for j in cf.as_completed(js):
   try:r=j.result()
   except Exception as e:print(str(e)[:150],flush=True);continue
   f.write(json.dumps(r)+'\n');rows.append(r)
   if len(rows)%200==0:print(len(rows),flush=True)
 for k in design:
  g=[r for r in rows if r['case']==k]
  print(k,len(g),sum(r['ok'] for r in g),set(r['input'] for r in g),set(r['reasoning'] for r in g))
