import collections,statistics as st
from stats import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':12,'text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666','axes.edgecolor':'#cfcfcf'})
BL,OR,AQ,YE='#257de0','#f47230','#00b894','#f2a600'
fig,(a,b,c)=plt.subplots(1,3,figsize=(16,6.3),gridspec_kw=dict(width_ratios=[1.35,1,1]));fig.subplots_adjust(left=.05,right=.985,top=.76,bottom=.17,wspace=.2)
def style(x,t,s):
 for k in('top','right','left'):x.spines[k].set_visible(False)
 x.grid(axis='y',color='#e8e8e8',lw=.8);x.set_axisbelow(True);x.tick_params(length=0);x.text(0,1.115,t,transform=x.transAxes,fontsize=14,weight='bold');x.text(0,1.05,s,transform=x.transAxes,fontsize=11,color='#666666')
def draw(x,X,T,col,ls='-',mk='o'):
 for i,t in zip(X,T):x.plot([i,i],t[1:],color=col,lw=1.6,alpha=.5)
 x.plot(X,[t[0] for t in T],color=col,lw=2,ls=ls);x.plot(X,[t[0] for t in T],mk,color=col,ms=8.5,mec='white',mew=1.5)
S=(1,2,3,4,5,7,15);X=range(7);size=lambda R:[ci([r for r in R if r['size']==d]) for d in S];L=lambda n:[r for r in load(f'{n}.{M}.jsonl') if n not in('iterate8','guided') or r['family']<48]
for n,k in(('high',BL),('guided',YE),('iterate8',AQ),('shots',OR)):draw(a,X,size(L(n)),k)
style(a,'Accuracy by number of equations','All shapes combined');a.set_xticks(list(X),S);a.set_xlabel('Equations to solve')
a.set_xlim(-.3,7.75);a.text(6.2,1.0,'Full reasoning',va='center');a.text(6.2,.705,'One value\nper call, step\nchosen for it',va='center');a.text(4.86,.62,'One value per call,\nmodel picks the step',ha='right',va='center');a.text(2.55,.33,'No reasoning',ha='right')
F=load('filled.jsonl');R=L('shots');K=(1,2,3,4,5)
draw(b,[k-.07 for k in K],[ci([r for r in R if r['size']==k]) for k in K],OR);draw(b,K,[ci([r for r in F if r['size']==7 and r['left']==k]) for k in K],BL,'--','s');draw(b,[k+.07 for k in K],[ci([r for r in F if r['size']==15 and r['left']==k]) for k in K],AQ,':','^')
style(b,'List length makes little difference','No reasoning, by equations left unsolved');b.set_xticks(K);b.set_xlabel('Unsolved equations')
from matplotlib.lines import Line2D
b.legend([Line2D([],[],color=q,ls=l,marker=m,ms=8,mec='white') for q,l,m in((OR,'-','o'),(BL,'--','s'),(AQ,':','^'))],['3–11 lines (main test)','15 lines','31 lines'],frameon=False,loc='upper right',bbox_to_anchor=(1.02,1.0),fontsize=11.5)
B={r['id']:r for r in L('shots')};N=load('nudge.jsonl')
for r in N:m=r['answer']-B[r['base']]['answer'];r['way']=(m*r['want']>0)-(m*r['want']<0)
D=range(1,8);T=[ci([r for r in N if (r['size'],r['height'],r['dist'])==(7,7,k)],lambda r:r['way']) for k in D];draw(c,D,T,OR);c.axhline(0,color='#666666',lw=1)
style(c,'A changed fact fades with distance','No reasoning, 7-equation lines');c.set_xticks(D);c.set_xlabel('Equations from changed number to answer');c.set_ylim(-.14,1.04);c.set_yticks([0,.25,.5,.75,1],['0','0.25','0.5','0.75','1']);c.text(1.2,.95,'1 = answer always moves the right way\n0 = no more often right than wrong',fontsize=11,color='#666666',va='top')
for x in(a,b):x.set_ylim(0,1.09);x.set_yticks([0,.25,.5,.75,1],['0%','25%','50%','75%','100%'])
fig.text(.05,.945,'Without reasoning, the model runs out after about three equations',fontsize=20,weight='bold');fig.text(.05,.9,'DeepSeek V4.1 Flash 1214, shuffled equation puzzles. Conditions without full reasoning get 8 worked examples.',fontsize=12,color='#666666')
fig.text(.05,.03,'Bars show 95% intervals over puzzle families. Guessing the most common answer scores 8–15%.',fontsize=11,color='#666666')
fig.savefig('Equations.png',dpi=150,facecolor='white')
