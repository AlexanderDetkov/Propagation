"""depth where one round = fill in every row that is already settled by its win total, however many facts that takes"""
import json,collections,statistics as st,glob,random
def rows(i,known):
 b=[tuple(x) for x in i['true']];P=sorted({p for x in b for p in x});tot={p:sum(x[0]==p for x in b) for p in P};won=set(known);new=set()
 for p in P:
  w=sum(x[0]==p for x in won);op=[o for o in P if o!=p and (p,o) not in won and (o,p) not in won]
  if op and w==tot[p]:new|={(o,p) for o in op}
  elif op and w+len(op)==tot[p]:new|={(p,o) for o in op}
 return new
def rowdepth(i,known,target,cap=30):
 won=set(known)
 for t in range(cap):
  if target in won:return t
  n=rows(i,won)
  if not n:return None
  won|=n
if __name__=='__main__':
 I={i['id']:i for i in json.load(open('../items.json'))};b=lambda i:{tuple(i['true'][m]) for m in i['shown']};tg=lambda i:(i['gold'],i['other'])
 RD={k:rowdepth(i,b(i),tg(i)) for k,i in I.items()};json.dump(RD,open('rowdepth.json','w'))
 assert all(RD[k] is None for k in I if I[k]['label']=='und')
 for l in('0','1','2n','2w','3n','3w','4n','4w','5','inf','und'):print(l,dict(sorted(collections.Counter(str(RD[k]) for k in I if I[k]['label']==l).items())))
 inf=[I[k] for k in I if I[k]['label']=='inf'];print('inf by width: row depth',{w:dict(collections.Counter(str(RD[i['id']]) for i in inf if i['width']==w)) for w in(5,6,7)})
 H={r['id']:r for r in map(json.loads,open('../high.jsonl'))};D=[json.loads(l) for l in open('../direct.jsonl')];K=[json.loads(l) for f in glob.glob('../implicit/main.kimi-k3.k8.*.jsonl') for l in open(f)];S=[json.loads(l) for f in glob.glob('../implicit/main.deepseek*.k8.*.jsonl') for l in open(f)]
 def ci(g,B=1500):
  by=collections.defaultdict(list)
  for r in g:by[r['id'][:2]].append(r['ok'])
  k=list(by);R=random.Random(0);v=sorted(st.mean(x for c in R.choices(k,k=len(k)) for x in by[c]) for _ in range(B));return f"{st.mean(r['ok'] for r in g):.0%} [{v[int(.025*B)]:.0%},{v[int(.975*B)]:.0%}] n={len(g)}"
 for r in D:r['ok']=int(r['result']=='gold')
 print('row depth | tokens median | high correct | DeepSeek direct | DeepSeek 8-shot | Kimi 8-shot')
 for d in(0,1,2,3,4,5,None):
  ids={k for k in I if RD[k]==d and I[k]['label']!='und'};h=[H[k] for k in ids]
  if ids:print(d,len(ids),st.median(r['reasoning'] for r in h),sum(r['result']=='gold' for r in h),*[ci([r for r in X if r['id'] in ids]) for X in(D,S,K)],sep=' | ')
 F=json.load(open('facts.json'));c=collections.Counter();fin=collections.Counter();ok=n=0;new=collections.Counter()
 for k,E in F.items():
  i=I[k];won=b(i);sz=[];line=None;base=set(won)
  for e in E:
   if e['kind']!='match' or not e['true']:continue
   t=(e['winner'],e['loser'])
   if e['quote']!=line:base=set(won);line=e['quote']
   d=rowdepth(i,base,t);sz.append(d);won.add(t)
   if t==tg(i):fin[str(d)]+=1;break
  c.update(map(str,sz));n+=1;ok+=set(sz)=={1}
 t=sum(c.values());print('size of each written conclusion in row rounds',{k:f'{v/t:.1%}' for k,v in c.most_common()},t);print('final step',dict(fin));print('traces where every step is one row fill',ok,n)
