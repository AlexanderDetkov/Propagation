"""post hoc: what limits direct answers at depth 1, and is there any cheap rule that predicts them?"""
from analyze import *
from collections import Counter
D1=collections.defaultdict(list)
for r in D:
 i=I[r['id']]
 if i['label'] not in('1','2n','2w','3n','3w','4n','4w','inf','und'):continue
 b=[tuple(x) for x in i['true']];S=i['shown'];a,o=i['gold'],i['other']
 won=lambda p:sum(b[m][0]==p for m in S);seen=lambda p:sum(p in b[m] for m in S);tot=lambda p:sum(x==p for x,_ in b)
 r['prem']=None
 if i['label']=='1':
  c=[]
  if tot(o)==won(o):c.append(1+won(o))                       # loser has all its wins already
  if 7-tot(a)==seen(a)-won(a):c.append(1+seen(a)-won(a))      # winner has all its losses already
  r['prem']=min(c) if c else 'group'
 lost=lambda p:seen(p)-won(p)
 r['cue']={'more total wins':(tot(a)>tot(o))-(tot(a)<tot(o)),'more shown wins':(won(a)>won(o))-(won(a)<won(o)),'fewer shown losses':(lost(o)>lost(a))-(lost(o)<lost(a)),'needs more of open matches':{1.:1,0.:-1,.5:0}[i['h']]}
g=collections.defaultdict(list)
for r in D:
 if r.get('prem'):g[r['prem']].append(r)
print('depth 1 direct accuracy by number of premises',{k:(round(st.mean(x['ok'] for x in v),2),len(v)) for k,v in sorted(g.items(),key=str)})
R=[r for r in D if 'cue' in r]
for c in R[0]['cue']:
 v=[(r['ok']==(r['cue'][c]>0)) for r in R if r['cue'][c]];lo,hi=ci([r for r in R if r['cue'][c]],lambda g:st.mean(r['ok']==(r['cue'][c]>0) for r in g))
 print(f'direct answer follows "{c}": {st.mean(v):.2f} [{lo:.2f},{hi:.2f}] n={len(v)}')
p=collections.defaultdict(dict)
for r in D:p[r['id']][r['order']]=r['ok']
q=[v for k,v in p.items() if I[k]['label'] not in('0',)];print('same winner in both name orders',round(st.mean(v['given']==v['swapped'] for v in q),2),'of',len(q))
u=[r for r in H if r['label']=='und'];print('undetermined, high: picks true winner',sum(r['ok'] for r in u),len(u),'mean posterior',round(st.mean(r['posterior'] for r in u),2),'picks majority side',sum(r['ok']==(r['posterior']>.5) for r in u if r['posterior']!=.5))
print('undetermined, direct: true winner',round(st.mean(r['ok'] for r in D if r['label']=='und'),2))
w=collections.defaultdict(list)
for r in H:
 if r['label']=='inf':w[r['width']].append(r)
print('inf by width (7 = more than 6)',{k:(sum(r['ok'] for r in v),len(v),st.median(r['reasoning'] for r in v)) for k,v in sorted(w.items())})
print('high errors',[(r['id'],r['answer'],r['finish'],r['reasoning']) for r in H if not r['ok'] and r['label']!='und'])
