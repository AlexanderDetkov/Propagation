"""One inference, no reasoning. A's total T and all of A's results except A-B are given, so A beat B iff T is one more than A's shown wins w.
Cells (w,T) with T in {m,m+1}, w in {T-1,T}: going by T alone scores 50%, going by 'more shown wins' alone scores 25%. Only comparing them works.
python3 implicit.py <model> <variant,...> <workers> [per cell]"""
import json,random,sys,time,os,re,urllib.request,urllib.error,collections,statistics as st,concurrent.futures as cf
from itertools import combinations
sys.path.insert(0,'..')
from gen import NAMES
HERE=os.path.dirname(os.path.abspath(__file__));NUM={4:'Four',6:'Six',8:'Eight'}
def cells(n):m=(n-2)//2;return [(m-1,m),(m,m),(m,m+1),(m+1,m+1)]
def world(rng,n,w,T,flip):
 P=rng.sample(NAMES,n);A,B,rest=P[0],P[1],P[2:];win=set(rng.sample(rest,w))
 L=[(A,x) if x in win else (x,A) for x in rest]+[p if rng.random()<.5 else p[::-1] for p in rng.sample(list(combinations([B]+rest,2)),3)]
 rng.shuffle(L);gold=A if T==w+1 else B;assert w+(gold==A)==T
 return dict(n=n,w=w,T=T,A=A,B=B,gold=gold,other=B if gold==A else A,q=(B,A) if flip else (A,B),L=L)
def text(x,v='base'):
 n=x['n'];intro=f"{NUM[n]} players played a round-robin tournament. Every pair of players met in exactly one match, and no match was drawn.\n\n"
 facts='Some of the results, in random order:\n'+'\n'.join(f'{a} beat {b}.' for a,b in x['L'])+f"\n\n{x['A']} won {x['T']} of {n-1} matches in total."
 q='Who won the match between {} and {}?'.format(*x['q']);end=" Answer with only the winner's name."
 if v=='first':return intro+q+'\n\n'+facts+'\n\n'+q+end
 if v=='twice':return intro+facts+'\n\nHere are the same facts again.\n\n'+facts+'\n\n'+q+end
 if v=='tally':return intro+facts+f" In the results above, {x['A']} won {x['w']} and lost {n-2-x['w']}.\n\n"+q+end
 if v=='count':return intro+facts+f"\n\nIn how many of the results listed above did {x['A']} win? Answer with only a number."
 if v=='wl':return intro+facts+f"\n\nDid {x['A']} win or lose the match against {x['B']}? Answer with only won or lost."
 if v=='write':return intro+facts+'\n\n'+q+f" Reply in exactly this form:\n{x['A']}'s wins listed above: <number>. {x['A']}'s total wins: <number>. Winner: <name>."
 return intro+facts+'\n\n'+q+end
def items(per):
 out=[]
 for n in (4,6,8):
  for c,(w,T) in enumerate(cells(n)):
   for i in range(per):
    rng=random.Random(f'{n}-{c}-{i}');x=world(rng,n,w,T,i%2);x['id']=f'{n}-{w}-{T}-{i}'
    s=[world(rng,n,*k,(j+rep)%2) for rep in range(4) for j,k in enumerate(cells(n))];s=[y for rep in range(4) for y in rng.sample(s[4*rep:4*rep+4],4)];x['shots']=s;out.append(x)
 return out
def messages(x,v):
 if 'shots' not in v:return [dict(role='user',content=text(x,v))]
 k=16 if '16' in v else 4;b='tally' if 'tally' in v else 'base'     # shots, shots16, tallyshots, tallyshots16
 return [m for s in x['shots'][-k:] for m in(dict(role='user',content=text(s,b)),dict(role='assistant',content=s['gold']))]+[dict(role='user',content=text(x,b))]
def ask(model,msgs,choices,effort='none',form=None):
 b=dict(model='accounts/fireworks/models/'+model,messages=msgs,temperature=0,reasoning_effort=effort,max_tokens=60 if form else 12 if effort=='none' else 8192)
 if effort=='none':b['response_format']=dict(type='grammar',grammar='root ::= '+' | '.join(f'"{c}"' for c in choices))
 if form:b['response_format']['grammar']=form
 r=urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY']})
 for i in range(5):
  try:
   with urllib.request.urlopen(r,timeout=120) as f:z=json.load(f)
   break
  except urllib.error.HTTPError as e:
   if (e.code!=429 and e.code<500) or i==4:raise ValueError(f'{e.code} {e.read().decode()[:200]}')
  except (TimeoutError,urllib.error.URLError,ConnectionError):
   if i==4:raise
  time.sleep(2**i+random.random())
 m=z['choices'][0]['message'];u=z['usage']
 return dict(answer=(m['content'] or '').strip(),reasoning=(u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0,total=u['completion_tokens'],hidden=len(m.get('reasoning_content') or ''))
def go(model,v,x):
 ch=[str(i) for i in range(x['n'])] if v=='count' else ['lost','won'] if v=='wl' else sorted((x['A'],x['B']))
 form=f'''root ::= "{x['A']}'s wins listed above: " [0-7] ". {x['A']}'s total wins: " [0-7] ". Winner: " ("{ch[0]}" | "{ch[1]}")''' if v=='write' else None
 r=ask(model,messages(x,'base' if v=='high' else v),ch,'high' if v=='high' else 'none',form)
 gold=str(x['w']) if v=='count' else ('won' if x['gold']==x['A'] else 'lost') if v=='wl' else x['gold'];a=re.findall(r'\w+',r['answer'])
 return dict(model=model,variant=v,id=x['id'],n=x['n'],w=x['w'],T=x['T'],gold=gold,ok=int(a[-1:]==[gold]),saysA=int(a[-1:] in([x['A']],['won'])),**r)
def table(R):
 for (m,v),g in sorted(collections.defaultdict(list,{k:[r for r in R if (r['model'],r['variant'])==k] for k in {(r['model'],r['variant']) for r in R}}).items()):
  o=[]
  for n in(4,6,8):
   h=[r for r in g if r['n']==n]
   if h:p=st.mean(r['ok'] for r in h);o.append(f"n={n}: {p:.0%} ±{1.96*(p*(1-p)/len(h))**.5:.0%} cells "+'/'.join(f"{st.mean(r['ok'] for r in h if (r['w'],r['T'])==c):.0%}" for c in cells(n)))
  print(f"{m[:26]:26} {v:6} N={len(g):3} | "+' | '.join(o),'| tokens',st.median(r['total'] for r in g),'hidden',sum(r['hidden']>0 for r in g))
if __name__=='__main__':
 model,vs,workers=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]);per=int(sys.argv[4]) if len(sys.argv)>4 else 30
 X=items(per);R=[];t=time.time();bad=0
 with cf.ThreadPoolExecutor(workers) as P:
  for j in cf.as_completed([P.submit(go,model,v,x) for v in vs for x in X]):
   try:R.append(j.result())
   except Exception as e:
    bad+=1
    if bad<3:print('failed',str(e)[:200])
 with open(f'{HERE}/{model}.{"-".join(vs)}.jsonl','w') as f:f.writelines(json.dumps(r)+'\n' for r in R)
 table(R);print('failed',bad,round(time.time()-t),'s')
