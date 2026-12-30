"""Matched families. One 8-player table, one question, the full standings and 12 of 28 results in every prompt.
Only the choice of revealed results changes, which sets the depth of the answer (k=4, so one round can complete any row).
Labels: 0,1, then n/w = short or long minimum proof at the same depth: 2n (2 steps) 2w (3+) 3n (3) 3w (5+) 4n (4) 4w (6+),
5 (optional), inf (entailed, out of reach at k=4), und (not entailed).
Strata: the winner finished below (upset), level with (equal) or above (favourite) the loser, so the standings cannot give the answer away.
h: does the naive guess (wins still needed / matches still open, compared between the two players) favour the true winner? 1,0 or tie .5
"""
import random,collections,json,sys,time,math
from multiprocessing import Pool
from logic import *
N,K,M=8,4,12
LABELS=['0','1','2n','2w','3n','3w','4n','4w','inf','und']
STRATA=['upset','equal','favourite']
NAMES=("Aaron Abby Adele Alan Alma Amos Anita Anton Asher Basil Bella Boris Bruno Carla Cecil Chloe Clara Clive Colin Daisy Dante "
 "Derek Diana Edgar Edith Elena Elias Elsa Emil Erik Ethan Fiona Flora Frank Gavin Gemma Grant Greta Hanna Harry Hazel Hector Hugo "
 "Irene Iris Ivan Jared Joel Jonah Julia Karen Keith Lance Laura Leon Logan Lucas Lydia Marco Maria Miles Nadia Nigel Nina Noah Nora "
 "Oliver Olga Oscar Owen Paula Pedro Petra Quinn Ralph Ramon Robin Rosa Simon Sonia Stella Tara Tessa Theo Victor Wanda Wendy").split()
def heuristic(T,ids,q):
 i,j=T.beats[q];r=[]
 for p in (i,j):
  w=sum(T.beats[m][0]==p for m in ids);g=sum(p in T.beats[m] for m in ids)
  r.append((T.score[p]-w)/(N-1-g) if g<N-1 else None)
 return .5 if None in r or r[0]==r[1] else float(r[0]>r[1])
def label(T,A,q):
 seq=T.rounds(A);d=next((t for t,B in enumerate(seq) if B>>q&1),INF)
 if d==INF:return ('inf' if T.entails(A,q) else 'und'),d,None
 s=T.steps(A,q)
 if d in(2,3,4):
  if s==d:return f'{d}n',d,s
  if s>={2:3,3:5,4:6}[d]:return f'{d}w',d,s
  return None,d,s
 return (str(d) if d<=5 else None),d,s
def job(a):
 seed,budget=a;want=(1,0,-1)[seed%3];rng=random.Random(9000+seed);t=time.time();fams=[];tried=0;ds=collections.Counter()
 while time.time()-t<budget:
  T=Table(N,[(i,j) if rng.random()<.5 else (j,i) for i,j in combinations(range(N),2)],K);tot=((1<<N)-1)<<T.nb
  full=T.rules;R=[(p&~tot,c) for p,c in full];T.rules=[(p,c) for p,c in set(R) if not any(c==c2 and p2!=p and p2&p==p2 for p2,c2 in R)]
  sg=lambda x:(x>0)-(x<0)
  Q=[q for q,(i,j) in enumerate(T.beats) if sg(T.score[j]-T.score[i])==want]
  for q in rng.sample(Q,min(5,len(Q))):
   i,j=T.beats[q]
   tried+=1;got=collections.defaultdict(dict);pool=[x for x in range(T.nb) if x!=q]
   for restart in range(4):
    S=set(rng.sample(pool,M));cur=-9
    for it in range(260):
     S2=set(S);S2.remove(rng.choice(sorted(S2)));S2.add(rng.choice([x for x in pool if x not in S2]))
     l,d,s=label(T,tot|sum(1<<f for f in S2),q);h=heuristic(T,S2,q);v=(-1 if d==INF else d)-(restart&1)*1.2*h
     if s is not None:ds[d,s]+=1
     if l:
      if h not in got[l] or rng.random()<.1:got[l][h]=(sorted(S2),d,s)
     if v>=cur or rng.random()<math.exp((v-cur)*3):S,cur=S2,v
    if restart==1 and not any(l in got for l in('3w','4n','4w')):break
   S0=sorted(rng.sample(pool,M-1)+[q]);got['0'][heuristic(T,S0,q)]=(S0,0,0)
   if all(l in got for l in LABELS):fams.append(dict(beats=T.beats,q=q,stratum=STRATA[seed%3],scores=T.score,got=dict(got)))
 return fams,tried,ds
if __name__=='__main__':
 procs,budget,want=map(int,sys.argv[1:])
 with Pool(procs) as p:res=p.map(job,[(s,budget) for s in range(procs)])
 fams=[f for r in res for f in r[0]];ds=sum((r[2] for r in res),collections.Counter())
 print('questions tried',sum(r[1] for r in res),'complete families',len(fams),collections.Counter(f['stratum'] for f in fams),'with depth 5',sum('5' in f['got'] for f in fams))
 print('depth: {steps: count}',{d:{s:v for (e,s),v in sorted(ds.items()) if e==d} for d in range(1,8)})
 for l in LABELS:print(l,'offering h',*[(z,{h:sum(h in f['got'][l] for f in fams if f['stratum']==z) for h in (1.,0.,.5)}) for z in STRATA])
 import pickle;pickle.dump(fams,open('families.pkl','wb'))
