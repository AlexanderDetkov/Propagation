from run import ROOT,random,json
from collections import Counter
settings={'Age':('is older than','is younger than'),
          'Birth':('was born before','was born after'),
          'Arrival':('arrived before','arrived after'),
          'Hiring':('joined the company before','joined the company after'),
          'Height':('is taller than','is shorter than')}
names="""Alice Ben Claire David Emma Felix Grace Henry Ivy Jack Kate Liam Mia Noah Olivia Paul Rose Sam Theo Zoe
Anna Blake Chloe Daniel Eva Finn George Hannah Isaac James Julia Leo Maya Nick Oscar Peter Ruby Sara Tom Will
Abby Adam Beth Carl Dean Ella Frank Gina Helen Iris John Kara Louis Max Nina Owen Ryan Simon Tess Vera
Amy Alex Brian Colin Eric Emily Jane Joe Laura Lucy Mark Nora Oliver Rachel Ravi Sofia Stella Tim Victor Wendy""".split()
assert len(names)==len(set(names))
def build():
    # Balance the query direction across worlds and match it for both labels.
    dirs=[0,1]*25
    random.Random(703).shuffle(dirs)
    for f,reverse in enumerate(dirs):
        g=random.Random(742381+f)
        v=g.sample(names,20)
        broken=g.randrange(2)
        edges=[]
        for b in range(2):
            for j in range(9):
                a=10*b+j
                i,k=(a+1,a) if b==broken and j==4 else (a,a+1)
                edges.append((i,k,g.randrange(2)))
        g.shuffle(edges)
        start2=g.choice([3,4])
        for setting,rel in settings.items():
            facts=[]
            G={n:[] for n in v}
            for i,k,r in edges:
                x,y=(v[k],v[i]) if r else (v[i],v[k])
                facts.append(f'{x} {rel[r]} {y}.')
            for line in facts:
                a,s,b=line[:-1].split(' ',1)[0],line[:-1].split(' ',1)[1].rsplit(' ',1)[0],line[:-1].rsplit(' ',1)[1]
                if rel.index(s):a,b=b,a
                G[a].append(b)
            for L,start in [(1,4),(2,start2),(3,3),(5,2),(7,1)]:
                b=1-broken
                i=b*10+start
                u,w=v[i],v[i+L]
                assert len(G[u])==len(G[w])==1
                def distance(a,z):
                    q=[(a,0)]
                    for current,cost in q:
                        if current==z:return cost
                        q.extend((t,cost+1) for t in G[current])
                assert distance(u,w)==L and distance(w,u) is None
                for flip in (0,1):
                    x,y=(w,u) if (flip ^ reverse) else (u,w)
                    word=rel[reverse].split()[-1]
                    question={'Age':f'Is {x} {rel[reverse][3:]} {y}?',
                              'Height':f'Is {x} {rel[reverse][3:]} {y}?',
                              'Birth':f'Was {x} born {word} {y}?',
                              'Arrival':f'Did {x} arrive {word} {y}?',
                              'Hiring':f'Did {x} join the company {word} {y}?'}[setting]
                    question+=' Reply with only Y or N.'
                    yield dict(id=f'direct-{f:02}-{L}-{flip}-{setting}',family=f,setting=setting,L=L,
                               depth=(L-1).bit_length(),chain=b,reverse=reverse,gold='N' if flip else 'Y',
                               prompt='\n'.join(facts+['',question]))
if __name__=='__main__':
    data=list(build())
    assert len(data)==len({r['prompt']for r in data})==2500
    assert set(Counter((r['setting'],r['L'],r['reverse'],r['gold']) for r in data).values())=={25}
    (ROOT/'prompts.jsonl').write_text(''.join(json.dumps(r)+'\n'for r in data))
    print(data[0]['prompt'])
