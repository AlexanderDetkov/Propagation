"""Independent certificate by enumeration of signed placements. No bounds on dates."""
import itertools,re
from collections import Counter
from client import read

def verify(worlds):
    triples={}
    for w in worlds:
        E=[]
        for fact in w['facts']:
            u,v,a=re.fullmatch(r'(\w+) and (\w+) were born (\d+) years apart\.',fact).groups()
            E.append((u,v,int(a)))
        x,y=w['x'],w['y']
        vertices=sorted({a for u,v,d in E for a in (u,v)})
        assert len(vertices)==len(E)==4
        assert len(set((frozenset([a,b]) for a,b,t in E)))==4
        assert {x,y}.isdisjoint(w['via'])
        assert all(len(set([u,v])&{x,y})==1 for u,v,a in E)
        for upto in range(1,5):
            for subset in itertools.combinations(E,upto):
                solutions=[]
                for signs in itertools.product((-1,1),repeat=upto):
                    coords={n:(i,0)for i,n in enumerate(vertices)}
                    for (u,v,d),s in zip(subset,signs):
                        c,a=coords[u];e,b=coords[v]
                        if c==e and b-a!=s*d:break
                        if c!=e:
                            for z,(j,h) in list(coords.items()):
                                if j==e:coords[z]=(c,h+a+s*d-b)
                    else:solutions.append(coords)
                assert solutions
                for u,v in itertools.combinations(vertices,2):
                    if solutions[0][u][0]!=solutions[0][v][0]:continue
                    domain={abs(s[u][1]-s[v][1])for s in solutions}
                    observed=any({a,b}=={u,v}for a,b,d in subset)
                    if upto<4 and not observed:assert len(domain)>1
                    if {u,v}=={x,y}:
                        if upto==4:assert domain=={w['gold']}
                        if upto==2:
                            via,={m for a,b,d in subset for m in (a,b)}-{u,v}
                            assert sorted(domain)==w['sets'][w['via'].index(via)]
        triples.setdefault(w['family'],[]).append((x,y,tuple(d for a,b,d in E),w['gold']))
    assert len(triples)==120
    for rows in triples.values():
        assert len(rows)==3 and len({r[:3] for r in rows})==1 and len({r[3]for r in rows})==3
    print('PASS: 120 matched triples, 360 problems each with a unique answer, all 4 facts necessary.')
    print('No proper subset implies a new exact pairwise gap.',Counter(w['kind']for w in worlds))
if __name__=='__main__': verify(read('worlds.jsonl'))
