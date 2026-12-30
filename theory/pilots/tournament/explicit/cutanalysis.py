"""accuracy of a forced answer at each cut, against sentences left, depth left and original depth"""
import sys,json,glob,collections,random,statistics as st
from multiprocessing import Pool
sys.path.insert(0,'..')
from logic import *
from cut import rawpos,OFF
I={i['id']:i for i in json.load(open('../items.json'))};F=json.load(open('facts.json'));H={r['id']:r for r in map(json.loads,open('../high.jsonl'))}
C=collections.defaultdict(list)
for f in glob.glob('cut.*.jsonl'):
 for r in map(json.loads,open(f)):C[r['id']].append(r)
def fam(f):
 out=[]
 for k,L in C.items():
  i=I[k]
  if i['family']!=f:continue
  P=sorted({p for m in i['true'] for p in m});ix={p:n for n,p in enumerate(P)};B=[(ix[a],ix[b]) for a,b in i['true']];T=Table(8,B,4);fid={b:n for n,b in enumerate(T.beats)}
  K=((1<<8)-1)<<T.nb
  for m in i['shown']:K|=1<<fid[B[m]]
  t=H[k]['trace'];M=[(rawpos(t,e['end']),fid[(ix[e['winner']],ix[e['loser']])]) for e in F[k] if e['kind']=='match' and e['true'] and e['pos'] is not None];q=fid[(ix[i['gold']],ix[i['other']])]
  for r in L:
   A=K
   for p,b in M:
    if p<=r['cut']+1:A|=1<<b
   out.append(dict(r,label=i['label'],depth=i['depth'],stratum=i['stratum'],family=f,left=T.depth(A,q),facts=(A&~K).bit_count()))
 return out
def ci(g,B=1000):
 by=collections.defaultdict(list)
 for r in g:by[r['family']].append(r['ok'])
 k=list(by);R=random.Random(0);v=sorted(st.mean(x for c in R.choices(k,k=len(k)) for x in by[c]) for _ in range(B));return f"{st.mean(r['ok'] for r in g):.0%} [{v[int(.025*B)]:.0%},{v[int(.975*B)]:.0%}] n={len(g)}"
if __name__=='__main__':
 with Pool(9) as p:R=[r for x in p.map(fam,range(48),1) for r in x]
 json.dump(R,open('cuts.json','w'));nm=lambda d:'inf' if d in(INF,None) else d
 D=[('1',['1']),('2',['2n','2w']),('3',['3n','3w']),('4-5',['4n','4w','5']),('inf',['inf'])]
 print('sentences before the answer is stated -> accuracy, overall and by original depth')
 for o in OFF:
  g=[r for r in R if r['off']==o];print(f"{str(o):>5} {ci(g):28}",{n:f"{st.mean(r['ok'] for r in g if r['label'] in ls):.0%}" for n,ls in D if any(r['label'] in ls for r in g)},'upsets',f"{st.mean(r['ok'] for r in g if r['stratum']=='upset'):.0%}")
 print('\nbefore the answer is stated: depth left (rows) by original depth (columns)')
 G=[r for r in R if r['off'] is not None and r['off']<=0]
 for l in(1,2,3,4,INF):
  g=[r for r in G if r['left']==l]
  if g:print(nm(l),ci(g),{n:(f"{st.mean(r['ok'] for r in h):.0%}",len(h)) for n,ls in D if len(h:=[r for r in g if r['label'] in ls])>=20})
 print('\ndepth left = 1 only, by sentences to go')
 for o in OFF[1:-1]:
  g=[r for r in G if r['left']==1 and r['off']==o];print(o,ci(g))
