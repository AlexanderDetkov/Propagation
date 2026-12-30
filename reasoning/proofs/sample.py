from pathlib import Path
import json,os,urllib.request,urllib.error,time,concurrent.futures as cf,random,re,sys,statistics as st
root=Path(__file__).resolve().parent
model="accounts/fireworks/models/deepseek-v4p1-flash-1214"
base={r['trial']:r for r in map(json.loads,(root.parent/'direct'/'responses.jsonl').read_text().splitlines())}
def ask(prompt,effort='high',limit=4096):
 body=dict(model=model,messages=[dict(role='user',content=prompt)],temperature=0,reasoning_effort=effort,max_tokens=limit)
 req=urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
 for i in range(6):
  try:
   with urllib.request.urlopen(req,timeout=145) as f:z=json.load(f)
   break
  except urllib.error.HTTPError as e:
   if e.code!=429 and e.code<500:raise ValueError(str(e.code)+' '+e.read().decode()[:280])
   if i==5:raise
  except (TimeoutError,urllib.error.URLError,ConnectionError):
   if i==5:raise
  time.sleep(2**i+random.random())
 u=z['usage']; c=z['choices'][0];a=(c['message']['content'] or '').strip()
 return dict(trace=c['message'].get('reasoning_content') or c['message'].get('reasoning') or '',answer=a,finish=c['finish_reason'],reasoning=u.get('completion_tokens_details',{}).get('reasoning_tokens'),total=u['completion_tokens'],input=u['prompt_tokens'],model=z['model'],rid=z['id'])
def trial(t):
 x=base[t]
 return dict(t=t,**ask(x['prompt']))
def run(name,ids,func,n=12):
 p=root/(name+'.jsonl')
 done={r['t'] for r in map(json.loads,p.read_text().splitlines())} if p.exists() else set()
 with p.open('a',buffering=1) as f,cf.ThreadPoolExecutor(max_workers=n) as pool:
  jobs={pool.submit(func,t):t for t in ids if t not in done}
  for j in cf.as_completed(jobs):
   try:r=j.result()
   except Exception as e:
    print('failed',jobs[j],str(e)[:300],flush=True); continue
   f.write(json.dumps(r)+'\n');done.add(r['t'])
   if len(done)%20==0 or len(ids)<9:print(len(done),r['t'],r.get('answer','')[:25],r.get('reasoning'),r.get('finish'),flush=True)
if __name__=='__main__':
 ids=sys.argv[1:] or list(base)
 run('traces',ids,trial,12)
