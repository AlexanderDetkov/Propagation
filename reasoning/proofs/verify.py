from check import *
import csv,math
def verify(t,cert):
 world=coords(t)
 target=tuple(sorted(world[base[t][i]] for i in ('first','second')))
 given={(i,i+1) for i in range(63)}
 def parent(e,avail):
  i,j=e
  return [(i,m,j) for m in range(i+1,j) if (i,m) in avail and (m,j) in avail]
 lines=[line.strip() for line in cert.splitlines() if line.strip()]
 steps=[];bad=0
 for line in lines:
  hit=re.fullmatch(r'(E\d\d)\s*<\s*(E\d\d)',line)
  if hit and all(v in world for v in hit.groups()):steps.append(tuple(world[v] for v in hit.groups()))
  else:bad+=1
 seen=set(given);verified={e:0 for e in given};allfacts=given|set(steps)
 good=late=missing=wrong=dup=cascade=0
 for e in steps:
  if e[0]>=e[1]:wrong+=1;continue
  if e in seen:dup+=1;continue
  ps=parent(e,verified)
  if ps:
   verified[e]=1+min(max(verified[i,m],verified[m,j]) for i,m,j in ps)
   good+=1
  elif parent(e,seen):cascade+=1
  elif parent(e,allfacts):late+=1
  else:missing+=1
  seen.add(e)
 reached=target in verified
 strict=reached and bad+late+missing+wrong+cascade==0 and steps[-1]==target
 return dict(lines=len(lines),checked=good,late=late,omitted=missing,cascade=cascade,wrong=wrong,repeated=dup,malformed=bad,states_correct_target=int(target in steps),certified_target=int(reached),strict=int(strict),tree_depth=verified.get(target,''))
def results():
 rows=[]
 for r in map(json.loads,open('cert.jsonl')):
  t,mode=r['t'].split('/')
  rows.append(dict(trial=t,condition=mode,depth=base[t]['depth'],finish=r['finish'],**verify(t,r['answer']),prompt=r['prompt'],certificate=r['answer']))
 return rows
def show(rows):
 for m in ['open','rule']:
  for d in [3,4,None]:
   g=[z for z in rows if z['condition']==m and (not d or z['depth']==d)]
   print(m,d,len(g),Counter(x['finish'] for x in g),{k:sum(x[k] for x in g) for k in ['checked','late','omitted','cascade','wrong','malformed','states_correct_target','certified_target','strict']},Counter(x['tree_depth'] for x in g if x['strict']))
 print('nonpasses',[(i['trial'],i['condition'],i['late'],i['omitted'],i['wrong'],i['malformed'],i['lines']) for i in rows if not i['strict']][:35])
def write(file,rr):
 with open(file,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
if __name__=='__main__':
 show(results())
