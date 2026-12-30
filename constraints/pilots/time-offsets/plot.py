from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import csv
for key, font in [('reg','Arial'), ('bold','Arial Bold')]:
    path=Path('/System/Library/Fonts/Supplemental')/(font+'.ttf')
    if path.exists(): pdfmetrics.registerFont(TTFont(key,str(path)))
    else: pdfmetrics.registerFont(pdfmetrics.Font(key,'Helvetica-Bold' if key=='bold' else 'Helvetica','WinAnsiEncoding'))
W,H=974,495
c=canvas.Canvas('DeepSeek-temporal-A.pdf',pagesize=(W,H))
c.setTitle('Temporal propagation in DeepSeek V4.1 Flash')
ink='#152C43'; sub='#4B6175'; grid='#DFE6EB'; teal='#007A71'; orange='#BF521E'; blue='#405ABC'; gray='#61778D'
def txt(x,y,s,sz=12,col=ink,b=False,align=0):
    c.setFont('bold' if b else 'reg',sz)
    c.setFillColor(HexColor(col))
    [c.drawString,c.drawCentredString,c.drawRightString][align](x,H-y,str(s))
def line(x,y,u,v,color=grid,w=1,dash=False):
    c.setLineWidth(w);c.setStrokeColor(HexColor(color))
    if dash:c.setDash([4,3])
    c.line(x,H-y,u,H-v);c.setDash()
def mark(x,y,color,shape=0):
    c.setStrokeColor(HexColor('#FFFFFF'));c.setLineWidth(1.1);c.setFillColor(HexColor(color))
    if shape==0:c.circle(x,H-y,4.7,fill=1,stroke=1)
    if shape==1:c.rect(x-4.3,H-y-4.3,8.6,8.6,fill=1,stroke=1)
    if shape==2:
        p=c.beginPath();p.moveTo(x,H-y+6);p.lineTo(x-5.6,H-y-4.4);p.lineTo(x+5.6,H-y-4.4);p.close()
        c.drawPath(p,fill=1,stroke=1)
rows={(r['study'],r['task'],int(r['value'])):r for r in csv.DictReader(open('DeepSeek-A-summary.csv')) if r['group_by']=='depth'}
txt(25,34,'Temporal propagation in DeepSeek V4.1 Flash',23,ink,True)
txt(26,58,'32 matched families per length    /    Direct answers    /    Reasoning disabled    /    20 events in the original world',12.5,sub)
line(25,75,949,75);line(485,90,485,424)
for j,study in enumerate(['main','relevant_only']):
    offset=26+476*j
    txt(offset,104,('A    All 18 facts' if not j else 'B    Only the relevant facts'),16,ink,True)
    txt(offset,126,('Is the relation guaranteed? All tasks use yes or no.' if not j else 'Order uses yes or no. The other tasks ask for a number of years.'),12,sub)
    legend=[(0,'Order',teal,0),(102,'Offset and proximity',gray,1)] if not j else [(0,'Order',teal,0),(105,'Offset',orange,1),(207,'Proximity',blue,2)]
    for xx,label,col,sh in legend:
        x=offset+xx;line(x,150,x+24,150,col,2.3,not j and sh==1);mark(x+12,150,col,sh)
        txt(x+30,154,label,12,col,True)
    X=lambda d:offset+62+(d-1)*117
    Y=lambda p:361-176*p
    for rate in (0,.25,.5,.75,1):
        y=Y(rate)
        line(X(1)-8,y,X(4)+8,y,grid,1.0)
        txt(offset+42,y+4,f'{rate:.0%}',11,sub,False,2)
    for d in range(1,5):
        txt(X(d),383,str(d),13,ink,True,1)
        txt(X(d),400,['2 facts','3–4 facts','5 or 8 facts','9 facts'][d-1],10.5,sub,False,1)
    txt((X(1)+X(4))/2,423,'Binary proof depth',12,ink,True,1)
    series=[('order',teal,0),('signed',gray,1)] if not j else [('order',teal,0),('bound',blue,2),('signed',orange,1)]
    for task,col,sh in series:
        vals=[float(rows[study,task,d]['accuracy'])for d in range(1,5)]
        for i in range(3):
            line(X(i+1),Y(vals[i]),X(i+2),Y(vals[i+1]),col,2.5,(j==0 and sh==1) or (j==1 and sh==1))
        for i,v in enumerate(vals):
            x,y=X(i+1),Y(v)
            if j==1 and sh==1 and i>=2:continue
            mark(x,y,col,sh)
            if not j and sh==1: continue
            if j==1 and sh==1: dy=17
            elif j==1 and sh==2 and i==0:dy=-9
            else:dy=-11
            if j and i==1 and sh==2:
                txt(x+14,y-5,'16%',11.5,col,True)
            elif j and sh==0 and i==0:
                txt(x+20,y-2,f'{100*v:.0f}%',11.5,col,True)
            elif j and i>=2 and sh==2:
                txt(x,y-10,'0%',11.5,gray,True,1)
            else:txt(x,y+dy,f'{100*v:.0f}%',11.5,col,True,1)
    if not j:txt(offset+236,301,'50% on both numerical tasks. Every answer was N.',11.7,sub,False,1)
line(25,439,949,439)
txt(26,461,'Accuracy by depth. Each length has 128 trials per task in A and 64 in B. The binary labels are balanced.',12,ink)
txt(26,480,'Panel B changes both context and answer format for numerical tasks. Exact numbers have a different chance level from yes/no answers.',11.7,sub)
c.showPage();c.save()
