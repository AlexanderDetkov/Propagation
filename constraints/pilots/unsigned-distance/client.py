"""Fireworks API. Prompts only, direct numeric answers, no chain of thought."""
import json,os,random,time,urllib.request,urllib.error
import concurrent.futures as cf
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODEL='accounts/fireworks/models/deepseek-v4p1-flash-1214'
ENDPOINT='https://api.fireworks.ai/inference/v1/chat/completions'
def ask(row):
    grammar='root ::= num "," num' if row['format']=='pair' else 'root ::= num'
    if row['format']=='steps':grammar='root ::= num "," num ";" num "," num ";" num'
    grammar+='\nnum ::= [0-9] | [1-9] [0-9] | [1-9] [0-9] [0-9]'
    body=dict(model=MODEL,messages=[dict(role='user',content=row['prompt'])],temperature=0,
              reasoning_effort='none',max_tokens=32 if row['format']=='steps' else 16,response_format=dict(type='grammar',grammar=grammar))
    req=urllib.request.Request(ENDPOINT,data=json.dumps(body).encode(),headers={'Content-Type':'application/json',
                               'Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
    for i in range(5):
        try:
            with urllib.request.urlopen(req,timeout=25) as f:
                z=json.load(f)
            break
        except urllib.error.HTTPError as exc:
            if exc.code!=429 and exc.code<500:
                raise ValueError('Fireworks HTTP '+str(exc.code)) from None
            if i==4:raise
        except (TimeoutError,urllib.error.URLError,ConnectionError):
            if i==4:raise
        time.sleep(2**i+random.random())
    c=z['choices'][0]
    u=z['usage']
    return dict(id=row['id'],answer=c['message']['content'].strip(),finish=c['finish_reason'],
                model=z['model'],reasoning=(u.get('completion_tokens_details') or {}).get('reasoning_tokens'),
                input_tokens=u['prompt_tokens'],output_tokens=u['completion_tokens'])

def read(name):
    return [json.loads(x) for x in (ROOT/name).read_text().splitlines()]
def save(name,rows):
    (ROOT/name).write_text(''.join(json.dumps(x)+'\n' for x in rows))
def run(batch,out='responses.jsonl',workers=32):
    path=ROOT/out
    seen={r['id'] for r in read(out)} if path.exists() else set()
    todo=[x for x in batch if x['id'] not in seen]
    random.Random(401).shuffle(todo)
    if not todo:return
    errors=0
    with path.open('a',buffering=1) as f:
        first=ask(todo.pop())
        f.write(json.dumps(first)+'\n')
        print('First response:',first,flush=True)
        with cf.ThreadPoolExecutor(workers) as pool:
            for j,job in enumerate(cf.as_completed([pool.submit(ask,x) for x in todo])):
                try:
                    result=job.result()
                except Exception as e:
                    errors+=1
                    if errors<4:print(type(e).__name__,flush=True)
                    continue
                f.write(json.dumps(result)+'\n')
                if (j+2)%300==0:print(j+2,flush=True)
    print('attempted',len(todo)+1,'failed',errors,flush=True)
