from score import *
from alias import aliases
def controls():
 R=[]
 for m in models:
  data=sorted(map(json.loads,(root/('alias-'+m+'.jsonl')).read_text().splitlines()),key=lambda x:(x['family'],x['pattern']))
  assert len(data)==200
  for i in range(100):
   a,b=data[2*i:2*i+2]
   assert len(a['prompt'])==len(b['prompt']) and sum(u!=v for u,v in zip(a['prompt'],b['prompt']))==1
   for x,r in zip(aliases(i),[a,b]):
    assert all(r[k]==q for k,q in x.items()) and r['model'].endswith('/'+models[m])
    check(r)
    R.append(dict(name=m,**r))
 write('Alias-trials.csv',R)
 return np.array([r['ok'] for r in R]).reshape(3,100,2)
def compare(Y,ps):
 z=np.stack([Y[:,:,a]-Y[:,:,b] for a,b in ps]).mean(axis=0)
 for m,t in zip([*models,'average'],[*z,z.mean(axis=0)]):
  lo=t.mean()-1.96*t.std(ddof=1)/10;hi=2*t.mean()-lo
  print(m,np.round(100*np.array([t.mean(),lo,hi]),1))
if __name__=='__main__':
 P,Y=load()
 for n in ['size','depth','support']:
  print(n)
  for k in sorted(set(p[n]for p in P)):
   print(k,np.round(Y[:,:,[p['pattern'] for p in P if p[n]==k]].mean(axis=(1,2))*100,1))
 print('depth comparison, shallower minus deeper at fixed support and size')
 compare(Y,[(3,6),(4,7),(8,12),(9,13),(10,14)])
 print('size comparison, fewer minus more at fixed support and depth')
 compare(Y,[(7,8)])
 print('extra input, adjacent levels within size and depth')
 compare(Y,[(j,j-1) for j in [2,4,6,7,9,10,12,13,14]])
 T=controls();print('alias, two separate letters minus same letter',T.sum(axis=1));compare(T,[(1,0)])
