from score import *
R=[]
P=[get(s) for s in patterns]
for name in ['Complexity','Alias']:
 for x in csv.DictReader(open(name+'-trials.csv')):
  j=int(x['pattern']);p=j if name=='Complexity' else j+1
  stage=('main' if j else 'baseline') if name=='Complexity' else 'alias'
  R.append(dict(stage=stage,**x,**P[p]))
assert len(R)==5100
print(Counter(x['stage'] for x in R))
for k in '1234':
 g=[int(x['ok'])for x in R if x['stage']!='alias' and x['size']==k]
 print(k,len(g),st.mean(g))
write('Propagation-complexity.csv',R)
