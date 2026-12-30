"""Select the two essential sentences from each original depth-one pair."""
import re, json
from run import ROOT, read

def reduce_one(row):
    intro,*facts,question=row['prompt'].splitlines()
    edges=[set(re.findall('E[0-9]{3}',s)) for s in facts]
    u,v=row['x'],row['y']
    def neighbors(node):
        return set().union(*(e-{node} for e in edges if node in e))
    mid,=neighbors(u)&neighbors(v)
    keep=[s for s,e in zip(facts,edges) if e=={u,mid} or e=={mid,v}]
    assert len(keep)==2
    return dict(row,id='short-'+row['id'],group='short-'+row['group'],source=row['id'],
                prompt='\n'.join([intro]+keep+[question]))

def main():
    rows=[reduce_one(row) for row in read(ROOT/'core.jsonl') if row['L']==2 and row['arm'][1]=='0']
    assert len(rows)==192 and len({x['prompt'] for x in rows})==192
    (ROOT/'short.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
if __name__=='__main__': main()
