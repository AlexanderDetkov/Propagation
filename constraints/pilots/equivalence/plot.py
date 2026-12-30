from analyze import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for k,s in [('A','Arial'),('B','Arial Bold')]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/Supplemental/'+s+'.ttf'))
W,H=990,475
c=canvas.Canvas('Copy-propagation.pdf',pagesize=(W,H));c.setTitle('What determines accuracy on a copy chain?')
ink='#102C46';slate='#465F74';grid='#D6E1E9';teal='#007C72';blue='#2863C8';purple='#9A4295'
def label(x,y,z,sz=12,col=ink,b=0,align=0):
 c.setFont('B' if b else 'A',sz);c.setFillColor(HexColor(col))
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,H-y,str(z))
def line(x,y,u,v,col=grid,w=1):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,u,H-v)
def dot(x,y,col):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(.8);c.circle(x,H-y,4.45,stroke=1,fill=1)
rows={(r['mode'],int(r['links'])):r for r in csv.DictReader(open('Copy-summary.csv'))}
def rate(mode,d=5,m=None):
 r=rows[mode,d]
 return int(r[m])/80 if m else float(r['accuracy'])
def marker(x,y,col,j):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(.8)
 if j==0:c.circle(x,H-y,4.1,stroke=1,fill=1)
 if j==1:c.rect(x-3.6,H-y-3.6,7.2,7.2,stroke=1,fill=1)
 if j==2:
  p=c.beginPath();p.moveTo(x,H-y+4.6);p.lineTo(x-4.6,H-y-3.8);p.lineTo(x+4.6,H-y-3.8);p.close();c.drawPath(p,fill=1,stroke=1)
amber='#BC5526'
label(26,34,'Copying a value depends on the order of unrelated facts',22,ink,1)
label(27,58,'Four chains of six letters    /    80 matched worlds    /    Three models    /    Reasoning disabled    /    Chance is 25%',12,slate)
line(26,75,964,75)
label(27,105,'A    Reorder all four chains',15,ink,1)
label(27,127,'Mean accuracy across models at each distance',12,slate)
label(514,105,'B    Shuffle only unrelated links',15,ink,1)
label(514,127,'Five links. Every digit and every relevant line stays in place.',12,slate)
line(490,92,490,398)
X=lambda v:70+74*v
Y=lambda v:371-v*184
for v in [.25,.5,.75,1]:
 if v==.25:c.setDash(3,4)
 line(65,Y(v),448,Y(v),slate if v==.25 else grid,.8);c.setDash()
 label(57,Y(v)+4,f'{v:.0%}',11,slate,0,2)
for j,(mode,title,col) in enumerate(zip(base,['Forward','Shuffled','Reverse'],[teal,amber,blue])):
 x=49+145*j
 line(x,156,x+27,156,col,2.1);marker(x+13.5,156,col,j);label(x+34,160,title,11.5,ink)
 pts=[(X(d),Y(rate(mode,d)))for d in range(6)]
 if j==2:
  c.setDash(5,3)
 for (x,y),(u,v) in zip(pts,pts[1:]):line(x,y,u,v,col,2.1)
 c.setDash()
 for x,y in pts:marker(x,y,col,j)
for d in range(6):label(X(d),364,d,11.5,slate,0,1)
label(254,390,'Copy links from the given digit',12,ink,1,1)
for x,col,t in [(515,teal,'All chains forward'),(708,amber,'Unrelated links shuffled')]:
 dot(x+5,156,col);label(x+17,160,t,11.5,ink)
Z=lambda v:627+304*v
for v in [0,.25,.5,.75,1]:
 if v==.25:c.setDash(3,4)
 line(Z(v),179,Z(v),343,slate if v==.25 else grid,.8);c.setDash()
 label(Z(v),364,f'{v:.0%}',11,slate,0,1)
for i,(m,title)in enumerate(zip(models,['DeepSeek','Qwen','Kimi'])):
 y=205+i*55
 label(514,y+4,title,12,ink,1)
 a=rate('forward',5,m);b=rate('fixed_digits_random',5,m)
 line(Z(a),y,Z(b),y,'#BACBD9',3.5)
 for u,col,sign in [(a,teal,1),(b,amber,-1)]:
  c.setFillColor(HexColor(col));c.circle(Z(u),H-y,5.3,stroke=0,fill=1)
  label(Z(u)+sign*10,y+4,f'{100*u:.1f}%',11.5,col,1,2 if sign<0 else 0)
label(779,390,'Direct-answer accuracy',12,ink,1,1)
line(26,411,964,411)
label(27,435,'Forward order puts each value before the line that copies it. The four chains remain interleaved. Each point in A averages 240 answers.',11.4,slate)
label(27,454,'In B, only the 15 copy lines on the three unrelated chains can move. Each point averages 80 answers from the indicated model.',11.4,slate)
c.showPage();c.save()
