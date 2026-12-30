"""original 8-player items answered directly, after k worked examples of the same label from other families. python3 mainshots.py <model> <k> <workers> <shard> <shards>"""
import json,random,sys,time,collections,concurrent.futures as cf
from implicit import ask,HERE
model,k,workers,sh,shs=sys.argv[1],*map(int,sys.argv[2:]);I=json.load(open('../items.json'))
def shots(i):
 rng=random.Random(i['id']);pool=[x for x in I if x['label']==i['label'] and x['family']!=i['family']];out=[]
 for z in('upset','favourite','equal','equal')*(k//4):
  c=[x for x in pool if x['stratum']==z and x not in out] or [x for x in pool if x not in out];out.append(rng.choice(c))
 rng.shuffle(out);f=[j%2 for j in range(k)];rng.shuffle(f)
 return [m for x,s in zip(out,f) for m in(dict(role='user',content=x['swapped' if s else 'prompt']),dict(role='assistant',content=x['gold']))]
def go(i,o):
 r=ask(model,shots(i)+[dict(role='user',content=i['prompt' if o=='given' else 'swapped'])],sorted((i['gold'],i['other'])))
 return dict(id=i['id'],order=o,family=i['family'],label=i['label'],stratum=i['stratum'],ok=int(r['answer']==i['gold']))
if __name__=='__main__':
 t=time.time();R=[];bad=0
 with cf.ThreadPoolExecutor(workers) as P:
  for j in cf.as_completed([P.submit(go,i,o) for n,i in enumerate(I) if n%shs==sh for o in('given','swapped')]):
   try:R.append(j.result())
   except Exception as e:bad+=1;print(str(e)[:150]) if bad<3 else 0
 with open(f'{HERE}/main.{model}.k{k}.{sh}.jsonl','w') as f:f.writelines(json.dumps(r)+'\n' for r in R)
 print(model,k,sh,len(R),'failed',bad,round(time.time()-t),'s')
