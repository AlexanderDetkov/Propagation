"""Repeat the two subquestions with all four observations visible in each call."""
from client import read,save,run
from study import pipeline,combine
import sys

def build(worlds):
    for w in worlds:
        for k,m in enumerate(w['via']):
            text='\n'.join(w['facts'])
            prompt=text+f"\nUsing only the two facts about {m}, what are the two possible numbers of years between the births of {w['x']} and {w['y']}? Reply with only the two numbers in ascending order separated by a comma."
            yield dict(id=w['id']+'-full'+str(k),task='full'+str(k),prompt=prompt,format='pair',gold=w['sets'][k])
def join(worlds,answers,original):
    renamed={w['id']+'-leg'+str(i):answers[w['id']+'-full'+str(i)] for w in worlds for i in (0,1)}
    more,links=pipeline(worlds,renamed)
    known={j['prompt']:j['id'] for j in original}
    extra=[]
    for item in more:
        if item['prompt'] not in known:
            item.update(id=item['id'].replace('-generated','-fulljoin'),task='fulljoin')
            known[item['prompt']]=item['id']
            extra.append(item)
    for w,l in zip(worlds,links):
        if l['source']:l['source']=known[combine(w,l['state'])]
    return extra,links
if __name__=='__main__':
    worlds=read('worlds.jsonl')
    jobs=list(build(worlds))
    save('full.jsonl',jobs)
    run(jobs,out='full-results.jsonl',workers=32)
    a={r['id']:r['answer']for r in read('full-results.jsonl')}
    ext,links=join(worlds,a,read('prompts.jsonl')+read('extra.jsonl'))
    save('full-extra.jsonl',ext);save('full-links.jsonl',links)
    run(ext,out='full-results.jsonl',workers=18)
