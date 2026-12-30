from fire import *
import itertools as it,string,fire,functools
colors=['R','G','B']
head='''R, G and B stand for red, green and blue. Each variable has one of these colors. To mix two colors, keep the color if they are the same, otherwise use the third color.
R * R = R    R * G = B    R * B = G
G * R = B    G * G = G    G * B = R
B * R = G    B * G = R    B * B = B

Facts in random order:
'''
models={'DeepSeek':'deepseek-v4p1-flash-1214','Qwen':'qwen4-max','Kimi':'kimi-k3'}
# Lowercase letters denote constants. Each successive pair defines U, V, W, X.
patterns=[
 'ab',
 'ab Ua','ab Uc',
 'ab ac UV','ab cd UV',
 'ab Ua Va','ab Uc Va','ab Uc Vd',
 'ab Uc ac VW','ab Uc ad VW','ab Uc de VW',
 'ab Ua Va Wa','ab Uc Va Wb','ab Uc Vd Wa','ab Uc Vd We']
def props(s):
 g=s.split();a=len(g);h={x:0 for x in 'abcde'}
 for i,(x,y) in enumerate(g):h['UVWX'[i]]=1+max(h[x],h[y])
 d=h['UVWX'[a-1]];u=len(set(s)&set('abcde'))
 return a,d,u
@functools.lru_cache(None)
def pool(s):
 a,d,u=props(s)
 vals={}
 for ns in it.product(range(3),repeat=u):
  v=dict(zip('abcde',ns))
  for i,(x,y) in enumerate(s.split()):
   k='UVWX'[i];v[k]=(-v[x]-v[y])%3
  vals.setdefault(v[k],[]).append(ns)
 return vals
def generate(i):
 r=random.Random(71819+i)
 letters=r.sample('ACDEFHIJKLMNOPQSTUVWXYZ',9)
 perm=r.sample(range(9),9)
 swaps=[r.randrange(2) for _ in range(4)]
 target=i%3
 for j,s in enumerate(patterns):
  rng=random.Random(7654321+100*i+10*props(s)[0]+props(s)[2])
  a,d,u=props(s)
  g=target
  vals=list(rng.choice(pool(s)[g]))
  vals+=rng.choices(range(3),k=5-u)
  # Randomize placement of relevant inputs and intermediate equations.
  loc=rng.sample(range(5),5);rel=rng.sample(range(5,8),a-1)+[8]
  keys=dict(zip('abcde',loc));keys.update(zip('UVWX',rel))
  value=dict(zip(loc,(colors[v] for v in vals)))
  used=set()
  for pos,(x,y) in zip(rel,s.split()):
   p,q=keys[x],keys[y]
   if swaps[pos-5]:p,q=q,p
   value[pos]=letters[p]+' * '+letters[q]
   used.add(tuple(sorted((p,q))))
  for k in sorted(set(range(5,8))-set(rel)):
   pq=rng.choice([z for z in it.combinations(range(5),2) if z not in used])
   used.add(pq);p,q=pq if not swaps[k-5] else pq[::-1]
   value[k]=letters[p]+' * '+letters[q]
  prompt=head+'\n'.join(f'{letters[k]} = {value[k]}' for k in perm)+f'\nWhat color is {letters[8]}? Reply with R, G or B.\n{letters[8]} ='
  yield dict(family=i,pattern=j,written_size=a,written_depth=d,inputs=u,lines_used=a+u,gold=colors[g],prompt=prompt)
def go(r):
 z=ask(r['prompt'],'none',6)
 assert z['reasoning']==0 and z['finish']=='stop' and z['answer'] in colors,str(z)
 return dict(**r,**z,ok=int(z['answer']==r['gold']))
if __name__=='__main__':
 m=sys.argv[1];fire.model='accounts/fireworks/models/'+models[m];n=int(sys.argv[2]);workers=int(sys.argv[3])
 out=root/(m+'.jsonl')
 rows=[json.loads(s) for s in out.read_text().splitlines()] if out.exists() else []
 done={(x['family'],x['pattern'])for x in rows}
 todo=[x for i in range(n) for x in generate(i) if (i,x['pattern']) not in done]
 random.Random(341).shuffle(todo);todo.sort(key=lambda x:x['family']//10)
 fail=0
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
