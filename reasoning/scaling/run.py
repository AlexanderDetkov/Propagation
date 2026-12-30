from fire import *
import math
sizes=[32,64,128,256,512]
gaps=[1,2,3,4,5,8,12,24,48,96,192,384]
def generate(w):
 rng=random.Random(37051+w)
 ids=rng.sample(['E%03d'%i for i in range(1000)],512)
 perm=rng.sample(range(511),511)
 out={}
 for gap in gaps:
  m=min(n for n in sizes if gap*4<=3*n)
  i=(512-m)//2+rng.randrange(1,m-gap-1)
  flip=(random.Random(50137+w//2*1000+gap).randrange(2)+w)%2
  a,b=ids[i],ids[i+gap]
  if flip:a,b=b,a
  for n in sizes:
   if n<m:continue
   left=(512-n)//2
   facts=[ids[j]+' < '+ids[j+1] for j in perm if left<=j<left+n-1]
   p=f'These {n} events occurred in a strict total order. X < Y means X happened before Y. The following facts are in random order.\n'+'\n'.join(facts)+f'\nDid {a} happen before {b}? Answer only Y or N.'
   out[(w,n,gap)]=dict(world=w+1,n=n,gap=gap,depth=math.ceil(math.log2(gap)),first=a,second=b,gold='N' if flip else 'Y',prompt=p)
 return out
def main(effort,rep,workers,tag='',offset=0):
 cases={k:x for i in range(offset,rep) for k,x in generate(i).items()}
 dst=root/(effort+tag+'.jsonl')
 done={(x['world']-1,x['n'],x['gap']) for x in map(json.loads,dst.read_text().splitlines())} if dst.exists() else set()
 todo=[k for k in cases if k not in done];random.Random(224).shuffle(todo)
 todo.sort(key=lambda k:k[0]//4)
 cap=8192 if effort=='high' else 6
 def trial(key):
  x=cases[key].copy()
  z=ask(x.pop('prompt'),effort,cap)
  return dict(**x,**z,effort=effort,limit=cap,correct=int(x['gold']==z['answer'].strip().upper()))
 print('jobs',len(todo),'workers',workers,flush=True)
 with dst.open('a',buffering=1) as f,cf.ThreadPoolExecutor(max_workers=workers) as pool:
  jobs={pool.submit(trial,k):k for k in todo}
  for j in cf.as_completed(jobs):
   try:r=j.result()
   except Exception as e:
    print('failed',jobs[j],str(e)[:250],flush=True);continue
   f.write(json.dumps(r)+'\n');done.add(jobs[j])
   if len(done)%25==0:print(len(done),r['n'],r['reasoning'],r['finish'],flush=True)
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
