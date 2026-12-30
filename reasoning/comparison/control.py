from replay import *
def load(name):
 return {r['t']:r for r in map(json.loads,open(root/(name+'.jsonl')))}
def single(t):
 p='The 64 events form a single timeline. X < Y means X occurred immediately before Y. The links are shuffled.\n'+facts(t)+'\nStart at the unique event with no predecessor. List all 64 events in chronological order. Output only 64 event IDs separated by spaces. No explanation.'
 r=ask(p,'none',384)
 return dict(t=t,order=re.findall(r'E\d\d',r['answer']),calls=[dict(prompt=p,**r)])
def main():
 lists=load('lists')
 run('single',sorted(lists),single,8)
 ids=[t for t in base if lists[t[:2]+'-0']['order']!=trueorder(t)]
 run('oracle',ids,lambda t:present(t,trueorder(t)),10)
if __name__=='__main__':main()
