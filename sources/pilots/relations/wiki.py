"""Order from memory on source-checked Wikidata links, DeepSeek. python3 wiki.py run | score   (python3 fetch.py teachers rivers first)"""
import json,os,random,sys,time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import types
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/experiment.py').read().rsplit('\n',2)[0];X=types.ModuleType('x');X.__file__=H+'/experiment.py';sys.path.insert(0,H);exec(compile(src,'experiment.py','exec'),X.__dict__)
from facts import KIND
NAME=dict(teachers='Teachers and students',rivers='Rivers')
def build():
    J=[]
    for s,L in json.load(open(H+'/links.json')).items():
        R=random.Random(s);_,down,up=KIND[NAME[s]];ids=defaultdict(set);Y={}
        for l in L:
            ids[l['a']].add(l['i']);ids[l['b']].add(l['j'])
            if l['x']:Y[l['a']]=l['x']
            if l['y']:Y[l['b']]=l['y']
        good=lambda n:len(ids[n])==1 and not(n[0]=='Q' and n[1:].isdigit())      # drop names shared by two things
        E,U=defaultdict(set),defaultdict(set)
        for l in L:
            if l['a']!=l['b'] and good(l['a']) and good(l['b']) and (s=='rivers' or (l['a'] in Y and l['b'] in Y and 5<=Y[l['b']]-Y[l['a']]<=70)):E[l['a']].add(l['b']);U[l['b']].add(l['a'])
        V=sorted(set(E)|set(U));N={v:E.get(v,set())|U.get(v,set()) for v in V};desc={v:X.walk(E,v) for v in V};anc={v:X.walk(U,v) for v in V}
        def path(a,g):
            p=[g]
            while p[-1]!=a:p.append(min((m for m in U[p[-1]] if a==m or a in anc[m]),key=lambda m:(anc[m].get(a,0),m)))
            return p[::-1]
        def ask(a,g,k,isdown,kind,pth):
            x,t=(a,g) if isdown else (g,a);no=set(desc[x])|set(anc[x]);fits=[b for b in V if b not in no and (s=='rivers' or abs(Y[b]-Y[t])<=15)]
            if not fits:return
            if kind=='close':
                D=X.walk(N,x);c=[b for b in fits if b in D and (s=='teachers' or bool(E.get(b))==bool(E.get(t)))]
                if not c:return
                m=min(D[b] for b in c);b=R.choice([b for b in c if D[b]==m])
            else:b=R.choice(fits)
            for o in((t,b),(b,t)):J.append(dict(set=s,k=k,a=a,z=g,g=t,b=b,wrong=kind,path=pth,prompt=f'{(down if isdown else up).format(x)}: {o[0]} or {o[1]}? Reply with only the name.'))
        need=set()
        for k in(2,3,4,5):
            P=[(a,g) for a in V for g,d in desc[a].items() if d==k]
            for a,g in R.sample(P,min(len(P),260 if k<4 else 330)):
                p=path(a,g);need|=set(zip(p,p[1:]));d=R.random()<.5
                for kind in('unrelated','close'):ask(a,g,k,d,kind,p)
        for a,g in sorted(need):
            for d,kind in((1,'unrelated'),(0,'unrelated'),(1,'close')):ask(a,g,1,d,kind,[a,g])
    return J
def run():
    J=build();t=time.time();print(len(J),'questions')
    with ThreadPoolExecutor(110) as p:out=list(p.map(X.ask,J))
    json.dump(out,open(H+'/wiki-answers.json','w'),ensure_ascii=False);print('failed',sum(x['ok'] is None for x in out),round(time.time()-t),'s, tokens',sum(x['tok'] for x in out))
def score():
    import numpy as np
    A=[x for x in json.load(open(H+'/wiki-answers.json')) if x['ok'] is not None];r=np.random.default_rng(0);link=defaultdict(list)
    for x in A:
        if x['k']==1:link[x['set'],x['a'],x['z']].append(x['ok'])
    known={l for l,v in link.items() if all(v)}
    for s in NAME:
        L=[l for l in link if l[0]==s];print(f'\n{NAME[s]}: always right on {sum(l in known for l in L)} of {len(L)} single links')
        for label,keep in(('every link known',lambda x:all((s,a,b) in known for a,b in zip(x['path'],x['path'][1:]))),('all chains',lambda x:True)):
            for kind in('unrelated','close'):
                row=[]
                for k in(2,3,4,5):
                    g=defaultdict(list)
                    for x in A:
                        if (x['set'],x['k'],x['wrong'])==(s,k,kind) and keep(x):g[x['a'],x['z']].append(x['ok'])
                    if len(g)>4:v=np.array([np.mean(z) for z in g.values()]);b=v[r.integers(0,len(v),(3000,len(v)))].mean(1);row.append('%d facts %3.0f [%.0f,%.0f] (%d)'%(k,100*v.mean(),*(100*np.quantile(b,(.025,.975))),len(v)))
                print(f'  {label:17} wrong option {kind:9}',' | '.join(row))
dict(run=run,score=score)[sys.argv[1]]()
