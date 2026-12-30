"""Extend the short direct-answer probes through every length."""
from run import ROOT, read
from diagnostics import numbers,write
import re

def reduce_path(r):
    h,*facts,q=r['prompt'].splitlines()
    edges=[set(re.findall('E[0-9]{3}',s)) for s in facts]
    visited={r['x']}
    while r['y'] not in visited:
        v,=set().union(*(e-visited for e in edges if e&visited))
        visited.add(v)
    keep=[s for s,e in zip(facts,edges) if e<=visited]
    assert len(keep)==r['L'] and len(keep)+1==len(visited)
    item=dict(r,source=r['id'],id='short-'+r['id'],prompt='\n'.join([h]+keep+[q]))
    return item if r['task']=='order' else numbers(item)

if __name__=='__main__':
    rows=[reduce_path(r) for r in read(ROOT/'core.jsonl') if r['arm'][1]=='0']
    old={r['id']:r for r in read(ROOT/'short.jsonl')+read(ROOT/'numeric.jsonl')}
    for r in rows:
        if r['L']==2:
            assert old[r['id']]['prompt']==r['prompt'] and old[r['id']]['gold']==r['gold']
    assert len(rows)==1152 and len({r['prompt']for r in rows})==1152
    write('minimal.jsonl',rows)
    write('minimal-new.jsonl',[r for r in rows if r['L']>2])
