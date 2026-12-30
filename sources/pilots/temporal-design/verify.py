"""Independent text parser and difference-constraint solver. No model calls."""
import json,re,math
from collections import Counter,defaultdict
from generate import root,seeds,LENS,N
inf=math.inf
def read(name):
 return [json.loads(l)for l in (root/name).read_text().splitlines()]
def canon(s):return s[0].lower()+s[1:] if s.startswith('The ') else s
def parse(s):
 # Output (x,y,l,u) for l <= year[y]-year[x] <= u, allowing infinite bounds.
 a=re.fullmatch(r'(.+?) occurred in (\d{4})\.',s)
 if a:return ('0',canon(a[1]),int(a[2]),int(a[2]))
 a=re.fullmatch(r'(.+?) occurred in the same year as (.+)\.',s)
 if a:return (canon(a[2]),canon(a[1]),0,0)
 a=re.fullmatch(r'(.+?) and (.+?) occurred at most (\d+) years apart\.',s)
 if a:return (a[1],a[2],-int(a[3]),int(a[3]))
 a=re.fullmatch(r'(.+?) occurred (?:exactly (\d+) years )?(after|before) (.+)\.',s);assert a,s
 lo,hi=(int(a[2]),)*2 if a[2] else (1,inf)
 if a[3]=='before':lo,hi=-hi,-lo
 return canon(a[4]),canon(a[1]),lo,hi
def bounds(F,x,y):
 # Bellman-Ford distances on directed upper bounds, including reverse lower bounds.
 E=[];V={x,y}
 for u,v,l,h in F:
  V|={u,v}
  if h<inf:E.append((u,v,h))
  if l>-inf:E.append((v,u,-l))
 def solve(source):
  d=dict.fromkeys(V,0 if source is None else inf)
  if source is not None:d[source]=0
  for _ in V:
   any_change=False
   for u,v,c in E:
    if d[v]>d[u]+c:d[v]=d[u]+c;any_change=True
   if not any_change:return d
  raise ValueError('inconsistent constraints')
 solve(None)
 return -solve(y)[x],solve(x)[y]
def distance(F,x,y):
 # Parallel closure of the undirected input graph.
 r={x};t=0
 while y not in r:
  old=r.copy()
  for u,v,*_ in F:
   if u in old:r.add(v)
   if v in old:r.add(u)
  if r==old:return inf
  t+=1
 return t
def check_path(F,x,y,L):
 assert distance(F,x,y)==L
 essential=0
 for i in range(len(F)):
  if distance(F[:i]+F[i+1:],x,y)==inf:essential+=1
 assert essential==L
 # Find minimum rounds of parallel pair closure independently of L.
 reach={frozenset((u,v))for u,v,*_ in F};n=0
 while frozenset((x,y)) not in reach:
  ext={a^b for a in reach for b in reach if len(a&b)==1 and a!=b}
  assert ext-reach;reach.update(ext);n+=1
 return n
def lines(p):return p.splitlines()[1:-1]
def year_target(p):return p.splitlines()[-1].split('did ')[1].split(' occur?')[0]
def diff(a,b):
 assert len(a)==len(b)
 return {j for j,(x,y)in enumerate(zip(a,b)) if x!=y}
def main():
 data=read('items.jsonl');late=read('late.jsonl');prompts=read('prompts.jsonl')
 assert prompts==[dict(id=r['id'],prompt=r['prompt'])for r in data]
 assert len({r['id']for r in data+late})==len(data+late)
 assert len(set(x['prompt']for x in data))==len(data)
 groups=defaultdict(dict);C=Counter()
 pairs=seeds()
 D={(r[a],b):int(r[b])for r in pairs for a,b in [('first','death'),('second','birth')]}
 for r in data:
  s=r['stage'];p=r['prompt'];C[s]+=1
  if s=='recall':
   assert D[r['name'],r['kind']]==int(r['gold'])
   continue
  if s=='history':
   z=pairs[r['family']];assert (r['gold']=='Y')==((int(z['death'])<int(z['birth']))!=bool(r['reverse']))
   continue
  groups[r['group']][r['arm']]=r
  F=list(map(parse,lines(p)))
  if s=='anchor':
   assert D[r['name'],r['kind']]==r['year']
   if r['task']=='memory_anchor':
    assert len(F)==16 and bounds(F,'0',r['y'])==(-inf,inf)
    F.append(('0',r['x'],r['year'],r['year']))
   assert len(F)==17
   x,y='0',year_target(p);assert y==r['y']
   assert bounds(F,x,y)==(int(r['gold']),)*2
  else:
   assert len(F)==18
   x,y=r['x'],r['y'];lo,hi=bounds(F,x,y)
   if r['task']=='order':
    yes=lo>0;no=hi<=0
    assert f'{x} occurred before {y}?'in p
   else:
    R=r['threshold'];yes=lo>=-R and hi<=R;no=hi<-R or lo>R
    assert f'{x} and {y} occurred at most {R} years apart?'in p
    assert hi==R+(1 if r['arm'][0]=='1' else -1)*r['margin']
   assert ('entailed' if yes else 'contradicted' if no else 'undetermined')==r['status']
   assert ('Y' if yes else 'N')==r['gold']
  assert r['support']==r['size']+1==r['L']
  assert check_path(F,x,y,r['L'])==r['depth']
 for g,block in groups.items():
  r=block['00']
  assert len({t['prompt'].splitlines()[-1] for t in block.values()})==1
  a,b,c=[lines(block[k]['prompt'])for k in ('00','10','01')]
  assert len(diff(a,b))==len(diff(a,c))==1 and diff(a,b).isdisjoint(diff(a,c))
  if r['stage']=='anchor':
   assert block['01']['gold']==r['gold'] and int(block['10']['gold'])-int(r['gold'])==r['delta']
  else:
   d=lines(block['11']['prompt']);assert diff(a,b)==diff(c,d) and diff(a,c)==diff(b,d)
   assert Counter(t['gold'] for t in block.values())=={'Y':2,'N':2}
 old={};raw={};samples=defaultdict(dict)
 for r in late:
  m,f=r['m'],r['family'];v=int(r['gold']);C['late']+=1
  assert r['old']==old.setdefault((f,m),r['old'])
  assert r['raw_prompt']==raw.setdefault((f,r['arm']),r['raw_prompt'])
  assert len(r['old'])==2*(9-m) and len(r['new'])==2*m
  assert sorted(r['old']+r['new'])==sorted(lines(r['raw_prompt']))
  assert lines(r['trained_prompt'])==r['new']
  for u,w,l,h in map(parse,r['summary']):
   assert bounds(list(map(parse,r['old'])),u,w)==(l,h)
  for key,L,d in [('raw_prompt',9,4),('cached_prompt',m+1,r['cached_depth'])]:
   y=year_target(r[key]);F=list(map(parse,lines(r[key])))
   assert check_path(F,'0',y,L)==d and bounds(F,'0',y)==(v,v)
  assert bounds(list(map(parse,r['new'])),'0',y)==(-inf,inf)
  samples[r['group']][r['arm']]=r
 for g,b in samples.items():
  assert len(diff(b['00']['new'],b['01']['new']))==len(diff(b['00']['new'],b['10']['new']))==1
  assert b['00']['gold']==b['01']['gold'] and int(b['10']['gold'])-int(b['00']['gold'])==b['00']['delta']
 learned=read('learned.jsonl')
 assert len(learned)==len(late) and len({x['id']for x in learned})==len(learned)
 corpora={c:(root/c).read_text().splitlines()for c in set(x['corpus']for x in learned)}
 assert len(corpora)==12
 for m in (1,2,4,8):
  a,b,c=[corpora[f'train/m{m}-{k}.txt'] for k in ('00','10','01')]
  assert len(a)==2*(9-m)*N and len(diff(a,b))==len(diff(a,c))==N
  assert diff(a,b).isdisjoint(diff(a,c))
 for t in learned:
  i,m=t['family'],t['m'];p=t['prompt'];key=f'late-{i:03}-{m}'
  z=samples[key]['00'];assert p==z['trained_prompt'] and t['delta']==z['old_delta']
  old=[s for s in corpora[t['corpus']] if s.startswith(f'F{i:03}E')]
  if t['arm']=='00':assert sorted(old)==sorted(z['old'])
  assert len(old)==2*(9-m) and all('exactly' in x for x in old)
  F=list(map(parse,old+lines(p)));y=year_target(p)
  assert check_path(F,'0',y,9)==4
  v=int(z['gold'])+(t['delta'] if t['arm']=='10' else 0)
  assert bounds(F,'0',y)==(v,v) and v==int(t['gold'])
 print('PASS',len(learned),'training-edit records,',len(corpora),'separate training corpora.')
 print('PASS',dict(C),len(groups),'prompt groups,',len(samples),'late groups,',len(raw),'distinct raw late prompts.')
if __name__=='__main__':main()
