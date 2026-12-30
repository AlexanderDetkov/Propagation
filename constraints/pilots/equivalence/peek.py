from run import *
from collections import Counter
for path in sorted(root.glob('*.jsonl')):
 R=list(map(json.loads,path.read_text().splitlines()))
 print(path.stem,len(R),Counter(r['answer']for r in R))
 for mode in sorted(set(r['mode'] for r in R)):
  print(mode,[round(100*st.mean(q)) if(q:=[r['ok']for r in R if r['depth']==d and r['mode']==mode]) else '-' for d in range(6)])
