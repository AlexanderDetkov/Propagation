from scores import *
import csv,math
g=load('guided')
only=load('only') if (root/'only.jsonl').exists() else {}
def correct(t,ans):return int(ans==base[t]['gold'])
def pos(t,seq):
 a,b=base[t]['first'],base[t]['second']
 if seq.count(a)!=1 or seq.count(b)!=1:return '?'
 return 'Y' if seq.index(a)<seq.index(b) else 'N'
if __name__=='__main__':
 for ds in [[i] for i in range(7)]+[range(7),range(3,7)]:
  ids=[t for t in g if base[t]['depth'] in ds]
  print(ds,len(ids),[(n,sum(correct(t,m[t]['answer']) for t in ids if t in m)) for n,m in zip(['dir','guided','reason','appended','only'],[base,g,h,r,only])],sum(g[t]['order']==trueorder(t) for t in ids),sum(correct(t,pos(t,g[t]['order'])) for t in ids))
 print(Counter((v['finish'],v['answer']) for v in g.values()))
 print('guided order and answer',Counter((z['order']==trueorder(t),correct(t,z['answer'])) for t,z in g.items()))
 print('guided median',st.median(z['total'] for z in g.values()))
 print('generated timeline yields correct relative order by position versus answer',Counter((correct(t,pos(t,y['order'])),correct(t,y['answer'])) for t,y in g.items()))
 print('appended v only for correct lists',Counter((correct(t,r[t]['answer']),correct(t,only[t]['answer'])) for t in only if l[t[:2]+'-0']['order']==trueorder(t)))
