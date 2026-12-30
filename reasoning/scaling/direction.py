import figure as fig
from figure import *
from paired import compare
rows=compare()
fig.ht=ht=608
c=canvas.Canvas(str(root/'Direction.pdf'),pagesize=(W,ht));fig.c=c
c.setTitle('Reasoning tokens by query direction')
txt(27,34,'Reversing the question changes the token cost',22,navy,True)
txt(28,57,'DeepSeek V4.1 Flash 1214     /     Median reasoning tokens by correct answer     /     High reasoning effort     /     Logarithmic scale',12,gray)
line(27,71,962,71,grid)
txt(28,97,'Events per world',12,navy,True)
for i,n in enumerate(sizes):
 xx=180+i*149;col=palette[i]
 line(xx,93,xx+25,93,col,2.1);dot(xx+12,93,col,i);txt(xx+34,97,n,12,navy,True)
line(27,112,962,112,grid)
for j,ans in enumerate('YN'):
 left=67+j*514
 txt(28+j*499,140,['A    Yes    /    Earlier event named first','B    No    /    Later event named first'][j],15,navy,True)
 X=lambda d:left+41.3*d
 Y=lambda a:350-182*math.log2(a/32)/7
 for v in [32,64,128,256,512,1024,2048,4096]:
  line(left-3,Y(v),X(9)+5,Y(v),grid,.7)
  txt(left-10,Y(v)+3.7,f'{v:,}',10.7,gray,False,'right')
 for d in range(10):txt(X(d),375,d,11,gray,False,'center')
 txt(X(4.5),395,'Propagation depth',12,navy,True,'center')
 for i,n in enumerate(sizes):
  col=palette[i]
  pts=[(X(d),Y(st.median(r['reasoning'] for r in g))) for d,g in sorted(group([r for r in H if r['n']==n and r['gold']==ans],lambda r:r['depth']).items())]
  for (x,y),(u,v) in zip(pts,pts[1:]):line(x,y,u,v,col,1.9)
  for x,y in pts:dot(x,y,col,i)
line(493,128,493,400,grid)
line(27,410,962,410,grid)
txt(28,435,'Paired check at depth 5',15,navy,True)
txt(247,435,'Each 24-link question was asked in both directions on the same 20 timelines per size.',12,gray)
for i,title in enumerate(['Events per world','Yes, median tokens','No, median tokens','Pairs with longer No']):
 txt(28,463+22*i,title,12,navy,i==0)
for j,row in enumerate(rows):
 for i,v in enumerate([row['n'],f"{row['yes']:,g}",f"{row['no']:,g}",str(row['longer_no'])+' / 20']):
  txt(239+164*j,463+22*i,v,12,palette[j] if not i else navy,not i,'center')
line(27,543,962,543,grid)
txt(28,566,'Curves use the original 1,000 calls, with 10 or 20 trials per point. The paired check adds 100 reversed queries.',11,gray)
txt(28,584,'Each reversal swaps only the names in the question. The facts, their order, the proof depth and the prompt length stay fixed.',11,gray)
c.showPage();c.save()
