"""Same facts and rule in one call with an explicit five-number scratchpad."""
from client import read,save,run
from study import makeprompts

def buildsteps(worlds):
    prompt={j['id']:j['prompt'] for j in makeprompts(worlds) if j['task']=='rule'}
    for w in worlds:
        h,j=w['via']
        text=prompt[w['id']+'-rule'].removesuffix(' Reply with only the number.')
        text+=f' Give the two possible gaps using only the facts about {h}, then the two using only the facts about {j}, then the final answer. Use the format a,b;c,d;e with each pair in ascending order.'
        yield dict(id=w['id']+'-steps',format='steps',task='steps',prompt=text,gold=w['gold'])
if __name__=='__main__':
    rows=list(buildsteps(read('worlds.jsonl')))
    save('steps.jsonl',rows)
    print(rows[0]['prompt'])
    run(rows,out='steps-results.jsonl',workers=28)
