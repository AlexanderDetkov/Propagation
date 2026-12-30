import json,collections,statistics as st
from cutanalysis import ci,OFF,F,H,I,rawpos
from rowdepth import rowdepth
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=json.load(open('cuts.json'))
for r in R:
 i=I[r['id']];k={tuple(i['true'][m]) for m in i['shown']};t=H[r['id']]['trace']
 for e in F[r['id']]:
  if e['kind']=='match' and e['true'] and e['pos'] is not None and rawpos(t,e['end'])<=r['cut']+1:k.add((e['winner'],e['loser']))
 r['rl']=rowdepth(i,k,(i['gold'],i['other']))
G=[r for r in R if r['off'] is not None and r['off']<0]
print('at least one full sentence before the answer, by row rounds left')
for d in(1,2,3,4,None):g=[r for r in G if r['rl']==d];print(d,ci(g))
z=[r for r in R if r['off']==0];print('just before the deciding sentence, rounds left 1:',ci([r for r in z if r['rl']==1]),'more:',ci([r for r in z if r['rl']!=1]))
L=[r for r in json.load(open('lastsentence.json')) if len(r['lead'])<8];print('conclusion opens the sentence',ci(L))
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':12,'text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666','axes.edgecolor':'#cfcfcf'})
fig,a=plt.subplots(figsize=(10.5,6));fig.subplots_adjust(left=.075,right=.97,top=.8,bottom=.2)
for s in('top','right','left'):a.spines[s].set_visible(False)
a.grid(axis='y',color='#e8e8e8',lw=.8);a.set_axisbelow(True);a.tick_params(length=0)
X=range(len(OFF));Y=[]
for x,o in zip(X,OFF):
 g=[r for r in R if r['off']==o];m=st.mean(r['ok'] for r in g);c=ci(g);lo,hi=[int(v.strip('%'))/100 for v in c[c.index('[')+1:c.index(']')].split(',')];Y.append(m);a.plot([x,x],[lo,hi],color='#257de0',lw=1.6,alpha=.5)
a.plot(X,Y,color='#257de0',lw=2);a.plot(X,Y,'o',color='#257de0',ms=9,mec='white',mew=1.6)
a.axhline(.5,color='#666666',lw=1,ls=(0,(5,4)));a.text(.13,.515,'Chance',color='#666666',fontsize=11)
a.text(9.8,Y[-2]-.015,f'{Y[-2]:.0%}',weight='bold',ha='right');a.text(10.78,Y[-1]-.015,f'{Y[-1]:.0%}',weight='bold',ha='right')
a.set_xticks(list(X),['No\nreasoning']+[str(-o) for o in OFF[1:-2]]+['0','Answer\nstated']);a.set_xlabel('Sentences left before the trace states the answer');a.set_ylim(0,1.04);a.set_yticks([0,.25,.5,.75,1],['0%','25%','50%','75%','100%'])
fig.text(.075,.93,'The answer appears only when the model writes it',fontsize=19,weight='bold')
fig.text(.075,.875,'Accuracy when reasoning is cut off early and an answer is forced  /  DeepSeek V4.1 Flash 1214  /  397 tournament questions',fontsize=11.5,color='#666666')
fig.text(.075,.03,'Bars show 95% intervals over 48 question families. Zero is the cut just before the sentence that states the answer.',fontsize=10.8,color='#666666')
fig.savefig('Tournament-explicit.png',dpi=150,facecolor='white')
