"""Exploratory controls. Reuse baseline and any already evaluated identical prompts."""
from run import ROOT, read
import re
import json

def numbers(row):
    x,y=row['x'],row['y']
    tail=f'between {x} and {y}? Reply with only the number.'
    if row['task']=='signed':
        q='How many years apart did '+x+' and '+y+' occur? Reply with only the number.'
    else:
        q='What is the largest possible number of years '+tail
    prompt=row['prompt'].rsplit('\n',1)[0]+'\n'+q
    truth=row['threshold']+(1 if row['arm']=='10' else -1)*row['margin']
    assert 10<=truth<=99 and (truth<=row['threshold'])==(row['gold']=='Y')
    return dict(row,source=row['id'],prompt=prompt,id='num-'+row['id'],gold=str(truth))

def positioning(row):
    x,y=row['x'],row['y']
    intro,*facts,question=row['prompt'].splitlines()
    edges=[set(re.findall('E[0-9]{3}',s)) for s in facts]
    chain=[x]
    while chain[-1]!=y:
        u=chain[-1]
        v,=set().union(*(e-{u} for e in edges if u in e))-set(chain)
        chain.append(v)
    assert len(chain)==10
    for j in (0,4,8):
        idx=edges.index(set(chain[j:j+2]))
        old=facts[idx]
        u,v=chain[j:j+2]
        assert old in (v+' occurred after '+u+'.',u+' occurred before '+v+'.')
        new=old.replace('after','before') if 'after' in old else old.replace('before','after')
        yield dict(row,id='pos-'+row['id']+'-'+str(j),source=row['id'],arm='10',gold='N',status='undetermined',edit=j,
                   prompt=row['prompt'].replace(old,new))

def write(name,rows):
    (ROOT/name).write_text(''.join(json.dumps(r)+'\n' for r in rows))

if __name__=='__main__':
    full=read(ROOT/'core.jsonl')
    short=read(ROOT/'short.jsonl')
    nums=[numbers(r) for r in full+short if r['L']==2 and r['task']!='order' and r['arm'][1]=='0']
    assert len(nums)==256 and len({r['prompt'] for r in nums})==256
    write('numeric.jsonl',nums)
    positions=[t for r in full if (r['task'],r['L'],r['arm'])==('order',9,'00') for t in positioning(r)]
    already={r['prompt']:r['id'] for r in full}
    for pos in positions:
        pos['reuse']=already.get(pos['prompt'])
    assert len(positions)==96
    write('positions.jsonl',positions)
    write('positions-new.jsonl',[r for r in positions if not r['reuse']])
