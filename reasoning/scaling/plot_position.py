import figure as fig
from figure import *
from outcome import check
pairs=check()
fig.ht=ht=450
c=canvas.Canvas(str(root/'Position.pdf'),pagesize=(W,ht));fig.c=c
c.setTitle('A fixed-depth position test')
txt(27,34,'How far is the first event from the end of the timeline?',22,navy,True)
txt(28,57,'512 events     /     24 links     /     Depth 5     /     Correct answer always No     /     3,138 prompt tokens     /     20 matched timelines',12,gray)
line(27,71,962,71,grid)
X=lambda i:128+186*i
Y=lambda z:337-211*math.log2(z/512)/4
for v in [512,1024,2048,4096,8192]:
 line(86,Y(v),534,Y(v),grid,.8)
 txt(76,Y(v)+4,f'{v:,}',11,gray,False,'right')
txt(28,100,'Reasoning tokens',13,navy,True)
for triple in pairs:
 for i in range(2):line(X(i),Y(triple[i]),X(i+1),Y(triple[i+1]),'#BBCED8',.9)
for i,g in enumerate(zip(*pairs)):
 for v in g:dot(X(i),Y(v),'#7796A5',0)
 mid=st.median(g)
 line(X(i)-20,Y(mid),X(i)+20,Y(mid),navy,3.6)
 txt(X(i),362,['12','241–246','475'][i],12,navy,True,'center')
txt(310,385,'Links from the first named event to the end',12,navy,True,'center')
line(566,92,566,386,grid)
txt(600,108,'Median reasoning tokens',15,navy,True)
for i,g in enumerate(zip(*pairs)):
 txt(600,147+33*i,['Near the end','Near the middle','Near the start'][i],13,gray)
 txt(930,147+33*i,f'{st.median(g):,g}',15,navy,True,'right')
line(600,232,930,232,grid)
txt(600,267,f'{sum(z>x for x,y,z in pairs)} of 20 timelines',18,'#016C70',True)
txt(600,290,'used more tokens near the start than near the end.',12,gray)
txt(600,332,'Each line connects the same question across',12,gray)
txt(600,350,'three timelines. Moving the interval changes',12,gray)
txt(600,368,'one comparison in the original prompt.',12,gray)
line(27,401,962,401,grid)
txt(28,427,'Bars show medians. The vertical axis is logarithmic. Calls that reached the 8,192-token limit are included at their observed length.',11,gray)
c.showPage();c.save()
