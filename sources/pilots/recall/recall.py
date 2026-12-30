import json,os,random,re,sys,time,urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from real import *
from pathlib import Path
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));D=str(Path(__file__).resolve().parents[3] / 'constraints');sys.path.insert(0,D)
from experiment import MODELS
BORN=[l.rsplit(' ',2)[:2] for l in open(H+'/lives.py').read().split('"""')[1].split('\n')];BORN=sorted({y:(n,int(y)) for n,y in BORN}.values(),key=lambda x:x[1])   # one person per year
CNT=dict(presidents='Who came {} place{} after {} in the list of US presidents: {} or {}?',elements='Which element comes {} place{} after {} in the periodic table: {} or {}?',films='Which film won Best Picture {} year{} after {}: {} or {}?',states='Which state comes {} place{} after {} in the order of joining the US: {} or {}?')
ORD=dict(presidents='Who was president first: {} or {}?',films='Which film came out first: {} or {}?',births='Who was born first: {} or {}?',elements='Which element is lighter: {} or {}?')
SAME=dict(continents='Which country is on the same continent as {}: {} or {}?',cities='Which city is in the same country as {}: {} or {}?',animals='Which animal is in the same class as a {} (mammal, bird or fish): {} or {}?')
NUM={1:'one',2:'two',3:'three',4:'four',5:'five',7:'seven'};num='root ::= [0-9] [0-9]? [0-9]? [0-9]?';J=[]
def add(kind,set_,k,p,gold,g=None):J.append(dict(kind=kind,set=set_,k=k,gold=gold,prompt=p,g=g))
nxt=dict(presidents='Which US president came right after {}? Reply with only the full name.',elements='Which element comes right after {} in the periodic table? Reply with only the name.',films='Which film won the Best Picture Oscar one year after {}? Reply with only the title.',states='Which state joined the US right after {}? Reply with only the name.')
pos=dict(presidents='What number president of the US was {}? Reply with only the number.',elements='What is the atomic number of {}? Reply with only the number.',films='In what year was the Best Picture winner {} released? Reply with only the year.',states='What number state was {} to join the US? Reply with only the number.')
for s,parts in SEQ.items():
    for p,a in zip(parts,START[s]):
        for i,x in enumerate(p):
            add('position',s,0,pos[s].format(x),str(a+i),num)
            if i+1<len(p):add('next',s,0,nxt[s].format(x),p[i+1])
for n,y in BORN:add('position','births',0,f'In what year was {n} born? Reply with only the year.',str(y),num)
gq=dict(continents='Which continent is {} on?',cities='Which country is the city of {} in?',animals='Is a {} a mammal, a bird or a fish?')
for s,G in GROUP.items():
    gr='root ::= '+' | '.join('"%s"'%a for a in G)
    for a,v in G.items():
        for x in v:add('label',s,0,gq[s].format(x)+f" Reply with only {', '.join(G)}.",a,gr)
R=random.Random(1)
def pair(kind,s,k,t,who,g,b):
    for o in((g,b),(b,g)):add(kind,s,k,t.format(*who,*o)+' Reply with only the answer.',g,'root ::= "%s" | "%s"'%(g,b))
for k in NUM:
    for s,t in CNT.items():
        for n in range(100):
            p=R.choice(SEQ[s]);off=1 if k==1 or n%2 else -1;i=R.randrange(len(p)-k-1);pair('counting',s,k,t,(NUM[k],'s'*(k>1),p[i]),p[i+k],p[i+k+off])
    for s,t in ORD.items():
        for n in range(100):
            p=[x for x,_ in BORN] if s=='births' else R.choice(SEQ[s]);i=R.randrange(len(p)-k);pair('order',s,k,t,(),p[i],p[i+k])
for s,t in SAME.items():
    for n in range(200):
        a,b=R.sample(list(GROUP[s]),2);x,g=R.sample(GROUP[s][a],2);pair('same group',s,0,t,(x,),g,R.choice(GROUP[s][b]))
name=sys.argv[1]
def ask(x):
    b=dict(model=MODELS[name],messages=[dict(role='user',content=x['prompt'])],temperature=0,reasoning_effort='none',max_tokens=16)
    if x['g']:b['response_format']=dict(type='grammar',grammar=x['g'])
    for n in range(6):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY'],'User-Agent':'python'}),timeout=25));return dict(x,a=(r['choices'][0]['message']['content'] or '').strip(),tok=r['usage']['prompt_tokens'])
        except Exception as e:time.sleep(1.6**n)
    return dict(x,a=None,tok=0)
t=time.time()
with ThreadPoolExecutor(90) as p:out=list(p.map(ask,J))
json.dump(out,open(f'{H}/recall-{name}.json','w'));print(name,len(out),'failed',sum(x['a'] is None for x in out),round(time.time()-t),'s, tokens',sum(x['tok'] for x in out))
