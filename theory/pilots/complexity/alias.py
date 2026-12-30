from run import *
def aliases(i):
 r=random.Random(922411+i)
 labels=r.sample(string.ascii_uppercase,9);a,b,c,d,e,u,v,w,t=labels
 gold=15+i%10
 x,y=r.choice(pool('ab Ua')[gold])
 nums=[x,y,x]+r.sample(sorted(set(range(1,10))-{x,y}),2)
 order=r.sample(labels,9);swap=[r.randrange(2)for _ in range(4)]
 for j,z in enumerate([a,c]):
  values=dict(zip(labels[:5],map(str,nums)))
  for s,(k,pair) in enumerate([(u,(a,b)),(v,(b,d)),(w,(d,e)),(t,(u,z))]):
   values[k]=' + '.join(pair[::-1]if swap[s] else pair)
  prompt='Each letter has a value. The equations are shuffled.\n'+'\n'.join(f'{k} = {values[k]}' for k in order)+f'\nWhat is the value of {t}? Answer with only the number.'
  yield dict(family=i,pattern=j,size=2,depth=2,inputs=2+j,support=4+j,gold=gold,prompt=prompt)
if __name__=='__main__':
 m=sys.argv[1];fire.model='accounts/fireworks/models/'+models[m]
 out=root/('alias-'+m+'.jsonl')
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(x['family'],x['pattern'])for x in rows}
 todo=[x for i in range(100) for x in aliases(i) if (i,x['pattern']) not in done]
 random.Random(352).shuffle(todo)
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(10) as p:
  for j in cf.as_completed([p.submit(go,x)for x in todo]):
   try:r=j.result()
   except Exception as e:print(repr(e)[:180]);continue
   f.write(json.dumps(r)+'\n');rows.append(r)
 print(m,len(rows),[sum(r['ok'] for r in rows if r['pattern']==j)for j in range(2)])
