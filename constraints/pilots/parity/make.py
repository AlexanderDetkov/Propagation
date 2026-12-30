"""Five semantic settings x two constraints. Deterministic matched worlds."""
import json,random
from collections import Counter
from names import names
from run import ROOT
LENGTHS=[1,2,3,5,7]
N=50
# Shared context, order statement and question, group statement and question.
settings={
 'School':('Each student is in one of two classrooms.',
           'is older than|is younger than','Is {x} older than {y}?|Is {x} younger than {y}?',
           'are in the same classroom|are in different classrooms','Are {x} and {y} in the same classroom?|Are {x} and {y} in different classrooms?'),
 'Company':('Each employee works at one of two offices.',
           'joined the company before|joined the company after','Did {x} join the company before {y}?|Did {x} join the company after {y}?',
           'work at the same office|work at different offices','Do {x} and {y} work at the same office?|Do {x} and {y} work at different offices?'),
 'Sports':('Each runner is on one of two teams.',
           'finished the race before|finished the race after','Did {x} finish the race before {y}?|Did {x} finish the race after {y}?',
           'are on the same team|are on different teams','Are {x} and {y} on the same team?|Are {x} and {y} on different teams?'),
 'Travel':('Each traveler arrived at the station and took one of two buses.',
           'arrived before|arrived after','Did {x} arrive before {y}?|Did {x} arrive after {y}?',
           'took the same bus|took different buses','Did {x} and {y} take the same bus?|Did {x} and {y} take different buses?'),
 'Conference':('Each attendee registered for one of two sessions.',
           'registered before|registered after','Did {x} register before {y}?|Did {x} register after {y}?',
           'registered for the same session|registered for different sessions','Did {x} and {y} register for the same session?|Did {x} and {y} register for different sessions?')
}
def balanced(seed):
    z=[0,1]*(N//2)
    random.Random(seed).shuffle(z)
    return z

def build():
    orientation=balanced(703)
    targets={L:balanced(62200+L) for L in LENGTHS}
    for f in range(N):
        # Same topology, names, fact directions and shuffle as Direct-order.
        g=random.Random(742381+f)
        v=g.sample(names,20)
        other=g.randrange(2)
        edges=[]
        for b in range(2):
            for j in range(9):
                a=10*b+j
                i,k=(a+1,a) if b==other and j==4 else (a,a+1)
                edges.append((i,k,g.randrange(2)))
        g.shuffle(edges)
        start={1:4,2:g.choice([3,4]),3:3,5:2,7:1}
        base=10*(1-other)
        r=random.Random(127000+f)
        bits={min(i,k):r.randrange(2) for i,k,s in edges}
        # The spans are nested. Set one new bit uniformly conditional on each
        # matching target so both same and different are true in 25 worlds.
        locked=set()
        for L in LENGTHS:
            m=base+start[L]
            path=set(range(m,m+L))
            assert locked < path
            selected=r.choice(sorted(path-locked))
            bits[selected]^=(sum(bits[j] for j in path)%2)^targets[L][f]
            locked=path
        for domain,(header,ords,ordq,pars,parq) in settings.items():
            for constraint in ('Order','Parity'):
                facts=[]
                for i,k,s in edges:
                    x,y=(v[k],v[i]) if s else (v[i],v[k])
                    if constraint=='Order':
                        facts.append(f"{x} {ords.split('|')[s]} {y}.")
                    else:
                        facts.append(f"{x} and {y} {pars.split('|')[bits[min(i,k)]]}.")
                for L in LENGTHS:
                    m=base+start[L]
                    x,y=v[m],v[m+L]
                    if orientation[f]:x,y=y,x
                    correct=orientation[f] if constraint=='Order' else targets[L][f]
                    for qbit in (0,1):
                        q=(ordq if constraint=='Order' else parq).split('|')[qbit].format(x=x,y=y)
                        prompt='\n'.join([header,*facts,'',q+' Reply with only Y or N.'])
                        yield dict(id=f'{f:02}-{L}-{domain}-{constraint}-{qbit}',family=f,L=L,depth=(L-1).bit_length(),
                            setting=domain,constraint=constraint,x=x,y=y,query=qbit,gold='Y' if correct==qbit else 'N',prompt=prompt)

def verify(data):
    # Parse actual text. Directed reachability checks order. Independent
    # propagation of two colors checks parity. Compare paired names and positions.
    assert len(data)==len({r['prompt']for r in data})==len({r['id']for r in data})==N*100
    signatures,queries,contexts={},{},{}
    for r in data:
        f,L,domain,c=r['family'],r['L'],r['setting'],r['constraint']
        header,*facts,blank,q=r['prompt'].splitlines()
        h,ords,ordq,pars,parq=settings[domain]
        assert header==h and len(facts)==18 and blank==''
        graph={};sig=[]
        for line in facts:
            if c=='Order':
                a,rel,b=line[:-1].split(' ',1)[0],line[:-1].split(' ',1)[1].rsplit(' ',1)[0],line[:-1].rsplit(' ',1)[1]
                bit=ords.split('|').index(rel)
                sig.append((a,b))
                if bit:a,b=b,a
                graph.setdefault(a,[]).append((b,0))
            else:
                a,andword,b,rel=line[:-1].split(' ',3)
                assert andword=='and'
                bit=pars.split('|').index(rel)
                sig.append((a,b))
                graph.setdefault(a,[]).append((b,bit))
                graph.setdefault(b,[]).append((a,bit))
        assert signatures.setdefault(f,sig)==sig
        assert contexts.setdefault((f,domain,c),facts)==facts
        x,y=r['x'],r['y']
        assert queries.setdefault((f,L),(x,y))==(x,y)
        assert len({j for pair in sig for j in pair})==20
        assert all(sum(j in edge for edge in sig)==2 for j in [x,y])
        qs=ordq if c=='Order' else parq
        assert q==qs.split('|')[r['query']].format(x=x,y=y)+' Reply with only Y or N.'
        def trace(a,b):
            queue=[(a,0,0)]
            seen={a}
            for t,length,sign in queue:
                if t==b:return length,sign
                for u,k in graph.get(t,[]):
                    if u not in seen:
                        seen.add(u)
                        queue.append((u,length+1,sign^k))
        if c=='Order':
            p,t=trace(x,y),trace(y,x)
            assert (p,t) in (((L,0),None),(None,(L,0)))
            expected=int(p is None)
        else:
            length,expected=trace(x,y)
            assert length==L
        assert (r['gold']=='Y')==(expected==r['query'])
    assert set(Counter((r['setting'],r['constraint'],r['L'],r['query'],r['gold'])for r in data).values())=={N//2}
    print('PASS',len(data),'matched prompts. Every question is determined and every cell is balanced.')
if __name__=='__main__':
    rows=list(build())
    verify(rows)
    (ROOT/'prompts.jsonl').write_text(''.join(json.dumps(r)+'\n'for r in rows))
    print(rows[10]['prompt'])
