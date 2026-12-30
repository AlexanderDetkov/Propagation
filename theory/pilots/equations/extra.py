"""Two follow-ups, reasoning off with 8 worked examples. python3 extra.py <filled|nudge> <workers>
filled  long lists (7 or 15 equations' worth of lines) in which all but r equations are replaced by their value, so work left is r at constant length
nudge   change one given number by d; does the answer move the right way? distance = equations between that number and the answer"""
import json,random,sys,time,concurrent.futures as cf
from gen import values
from run import ask_text,chat,NUM
M='deepseek-v4p1-flash-1214';u=lambda t:dict(role='user',content=t);a=lambda t:dict(role='assistant',content=t)
def keep(x,r,deep,rng):
 """r equations forming the top of the tree: a single path if deep, otherwise filled level by level"""
 E={e[0]:e for e in x['eqs']};K=[x['target']];front=[c for c in(E[x['target']][1],E[x['target']][3]) if c in E]
 while len(K)<r:
  if deep:front=sorted(front,key=lambda n:-E[n][4]);n=front[0];front=[]
  else:n=front.pop(0)
  K.append(n);front+=[c for c in(E[n][1],E[n][3]) if c in E]
 return K
def fill(x,K):
 v=values(x);y=dict(x);y['eqs']=[e for e in x['eqs'] if e[0] in K];S=[f'{n} = {q}' for n,q in x['given']]+[(f'{e[0]} = {e[1]} {e[2]} {e[3]}' if e[0] in K else f'{e[0]} = {v[e[0]]}') for e in x['eqs']]
 return [S[i] for i in x['perm']]
def text(L,t):return ask_text(dict(given=[],eqs=[],perm=[],target=t)).replace('\n\n\n\n','\n\n'+'\n'.join(L)+'\n\n')
def level(x,K):
 E={e[0]:e for e in x['eqs']};h=lambda n:0 if n not in K else 1+max(h(E[n][1]),h(E[n][3]));return h(x['target'])
def filled(D):
 for x in D['items']:
  if x['size'] not in(7,15) or x['family']>=96 or x['height'] not in(min(3,x['size'])if x['size']==7 else 4,x['size']):continue
  deep=x['height']==x['size'];S=D['shots'][x['shots']];rng=random.Random(x['id']);m=[]
  for i,y in enumerate(S):
   r=1+i%5;K=keep(y,min(r,y['height'] if i%2 else r),bool(i%2),rng);m.append((text(fill(y,K),y['target']),y['gold']))
  rng.shuffle(m)
  for r in(1,2,3,4,5):
   if r<3 and not deep:continue
   K=keep(x,r,deep,rng);yield dict(id=f"{x['id']}-{r}",family=x['family'],size=x['size'],left=r,depth=level(x,K),deep=deep,gold=x['gold']),[z for p,g in m for z in(u(p),a(str(g)))]+[u(text(fill(x,K),x['target']))]
def nudge(D):
 for x in D['items']:
  if (x['size'],x['height']) not in((3,2),(3,3),(5,3),(5,5),(7,3),(7,7)) or x['family']>=96:continue
  par={c:e[0] for e in x['eqs'] for c in(e[1],e[3])};rng=random.Random('n'+x['id']);pre=[z for y in D['shots'][x['shots']] for z in(u(ask_text(y)),a(str(y['gold'])))]
  for i,(n,q) in enumerate(x['given']):
   c=[]
   for d in(-4,-3,-2,2,3,4):
    y=dict(x,given=[[m,w+d if m==n else w] for m,w in x['given']]);v=values(y)
    if 1<=q+d<=9 and all(1<=z<=20 for z in v.values()):c.append((d,y,v[x['target']]))
   if not c:continue
   d,y,g=rng.choice(c);k=0;t=n
   while t in par:t=par[t];k+=1
   yield dict(id=f"{x['id']}-{i}",base=x['id'],family=x['family'],size=x['size'],height=x['height'],dist=k,want=g-x['gold'],gold=g),pre+[u(ask_text(y))]
if __name__=='__main__':
 arm,w=sys.argv[1],int(sys.argv[2]);D=json.load(open('items.json'));J=list(dict(filled=filled,nudge=nudge)[arm.rstrip('0')](D))
 if arm[-1]=='0':J=[(j,m[-1:]) for j,m in J]                      # filled0, nudge0: no worked examples
 t=time.time();bad=0
 def one(j):r=chat(M,j[1],8,'root ::= '+NUM);return dict(j[0],answer=int(r['text']),ok=int(int(r['text'])==j[0]['gold']),input=r['input'])
 with open(f'{arm}.jsonl','w') as f,cf.ThreadPoolExecutor(w) as P:
  for q in cf.as_completed([P.submit(one,j) for j in J]):
   try:f.write(json.dumps(q.result())+'\n')
   except Exception as e:bad+=1;print(repr(e)[:200]) if bad<4 else 0
 print(arm,len(J),'failed',bad,round(time.time()-t),'s')
