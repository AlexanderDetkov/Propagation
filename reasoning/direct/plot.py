from pathlib import Path
ROOT = Path(__file__).resolve().parent
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
for name,file in [('A','Arial'),('B','Arial Bold')]:
 pm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file+'.ttf'))
rows=list(csv.DictReader(open(str(ROOT) + '/DeepSeek-depth.csv')))
W,H=720,444
c=canvas.Canvas(str(ROOT) + '/DeepSeek-depth.pdf',pagesize=(W,H))
c.setTitle('In-context accuracy by propagation depth | DeepSeek V4.1 Flash 1214')
navy='#15283B'; gray='#4A5E72'; accent='#006D76'; grid='#D6E0E7'
def txt(x,y,msg,size=12,color=navy,bold=False,align='left'):
 c.setFillColor(HexColor(color)); c.setFont('B' if bold else 'A',size)
 {'left':c.drawString,'middle':c.drawCentredString,'right':c.drawRightString}[align](x,H-y,str(msg))
def line(x,y,X,Y,col,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,X,H-Y)
txt(30,35,'In-context accuracy by propagation depth',22,navy,True)
txt(30,58,'DeepSeek V4.1 Flash 1214   /   64 events, 63 shuffled comparisons   /   Reasoning off',12,gray)
X=lambda d:82+92*d
Y=lambda a:334-2.27*a
for v in [0,25,50,75,100]:
 if v==50:c.setDash(5,4)
 line(65,Y(v),654,Y(v),'#8191A0' if v==50 else grid,1.3 if v==50 else .8)
 c.setDash()
 txt(53,Y(v)+4,f'{v}%',11.6,gray,False,'right')
txt(660,Y(50)+4,'Chance',11,gray)
coords=[]
for d in range(7):
 r=[x for x in rows if int(x['depth'])==d]
 a=sum(int(x['correct']) for x in r)*100/len(r)
 coords.append((X(d),Y(a),a))
 txt(X(d),355,d,13,navy,True,'middle')
for (x,y,a),(u,v,b) in zip(coords,coords[1:]):line(x,y,u,v,accent,2.8)
for i,(x,y,a) in enumerate(coords):
 c.setFillColor(HexColor(accent)); c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(1.7)
 c.circle(x,H-y,5.1,stroke=1,fill=1)
 txt(x,y+(23 if a<50 else -13),('100%' if a==100 else f'{a:.1f}%'),13,accent,True,'middle')
txt(359,380,'Propagation depth',14,navy,True,'middle')
line(30,397,690,397,grid)
txt(30,417,'32 trials per depth, evenly split between yes and no. Depth 0 tests a stated comparison.',11.6,gray)
c.showPage();c.save()
