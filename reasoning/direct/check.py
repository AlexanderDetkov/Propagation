from pathlib import Path
ROOT = Path(__file__).resolve().parent
import csv,re,math,collections
rs=list(csv.DictReader(open(str(ROOT) + "/DeepSeek-depth.csv")))
assert len(rs)==224
assert len(set(r['prompt'] for r in rs))==len(rs)
assert len({r['prompt'].split('Did ')[0] for r in rs})==32
for r in rs:
    pairs=re.findall(r'(E\d+) < (E\d+)',r['prompt'])
    m=dict(pairs)
    assert len(m)==len(pairs)==63
    seq=list(set(m)-set(m.values()))
    assert len(seq)==1
    for _ in range(63):seq.append(m[seq[-1]])
    assert len(set(seq))==64
    a,b=map(seq.index,[r['first'],r['second']])
    assert min(a,b)>0 and max(a,b)<63
    assert r['gold']==('Y' if a<b else 'N')
    assert int(r['depth'])==math.ceil(math.log2(abs(a-b))) and int(r['distance'])==abs(a-b)
    assert r['answer'] in ['Y','N'] and int(r['correct'])==int(r['gold']==r['answer'])
for d in range(7):
    sub=[r for r in rs if int(r['depth'])==d]
    assert len(set(r['world'] for r in sub))==32 and sum(r['gold']=='Y' for r in sub)==16
    print(d,collections.Counter((r['gold'],r['answer']) for r in sub))
print('tokens',collections.Counter((r['prompt_tokens'],r['completion_tokens'],r['reasoning_tokens']) for r in rs))
print('overall predicted Y',sum(r['answer']=='Y' for r in rs),'depth>=3',sum(int(r['correct']) for r in rs if int(r['depth'])>=3))
