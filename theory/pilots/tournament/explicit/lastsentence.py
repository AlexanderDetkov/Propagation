"""cut inside the deciding sentence, right before the words that state the answer"""
import json,concurrent.futures as cf,statistics as st
from cut import *
I={i['id']:i for i in json.load(open('../items.json'))};H={r['id']:r for r in map(json.loads,open('../high.jsonl'))};F=json.load(open('facts.json'));J=[]
for k in F:
 i=I[k];e=next(e for e in F[k] if e['kind']=='match' and {e['winner'],e['loser']}=={i['gold'],i['other']})
 if e['pos'] is None:continue
 t=H[k]['trace'];p=rawpos(t,e['pos']);s=max(x for x in bounds(t) if x<=p);J.append((k,s,p,rawpos(t,e['end'])))
with cf.ThreadPoolExecutor(45) as P:A=list(P.map(lambda j:force(I[j[0]],H[j[0]]['trace'][:j[2]].rstrip()),J))
R=[dict(id=k,s=s,p=p,e=e,answer=a,ok=int(a==I[k]['gold']),lead=H[k]['trace'][s:p],quote=H[k]['trace'][p:e+1],stratum=I[k]['stratum'],label=I[k]['label'],family=I[k]['family']) for (k,s,p,e),a in zip(J,A)];json.dump(R,open('lastsentence.json','w'))
from cutanalysis import ci
for n,c in (('conclusion opens the sentence',lambda r:len(r['lead'])<8),('some working precedes it in the sentence',lambda r:len(r['lead'])>=25)):
 g=[r for r in R if c(r)];print(n,ci(g),'upsets',ci([r for r in g if r['stratum']=='upset']))
