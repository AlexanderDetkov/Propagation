"""Create both figures from the trial summaries. Requires matplotlib."""
import csv,matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from client import ROOT
with (ROOT/'summary.csv').open() as f:R={x['test']:x for x in csv.DictReader(f)}
ink='#142C40';soft='#456075';grid='#DDE5EA';teal='#007A70';blue='#3762A6';gold='#BF521F'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.spines.left':False,'axes.spines.bottom':False,
                     'axes.spines.top':False,'axes.spines.right':False})
fig=plt.figure(figsize=(12.5,5.15))
def txt(x,y,s,f=10,c=ink,b=False):
    fig.text(x,y,s,color=c,fontsize=f,weight='bold' if b else 'normal')
def line(x,y,u,v):
    fig.add_artist(Line2D([x,u],[y,v],color=grid,linewidth=1,transform=fig.transFigure))
txt(.025,.909,'Inferring the gap between two birth years',20,b=True)
txt(.026,.846,'DeepSeek V4.1 Flash    /    360 four-fact problems    /    120 matched families    /    Reasoning mode off',11,soft)
line(.025,.805,.975,.805);line(.504,.175,.504,.766)
txt(.026,.727,'A   One response per problem',13,b=True)
txt(.026,.661,'Exact final answer, with different levels of help',10.6,soft)
txt(.527,.727,'B   Two subquestions, then a final answer',13,b=True)
txt(.527,.661,'Same subquestions, different facts in view',10.6,soft)
for x,title,col in [(.53,'All four facts',gold),(.714,'Only the two relevant facts',teal)]:
    fig.add_artist(Line2D([x+.006],[.603],lw=0,transform=fig.transFigure,marker='s',color=col,markersize=7))
    txt(x+.018,.593,title,9.6,col,True)
def panel(x,w):
    a=fig.add_axes([x,.235,w,.33])
    a.set_xlim(0,115);a.set_ylim(-.55,3.55)
    a.set_xticks([0,25,50,75,100],[str(i)+'%'for i in [0,25,50,75,100]])
    a.tick_params(axis='x',length=0,labelsize=9,pad=7,labelcolor=soft)
    a.tick_params(axis='y',length=0,labelsize=9.7,pad=7,labelcolor=ink)
    a.grid(axis='x',color=grid,linewidth=.8);a.set_axisbelow(True)
    return a
def bar(a,y,t,col):
    v,lo,hi=[float(R[t][s]) for s in ('accuracy_pct','lower_pct','upper_pct')]
    a.barh([y],[v],height=.46,color=col,alpha=.95)
    a.plot([lo,hi],[y,y],color=ink,linewidth=1.3,marker='|',ms=6,mew=1)
    a.annotate(f'{v:.1f}%',xy=(hi,y),xytext=(5,0),textcoords='offset points',va='center',color=col,fontsize=9.5,weight='bold')
a=panel(.21,.28)
a.set_yticks([3,2,1,0],['Four facts alone','Rule explained','Write out both sets first','Correct sets supplied'])
for y,t in [(3,'direct'),(2,'rule'),(1,'steps'),(0,'oracle')]:bar(a,y,t,blue)
a=panel(.687,.28)
a.set_yticks([2.58,.42],['Correct pair per call\n(720 questions)','Final answer correct\n(360 problems)'])
for y,key in [(2.58,'_one_set'),(.42,'')]:
    bar(a,y+.32,'full'+key,gold)
    bar(a,y-.32,'matched'+key,teal)
line(.025,.15,.975,.15)
txt(.026,.093,'Each intermediate set lists the two possible year gaps through one person. The final answer must appear in both sets.',10,ink)
txt(.026,.043,'In B, a missing or ambiguous intersection counts as a failure. Whiskers show 95% bootstrap intervals over matched families.',9.7,soft)
fig.savefig(ROOT/'Geometry-pilot.png',dpi=160)
fig.savefig(ROOT/'preview.png',dpi=88)
