from demos import *
def hidden(i,hint):
 r=list(generate(i))[1]
 p=r['prompt']
 rows=p[len(head):].splitlines()
 target=rows[-1].split(' is ')[1][0]
 values=dict(line.split(' = ') for line in rows[:-1])
 top=values[target].split(' * ')
 sub=next(x for x in top if values[x] not in colors)
 a=next(x for x in top if x!=sub)
 b=next(x for x in values[sub].split(' * ') if x!=a)
 assert a in values[sub].split(' * ') and values[b]==r['gold']
 # Withhold the repeated input's assignment, retaining every other fact.
 # Its only other appearances can be as input to unused outputs.
 assert p.count('\n'+a+' = '+values[a]+'\n')==1
 p=p.replace('\n'+a+' = '+values[a]+'\n','\n')
 p=p.replace('Facts in random order:',('For any colors x and y, x * (x * y) = y.\n' if hint else '')+'Some colors are unspecified. The answer is uniquely determined.\nFacts in random order:')
 return dict(family=i,pattern=1,hint=int(hint),omitted=a,source=b,gold=r['gold'],prompt=p)
if __name__=='__main__':
 m=sys.argv[1];fire.model='accounts/fireworks/models/'+models[m]
 out=root/('hidden-'+m+'.jsonl')
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(x['family'],x['hint'])for x in rows}
 todo=[hidden(i,h) for i in range(100) for h in (0,1) if (i,h) not in done]
 random.Random(123).shuffle(todo)
 fire.pre=example_set()
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(6) as p:
  for j in cf.as_completed([p.submit(go,x)for x in todo]):
   try:r=j.result()
   except Exception as e:print(repr(e)[:150]);continue
   f.write(json.dumps(r)+'\n');rows.append(r)
 print(m,len(rows),[sum(r['ok'] for r in rows if r['hint']==j)for j in (0,1)])
