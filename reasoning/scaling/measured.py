from pathlib import Path
import json,os,urllib.request,urllib.error,time,concurrent.futures as cf,random,re,sys,statistics as st
root=Path(__file__).resolve().parent
model="accounts/fireworks/models/deepseek-v4p1-flash-1214"

def ask(prompt,effort='high',limit=4096):
 body=dict(model=model,messages=[dict(role='user',content=prompt)],temperature=0,reasoning_effort=effort,max_tokens=limit)
 req=urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
 for i in range(6):
  try:
   with urllib.request.urlopen(req,timeout=260) as f:z=json.load(f)
   break
  except urllib.error.HTTPError as e:
   if e.code!=429 and e.code<500:raise ValueError(str(e.code)+' '+e.read().decode()[:280])
   if i==5:raise
  except (TimeoutError,urllib.error.URLError,ConnectionError):
   if i==5:raise
  time.sleep(2**i+random.random())
 u=z['usage']; c=z['choices'][0];a=(c['message']['content'] or '').strip()
 from coverage import measure
 trace=c['message'].get('reasoning_content') or c['message'].get('reasoning') or ''
 return dict(**measure(trace,prompt),answer=a,finish=c['finish_reason'],reasoning=u.get('completion_tokens_details',{}).get('reasoning_tokens'),total=u['completion_tokens'],input=u['prompt_tokens'],model=z['model'],rid=z['id'])
