from run import *
import run
# Six fixed answer-only examples on independent families. Two examples of each answer.
def example_set():
 msgs=[]
 for i,j in enumerate([0,2,0,2,0,2]):
  r=list(generate(1026+i))[j]
  msgs.extend([dict(role='user',content=r['prompt']),dict(role='assistant',content=r['gold'])])
 return msgs
if __name__=='__main__':
 m=sys.argv[1];fire.model='accounts/fireworks/models/'+models[m];n=int(sys.argv[2]);workers=int(sys.argv[3])
 out=root/('demos-'+m+'.jsonl')
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(x['family'],x['pattern'])for x in rows}
 todo=[x for i in range(n) for x in generate(i) if (i,x['pattern']) not in done and (len(sys.argv)<5 or x['pattern'] in (0,1,2,4,7))]
 random.Random(341).shuffle(todo);todo.sort(key=lambda x:x['family']//10)
 fail=0
 fire.pre=example_set()
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(workers) as p:
  for j in cf.as_completed([p.submit(go,x)for x in todo]):
   try:r=j.result()
   except Exception as e:
    fail+=1
    if fail<5:print(repr(e)[:240],flush=True)
    continue
   f.write(json.dumps(r)+'\n');rows.append(r)
   if len(rows)%300==0:print(m,len(rows),flush=True)
 print(m,len(rows),fail,set(r['input'] for r in rows),[sum(r['ok'] for r in rows if r['pattern']==j) for j in range(len(patterns))])
