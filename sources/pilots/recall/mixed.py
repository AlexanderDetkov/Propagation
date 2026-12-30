import json,os,random,sys,time,urllib.request
from collections import defaultdict
from labels import label
from concurrent.futures import ThreadPoolExecutor
from real import *
from pathlib import Path
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,str(Path(__file__).resolve().parents[3] / 'constraints'))
from experiment import MODELS,NAMES
BORN=[l.rsplit(' ',2)[:2] for l in open(H+'/lives.py').read().split('"""')[1].split('\n')];BORN=[n for n,_ in sorted({y:(n,int(y)) for n,y in BORN}.values(),key=lambda x:x[1])]
SEQ['books']=["Ezra;Nehemiah;Esther;Job;Psalms;Proverbs;Ecclesiastes;Song of Solomon;Isaiah;Jeremiah;Lamentations;Ezekiel;Daniel;Hosea;Joel;Amos;Obadiah;Jonah;Micah;Nahum;Habakkuk;Zephaniah;Haggai;Zechariah;Malachi".split(';')]
SEQ['letters']=[list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')];SEQ['births']=[BORN]
NUM={1:'one',2:'two',3:'three',4:'four',5:'five',7:'seven'};J=[]
# material: (memory question, prompt fact, mixed question)
CNT=dict(presidents=('Who came {} place{} after {} in the list of US presidents','{} picked {}.','Whose pick comes {} place{} after {}\'s pick in the list of US presidents'),
 elements=('Which element comes {} place{} after {} in the periodic table','{} picked {}.','Whose pick comes {} place{} after {}\'s pick in the periodic table'),
 books=('Which book comes {} place{} after {} in the Bible','{} picked {}.','Whose pick comes {} place{} after {}\'s pick in the Bible'),
 letters=('Which letter comes {} place{} after {} in the alphabet','{} picked the letter {}.','Whose letter comes {} place{} after {}\'s letter in the alphabet'))
ORD=dict(births=('Who was born first','{} was born in the same year as {}.','Who was born first'),
 films=('Which film came out first','{} picked the film {}.','Whose film came out first'),
 presidents=('Who was president first','{} picked {}.','Whose pick was president first'))
SAME=dict(cities=('Which city is in the same country as {}','{} lives in {}.','Who lives in the same country as {}'),
 continents=('Which country is on the same continent as {}','{} lives in {}.','Who lives on the same continent as {}'),
 animals=('Which animal is in the same class as a {} (mammal, bird or fish)','{} picked the {}.','Whose animal is in the same class as {}\'s (mammal, bird or fish)'))
R=random.Random(7)
def add(con,s,k,t,num,who,g,b,pool):
    for o in((g,b),(b,g)):J.append(dict(src='memory',con=con,set=s,k=k,gold=g,wrong=b,prompt=f'{t[0].format(*num,*who)}: {o[0]} or {o[1]}? Reply with only the answer.'))
    need=[*who,g,b];rest=[x for x in pool if x not in need];items=need+R.sample(rest,min(len(rest),20-len(need)));P=dict(zip(items,R.sample(NAMES,len(items))));f=[t[1].format(P[x],x) for x in items];R.shuffle(f)
    for o in((g,b),(b,g)):J.append(dict(src='mixed',con=con,set=s,k=k,gold=P[g],wrong=P[b],prompt=' '.join(f)+f'\n\n{t[2].format(*num,*[P[x] for x in who])}: {P[o[0]]} or {P[o[1]]}? Reply with only the name.'))
for n in range(60):
    for k in NUM:
        for s,t in CNT.items():
            p=R.choice(SEQ[s]);off=1 if k==1 or n%2 else -1;i=R.randrange(len(p)-k-1);add('counting',s,k,t,(NUM[k],'s'*(k>1)),(p[i],),p[i+k],p[i+k+off],p)
    for k in(1,3,7,15):
        for s,t in ORD.items():p=R.choice(SEQ[s]);i=R.randrange(len(p)-k);add('order',s,k,t,(),(),p[i],p[i+k],p)
    for s,t in SAME.items():
        a,b=R.sample(list(GROUP[s]),2);x,g=R.sample(GROUP[s][a],2);add('same group',s,0,t,(),(x,),g,R.choice(GROUP[s][b]),[z for v in GROUP[s].values() for z in v])
name=sys.argv[1]
def ask(x):
    b=dict(model=MODELS[name],messages=[dict(role='user',content=x['prompt'])],temperature=0,reasoning_effort='none',max_tokens=16,response_format=dict(type='grammar',grammar='root ::= "%s" | "%s"'%(x['gold'],x['wrong'])))
    for n in range(6):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY'],'User-Agent':'python'}),timeout=25));return dict(x,ok=r['choices'][0]['message']['content'].strip()==x['gold'],tok=r['usage']['prompt_tokens'],th=(r['usage'].get('completion_tokens_details') or {}).get('reasoning_tokens') or 0)
        except Exception:time.sleep(1.6**n)
    return dict(x,ok=None,tok=0,th=0)
if name=='show':
    A={m:json.load(open(f'{H}/mixed-{m}.json')) for m in MODELS}
    for con,M,K in(('same group',SAME,(0,)),('order',ORD,(1,3,7,15)),('counting',CNT,tuple(NUM))):
        print(label(con),'steps apart:',K)
        for s in M:
            for m in A:
                f=lambda src:' '.join('%4.0f'%(100*sum(v)/len(v)) for k in K for v in [[x['ok'] for x in A[m] if (x['src'],x['con'],x['set'],x['k'])==(src,con,s,k)]])
                print('  %-11s %-9s memory %s  | new fact + memory %s'%(s,m,f('memory'),f('mixed')))
    for c in('same group','order','counting'):print('\n'+next(x['prompt'][-230:]+' -> '+x['gold'] for x in A['deepseek'] if x['src']=='mixed' and x['con']==c and x['k'] in(0,3)))
else:
    t=time.time()
    with ThreadPoolExecutor(90) as p:out=list(p.map(ask,J))
    json.dump(out,open(f'{H}/mixed-{name}.json','w'));print(name,len(out),'failed',sum(x['ok'] is None for x in out),'reasoning',sum(x['th'] for x in out),round(time.time()-t),'s, tokens',sum(x['tok'] for x in out))
