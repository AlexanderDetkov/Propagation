import json,concurrent.futures as cf,collections
from api import *
I={i['id']:i for i in json.load(open('../items.json'))};H={r['id']:r for r in map(json.loads,open('../high.jsonl'))};F=json.load(open('facts.json'))
Q='''Here is someone's working on a tournament puzzle (they abbreviate names). Question: who won {a} vs {b}?
How does the working FIRST justify its conclusion about that match? Choose one:
"row": one player's own count settles it (that player already has all its wins, or must win all the rest, or this is its only match left)
"combine": counts of two or more players are combined (for example, two players cannot both lose because they play each other, or a sum over a group)
"contradiction": it assumes one result of this match, follows the consequences and finds them impossible
"unproved": it calls the result likely or guesses, without a proof at that point
Reply with JSON {{"type":"...","quote":"the deciding sentence, verbatim, at most 40 words"}}

Working:
{t}'''
def go(k):
 z=post('chat/completions',dict(model='accounts/fireworks/models/kimi-k3',messages=[dict(role='user',content=Q.format(a=I[k]['gold'],b=I[k]['other'],t=H[k]['trace']))],temperature=0,reasoning_effort='none',max_tokens=1500,response_format=dict(type='json_object')))
 try:return k,json.loads(z['choices'][0]['message']['content'])
 except ValueError:return k,dict(type='unparsed',quote='')
with cf.ThreadPoolExecutor(45) as P:R=dict(P.map(go,F))
json.dump(R,open('justify.json','w'))
for l in('1','2n','2w','3n','3w','4n','4w','5','inf'):print(l,dict(collections.Counter(v['type'] for k,v in R.items() if I[k]['label']==l)))
