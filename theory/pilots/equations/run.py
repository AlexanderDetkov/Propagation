"""python3 run.py <condition> <workers> <first family> <last family (exclusive)> [model]     resumable -> <condition>.<model>.jsonl
direct      reasoning off, answer only                      shots       same after 8 worked examples (answers only) of the same size
sorted      shots, premises always listed first             reversed    shots, premises always listed last
iterate     reasoning off, one new value per call, written back into the list until the target has a value
iterate8    same after 8 worked single steps                high        reasoning on
guided      iterate8, but the model may only name values whose two inputs are already known (choice made by rule, sums by the model)
sorted0, reversed0, guided0   the same without worked examples (direct and iterate already have none)
iterate0r, guided0r   no examples, and a solved equation is replaced by its value instead of the value being added at the end"""
import json,os,re,sys,time,random,concurrent.futures as cf
from api import post
from gen import lines,values
HEAD='Each line below gives the value of one quantity, either as a number or in terms of two other quantities. The lines are in random order.\n\n'
HEAD2=HEAD.replace(' The lines are in random order.','')
def ask_text(x,layout='random'):return (HEAD if layout=='random' else HEAD2)+'\n'.join(lines(x,layout))+f"\n\nWhat is the value of {x['target']}? Answer with only the number."
def step_text(L,t):return HEAD2+'\n'.join(L)+f'\n\nThe goal is to find the value of {t}. Work out one more value that follows from the lines above in a single step. Answer with only one line in the form: name = number'
def chat(model,msgs,limit,grammar=None,effort='none',timeout=150):
 b=dict(model='accounts/fireworks/models/'+model,messages=msgs,temperature=0,reasoning_effort=effort,max_tokens=limit)
 if grammar:b['response_format']=dict(type='grammar',grammar=grammar)
 z=post('chat/completions',b,timeout);c=z['choices'][0];m=c['message'];u=z['usage']
 return dict(text=(m['content'] or '').strip(),trace=m.get('reasoning_content') or '',finish=c['finish_reason'],tokens=u['completion_tokens'],input=u['prompt_tokens'])
NUM='"-"? [0-9] [0-9]?'
def stepshots(S,rng):
 """one single step from a random stage of each example: the next value on the way, chosen at random among those ready"""
 M=[]
 for y in S:
  v=values(y);k=dict(map(tuple,y['given']));L=lines(y);n=rng.randrange(len(y['eqs']))
  for i in range(n+1):
   ready=[e for e in y['eqs'] if e[0] not in k and e[1] in k and e[3] in k];e=rng.choice(ready);new=f'{e[0]} = {v[e[0]]}'
   if i==n:M+=[dict(role='user',content=step_text(L,y['target'])),dict(role='assistant',content=new)]
   L=L+[new];k[e[0]]=v[e[0]]
 return M
def go(cond,model,x,S):
 swap=cond.endswith('r');cond=cond[:-1] if swap else cond
 if cond.endswith('0'):cond,S=cond[:-1],[]
 u=lambda t:dict(role='user',content=t);a=lambda t:dict(role='assistant',content=t);base=dict(id=x['id'],family=x['family'],size=x['size'],height=x['height'],gold=x['gold'])
 if cond=='high':
  r=chat(model,[u(ask_text(x))],16384,None,'high',280);n=re.findall(r'-?\d+',r['text'])
  return dict(base,answer=int(n[-1]) if n else None,ok=int(n[-1:]==[str(x['gold'])]),**r)
 if cond in('direct','shots','sorted','reversed'):
  lay=cond if cond in('sorted','reversed') else 'random'
  M=[] if cond=='direct' else [m for y in S for m in(u(ask_text(y,lay)),a(str(y['gold'])))]
  r=chat(model,M+[u(ask_text(x,lay))],8,'root ::= '+NUM);r.pop('trace');return dict(base,answer=int(r['text']),ok=int(int(r['text'])==x['gold']),**r)
 v=values(x);known=dict(map(tuple,x['given']));L=lines(x);eq={e[0]:e for e in x['eqs']};log=[];pre=stepshots(S,random.Random(x['id'])) if cond in('iterate8','guided') else []
 while x['target'] not in known:
  un=sorted(n for n in set(eq)-set(known) if cond!='guided' or (eq[n][1] in known and eq[n][3] in known));r=chat(model,pre+[u(step_text(L,x['target']))],14,'root ::= ('+' | '.join(f'"{n}"' for n in un)+') " = " '+NUM)
  n,z=re.fullmatch(r'(\w+) = (-?\d+)',r['text']).groups();z=int(z);e=eq[n];ready=e[1] in known and e[3] in known
  loc=(known[e[1]]+(known[e[3]] if e[2]=='+' else -known[e[3]])) if ready else None
  log.append(dict(name=n,value=z,ready=ready,local=loc==z if ready else None,true=z==v[n],height=e[4]));known[n]=z;L=[r['text'] if l.startswith(n+' = ') else l for l in L] if swap else L+[r['text']]
 return dict(base,answer=known[x['target']],ok=int(known[x['target']]==x['gold']),calls=len(log),log=log)
if __name__=='__main__':
 cond,workers,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);model=sys.argv[5] if len(sys.argv)>5 else 'deepseek-v4p1-flash-1214'
 D=json.load(open('items.json'));out=f'{cond}.{model}.jsonl';done={json.loads(l)['id'] for l in open(out)} if os.path.exists(out) else set()
 todo=[x for x in D['items'] if lo<=x['family']<hi and x['id'] not in done];random.Random(1).shuffle(todo);t=time.time();n=bad=0
 with open(out,'a',buffering=1) as f,cf.ThreadPoolExecutor(workers) as P:
  J={P.submit(go,cond,model,x,D['shots'][x['shots']]):x for x in todo}
  for j in cf.as_completed(J):
   try:f.write(json.dumps(j.result())+'\n');n+=1
   except Exception as e:
    bad+=1
    if bad<4:print('failed',J[j]['id'],repr(e)[:250],flush=True)
 print(cond,model,'done',n,'failed',bad,round(time.time()-t),'s')
