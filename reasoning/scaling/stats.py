from run import *
from collections import Counter
def load(file):
 return list(map(json.loads,(root/(file+'.jsonl')).read_text().splitlines()))
def main():
 for file in ['none','high']:
  a=load(file)
  print(file,len(a),Counter(r['finish'] for r in a),Counter(r['answer'] for r in a).most_common(5))
  for n in sizes:
   g=[r for r in a if r['n']==n]
   print(n,Counter(r['input'] for r in g),'; '.join('%d:%d/%d (%d)'%(gap,sum(y['correct'] for y in h),len(h),st.median(y['reasoning'] for y in h)) for gap in gaps if (h:=[y for y in g if y['gap']==gap])))
if __name__=='__main__':main()
