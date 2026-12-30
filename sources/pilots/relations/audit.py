"""Read-only analysis of the existing Wikidata pilot. Expects wiki-answers.json."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,json,csv
from statistics import mean
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
dest=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent
data=json.loads((root/'wiki-answers.json').read_text())
R=[]
for s in ['teachers','rivers']:
    one=defaultdict(list);long=defaultdict(lambda:defaultdict(list));answer={};distractor={}
    for r in data:
        if r['set']!=s or r['ok'] is None:continue
        if r['k']==1:one[r['a'],r['z']].append(r['ok']);continue
        k=tuple(r['path']),r['g']
        assert r['g'] in [r['a'],r['z']] and len(k[0])==r['k']+1
        long[k][r['wrong']].append(r['ok'])
        distractor[k,r['wrong']]=r['b']
    assert all(len(v)==2 for g in long.values()for v in g.values())
    print(s,'one-step trial counts by unique edge',Counter(map(len,one.values())))
    known={i for i,v in one.items() if all(v)}
    paired=[k for k in long if len(long[k])==2]
    print(s,'matched',len(paired),'with identical decoys',sum(distractor[k,'close']==distractor[k,'unrelated'] for k in paired))
    for label,matched in [('all',paired),('passed edge checks',[k for k in paired if all(p in known for p in zip(k[0],k[0][1:]))])]:
        for L in (None,2,3,4,5):
            g=[k for k in matched if L is None or len(k[0])==L+1]
            if not g:continue
            v={kind:100*mean(mean(long[k][kind])for k in g) for kind in ['unrelated','close']}
            if L is None:print(s,label,len(g),v)
            R.append(dict(domain=s,subset=label,k=L or 'all',pairs=len(g),**v,gap=v['unrelated']-v['close']))
with (dest/'paired-memory.csv').open('w',newline='') as f:
    C=csv.DictWriter(f,fieldnames=list(R[0]));C.writeheader();C.writerows(R)
