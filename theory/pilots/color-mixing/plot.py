from score import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for k,s in [('A','Arial'),('B','Arial Bold')]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/Supplemental/'+s+'.ttf'))
W,H=936,478
c=canvas.Canvas('Color-propagation.pdf',pagesize=(W,H));c.setTitle('Two one-step inferences with different difficulty')
ink='#102C46';slate='#465F74';grid='#D6E1E9';teal='#007C72';blue='#2863C8';purple='#9A4295'
def label(x,y,z,sz=12,col=ink,b=0,align=0):
 c.setFont('B' if b else 'A',sz);c.setFillColor(HexColor(col))
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,H-y,str(z))
def line(x,y,u,v,col=grid,w=1):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,u,H-v)
def dot(x,y,col):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(.8);c.circle(x,H-y,4.45,stroke=1,fill=1)
rows=list(csv.DictReader(open('Color-trials.csv')))
def acc(m,p):
 g=[int(r['ok']) for r in rows if r['stage']=='paired' and r['name']==m and int(r['pattern'])==p]
 assert len(g)==100
 return sum(g)
label(27,37,'A single inference can hide a 40-point accuracy gap',23,ink,1)
label(28,62,'Three-color mixing    /    Reasoning off    /    Three examples of each rule    /    100 test questions per rule and model',12,slate)
line(27,79,909,79)
for j,(x,title,example,caption) in enumerate([(28,'Direct mixing','A = red,    B = green,    T = A * B','Two different colors give the third. T is blue.'),(493,'Cancellation','B = blue,    X = A * B,    T = A * X','Mixing twice with A returns B. T is blue.')]):
 label(x,108,title,15,[teal,purple][j],1)
 label(x,134,example,15,ink,1)
 label(x,156,caption,12,slate)
line(468,92,468,163)
line(27,177,909,177)
label(28,203,'Direct-answer accuracy',13,ink,1)
label(906,203,'The dashed line marks chance (33.3%).',11,slate,0,2)
def X(v):return 194+6.56*v
for v in [0,25,50,75,100]:
 x=X(v);line(x,224,x,385,grid,.75);label(x,404,f'{v}%',11,slate,0,1)
c.setDash(3,3);line(X(100/3),224,X(100/3),385,slate,1);c.setDash()
for i,(m,title)in enumerate(zip(models,['DeepSeek V4.1 Flash','Qwen4 Max','Kimi K3'])):
 y=246+58*i
 label(28,y+4,title,12,ink,1)
 a,b=acc(m,0),acc(m,1)
 line(X(b),y,X(a),y,'#BDC9D5',3.5)
 for v,col,sg in [(a,teal,1),(b,purple,-1)]:
  c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(1);c.circle(X(v),H-y,6.4,stroke=1,fill=1)
  label(X(v)+sg*11,y+4.5,f'{v}%',13,col,1,0 if sg==1 else 2)
line(27,420,909,420)
label(28,442,'Both examples need three facts and one inference under bounded semantic entailment with at most three premises.',11.5,ink)
label(28,461,'Only the required facts are shown. The test supplied nine shuffled facts, including the value of A in the cancellation case.',11.5,slate)
c.showPage();c.save()
