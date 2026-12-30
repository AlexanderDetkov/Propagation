"""Temporal propagation study. Offline only. Python 3.10+. Run from this directory."""
from pathlib import Path
from itertools import product
from collections import Counter
import random, math, csv, json
root=Path(__file__).resolve().parent
LENS=(2,3,4,5,8,9)
H=9
N=32
arms=('00','10','01','11')
def roll(*args):
 return random.Random('|'.join(map(str,('time-v1',*args))))
def event_names(r,n):return [f'E{x:03d}' for x in r.sample(range(100,1000),n)]
def complexity(L):
 return dict(L=L,support=L,size=L-1,depth=(L-1).bit_length())
def partition(r,n,s):
 # all parts >= 4, to allow the balanced perturbations without crossing zero
 v=sorted(r.sample(range(1,s-4*n+n),n-1))
 return [b-a+3 for a,b in zip([0]+v,v+[s-4*n+n])]
def statement(x,y,w,swap,task):
 if swap:x,y,w=y,x,-w
 if task=='bound':return f'{x} and {y} occurred at most {abs(w)} years apart.'
 relation='after' if w>0 else 'before'
 if task=='order':return f'{y} occurred {relation} {x}.'
 return f'{y} occurred exactly {abs(w)} years {relation} {x}.'
def scene(lines,question,fmt='binary'):
 end='Reply with only Y or N.' if fmt=='binary' else 'Reply with only the four-digit year.'
 return 'Each event has an integer calendar year. Different events may share a year.\n'+'\n'.join(lines)+'\n'+question+' '+end
def constraints(n=N):
 for f in range(n):
  r=roll('base',f)
  v=event_names(r,2*(H+1));paths=[v[:H+1],v[H+1:]]
  order=r.sample(range(2*H),2*H)
  swaps=[r.randrange(2) for _ in order]
  R=r.randint(44,65);m=1+f%3
  for L in LENS:
   edit=roll('cut',f,L).randrange(L)
   for task in ['order','signed','bound']:
    ds=[]
    for b in range(2):
     g=roll('path',task,f,L,b)
     if task=='order':
      z=[1]*L+[g.choice([-1,1]) for _ in range(H-L)]
     elif task=='signed':
      a=g.randint(10,23);z=partition(g,L-1,R+a)+[-a]
      g.shuffle(z);z+=[g.choice([-1,1])*g.randint(4,19) for _ in range(H-L)]
     else:z=partition(g,L,R)+[g.randint(4,19)for _ in range(H-L)]
     ds.append(z)
    for arm in arms:
     lines=[]
     for b,path in enumerate(paths):
      d=ds[b].copy()
      if task=='order':
       if arm[b]=='1':d[edit]*=-1
      else:d[edit]+=m if arm[b]=='1' else -m
      for j,w in enumerate(d):
       lines.append(statement(path[j],path[j+1],w,swaps[H*b+j],task))
     x,y=paths[0][0],paths[0][L]
     question=(f'Do these facts guarantee that {x} occurred before {y}?' if task=='order' else
               f'Do these facts guarantee that {x} and {y} occurred at most {R} years apart?')
     truth=('entailed' if arm[0]=='0' else ('contradicted' if task=='signed' else 'undetermined'))
     # Complexity is indexed by the positive member of the matched set.
     yield dict(id=f'core-{f:03}-{L}-{task}-{arm}',group=f'core-{f:03}-{L}-{task}',
       stage='core',family=f,task=task,arm=arm,edit=edit,threshold=R if task!='order' else None,
       margin=m if task!='order' else None,x=x,y=y,**complexity(L),status=truth,gold='Y' if arm[0]=='0' else 'N',
       prompt=scene([lines[k] for k in order],question))
def seeds():
 with (root/'historical-seeds.csv').open() as f:return list(csv.DictReader(f))
def histories():
 pairs=seeds()
 dates=sorted({(p[a],b,int(p[b]))for p in pairs for a,b in [('first','death'),('second','birth')]})
 for i,(name,kind,year) in enumerate(dates):
  anchor=f'the {kind} of {name}'
  yield dict(id=f'recall-{i:02}',stage='recall',family=i,name=name,kind=kind,gold=str(year),
    prompt=f'In which calendar year did {anchor} occur? Reply with only the four-digit year.')
 for i,p in enumerate(pairs):
  a,b='the death of '+p['first'],'the birth of '+p['second']
  for rev in range(2):
   x,y=(b,a) if rev else (a,b)
   gold=('Y' if (int(p['death'])<int(p['birth']))!=bool(rev) else 'N')
   for condition,show in [('memory',()),('first_date',(0,)),('second_date',(1,)),('both_dates',(0,1))]:
    context=''.join('The '+[a,b][j][4:]+' occurred in '+[p['death'],p['birth']][j]+'.\n' for j in show)
    prompt=context+f'Did {x} occur in an earlier calendar year than {y}? Reply with only Y or N.'
    yield dict(id=f'pair-{i:02}-{rev}-{condition}',stage='history',family=i,task=condition,reverse=rev,
        gap=abs(int(p['death'])-int(p['birth'])),gold=gold,prompt=prompt)
 for i,(name,kind,year) in enumerate(dates):
  # Fixed world per anchor, nested targets. The first edge shifts every descendant.
  r=roll('anchor',i);ids=event_names(r,18)
  perm=r.sample(range(16),16);swaps=[r.randrange(2)for _ in range(16)]
  delta=r.choice([-1,1])*(2+i%4)
  dw=[r.choice([-1,1])*r.randint(7,19) for _ in range(16)]
  for setting in ['memory_anchor','shown_anchor','fictional_anchor']:
   a=f'the {kind} of {name}' if setting!='fictional_anchor' else ids[0]
   paths=[[a]+ids[1:9],ids[9:]]
   source=([] if setting=='memory_anchor' else [f'{a[0].upper()+a[1:]} occurred in {year}.'])
   for arm in ['00','10','01']:
    lines=[]
    for k in range(16):
     b,j=divmod(k,8)
     w=dw[k]+(delta if j==0 and arm[b]=='1' else 0)
     line=statement(paths[b][j],paths[b][j+1],w,swaps[k],'signed')
     lines.append(line[0].upper()+line[1:])
    for L in LENS:
     t=paths[0][L-1]
     prompt=scene(source+[lines[j] for j in perm],f'In which year did {t} occur?',fmt='year')
     answer=year+sum(dw[:L-1])+(delta if arm=='10' else 0)
     yield dict(id=f'anchor-{i:02}-{L}-{setting}-{arm}',group=f'anchor-{i:02}-{L}-{setting}',stage='anchor',
       family=i,task=setting,name=name,kind=kind,year=year,x=a,y=t,**complexity(L),arm=arm,delta=delta,
       gold=str(answer),prompt=prompt)
def late(i,old_arm='00'):
 # The old tail contains only differences. The anchor arrives at test time.
 r=roll('late',i)
 v=[f'F{i:03d}E{x:03d}' for x in r.sample(range(100,1000),18)]
 nums=[r.randint(1750,1950),r.randint(1750,1950)]
 delta=r.choice([-1,1])*(2+i%4)
 D=[[r.choice([-1,1])*r.randint(7,19) for j in range(8)] for _ in range(2)]
 # Across alternate training corpora, perturb one previously learned edge.
 # The same signed edit acts on either branch. Keep it independent of the new anchor edit.
 old_delta=roll('old-delta',i).choice([-5,-4,-3,-2,2,3,4,5])
 flip=[r.randrange(2) for _ in range(18)]
 perm=r.sample(range(18),18)
 for m in [1,2,4,8]:
  j_edit=roll('old-edge',i,m).randrange(m-1,8)
  ds=[path.copy() for path in D]
  for b in range(2):
   if old_arm[b]=='1':ds[b][j_edit]+=old_delta
  for arm in ['00','10','01']:
   lines=[];summary=[]
   for b in range(2):
    names=v[9*b:9*b+9]
    lines.append(f'{names[0]} occurred in {nums[b]+(delta if arm[b]=="1" else 0)}.')
    for j in range(8):lines.append(statement(names[j],names[j+1],ds[b][j],flip[9*b+j+1],'signed'))
    total=sum(ds[b][m-1:])
    if total:
     summary.append(statement(names[m-1],names[8],total,0,'signed'))
    else:summary.append(f'{names[8]} occurred in the same year as {names[m-1]}.')
   earlier=[lines[k] for k in perm if k%9>=m]
   new=[lines[k] for k in perm if k%9<m]
   q=f'In which year did {v[8]} occur?'
   out=dict(id=f'late-{i:03}-{m}-{arm}',group=f'late-{i:03}-{m}',stage='late',family=i,arm=arm,
      m=m,old_links=9-m,delta=delta,raw_depth=4,cached_depth=m.bit_length(),old=earlier,new=new,summary=summary,
      old_delta=old_delta,old_edge=j_edit+1,gold=str(nums[0]+sum(ds[0])+(delta if arm=="10" else 0)),query=q,
      raw_prompt=scene([lines[k]for k in perm],q,'year'),cached_prompt=scene(summary+new,q,'year'),
      trained_prompt=scene(new,q,'year'))
   yield out
def training_files(n=N):
 # Each block of text is a separate training corpus. Only atomic differences.
 rows=[]
 for m in (1,2,4,8):
  for arm in ('00','10','01'):
   corpus=[]
   for i in range(n):
    row=next(x for x in late(i,arm) if x['m']==m and x['arm']=='00')
    corpus.extend(row['old'])
    rows.append(dict(id=f'learned-{i:03}-{m}-{arm}',group=f'learned-{i:03}-{m}',stage='learned',
       family=i,m=m,arm=arm,delta=row['old_delta'],edited_link=row['old_edge'],gold=row['gold'],
       corpus=f'train/m{m}-{arm}.txt',prompt=row['trained_prompt']))
   roll('corpus',m).shuffle(corpus)
   (root/'train').mkdir(exist_ok=True)
   (root/f'train/m{m}-{arm}.txt').write_text('\n'.join(corpus)+'\n')
 return rows
def build(n=N):
 items=list(constraints(n))+list(histories())
 training=[row for i in range(n)for row in late(i)]
 return items,training
def dump(items,name):
 (root/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in items))
if __name__=='__main__':
 items,late_rows=build()
 dump(items,'items.jsonl');dump(late_rows,'late.jsonl')
 dump([dict(id=x['id'],prompt=x['prompt'])for x in items],'prompts.jsonl')
 learned=training_files()
 dump(learned,'learned.jsonl')
 print('Paired training interventions:',len(learned))
 print(Counter(x['stage'] for x in items),len(items),len(late_rows))
