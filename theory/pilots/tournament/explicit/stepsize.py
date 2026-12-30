"""how big is each written step? depth of every new conclusion, given the clues and the conclusions written before it"""
import sys,json,collections,statistics as st
from multiprocessing import Pool
sys.path.insert(0,'..')
from logic import *
I={i['id']:i for i in json.load(open('../items.json'))};F=json.load(open('facts.json'));H={r['id']:r for r in map(json.loads,open('../high.jsonl'))}
def fam(f):
 out=[];T=None
 for k,E in F.items():
  i=I[k]
  if i['family']!=f:continue
  P=sorted({p for m in i['true'] for p in m});ix={p:n for n,p in enumerate(P)};B=[(ix[a],ix[b]) for a,b in i['true']]
  if T is None or P!=P0:T=Table(8,B,4);P0=P
  fid={b:n for n,b in enumerate(T.beats)};A=((1<<8)-1)<<T.nb
  for m in i['shown']:A|=1<<fid[B[m]]
  K0=A;q=fid[(ix[i['gold']],ix[i['other']])];S=[];tpos=None;rows=[];last=None
  M=[e for e in E if e['kind']=='match' and e['true'] and e['pos'] is not None]
  for e in M:
   b=fid[(ix[e['winner']],ix[e['loser']])];d=T.depth(A,b)
   touch=[p for p in T.beats[b] if any(pm&~A==0 and pm>>(T.nb+p)&1 for pm in T.by[b])]
   if e['quote']!=last or not rows:rows.append(0)
   rows[-1]+=1;last=e['quote'];A|=1<<b;S.append(d)
   if b==q:tpos=e['pos'];before=len(S)-1;dq=d;break
  if tpos is None:continue
  mn=i['steps'];stm=sum(1 for e in M)
  out.append(dict(id=k,label=i['label'],depth=i['depth'],steps=mn,sizes=S,final=dq,wrote=before+1,total=stm,tpos=tpos,derivable=i['derivable'],lines=len(rows),count=any(e['kind']=='count' and (e['pos'] or 1)<tpos for e in E),suppose=None))
 return out
if __name__=='__main__':
 with Pool(9) as p:R=[r for x in p.map(fam,range(48),1) for r in x]
 json.dump(R,open('steps.json','w'))
 nm=lambda d:'inf' if d==INF else d
 a=collections.Counter(nm(d) for r in R for d in r['sizes']);n=sum(a.values());print('all conclusions up to the answer',n,{k:f'{v/n:.1%}' for k,v in sorted(a.items(),key=str)})
 a=collections.Counter(nm(d) for r in R if r['depth'] for d in r['sizes'][:-1]);n=sum(a.values());print('  intermediate only, finite-depth items',{k:f'{v/n:.1%}' for k,v in sorted(a.items(),key=str)})
 for l in['1','2n','2w','3n','3w','4n','4w','5','inf']:
  g=[r for r in R if r['label']==l];c=collections.Counter(nm(r['final']) for r in g)
  print(f"{l:3} n={len(g)} step size of the final answer {dict(sorted(c.items(),key=str))} | matches written up to the answer: median {st.median(r['wrote'] for r in g)} (minimum proof {g[0]['steps']}..) | count fact first {sum(r['count'] for r in g)} | answer stated at {st.median(r['tpos'] for r in g):.0%} of trace")
 g=[r for r in R if r['depth'] and r['depth']>=2];print('depth>=2: reached the answer with every step one round',sum(set(r['sizes'])=={1} for r in g),len(g),'| wrote exactly the minimum',sum(r['wrote']==r['steps'] for r in g),'fewer',sum(r['wrote']<r['steps'] for r in g))
