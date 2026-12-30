"""From the same directory as the CSV, run python3 recheck.py. No network or external packages."""
import csv, re
from collections import Counter
from pathlib import Path
def verify(row):
    given=set(re.findall(r'^(E\d\d) < (E\d\d)$',row['prompt'],re.M))
    assert len(given)==63
    names=re.search(r'Which of (E\d\d) and (E\d\d) happened earlier',row['prompt']).groups()
    links=dict(given)
    order=list(set(links)-set(links.values()))
    for _ in range(63):order.append(links[order[-1]])
    assert len(set(order))==64
    target=tuple(sorted(names,key=order.index))
    output=[tuple(x.strip().split(' < ')) for x in row['certificate'].splitlines() if x.strip()]
    assert output[-1]==target
    assert len(set(output))==len(output)
    valid={e:0 for e in given}
    seen=set(given)
    allfacts=given|set(output)
    def depths(a,b,d):
        return [max(d[a,m],d[m,b])+1 for m in order if (a,m) in d and (m,b) in d]
    def supported(a,b,S):return any((a,m) in S and (m,b) in S for m in order)
    gaps=[]; late=0
    for i,(a,b) in enumerate(output):
        assert order.index(a)<order.index(b)
        possible=depths(a,b,valid)
        if possible:valid[a,b]=min(possible)
        if not supported(a,b,seen):
            gaps.append(i)
            if supported(a,b,allfacts):late+=1
        seen.add((a,b))
    assert row['tree_depth']==str(valid.get(target,''))
    assert int(row['late'])==late
    assert int(row['only_final_jump'])==(gaps==[len(output)-1])
    assert int(row['strict'])==(target in valid and not gaps)
    return row['condition'],row['depth'],row['certificate_type']
if __name__=='__main__':
    rows=list(csv.DictReader(Path(__file__).with_name('Proof-certificates.csv').open()))
    assert len(rows)==128
    print(Counter(map(verify,rows)))
