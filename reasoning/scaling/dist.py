import figure as fig
from figure import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
c=canvas.Canvas(str(root/'Saturation.pdf'),pagesize=(W,ht));fig.c=c
c.setTitle('Reasoning tokens and timeline coverage')
txt(29,34,'Reasoning at a fixed propagation depth',22,navy,True)
txt(29,57,'DeepSeek V4.1 Flash 1214     /     High reasoning effort     /     Each larger world adds events outside the queried interval',12,gray)
line(28,73,961,73,grid)
txt(28,103,'A    Token use for the same 24-link queries',15,navy,True)
txt(28,125,'Depth 5. Each dot is one trial. Dark bars show medians.',11.5,gray)
txt(555,103,'B    How much of the timeline appears in order?',15,navy,True)
txt(555,125,'Depths 3–5. The same 32 queries at each world size.',11.5,gray)
line(525,94,525,407,grid)
Y=lambda z:363-202*math.log2(z/128)/6
for v in [128,256,512,1024,2048,4096,8192]:
 line(76,Y(v),501,Y(v),grid,.8)
 txt(66,Y(v)+4,f'{v:,}',10.5,gray,False,'right')
colors=['#016C70','#73BCBC','#DFE6EC']
for i,n in enumerate(sizes):
 x=116+85*i
 pts=sorted([r['reasoning'] for r in H if r['gap']==24 and r['n']==n])
 assert len(pts)==20 and min(pts)>=120
 used=[]
 for pt in pts:
  y=Y(pt)
  for shift in [0,6,-6,12,-12,18,-18,24,-24,30,-30,36,-36]:
   if not any((xx-shift)**2+(yy-y)**2<34 for xx,yy in used):break
  used.append((shift,y))
  c.setFillColor(HexColor(palette[i]));c.circle(x+shift,ht-y,2.55,stroke=0,fill=1)
 y=Y(st.median(pts));line(x-23,y,x+23,y,'#ffffff',4);line(x-23,y,x+23,y,navy,2.1)
 txt(x,383,n,11,navy,True,'center')
 txt(x,402,f'{int(st.median(pts)+.5):,}',11,gray,True,'center')
 rs=[r for r in H if r['n']==n and 3<=r['depth']<=5 and 'covers' in r]
 assert len(rs)==32 and all(r['covers']>=r['full'] for r in rs)
 a=sum(r['full'] for r in rs);b=sum(r['covers'] for r in rs)-a
 y=201+40*i
 txt(588,y+4,n,11.5,navy,True,'right')
 x=603
 for count,col in zip([a,b,32-a-b],colors):
  c.setFillColor(HexColor(col));c.rect(x,ht-y-11,10.7*count,22,stroke=0,fill=1)
  if count>=3:txt(x+5.35*count,y+4,count,11.5,'#FFFFFF' if col==colors[0] else navy,True,'center')
  if count in [1,2]:txt(x+5.35*count,y-14,count,10,navy,True,'center')
  x+=10.7*count
txt(28,383,'Events',10,gray,True)
txt(28,402,'Median',10,gray,True)
for x,col,label in zip([556,683,847],colors,['Full timeline','Interval, partial list','Neither']):
 line(x,157,x+13,157,col,10)
 txt(x+18,161,label,11,gray)
txt(557,402,'Rows show counts for each world size. One trial per query.',11,gray)
line(28,420,962,420,grid)
txt(28,440,'The coverage check looks for consecutive event IDs in true order, forward or backward, after collapsing immediate repeats.',11,gray)
txt(28,457,'A partial run can include events outside the queried interval. The check measures only the order of written event IDs.',11,gray)
c.showPage();c.save()
