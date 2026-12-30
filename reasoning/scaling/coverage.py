"""Summarize contiguous event-ID runs, keeping only counts."""
import re
def measure(text,prompt):
 pairs=re.findall(r'^(E\d{3}) < (E\d{3})$',prompt,re.M)
 nxt=dict(pairs);q=list(set(nxt)-set(nxt.values()))
 for _ in range(len(nxt)):q.append(nxt[q[-1]])
 pos={a:i for i,a in enumerate(q)}
 a,b=sorted(pos[k] for k in re.findall(r'E\d{3}',prompt.splitlines()[-1]))
 ids=[pos.get('E%03d'%int(k),-10000) for k in re.findall(r'(?<![A-Za-z0-9])E(\d{1,4})(?!\d)',text)]
 runs=[];lo=hi=None
 for v in ids:
  if v==hi:continue
  if hi is not None and abs(v-hi)==1 and (lo==hi or (hi-lo)*(v-hi)>0):hi=v
  else:
   if hi is not None:runs.append((min(lo,hi),max(lo,hi)))
   lo,hi=(hi if hi is not None and abs(v-hi)==1 else v),v
 if hi is not None:runs.append((min(lo,hi),max(lo,hi)))
 return dict(mentions=len(ids),span=max([j-i for i,j in runs]+[0]),covers=int(any(i<=a and j>=b for i,j in runs)),full=int((0,len(q)-1) in runs))
