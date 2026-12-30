from analyze import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
for name,file in [('A','Arial'),('B','Arial Bold')]:
 pm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file+'.ttf'))
W,ht=990,473
navy='#122B43';gray='#455D71'; grid='#D8E1E8'
palette=['#0A887F','#2876CA','#9D53AA','#D67D00','#C53348']
def txt(x,y,msg,size=12,col=navy,b=False,align='left'):
 c.setFillColor(HexColor(col));c.setFont('B' if b else 'A',size)
 {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,ht-y,str(msg))
def line(x,y,X,Y,col,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,ht-y,X,ht-Y)
def dot(x,y,col,i):
 c.setFillColor(HexColor(col));c.setStrokeColor(HexColor('#ffffff'));c.setLineWidth(.8)
 if i in [0,4]:c.circle(x,ht-y,3.9 if not i else 3.5,fill=1,stroke=1)
 if i in [1,3]:c.rect(x-3.25,ht-y-3.25,6.5,6.5,fill=1,stroke=1)
 if i==2:
  p=c.beginPath();p.moveTo(x,ht-y+4.8);p.lineTo(x-4.6,ht-y-3.5);p.lineTo(x+4.6,ht-y-3.5);p.close();c.drawPath(p,fill=1,stroke=1)
def main():
 global c
 c=canvas.Canvas(str(root/'Scaling.pdf'),pagesize=(W,ht));c.setTitle('Propagation across world sizes')
 txt(27,34,'How propagation changes with world size',22,navy,True)
 txt(28,57,'DeepSeek V4.1 Flash 1214     /     Shuffled temporal comparisons     /     1,200 direct answers and 1,000 high-reasoning calls',12,gray)
 line(27,71,962,71,grid)
 txt(28,97,'Events per world',12,navy,True)
 for i,n in enumerate(sizes):
  xx=180+i*149;col=palette[i]
  line(xx,93,xx+25,93,col,2.1);dot(xx+12,93,col,i);txt(xx+34,97,n,12,navy,True)
 line(27,112,962,112,grid)
 for j,arr in enumerate([D,H]):
  left=67+j*514
  txt(28+j*499,140,['A    Direct-answer accuracy','B    Median reasoning tokens'][j],15,navy,True)
  txt(28+j*499,161,['Reasoning off. Dashed line marks chance.','High reasoning effort. Vertical scale is logarithmic.'][j],11.5,gray)
  X=lambda d:left+41.3*d
  Y=(lambda a:368-182*(a-25)/75) if not j else (lambda a:368-182*math.log2(a/32)/7)
  for v in ([25,50,75,100] if not j else [32,64,128,256,512,1024,2048,4096]):
   chance=v==50
   if chance:c.setDash(4,4)
   line(left-3,Y(v),X(9)+5,Y(v),gray if chance else grid,1 if chance else .7);c.setDash()
   txt(left-10,Y(v)+3.7,f'{v}%' if not j else f'{v:,}',10.7,gray,False,'right')
  for d in range(10):txt(X(d),387,d,11,gray,False,'center')
  txt(X(4.5),407,'Propagation depth',12,navy,True,'center')
  for i,n in enumerate(sizes):
   col=palette[i]
   pts=[]
   for d,g in sorted(group([r for r in arr if r['n']==n],lambda r:r['depth']).items()):
    v=st.median(r['reasoning'] for r in g) if j else 100*st.mean(r['correct'] for r in g)
    pts.append((X(d),Y(v)))
   for (x,y),(u,v) in zip(pts,pts[1:]):line(x,y,u,v,col,1.9)
   for x,y in pts:dot(x,y,col,i)
   x,y=pts[-1]
   if i==4:txt(x+8,y+3,n,10.3,col,True)
 line(493,128,493,409,grid)
 line(27,422,962,422,grid)
 txt(28,441,'Depth is the minimum number of parallel binary transitivity rounds. Each point pools 24 or 48 direct trials and 20 or 40 reasoning trials.',11,gray)
 txt(28,458,'At the last point of each curve the queried events are separated by 75% of the world size. From depth 4 onward, each additional round doubles the path length.',11,gray)
 c.showPage();c.save()
if __name__=='__main__':main()
