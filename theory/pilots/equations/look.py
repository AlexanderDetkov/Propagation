import json,sys,glob,collections,statistics as st
for p in sorted(glob.glob('*.deepseek*.jsonl')):
 R=[json.loads(l) for l in open(p)];g=collections.defaultdict(list)
 for r in R:g[r['size'],r['height']].append(r)
 print(p,len(R));print('   '+'  '.join(f"{s}/{h}:{st.mean(r['ok'] for r in v):.0%}" for (s,h),v in sorted(g.items())))
 if 'high' in p:print('   tokens '+'  '.join(f"{s}/{h}:{st.median(r['tokens'] for r in v):.0f}" for (s,h),v in sorted(g.items())),collections.Counter(r['finish'] for r in R))
 if 'iterate' in p:
  print('   calls '+'  '.join(f"{s}/{h}:{st.mean(r['calls'] for r in v):.1f}" for (s,h),v in sorted(g.items())));A=[e for r in R for e in r['log']];print('   steps',len(A),'ready',f"{st.mean(e['ready'] for e in A):.0%}",'right when ready',f"{st.mean(e['local'] for e in A if e['ready']):.1%}")
