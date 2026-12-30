from analyze import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for k,s in [('A','Arial'),('B','Arial Bold')]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/Supplemental/'+s+'.ttf'))
W,H=924,476
c=canvas.Canvas('Direct-complexity.pdf',pagesize=(W,H))
c.setTitle('Proof size and depth in direct answers')
ink='#122D44';slate='#415B73';light='#D9E5EB';accent='#087972';blue='#245ABE'
def label(x,y,z,sz=12,col=ink,b=0,center=0):
 c.setFont('B' if b else 'A',sz);c.setFillColor(HexColor(col))
 (c.drawCentredString if center else c.drawString)(x,H-y,str(z))
def line(x,y,u,v,col=light,w=1):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,u,H-v)
def node(x,y,n):
 c.setFillColor(HexColor(ink if n=='+' else '#E4F2F2'));c.circle(x,H-y,13,stroke=0,fill=1)
 label(x,y+4.4,n,14 if n=='+' else 12,'#FFFFFF' if n=='+' else accent,1,1)
label(26,34,'Proof size and depth both affect direct accuracy',23,ink,1)
label(27,58,'DeepSeek V4.1 Flash 1214    /    Reasoning off    /    512 matched sets    /    76 tokens per prompt',12,slate)
line(26,73,898,73)
sets=[[(0,0,'+'),(-27,1,21),(27,1,10)],[(0,0,'+'),(-28,1,'+'),(28,1,10),(-54,2,16),(-2,2,5)],[(0,0,'+'),(-43,1,'+'),(43,1,'+'),(-65,2,16),(-21,2,5),(21,2,6),(65,2,4)],[(0,0,'+'),(-21,1,'+'),(30,1,4),(-42,2,'+'),(9,2,6),(-66,3,16),(-18,3,5)]]
R=[json.loads(s) for s in open('direct.jsonl')]
for i,(k,(s,d)) in enumerate(design.items()):
 x=135+i*218
 if i:line(x-109,89,x-109,384)
 label(x,106,['One addition','Two additions','Three, balanced','Three, chained'][i],14,ink,1,1)
 label(x,127,'Depth '+str(d),12,slate,0,1)
 positions=[(x+dx,277-40*dy,v) for dx,dy,v in sets[i]]
 for j,(u,v,a) in enumerate(positions[1:],1):
  parent=(j-1)//2 if i!=3 else 2*int((j-1)//2)-int(j>2)
  xx,yy,_=positions[parent];line(xx,yy,u,v,'#7995A9',1.5)
 for u,v,a in positions:node(u,v,a)
 g=[r['ok'] for r in R if r['case']==k];p=st.mean(g)
 label(x,331,f'{p:.1%}',25,blue,1,1)
 line(x-76,348,x+76,348,'#E1EBF4',7);line(x-76,348,x-76+152*p,348,blue,7)
 label(x,376,f'{sum(g)} / {len(g)} correct',12,slate,0,1)
line(26,399,898,399)
label(27,425,'The diagrams show the required sums for one matched set. All four yield 31. Read from the given numbers down to the final sum.',12,ink)
label(27,449,'Each prompt contains six given values and three addition equations in shuffled order. Only the dependencies change within a set.',12,slate)
c.showPage();c.save()
