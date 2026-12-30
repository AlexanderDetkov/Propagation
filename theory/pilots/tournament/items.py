"""choose 48 families, balance the naive guess, write prompts, and re-check every item by exhaustive completion counting"""
import pickle,random,json,collections
from multiprocessing import Pool
from logic import *
from gen import LABELS,STRATA,NAMES,N,K,M
ORDER=LABELS+['5']
def completions(beats,score,known,q):
 """independent of logic.py: enumerate every way to finish the table. returns (#tables, #tables with the true winner of q)"""
 need=list(score);
 for m in known:need[beats[m][0]]-=1
 open_=[m for m in range(len(beats)) if m not in known];left=[sum(p in beats[m] for m in open_) for p in range(N)];tot=[0,0]
 def rec(i,win):
  if i==len(open_):tot[0]+=1;tot[1]+=win;return
  m=open_[i];a,b=beats[m]
  left[a]-=1;left[b]-=1
  for w in (a,b):
   need[w]-=1
   if need[w]>=0 and all(0<=need[p]<=left[p] for p in (a,b)):rec(i+1,win or (m==q and w==a))
   need[w]+=1
  left[a]+=1;left[b]+=1
 rec(0,q in known);return tot
def build(a):
 fi,f,pick=a;rng=random.Random(500+fi);T=Table(N,f['beats'],K);assert T.beats==f['beats']
 names=rng.sample(NAMES,N);so=rng.sample(range(N),N);mo=rng.sample(range(T.nb),T.nb);i,j=T.beats[f['q']];tot=((1<<N)-1)<<T.nb
 wide={k:Table(N,f['beats'],k) for k in (5,6)};out=[]
 for l,(S,d,s,h) in pick.items():
  A=tot|sum(1<<m for m in S);assert T.depth(A,f['q'])==d and len(S)==M
  c,w=completions(T.beats,T.score,set(S),f['q'])
  assert (w==c)==(l!='und') and w>0
  seq=T.rounds(A);cl=seq[-1];before=seq[d-1] if 0<d<INF else (A if d==0 else cl)
  width=4 if d<INF else next((k for k in (5,6) if wide[k].depth(A,f['q'])<INF),7) if l=='inf' else None
  first=(fi+ORDER.index(l))%2==0
  x,y=(names[i],names[j]) if first else (names[j],names[i])
  p=('Eight players played a round-robin tournament. Every pair of players met in exactly one match, and no match was drawn.\n\nFinal standings:\n'
   +'\n'.join(f'{names[p]} won {T.score[p]} of 7 matches.' for p in so)+'\n\nSome of the results, in random order:\n'
   +'\n'.join(f'{names[T.beats[m][0]]} beat {names[T.beats[m][1]]}.' for m in mo if m in S)
   +f"\n\nWho won the match between {{}} and {{}}? Answer with only the winner's name.")
  out.append(dict(id=f'{fi:02d}-{l}',family=fi,label=l,depth=d if d<INF else None,steps=s,width=width,stratum=f['stratum'],h=h,winner_first=int(first),gold=names[i],other=names[j],
   tables=c,posterior=w/c,derivable=(cl&~A).bit_count(),derived_before=(before&~A).bit_count(),
   true=[[names[a],names[b]] for a,b in T.beats],shown=sorted(S),q=f['q'],prompt=p.format(x,y),swapped=p.format(y,x)))
 return out
if __name__=='__main__':
 fams=pickle.load(open('families.pkl','rb'));rng=random.Random(3);jobs=[]
 for z in STRATA:
  F=[f for f in fams if f['stratum']==z];rng.shuffle(F)
  F.sort(key=lambda f:-(sum(all(h in f['got'][l] for h in(0.,1.)) for l in LABELS[2:])+1.5*('5' in f['got'])))
  used=set();sel=[]
  for f in F:
   if (k:=tuple(f['beats'])) not in used:used.add(k);sel.append(f)
   if len(sel)==16:break
  picks=[{} for _ in sel]
  for l in ORDER:
   have=[i for i in range(16) if l in sel[i]['got']];rng.shuffle(have)
   have.sort(key=lambda i:1. in sel[i]['got'][l])      # families lacking h=1 first
   n0=0
   for i in have:
    g=sel[i]['got'][l];h=0. if 0. in g and n0<len(have)/2 else 1. if 1. in g else .5 if .5 in g else 0.
    n0+=h==0.;picks[i][l]=(*g[h],h)
  jobs+=[(len(jobs)+i,f,p) for i,(f,p) in enumerate(zip(sel,picks))]
 with Pool(9) as p:items=[x for r in p.map(build,jobs,1) for x in r]
 json.dump(items,open('items.json','w'))
 print('items',len(items),'all answers re-verified by completion counting; distinct tables',len({str(i['true']) for i in items}))
 for l in ORDER:
  g=[i for i in items if i['label']==l];c=collections.Counter
  print(f"{l:4} n={len(g)} depth={g[0]['depth']} steps={sorted(c(i['steps'] for i in g).items(),key=str)} h={dict(c(i['h'] for i in g))} strata={dict(c(i['stratum'] for i in g))} first={sum(i['winner_first'] for i in g)} width={dict(c(i['width'] for i in g))} derivable~{sorted(i['derivable'] for i in g)[len(g)//2]} posterior~{sorted(round(i['posterior'],2) for i in g)[len(g)//2]}")
