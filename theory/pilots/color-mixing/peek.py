from run import *
from collections import Counter
for file in sorted(root.glob('*.jsonl')):
 R=list(map(json.loads,file.read_text().splitlines()))
 if not R:continue
 print(file.stem,len(R),Counter(x['answer'] for x in R),[round(100*st.mean(q)) if (q:=[r['ok'] for r in R if r['pattern']==j])else '-' for j in range(15)])
