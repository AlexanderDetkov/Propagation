import collections,numpy as np
def logit(A,y):
 b=np.zeros(A.shape[1])
 for _ in range(12):p=1/(1+np.exp(-A@b));b+=np.linalg.solve((A*(p*(1-p))[:,None]).T@A+1e-6*np.eye(len(b)),A.T@(y-p))
 return b
rg=np.random.default_rng(0)
def fit(R,B=200):
 fam=collections.defaultdict(list)
 for r in R:
  if 3<=r['size']<=5:fam[r['size'],r['family']].append((1,r['size'],r['height'],r['ok']))
 F=list(fam.values());z=lambda F:logit(*(lambda a:(a[:,:3],a[:,3]))(np.array([q for g in F for q in g],float)));b=z(F);lo,hi=np.percentile([z([F[i] for i in rg.integers(0,len(F),len(F))]) for _ in range(B)],[2.5,97.5],0)
 return f'per equation {b[1]:+.2f} [{lo[1]:+.2f},{hi[1]:+.2f}] per depth {b[2]:+.2f} [{lo[2]:+.2f},{hi[2]:+.2f}]'
