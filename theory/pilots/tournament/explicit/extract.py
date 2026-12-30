"""list, in order, the match results and counting facts each trace concludes. A second model reads the trace; every entry must quote it verbatim."""
import sys,json,re,concurrent.futures as cf
from api import *
P='''Below is someone's working on a tournament puzzle. They abbreviate player names; work out the abbreviations from the text.
Players: {names}
Results they were given (do NOT list these): {given}

List, in the order they appear, every NEW conclusion in the working. Two kinds:
- "match": they conclude that one player beat another (not a given result, not a guess, a question or a temporary assumption inside a "suppose/if" argument). One entry per match. List each match only the first time it is concluded.
- "count": they conclude that a player gets a certain number of wins among a specific set of two or more undecided opponents, where the number is more than 0 and less than the size of the set.
For each entry copy a short verbatim quote (5 to 60 characters) from the working where it is concluded.
Reply with JSON: {{"entries":[{{"kind":"match","winner":"Full Name","loser":"Full Name","quote":"..."}},{{"kind":"count","player":"Full Name","wins":1,"among":["Full Name","Full Name"],"quote":"..."}}]}}

Working:
{trace}'''
def extract(i,trace,model='kimi-k3'):
 names=sorted({p for m in i['true'] for p in m});given='; '.join('{} beat {}'.format(*i['true'][m]) for m in i['shown'])
 z=post('chat/completions',dict(model='accounts/fireworks/models/'+model,messages=[dict(role='user',content=P.format(names=', '.join(names),given=given,trace=trace))],temperature=0,reasoning_effort='none',max_tokens=6000,response_format=dict(type='json_object')))
 E=json.loads(z['choices'][0]['message']['content'])['entries'];won={tuple(x) for x in i['true']};shown={tuple(i['true'][m]) for m in i['shown']};out=[];cur=0;seen=set()
 norm=lambda s:re.sub(r'\s+',' ',s)
 T=norm(trace)
 for e in E:
  q=norm(e.get('quote',''));pos=T.find(q,max(0,cur-200)) if q else -1
  if pos<0:pos=T.find(q) if q else -1
  e['pos']=pos/len(T) if pos>=0 else None
  if pos>=0:cur=pos;e['end']=(pos+len(q))/len(T)
  if e['kind']=='match':
   k=(e['winner'],e['loser'])
   if k in shown or k[::-1] in shown or k in seen or k[::-1] in seen or not set(k)<=set(names):continue
   seen.add(k);e['true']=k in won
  else:
   if not set(e['among'])<=set(names) or e['player'] not in names:continue
   e['true']=sum((e['player'],o) in won for o in e['among'])==e['wins']
  out.append(e)
 return out
if __name__=='__main__':
 I={i['id']:i for i in json.load(open('../items.json'))};H=[json.loads(l) for l in open('../high.jsonl')]
 ids=sys.argv[1].split(',') if len(sys.argv)>1 else None;H=[r for r in H if (r['id'] in ids if ids else I[r['id']]['label'] not in('0','und')) and r['finish']=='stop']
 with cf.ThreadPoolExecutor(40) as p:
  jobs={p.submit(extract,I[r['id']],r['trace']):r['id'] for r in H};R={}
  for j in cf.as_completed(jobs):
   try:R[jobs[j]]=j.result()
   except Exception as e:print('failed',jobs[j],str(e)[:120])
 if ids:
  for k in ids:print(k,*[(e['kind'][0],e.get('winner') or e['player'],e.get('loser') or (e['wins'],e['among']),e['true'],round(e['pos'],2) if e['pos'] is not None else None,e['quote'][:40]) for e in R.get(k,[])],sep='\n  ')
 else:json.dump(R,open('facts.json','w'));print('traces',len(R))
