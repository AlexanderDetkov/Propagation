from control import *
from collections import Counter
h,l,r,s,oc,swap=map(load,['high','lists','replay','single','oracle','swap'])
o={**r,**oc}
def read(t,orders):
 x=base[t];a,b=x['first'],x['second'];seq=orders[t[:2]+'-0']['order']
 if seq.count(a)!=1 or seq.count(b)!=1:return '?'
 return 'Y' if seq.index(a)<seq.index(b) else 'N'
def meth(t):
 return [base[t]['answer'],r[t]['answer'],h[t]['answer'],o[t]['answer'],read(t,l),read(t,s)]
def by(ds,idx,mask=lambda t:True):
 ts=[t for t in base if base[t]['depth'] in ds and mask(t)]
 return [sum(meth(t)[idx]==base[t]['gold'] for t in ts),len(ts),sum(meth(t)[idx] not in ['Y','N'] for t in ts)]
if __name__=='__main__':
 print('direct, replay, reasoning, oracle, 8x, 1x')
 for ds in [[i] for i in range(7)]+[range(7),range(3,7)]:
  print(ds,[by(ds,i) for i in range(6)])
 print('perfect worlds',[by(range(7),i,lambda t:l[t[:2]+'-0']['order']==trueorder(t)) for i in range(6)])
 print('perfect worlds deep',[by(range(3,7),i,lambda t:l[t[:2]+'-0']['order']==trueorder(t)) for i in range(6)])
 for dic in [s,l]:
  print('perfect',sum(i['order']==trueorder(t) for t,i in dic.items()),Counter(len(x['order']) for x in dic.values()))
 print(Counter((x['answer'],x['finish']) for x in h.values()))
 print('pred',Counter(x['answer'] for x in r.values()))
 print('changed',Counter((base[t]['correct'],h[t]['answer']==base[t]['gold']) for t in base))
 for d in (base,h,r,l,s,oc,swap):
  calls=[c for row in d.values() for c in row.get('calls',[row])]
  print(len(calls),sum(c.get('input',c.get('prompt_tokens')) for c in calls),sum(c.get('total',c.get('completion_tokens')) for c in calls),sum(c.get('reasoning',c.get('reasoning_tokens')) for c in calls))
