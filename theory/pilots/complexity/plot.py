from score import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for k,s in [('A','Arial'),('B','Arial Bold')]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/Supplemental/'+s+'.ttf'))
W,H=966,542
c=canvas.Canvas('Propagation-measures.pdf',pagesize=(W,H));c.setTitle('Which measure predicts direct accuracy?')
ink='#102C46';slate='#465F74';grid='#D6E1E9';teal='#007C72';blue='#2863C8';purple='#9A4295'
def label(x,y,z,sz=12,col=ink,b=0,align=0):
 c.setFont('B' if b else 'A',sz);c.setFillColor(HexColor(col))
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,H-y,str(z))
def line(x,y,u,v,col=grid,w=1):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,u,H-v)
def dot(x,y,col):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(.8);c.circle(x,H-y,4.45,stroke=1,fill=1)
P=list(csv.DictReader(open('Complexity-patterns.csv')))[1:]
B={r['measure']:r for r in csv.DictReader(open('Complexity-scores.csv')) if r['scope']=='main'}
label(27,35,'Proof size best predicts direct accuracy on addition problems',22,ink,1)
label(28,59,'Reasoning disabled    /    14 problem structures    /    100 instances per structure and model    /    4,200 answers',12,slate)
line(27,76,940,76)
label(28,102,'Accuracy',12,ink,1);label(112,102,'Each dot averages 300 answers across the three models.',12,slate)
for i,(co,v) in enumerate(zip([teal,blue,purple],[2,3,4])):
 x=603+117*i;dot(x,98,co);label(x+10,102,str(v)+' additions',11,slate)
for i,(k,header,sub) in enumerate([('size','Proof size','Required additions'),('depth','Proof depth','Parallel rounds'),('support','Support','Required facts')]):
 x=62+i*304;y=313
 label(x+121,134,header,15,ink,1,1)
 values=sorted(set(int(p[k])for p in P))
 X=lambda v:x+20+(v-values[0])*202/(len(values)-1)
 Y=lambda p:y-p*2.19
 for p in [0,20,40,60]:
  line(x,Y(p),x+242,Y(p),grid,.85)
  label(x-7,Y(p)+4,str(p)+'%',10.5,slate,0,2)
 for v in values:
  label(X(v),330,v,11,slate,0,1)
  pts=sorted([(Y(st.mean(int(p[m]) for m in models)),int(p['size'])) for p in P if int(p[k])==v])
  used=[]
  for yy,size in pts:
   off=next(o for o in [0,9,-9,18,-18,27,-27] if all((yy-z)**2+(o-q)**2>=80 for z,q in used))
   used.append((yy,off));dot(X(v)+off,yy,[teal,blue,purple][size-2])
 label(x+121,350,sub,11.5,slate,0,1)
line(27,365,940,365)
label(27,390,'Held-out prediction error',14,ink,1)
label(260,390,'Lower is better. Each model was scored separately on unseen families.',11.5,slate)
for i,v in enumerate(['Measure','DeepSeek V4.1 Flash','Qwen4 Max','Kimi K3','Mean']):
 label([28,368,559,727,883][i],416,v,11.5,slate,1,int(i!=0))
for j,(k,title) in enumerate([('S3','Proof size'),('D3','Proof depth'),('support','Support')]):
 y=440+j*23
 label(28,y,title,12,teal if j==0 else ink,j==0)
 for x,m in zip([368,559,727,883],[*models,'mean']):
  label(x,y,f"{float(B[k][m]):.4f}",12,teal if j==0 else ink,j==0,1)
line(27,499,940,499)
label(27,522,'Brier scores use the success rate at the same complexity level in the other 99 families. The one-addition baseline is excluded.',11,slate)
c.showPage();c.save()
