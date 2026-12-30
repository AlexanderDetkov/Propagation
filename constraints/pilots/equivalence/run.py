from fire import *
import string,fire
models={'DeepSeek':'deepseek-v4p1-flash-1214','Qwen':'qwen4-max','Kimi':'kimi-k3'}
base=['forward','shuffled','reverse']
def generate(i):
 rng=random.Random(283174+i)
 letters=rng.sample(string.ascii_uppercase,24)
 gold=str(i%4+1)
 values=[gold]+rng.sample(sorted(set('1234')-{gold}),3)
 facts=[x+' = '+(letters[j-1] if j%6 else values[j//6]) for j,x in enumerate(letters)]
 # Interleave the four paths independently of their letters and values.
 order=rng.sample(range(24),24)
 slots=[[j for j,k in enumerate(order) if k//6==g]for g in range(4)]
 for mode in base:
  ids=order.copy()
  if mode!='shuffled':
   for g in range(4):
    for m,k in enumerate(slots[g]):ids[k]=g*6+(m if mode=='forward' else 5-m)
  for depth in range(6):
   lines=[facts[k] for k in ids]
   prompt='Each letter has one value, either 1, 2, 3 or 4. An equation like X = Y means X has the same value as Y.\n'+'\n'.join(lines)+f'\nWhat is the value of {letters[depth]}? Answer with only the digit.'
   pos=list(map(ids.index,range(depth+1)))
   yield dict(family=i,mode=mode,depth=depth,gold=gold,prompt=prompt,path_pos=pos)
def submit(x):
 z=ask(x['prompt'],'none',6)
 assert z['answer'] in list('1234') and z['reasoning']==0 and z['finish']=='stop',str(z)
 return dict(**x,**z,ok=int(z['answer']==x['gold']))
def main(m,n,workers,gen=generate,tag=''):
 fire.model='accounts/fireworks/models/'+models[m]
 out=root/(m+tag+'.jsonl')
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(r['family'],r['mode'],r['depth'])for r in rows}
 todo=[x for i in range(n) for x in gen(i) if (i,x['mode'],x['depth']) not in done]
 random.Random(222).shuffle(todo);todo.sort(key=lambda r:r['family']//8)
 fail=0
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(workers) as p:
  for j in cf.as_completed([p.submit(submit,x)for x in todo]):
   try:r=j.result()
   except Exception as e:
    fail+=1
    if fail<5:print(repr(e)[:200],flush=True)
    continue
   f.write(json.dumps(r)+'\n');rows.append(r)
   if len(rows)%360==0:print(m,len(rows),flush=True)
 print(m,len(rows),fail,set(r['input'] for r in rows))
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
