from run import *
def complexity(eqs):
 # A named variable is a linear form in the given input values and
 # equation residuals (x + y + z = 0 for z=x*y) over the three-element field.
 forms={c:[int(c==k) for k in 'abcdeUVWX'] for c in 'abcde'}
 V=[]
 for i,(x,y) in enumerate(eqs):
  v=[(-a-b)%3 for a,b in zip(forms[x],forms[y])]
  v[5+i]=1
  forms['UVWX'[i]]=v;V.append(v)
 n=len(V);target=1<<(n-1)
 cost={}
 for mask in range(target):
  prev=[v for j,v in enumerate(V) if mask>>j&1]
  cost[mask]={}
  for j,v in enumerate(V):
   if mask>>j&1:continue
   # Exhaust all linear combinations of previously proved values.
   # The remaining coordinates uniquely specify the required original facts.
   best=sum(bool(a) for a in v)
   for weights in it.product(range(3),repeat=len(prev)):
    d=sum(bool(a) for a in weights)
    if d>=best:continue
    d+=sum((a-sum(w*z[i] for w,z in zip(weights,prev)))%3!=0 for i,a in enumerate(v))
    best=min(best,d)
   cost[mask][j]=best
 out=dict(support=cost[0][n-1])
 for k in range(2,10):
  nxt={m:[j for j,v in J.items() if v<=k] for m,J in cost.items()}
  m=0;depth=0
  while not m&target and nxt[m]:
   depth+=1;m+=sum(1<<j for j in nxt[m])
  if k==2:
   assert m==0;continue
  assert m&target
  best=[99]*(1<<n);best[0]=0
  for mask,choices in nxt.items():
   for j in choices:
    w=mask+(1<<j);best[w]=min(best[w],best[mask]+1)
  out['D'+str(k)]=depth;out['S'+str(k)]=min(best[target:])
 return out
def get(s):
 return complexity(s.split())
if __name__=='__main__':
 for j,s in enumerate(patterns):
  a=get(s);print(j,s,props(s),a['support'],a['S3'],a['D3'])
