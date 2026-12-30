"""One-dimensional unsigned-distance study, with matched rearrangements."""
import itertools, random, sys
from client import ROOT,read,save,run
from names import names
SEED=60641
N=60
def candidates(a,b):return sorted((abs(a-b),a+b))
def build():
    g=random.Random(SEED)
    pool=[[],[]]
    for a,b,c,d in itertools.combinations(range(2,21),4):
        if a+d==b+c:pool[0].append([a,b,c,d])
        if a+b+c==d:pool[1].append([a,b,c,d])
    bundles=g.sample(pool[0],N)+g.sample(pool[1],N)
    g.shuffle(bundles)
    for family,gaps in enumerate(bundles):
        g.shuffle(gaps)
        x,y,h,j=g.sample(names,4)
        layouts=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]
        g.shuffle(layouts)
        flips=[g.randrange(2) for _ in gaps]
        for idx,layout in enumerate(layouts):
            edges=[None]*4
            legs=list(layout)
            g.shuffle(legs)
            for via,(i,k) in zip((h,j),legs):
                if g.randrange(2):i,k=k,i
                edges[i]=(x,via)
                edges[k]=(via,y)
            facts=[]
            for i,(u,v) in enumerate(edges):
                if flips[i]:u,v=v,u
                facts.append(f'{u} and {v} were born {gaps[i]} years apart.')
            sets=[candidates(gaps[i],gaps[k]) for i,k in legs]
            gold,=set(sets[0])&set(sets[1])
            kind=['difference+difference','sum+difference','sum+sum'][sum(gold==s[1]for s in sets)]
            yield dict(id=f'{family:03}-{idx}',family=family,layout=idx,x=x,y=y,via=[h,j],facts=facts,
                       gaps=gaps[:],legs=legs,sets=sets,gold=gold,kind=kind)
def final_question(w):
    return f"How many years apart were {w['x']} and {w['y']} born? Reply with only the number."
def combine(w,sets):
    a,b=w['x'],w['y']
    text=[f'According to the information about {h}, {a} and {b} were born either {s[0]} or {s[1]} years apart.' for h,s in zip(w['via'],sets)]
    return '\n'.join(text+[final_question(w)])
def makeprompts(worlds):
    jobs=[]
    for w in worlds:
        def add(task,prompt,gold,fmt='number'):
            jobs.append(dict(id=w['id']+'-'+task,task=task,format=fmt,prompt=prompt,gold=gold))
        context='\n'.join(w['facts'])+'\n'
        q=final_question(w)
        rule=('For two gaps through the same intermediate person, the possible gaps between the endpoints are the sum and the absolute difference. '
              'Use the value that both intermediate people allow.\n')
        add('direct',context+q,w['gold'])
        add('rule',context+rule+q,w['gold'])
        add('oracle',combine(w,w['sets']),w['gold'])
        for k,leg in enumerate(w['legs']):
            text='\n'.join(w['facts'][i]for i in sorted(leg))
            p=text+f"\nWhat are the two possible numbers of years between the births of {w['x']} and {w['y']}? Reply with only the two numbers in ascending order separated by a comma."
            add('leg'+str(k),p,w['sets'][k],'pair')
    return jobs
def pipeline(worlds,answers):
    extra=[];links=[]
    for w in worlds:
        state=[sorted(map(int,answers[w['id']+'-leg'+str(i)].split(','))) for i in (0,1)]
        intersection=sorted(set(state[0])&set(state[1]))
        src=None
        if len(intersection)==1:
            if state==w['sets']:src=w['id']+'-oracle'
            else:
                src=w['id']+'-generated'
                extra.append(dict(id=src,task='generated',format='number',prompt=combine(w,state),gold=w['gold']))
        links.append(dict(id=w['id'],state=state,intersection=intersection,source=src))
    return extra,links
if __name__=='__main__':
    if sys.argv[1]=='make':
        from verify import verify
        worlds=list(build())
        verify(worlds)
        jobs=makeprompts(worlds)
        assert len({r['prompt'] for r in jobs})==len(jobs)
        save('worlds.jsonl',worlds);save('prompts.jsonl',jobs)
        print('Example:',jobs[0]['prompt'],jobs[0]['gold'],jobs[2]['prompt'],sep='\n')
    if sys.argv[1]=='run':
        run(read('prompts.jsonl'),workers=36)
    if sys.argv[1]=='pipeline':
        a={r['id']:r['answer']for r in read('responses.jsonl')}
        ext,links=pipeline(read('worlds.jsonl'),a)
        save('extra.jsonl',ext);save('links.jsonl',links)
        run(ext,workers=16)
