"""python3 run.py <direct|high> <workers> [family ...]   resumable; needs FIREWORKS_API_KEY"""
from pathlib import Path
import json,os,re,sys,time,random,urllib.request,urllib.error,concurrent.futures as cf
root=Path(__file__).resolve().parent
model="accounts/fireworks/models/deepseek-v4p1-flash-1214"
CAP=dict(direct=12,high=16384)
def ask(prompt,effort,limit,names=None):
 # direct answers are restricted to the two names; unrestricted, the model starts explaining in ~45% of direct calls
 body=dict(model=model,messages=[dict(role='user',content=prompt)],temperature=0,reasoning_effort=effort,max_tokens=limit)
 if names:body['response_format']=dict(type='grammar',grammar='root ::= '+' | '.join(f'"{x}"' for x in sorted(names)))
 req=urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
 for i in range(6):
  try:
   with urllib.request.urlopen(req,timeout=280) as f:z=json.load(f)
   break
  except urllib.error.HTTPError as e:
   if (e.code!=429 and e.code<500) or i==5:raise ValueError(f'{e.code} {e.read().decode()[:200]}')
  except (TimeoutError,urllib.error.URLError,ConnectionError):
   if i==5:raise
  time.sleep(2**i+random.random())
 u=z['usage'];c=z['choices'][0];m=c['message']
 return dict(answer=(m['content'] or '').strip(),trace=m.get('reasoning_content') or m.get('reasoning') or '',finish=c['finish_reason'],reasoning=u.get('completion_tokens_details',{}).get('reasoning_tokens'),total=u['completion_tokens'],input=u['prompt_tokens'],model=z['model'],rid=z['id'])
def score(ans,it):
 w=re.findall(r'[A-Za-z]+',ans);hit=[x for x in w if x in (it['gold'],it['other'])]
 return 'gold' if hit and set(hit)=={it['gold']} else 'other' if hit and set(hit)=={it['other']} else 'invalid'
if __name__=='__main__':
 cond,workers=sys.argv[1],int(sys.argv[2]);fams=set(map(int,sys.argv[3:]));items=json.load(open(root/'items.json'))
 out=root/f'{cond}.jsonl';done={(r['id'],r['order']) for r in map(json.loads,out.read_text().splitlines())} if out.exists() else set()
 todo=[(i,o) for i in items for o in (('given','swapped') if cond=='direct' else ('given',)) if (not fams or i['family'] in fams) and (i['id'],o) not in done]
 random.Random(1).shuffle(todo);t=time.time();n=fail=0
 with out.open('a',buffering=1) as f,cf.ThreadPoolExecutor(workers) as pool:
  jobs={pool.submit(ask,i['prompt' if o=='given' else 'swapped'],'none' if cond=='direct' else 'high',CAP[cond],(i['gold'],i['other']) if cond=='direct' else None):(i,o) for i,o in todo}
  for j in cf.as_completed(jobs):
   i,o=jobs[j]
   try:r=j.result()
   except Exception as e:print('failed',i['id'],o,str(e)[:200],flush=True);fail+=1;continue
   f.write(json.dumps(dict(id=i['id'],order=o,result=score(r['answer'],i),**r))+'\n');n+=1
   if n%100==0:print(n,'of',len(todo),round(time.time()-t),'s',flush=True)
 print(cond,'done',n,'failed',fail,round(time.time()-t),'s')
