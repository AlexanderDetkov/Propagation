"""Final wording-matched comparison. Delete only the two sentences outside a leg."""
from client import read,save,run
from context import build,join

def matched(worlds):
    W={w['id']:w for w in worlds}
    jobs=[]
    for x in build(worlds):
        key,k=x['id'].split('-full')
        w=W[key];leg=w['legs'][int(k)]
        lines=x['prompt'].splitlines()
        assert lines[:4]==w['facts']
        short='\n'.join([lines[i] for i in sorted(leg)]+[lines[-1]])
        jobs.append(dict(x,id=key+'-matched'+k,task='matched'+k,prompt=short))
    return jobs

def finish(worlds,answers):
    jobs=read('prompts.jsonl')+read('extra.jsonl')+read('full-extra.jsonl')
    a={k.replace('-matched','-full'):v for k,v in answers.items() if '-matched' in k}
    ext,links=join(worlds,a,jobs)
    mapping={r['id']:r['id'].replace('fulljoin','matchedjoin') for r in ext}
    for x in ext:x.update(id=mapping[x['id']],task='matchedjoin')
    for u in links:u['source']=mapping.get(u['source'],u['source'])
    return ext,links
if __name__=='__main__':
    W=read('worlds.jsonl')
    jobs=matched(W)
    save('matched.jsonl',jobs)
    run(jobs,out='matched-results.jsonl',workers=36)
    a={r['id']:r['answer'] for r in read('matched-results.jsonl')}
    ext,links=finish(W,a)
    save('matched-extra.jsonl',ext);save('matched-links.jsonl',links)
    run(ext,out='matched-results.jsonl',workers=14)
