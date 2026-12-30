"""stop a trace N sentences before it first states the answer, close the thought, force a name. python3 cut.py <shard> <shards> <workers>"""
import sys,json,re,time,concurrent.futures as cf
from api import *
EFF='Reasoning Effort: 75 (range 1-100, the higher the value, the more thorough the reasoning)\n\n'
OFF=[None,-20,-14,-10,-7,-5,-4,-3,-2,-1,0,1]     # None = before any reasoning; 0 = just before the sentence that states it; 1 = just after
def bounds(t):return [0]+[m.end() for m in re.finditer(r'[.!?](?=\s)\s*|\n+',t)]+[len(t)]
def rawpos(t,frac):
 """extract.py positions are fractions of the whitespace-normalised trace"""
 idx=[];prev=False
 for k,c in enumerate(t):
  s=c.isspace()
  if not(s and prev):idx.append(k)
  prev=s
 return idx[min(len(idx)-1,round(frac*len(idx)))]
def cuts(t,frac):
 b=sorted(set(bounds(t)));p=rawpos(t,frac);s=max(k for k,x in enumerate(b) if x<=p);out={}
 for o in OFF:
  if o is None:out[o]=0
  elif 0<s+o<len(b):out[o]=b[s+o]
 return out
def force(i,text):
 n=sorted((i['gold'],i['other']))
 z=post('completions',dict(model=MODEL,prompt='<｜begin▁of▁sentence｜>'+EFF+'<｜User｜>'+i['prompt']+'<｜Assistant｜><think>'+text+'</think>',temperature=0,max_tokens=12,response_format=dict(type='grammar',grammar=f'root ::= "{n[0]}" | "{n[1]}"')))
 return z['choices'][0]['text'].strip()
if __name__=='__main__':
 sh,shs,workers=map(int,sys.argv[1:]);I={i['id']:i for i in json.load(open('../items.json'))};H={r['id']:r for r in map(json.loads,open('../high.jsonl'))};F=json.load(open('facts.json'));jobs=[];t=time.time()
 for k in sorted(F)[sh::shs]:
  i=I[k];e=next((e for e in F[k] if e['kind']=='match' and {e['winner'],e['loser']}=={i['gold'],i['other']} and e['pos'] is not None),None)
  if not e:continue
  for o,c in cuts(H[k]['trace'],e['pos']).items():jobs.append((k,o,c,e['pos']))
 bad=0
 with cf.ThreadPoolExecutor(workers) as p,open(f'cut.{sh}.jsonl','w') as f:
  J={p.submit(force,I[k],H[k]['trace'][:c]):(k,o,c) for k,o,c,_ in jobs}
  for j in cf.as_completed(J):
   k,o,c=J[j]
   try:a=j.result()
   except Exception as e:
    bad+=1;print(str(e)[:150]) if bad<3 else 0;continue
   f.write(json.dumps(dict(id=k,off=o,cut=c,frac=c/len(H[k]['trace']),answer=a,ok=int(a==I[k]['gold'])))+'\n')
 print('shard',sh,len(jobs),'failed',bad,round(time.time()-t),'s')
