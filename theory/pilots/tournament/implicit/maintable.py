import json,glob,random,collections,statistics as st
lab=[('0',['0']),('1',['1']),('2',['2n','2w']),('3',['3n','3w']),('4',['4n','4w']),('5',['5']),('inf',['inf']),('und',['und'])]
def ci(g,B=1500):
 by=collections.defaultdict(list)
 for r in g:by[r['family']].append(r['ok'])
 k=list(by);R=random.Random(0);v=sorted(st.mean(x for c in R.choices(k,k=len(k)) for x in by[c]) for _ in range(B));return f"{st.mean(r['ok'] for r in g):.0%} [{v[int(.025*B)]:.0%},{v[int(.975*B)]:.0%}]"
I={i['id']:i for i in json.load(open('../items.json'))}
S={'deepseek k0':[dict(I[r['id']],ok=int(r['result']=='gold')) for r in map(json.loads,open('../direct.jsonl'))]}
for m in('deepseek-v4p1-flash-1214','kimi-k3'):
 for k in(0,8):
  R=[json.loads(l) for f in glob.glob(f'main.{m}.k{k}.*.jsonl') for l in open(f)]
  if R:S[f'{m[:8].strip("-")} k{k}']=R
for n,R in S.items():
 print(n,len(R),' | '.join(f'{l}: {ci([r for r in R if r["label"] in ls])}' for l,ls in lab))
 d=[r for r in R if r['label'] not in('0','und')];print('   derived',ci(d),'by standings lower/level/higher',[ci([r for r in d if r['stratum']==z]) for z in('upset','equal','favourite')])
print('\nkimi k8, forced minus undetermined within the same standings stratum')
K=S['kimi-k3 k8']
def diff(ls,z=None,B=2000):
 by=collections.defaultdict(lambda:([],[]))
 for r in K:
  if z and r['stratum']!=z:continue
  if r['label'] in ls:by[r['family']][0].append(r['ok'])
  elif r['label']=='und':by[r['family']][1].append(r['ok'])
 f=lambda c:st.mean(x for k in c for x in by[k][0])-st.mean(x for k in c for x in by[k][1]);k=list(by);R=random.Random(0);v=sorted(f(R.choices(k,k=len(k))) for _ in range(B));return f"{f(k):+.0%} [{v[int(.025*B)]:+.0%},{v[int(.975*B)]:+.0%}]"
for l,ls in lab[1:7]:print(l,diff(ls),{z:diff(ls,z) for z in('upset','equal','favourite')} if l in('1','2') else '')
