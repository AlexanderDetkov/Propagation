from make import settings, build
from run import ROOT,read,MODEL
from collections import Counter,defaultdict
from statistics import mean
from itertools import combinations
import csv
def write(file,rows):
    with (ROOT/file).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
L=[1,2,3,5,7]
tasks=list(settings)
items=read(ROOT/'prompts.jsonl')
out=read(ROOT/'responses.jsonl')
a={r['id']:r for r in out}
assert len(out)==len(a)
assert all(r['answer']in ('Y','N') and r['finish']=='stop' and r['model']==MODEL and r['reasoning_tokens']==0 for r in out)
D=[dict(q,answer=a[q['id']]['answer'],correct=int(q['gold']==a[q['id']]['answer']),tokens=a[q['id']]['prompt_tokens']) for q in items if q['id'] in a]
groups=defaultdict(dict)
for r in D:
    groups[(r['family'],r['L'],r['gold'])][r['setting']]=r['answer']
s=[]
for t in tasks:
    for ell in L+[0]:
        b=[r for r in D if r['setting']==t and (not ell or r['L']==ell)]
        if not b:continue
        s.append(dict(relation=t,links=ell or 'all',n=len(b),accuracy=round(mean(x['correct'] for x in b),4),yes=sum(x['answer']=='Y' for x in b),true_yes=sum(x['answer']==x['gold']=='Y' for x in b),correct=sum(x['correct']for x in b)))
    print(t,[(x['links'],x['accuracy'],x['yes'],x['true_yes'])for x in s if x['relation']==t])
for ell in L+[0]:
    g=[v for k,v in groups.items() if len(v)==5 and (not ell or k[1]==ell)]
    print('unanimous',ell,sum(len(set(v.values()))==1 for v in g),len(g),'age birth disagreement',sum(v['Age']!=v['Birth'] for v in g))
if len(D)==2500:
    assert items==list(build())
    print('pools by L:',[(l,mean(r['correct']for r in D if r['L']==l))for l in L])
    print('overall',mean(r['correct']for r in D),Counter((r['answer'],r['gold'])for r in D))
    print('pairs',[(t,sum(sum(x['correct'] for x in D if x['family']==f and x['L']==l and x['setting']==t)==2 for l in L for f in range(50))) for t in tasks])
    write('Direct-order-trials.csv',D)
    write('summary.csv',s)
