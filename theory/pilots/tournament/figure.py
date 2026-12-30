from analyze import *
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#cfcfcf','xtick.color':'#666666','ytick.color':'#666666','text.color':'#191919','axes.labelcolor':'#666666'})
B,O,INK,G='#257de0','#f47230','#191919','#666666'
grp=[('0',['0']),('1',['1']),('2',['2n','2w']),('3',['3n','3w']),('4',['4n','4w']),('5',['5']),('∞',['inf'])]
fig,ax=plt.subplots(1,3,figsize=(15,6.5),gridspec_kw=dict(width_ratios=[1.12,1.25,.8],wspace=.27));fig.subplots_adjust(left=.05,right=.985,top=.755,bottom=.225)
def head(a,t,s):a.text(0,1.13,t,transform=a.transAxes,fontsize=14.5,weight='bold');a.text(0,1.065,s,transform=a.transAxes,fontsize=11.5,color=G)
def grid(a):a.grid(axis='y',color='#e8e8e8',lw=.8);a.set_axisbelow(True);a.tick_params(length=0)
a=ax[0];grid(a);head(a,'Accuracy','Bars show 95% intervals over the 48 question families')
for R,c,n,mk in((H,B,'High reasoning','o'),(D,O,'Direct answer','s')):
 y=[];
 for x,(_,ls) in enumerate(grp):
  g=[r for r in R if r['label'] in ls];m=st.mean(r['ok'] for r in g);lo,hi=ci(g);y.append(m);a.plot([x,x],[lo,hi],color=c,lw=1.6,alpha=.55,solid_capstyle='round')
 a.plot(range(6),y[:6],color=c,lw=2);a.plot(range(7),y,mk,color=c,ms=9,mec='white',mew=1.6)
 a.text(3,{'o':.945,'s':.62}[mk],n,ha='center',va='top' if mk=='o' else 'bottom',weight='bold')
a.axhline(.5,color=G,lw=1,ls=(0,(5,4)));a.text(-.25,.515,'Chance',color=G,fontsize=10.5)
a.set_xticks(range(7),[g[0] for g in grp]);a.set_ylim(0,1.04);a.set_yticks([0,.25,.5,.75,1],['0%','25%','50%','75%','100%']);a.set_xlabel('Propagation depth')
a=ax[1];grid(a);head(a,'Reasoning tokens','One dot per question, line at the median, log scale');rng=random.Random(2)
for x,(_,ls) in enumerate(grp+[('not\ndetermined',['und'])]):
 v=[r['reasoning'] for r in H if r['label'] in ls];a.scatter([x+rng.uniform(-.25,.25) for _ in v],v,s=17,color=B,alpha=.42,lw=0);m=st.median(v);a.plot([x-.34,x+.34],[m,m],color=INK,lw=2.4)
 a.text(x,21500,f'{m:,.0f}',ha='center',fontsize=11,weight='bold')
a.set_yscale('log',base=2);a.set_ylim(38,28000);a.set_yticks([64,256,1024,4096,16384],['64','256','1,024','4,096','16,384']);a.minorticks_off();a.set_xticks(range(8),[g[0] for g in grp]+['Not\nforced']);a.set_xlabel('Propagation depth')
a=ax[2];grid(a);head(a,'Pull of the standings','Direct accuracy at depth 1 and above')
for x,(z,n) in enumerate((('upset','Winner\nfinished\nlower'),('equal','Level'),('favourite','Winner\nfinished\nhigher'))):
 g=[r for r in D if r['stratum']==z and r['label'] not in('0','und')];m=st.mean(r['ok'] for r in g);lo,hi=ci(g)
 a.bar(x,m,.56,color=O);a.plot([x,x],[lo,hi],color=INK,lw=1.5);a.text(x+.06,hi+.02,f'{m:.0%}',ha='center',weight='bold')
a.axhline(.5,color=G,lw=1,ls=(0,(5,4)));a.set_xticks(range(3),['Winner\nfinished lower','Level in\nstandings','Winner\nfinished higher']);a.set_ylim(0,1.04);a.set_yticks([0,.25,.5,.75,1],['0%','25%','50%','75%','100%'])
fig.text(.05,.945,'In tournaments, propagation depth barely predicts difficulty',fontsize=20,weight='bold')
fig.text(.05,.895,'DeepSeek V4.1 Flash 1214  /  8 players, full standings and 12 of 28 results in every prompt  /  494 questions in 48 matched families',fontsize=12,color=G)
fig.text(.05,.025,'Depth counts parallel rounds in which each step combines at most 4 known facts. ∞ means the answer is forced but needs a bigger step, in 40 of 48 just 5+ facts at once.\nNot forced: the clues allow both winners. Within a family only the revealed results differ. Depth 5 has 14 questions, other groups 48 or 96.',fontsize=10.8,color=G,linespacing=1.5)
fig.savefig('Tournament-depth.png',dpi=150,facecolor='white')
