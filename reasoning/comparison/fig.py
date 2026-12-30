from pathlib import Path
ROOT = Path(__file__).resolve().parent
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
for name,file in [('A','Arial'),('B','Arial Bold')]:
 pm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file+'.ttf'))
rows=list(csv.DictReader(open(str(ROOT) + '/DeepSeek-reasoning.csv')))
W,H=972,465
c=canvas.Canvas(str(ROOT) + '/Fig.pdf',pagesize=(W,H))
c.setTitle('In-context accuracy by propagation depth | DeepSeek V4.1 Flash 1214')
navy='#15283B'; gray='#4A5E72'; accent='#006D76'; grid='#D6E0E7'
def txt(x,y,msg,size=12,color=navy,bold=False,align='left'):
 c.setFillColor(HexColor(color)); c.setFont('B' if bold else 'A',size)
 {'left':c.drawString,'middle':c.drawCentredString,'right':c.drawRightString}[align](x,H-y,str(msg))
def line(x,y,X,Y,col,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,X,H-Y)
teal='#007869';purple='#6544B9';rust='#CA5A19';navy='#172C43'
txt(27,34,'In-context accuracy by propagation depth',22,navy,True)
txt(28,57,'DeepSeek V4.1 Flash 1214    /    32 timelines, 64 events each    /    224 balanced questions per condition',12,gray)
line(28,72,944,72,grid)
txt(28,99,'A    Accuracy at each depth',14,navy,True)
txt(588,99,'B    Accuracy across depths 3–6',14,navy,True)
X=lambda d:73+75*d
Y=lambda a:365-2.05*a
def dot(x,y,col,j):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(1.2)
 if j==0:c.circle(x,H-y,4.5,stroke=1,fill=1)
 if j==1:c.rect(x-4.2,H-y-4.2,8.4,8.4,fill=1)
 if j==2:
  p=c.beginPath();p.moveTo(x,H-y+5.5);p.lineTo(x-5.5,H-y-4);p.lineTo(x+5.5,H-y-4);p.close();c.drawPath(p,stroke=1,fill=1)
for v in [0,25,50,75,100]:
 if v==50:c.setDash(5,4)
 line(61,Y(v),538,Y(v),'#768698' if v==50 else grid,1.1 if v==50 else .8);c.setDash()
 txt(51,Y(v)+4,f'{v}%',11.4,gray,False,'right')
txt(68,Y(50)+14,'Chance',10,gray)
def avg(k,ds):
 a=[int(row[k+'_correct']) for row in rows if int(row['depth']) in ds]
 return 100*sum(a)/len(a)
series=[('direct','Direct',teal,50),('extracted','Timeline + positions',rust,171),('high','High reasoning',purple,371)]
for j,(k,name,col,xx) in enumerate(series):
 line(xx,125,xx+25,125,col,2.3);dot(xx+12,125,col,j)
 txt(xx+32,129,name,11.5,navy,True)
 coords=[(X(d),Y(avg(k,[d]))) for d in range(7)]
 if j==2: c.setDash(6,3)
 for (x,y),(u,v) in zip(coords,coords[1:]):line(x,y,u,v,col,2.3)
 c.setDash()
 for x,y in coords:dot(x,y,col,j)
for d in range(7):txt(X(d),385,d,11.5,navy,True,'middle')
txt(298,407,'Propagation depth',12,navy,True,'middle')
line(562,92,562,407,grid)
txt(588,124,'128 questions requiring 8 to 48 comparisons',11.5,gray)
bars=[('direct','Direct answer',teal),('guided','Write timeline, then answer in one call','#869AAD'),('replay','Append timeline built over eight calls','#70869C'),('indexed','Number each event in that timeline','#516F89'),('extracted','Extract both positions before answering',rust),('high','High reasoning',purple)]
for i,(k,label,col) in enumerate(bars):
 y=154+45*i;a=avg(k,range(3,7))
 txt(588,y,label,11.5,navy,False)
 txt(940,y,f'{a:.1f}%',12,col if i in [0,4,5] else navy,True,'right')
 line(588,y+13,940,y+13,'#EDF0F4',9)
 line(588,y+13,588+3.52*a,y+13,col,9)
line(28,422,944,422,grid)
txt(28,445,'Depth 0 tests a stated fact. All conditions except high reasoning used reasoning mode off. Missing answers count as errors.',11,gray)
c.showPage();c.save()
