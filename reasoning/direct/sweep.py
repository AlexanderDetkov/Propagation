"""Run with Python 3.9+ and FIREWORKS_API_KEY set. Outputs a resumable JSONL file and trial CSV."""
import os,random,csv,json,re,concurrent.futures,time,urllib.request,urllib.error
from pathlib import Path
MODEL='accounts/fireworks/models/deepseek-v4p1-flash-1214'
URL='https://api.fireworks.ai/inference/v1/chat/completions'
L=[1,2,4,8,16,32,48]
N=32
out=Path(__file__).resolve().parent
log=out/'responses.jsonl'
def cases():
    rng=random.Random(4421)
    labels=[]
    for _ in L:
        l=[True,False]*(N//2)
        rng.shuffle(l)
        labels.append(l)
    cases=[]
    for w in range(N):
        seq=rng.sample(['E%02d'%i for i in range(64)],64)
        facts=[a+' < '+b for a,b in zip(seq,seq[1:])]
        rng.shuffle(facts)
        pre='These 64 events occurred in a strict total order. X < Y means X happened before Y. The following facts are in random order.\n'+'\n'.join(facts)
        for d,dist in enumerate(L):
            i=rng.randrange(1,63-dist)
            a,b=seq[i],seq[i+dist]
            if not labels[d][w]: a,b=b,a
            prompt=pre+f'\nDid {a} happen before {b}? Answer only Y or N.'
            cases.append(dict(trial=f'{w+1:02d}-{d}',world=w+1,depth=d,distance=dist,first=a,second=b,gold='Y' if labels[d][w] else 'N',prompt=prompt))
    rng.shuffle(cases)
    return cases
def ask(c):
    payload=dict(model=MODEL,temperature=0,max_tokens=6,reasoning_effort='none',messages=[dict(role='user',content=c['prompt'])])
    req=urllib.request.Request(URL,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
    for i in range(6):
        try:
            with urllib.request.urlopen(req,timeout=25) as r:data=json.load(r)
            break
        except urllib.error.HTTPError as e:
            if (e.code!=429 and e.code<500) or i==5:raise
        except (TimeoutError,urllib.error.URLError):
            if i==5:raise
        time.sleep(2**i)
    answer=(data['choices'][0]['message']['content'] or '').strip()
    label=answer.upper().rstrip('.!')
    label={'YES':'Y','NO':'N'}.get(label,label)
    usage=data['usage']
    return dict(**c,answer=answer,pred=label,correct=int(label==c['gold']),model=data['model'],prompt_tokens=usage['prompt_tokens'],completion_tokens=usage['completion_tokens'],reasoning_tokens=usage.get('completion_tokens_details',{}).get('reasoning_tokens'),response_id=data.get('id'))
if __name__=='__main__':
    cs=cases()
    results={x['trial']:x for x in map(json.loads,log.read_text().splitlines())} if log.exists() else {}
    assert all(results[c['trial']]['prompt']==c['prompt'] for c in cs if c['trial'] in results)
    with log.open('a',buffering=1) as f,concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for result in pool.map(ask,[c for c in cs if c['trial'] not in results]):
            f.write(json.dumps(result)+'\n')
            results[result['trial']]=result
            if len(results)%32==0:print(len(results),flush=True)
    with (out/'DeepSeek-depth.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(next(iter(results.values()))))
        wr.writeheader()
        for t in sorted(results):wr.writerow(results[t])
    for d in range(7):
        rows=[x for x in results.values() if x['depth']==d]
        print(d,len(rows),sum(x['correct'] for x in rows),[sum(x['correct'] for x in rows if x['gold']==g) for g in 'YN'])
    print({x['answer'] for x in results.values()},{x['reasoning_tokens'] for x in results.values()})
