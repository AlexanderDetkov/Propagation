"""Run the pre-generated in-context study via Fireworks. Only prompt text is sent."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse, datetime, json, os, random, time
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parent
MODEL = 'accounts/fireworks/models/deepseek-v4p1-flash-1214'
ENDPOINT = 'https://api.fireworks.ai/inference/v1/chat/completions'

def ask(item):
    payload = dict(model=MODEL, messages=[dict(role='user',content=item['prompt'])],
                   temperature=0, reasoning_effort='none', max_tokens=6,
                   response_format=dict(type='grammar',grammar='root ::= [0-9] [0-9]' if item['id'].startswith('num-') else 'root ::= [YN]'))
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(),
        headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
    for i in range(5):
        try:
            with urllib.request.urlopen(req,timeout=40) as f:
                result=json.load(f)
            break
        except urllib.error.HTTPError as exc:
            if exc.code !=429 and exc.code<500:
                raise ValueError(str(exc.code)+' '+exc.read().decode()[:150])
            if i==4: raise
        except (TimeoutError,urllib.error.URLError,ConnectionError):
            if i==4: raise
        time.sleep(2**i+random.random())
    choice=result['choices'][0]
    usage=result['usage']
    details=usage.get('completion_tokens_details') or {}
    return dict(id=item['id'],answer=(choice['message']['content'] or '').strip(),
        finish=choice['finish_reason'],model=result['model'],request_id=result['id'],
        prompt_tokens=usage['prompt_tokens'],completion_tokens=usage['completion_tokens'],
        reasoning_tokens=details.get('reasoning_tokens'),created=result.get('created'))

def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=28)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--items',default='core.jsonl')
    parser.add_argument('--out',default='responses.jsonl')
    args=parser.parse_args()
    data=read(ROOT/args.items)
    save=ROOT/args.out
    seen={r['id'] for r in read(save)} if save.exists() else set()
    pool=[r for r in data if r['id'] not in seen]
    random.Random(1717).shuffle(pool)
    pool.sort(key=lambda x: (x['family']//8, x['arm'][1]))
    jobs=pool[:args.limit]
    n=err=0
    t=time.monotonic()
    with save.open('a',buffering=1) as f,ThreadPoolExecutor(args.workers) as workers:
        for future in as_completed([workers.submit(ask,r) for r in jobs]):
            try:
                result=future.result()
            except Exception as e:
                err+=1
                if err<4: print(type(e).__name__,str(e)[:200],flush=True)
                continue
            f.write(json.dumps(result)+'\n')
            n+=1
            if n%288==0 or len(jobs)<9:print(n, round(time.monotonic()-t,2),result['answer'], result['reasoning_tokens'],flush=True)
    print('done',n,'errors',err,'seconds',round(time.monotonic()-t,1),flush=True)
if __name__=='__main__': main()
