import csv,json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
deaths='Albert Einstein|Ada Lovelace|Wolfgang Amadeus Mozart|Jane Austen|Charles Darwin|Mark Twain|Marie Curie|Nikola Tesla'.split('|')
births='Mahatma Gandhi|Ada Lovelace|Lord Byron|Agatha Christie|Vincent van Gogh|Marie Curie|Bob Dylan|Martin Luther King Jr.|Toni Morrison|Elvis Presley|Pablo Picasso|Robert Louis Stevenson|Alan Turing|Nelson Mandela|Franz Kafka|Michael Jackson|Elon Musk|Abraham Lincoln|Frida Kahlo|Freddie Mercury|Barack Obama|Ernest Hemingway|Percy Bysshe Shelley|Queen Elizabeth II|Ludwig van Beethoven|Mark Twain|Victor Hugo|Oprah Winfrey|Karl Marx|Stevie Wonder'.split('|')
D=[1955,1852,1791,1817,1882,1910,1934,1943]
B=[1869,1815,1788,1890,1853,1867,1941,1929,1931,1935,1881,1850,1912,1918,1883,1958,1971,1809,1907,1946,1961,1899,1792,1926,1770,1835,1802,1954,1818,1950]
people=[['Charles Darwin',1882,'Pablo Picasso',1881,'Franz Kafka',1883,'Marie Curie',1867,'Ernest Hemingway',1899],['Ada Lovelace',1852,'Robert Louis Stevenson',1850,'Vincent van Gogh',1853,'Mark Twain',1835,'Mahatma Gandhi',1869],['Wolfgang Amadeus Mozart',1791,'Lord Byron',1788,'Percy Bysshe Shelley',1792,'Ludwig van Beethoven',1770,'Abraham Lincoln',1809],['Marie Curie',1934,'Toni Morrison',1931,'Elvis Presley',1935,'Nelson Mandela',1918,'Stevie Wonder',1950],['Nikola Tesla',1943,'Bob Dylan',1941,'Freddie Mercury',1946,'Queen Elizabeth II',1926,'Barack Obama',1961],['Jane Austen',1817,'Ada Lovelace',1815,'Karl Marx',1818,'Victor Hugo',1802,'Mark Twain',1835],['Mark Twain',1910,'Frida Kahlo',1907,'Alan Turing',1912,'Agatha Christie',1890,'Martin Luther King Jr.',1929],['Albert Einstein',1955,'Oprah Winfrey',1954,'Michael Jackson',1958,'Elvis Presley',1935,'Elon Musk',1971]]
pairs=[(a,d,r[i],r[i+1]) for a,d,*r in people for i in range(0,8,2)]
seed=175
for i in range(31,0,-1):
 seed=seed*16807%2147483647
 j=seed%(i+1)
 pairs[i],pairs[j]=pairs[j],pairs[i]
answers={
'batch':'NYNNYNNYYY NY YYYY NNNNNYYNNYYNNNYN'.replace(' ',''),
'reverse':'NNNNYNYNNNNYNNNY NNNNNYYNNYNNNNYN'.replace(' ',''),
'dates':'NYNNYYYYYYNYNYYN NYNNYN YNYYNNNNYN'.replace(' ',''),
'single':'YYYYYYYYYYYYYYYYYYYNYYYNYYYYYNYN',
'before':'Y'*32}
idx=[0,1,2,4,12,14,18,22]
for k,r in [('short','YYNYYY YN'.replace(' ','')),('single_dates','NYNYNYNY')]:
 answers[k]=[dict(zip(idx,r)).get(i,'') for i in range(32)]
gold=['Y' if d>y else 'N' for a,d,b,y in pairs]
for k,v in answers.items():
 assert len(v)==32
 print(k,[(sum(v[i]==gold[i] for i in range(32) if v[i] and f(i)),sum(1 for i in range(32) if v[i] and f(i))) for f in [lambda i:True,lambda i:abs(pairs[i][1]-pairs[i][3])<=3,lambda i:gold[i]=='Y']],''.join(v))
assert all(dict(zip(deaths,D))[a]==d and dict(zip(births,B))[b]==y for a,d,b,y in pairs)
assert list(answers['dates'])==gold
assert sum(x!=y for x,y in zip(answers['batch'],answers['reverse']))==9
with open(ROOT / 'DeepSeek-timelines.csv','w') as f:
 w=csv.writer(f);w.writerow(['id','first','death','second','birth','death_minus_birth','overlap','recalled_death','recalled_birth',*answers])
 for i,(a,d,b,y) in enumerate(pairs): w.writerow([i+1,a,d,b,y,d-y,gold[i],D[deaths.index(a)],B[births.index(b)],*[v[i] for v in answers.values()]])
runs=[]
def add(c,p,resp,ids=[]):
 runs.append(dict(chat=len(runs)+1,condition=c,prompt=p,answers=resp,pair_ids=ids))
def listing(h,x):
 return h+'\n'+'\n'.join(f'{i+1}. {val}' for i,val in enumerate(x))
def batch(k):
 h=('For each pair, was the second person born before the first person died?' if k=='before' else 'For each pair, did their lifetimes overlap at all, even briefly?')+' Reply with just one numbered Y or N per line, in order. No explanations.'
 for j in [0,16]:
  lines=[f'{a} (died {d}) / {b} (born {y})' if k=='dates' else f'{b} / {a}' if k=='reverse' else f'{a} / {b}' for a,d,b,y in pairs[j:j+16]]
  add(k,listing(h,lines),list(answers[k][j:j+16]),list(range(j+1,j+17)))
batch('batch')
for what,names,vals in [('death',deaths,D),('birth',births[:15],B[:15]),('birth',births[15:],B[15:])]:
 add(what,listing(f'Give the {what} year for each person. Output only a numbered list with one four-digit year per line in order. No explanations.',names),vals)
batch('reverse');batch('dates')
for k in ['single','short','single_dates']:
 for i,(a,d,b,y) in enumerate(pairs):
  if answers[k][i]:
   p=f'Did {a} and {b} have overlapping lifetimes, even briefly? Answer only Y or N.'
   if k=='short':p=f'Did the lifetimes of {a} and {b} overlap? Answer only Y or N.'
   if k=='single_dates':p=f'{a} died in {d}. {b} was born in {y}. '+p
   add(k,p,[answers[k][i]],[i+1])
batch('before')
print(len(runs),sum(len(r['answers']) for r in runs))
json.dump(dict(model='accounts/fireworks/models/deepseek-v4p1-flash',provider='Fireworks AI Playground, Chat',date='2026-12-17',temperature=0,reasoning_effort='none',notes='Fresh chat per record. Answers normalized in prompt order, removing list numbering and whitespace. Pair IDs refer to the CSV. The first person was always born earlier. Nonzero margins only. Short and single_dates were exploratory follow-ups chosen after the initial trials. No training corpus audit.',chats=runs),open(ROOT / 'DeepSeek-prompts.json','w'),indent=2)
