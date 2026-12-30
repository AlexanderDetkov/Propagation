"""Order from memory, nine kinds of real facts, DeepSeek. python3 experiment.py run | score"""
import json,os,random,sys,time,urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from facts import KIND,BORN
H=os.path.dirname(os.path.abspath(__file__));MODEL='accounts/fireworks/models/deepseek-v4p1-flash-1214'
def walk(E,a):
    D={a:0};todo=[a]
    for z in todo:
        for m in sorted(E.get(z,())):
            if m not in D:D[m]=D[z]+1;todo.append(m)
    return D
def build():
    J=[]
    for name,(text,down,up) in KIND.items():
        R=random.Random(name);G=[]
        for line in text.split('\n'):
            E,U,V=defaultdict(set),defaultdict(set),set()
            for c in line.split(';'):
                c=[x.strip() for x in c.split('>')];V|=set(c)
                for a,b in zip(c,c[1:]):E[a].add(b);U[b].add(a)
            N={v:E.get(v,set())|U.get(v,set()) for v in V};level={};comp={}
            for v in sorted(V,key=lambda v:(len(U.get(v,())),v)):
                if v not in comp:
                    level[v]=0;comp[v]=v;todo=[v]
                    for z in todo:
                        for m in sorted(N[z]):
                            if m not in comp:comp[m]=v;level[m]=level[z]+(1 if m in E.get(z,()) else -1);todo.append(m)
            G.append((sorted(V),E,U,N,level,comp))
        for V,E,U,N,level,comp in G:
            for x in V:
                near=walk(N,x);no=set(walk(E,x))|set(walk(U,x))
                for D,q in((walk(E,x),down),(walk(U,x),up)):
                    for g,k in D.items():
                        if not k:continue
                        fits=lambda b:abs(BORN[b]-BORN[g])<=20 if g in BORN else True
                        close=sorted((b for b in V if comp[b]==comp[x] and b not in no and abs(level[b]-level[g])<=1 and fits(b)),key=lambda b:(near[b],R.random()))[:2]
                        far=[b for b in V if comp[b]!=comp[x] and fits(b)];far=R.sample(far,min(2,len(far)))
                        for kind,bs in(('far',far),('close',close)):
                            for b in bs:
                                for o in((g,b),(b,g)):J.append(dict(set=name,k=k,x=x,g=g,b=b,wrong=kind,down=q is down,prompt=f'{q.format(x)}: {o[0]} or {o[1]}? Reply with only the name.'))
    return J
def ask(x):
    b=dict(model=MODEL,messages=[dict(role='user',content=x['prompt'])],temperature=0,reasoning_effort='none',max_tokens=24,response_format=dict(type='grammar',grammar='root ::= '+' | '.join(json.dumps(o,ensure_ascii=False) for o in sorted((x['g'],x['b'])))))
    for n in range(8):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY'],'User-Agent':'python'}),timeout=15));return dict(x,ok=r['choices'][0]['message']['content'].strip()==x['g'],tok=r['usage']['prompt_tokens'])
        except Exception:time.sleep(1.4**n)
    return dict(x,ok=None,tok=0)
def run():
    J=build();t=time.time()
    with ThreadPoolExecutor(110) as p:out=list(p.map(ask,J))
    json.dump(out,open(f'{H}/answers.json','w'),ensure_ascii=False);print(len(out),'asked, failed',sum(x['ok'] is None for x in out),round(time.time()-t),'s, tokens',sum(x['tok'] for x in out))
def score():
    import numpy as np
    A=json.load(open(f'{H}/answers.json'));assert all(x['ok'] is not None for x in A);r=np.random.default_rng(0)
    link=defaultdict(list)
    for x in A:
        if x['k']==1:link[x['set'],*((x['x'],x['g']) if x['down'] else (x['g'],x['x']))].append(x['ok'])
    known={l for l,v in link.items() if all(v)};E=defaultdict(set)
    for s,a,b in known:E[s,a].add(b)
    def reach(s,a,g,k):
        F={a}
        for _ in range(k):F={m for z in F for m in E.get((s,z),())}
        return g in F
    print('Only chains where DeepSeek gets every single link right, whatever the wrong option.  [95% interval], (n pairs)')
    for s in KIND:
        L=[l for l in link if l[0]==s];print(f'\n{s}: knows {sum(l in known for l in L)} of {len(L)} links')
        for kind in('far','close'):
            row=[]
            for k in(2,3,4):
                g=defaultdict(list)
                for x in A:
                    if x['set']==s and (x['k']==k if k<4 else x['k']>=4) and x['wrong']==kind:
                        a,b=(x['x'],x['g']) if x['down'] else (x['g'],x['x'])
                        if reach(s,a,b,x['k']):g[a,b].append(x['ok'])
                if g:
                    v=np.array([np.mean(z) for z in g.values()]);b=v[r.integers(0,len(v),(3000,len(v)))].mean(1);row.append('%d%s facts %3.0f [%.0f,%.0f] (%d)'%(k,'+' if k==4 else '',100*v.mean(),*(100*np.quantile(b,(.025,.975))),len(v)))
            print('   wrong option',{'far':'unrelated','close':'close    '}[kind],' | '.join(row))
dict(run=run,score=score)[sys.argv[1]]()
