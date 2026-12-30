from ask import *
def facts(t):
 return base[t]['prompt'].split('random order.\n')[1].split('\nDid')[0]
def trueorder(t):
 pairs=re.findall(r'(E\d+) < (E\d+)',facts(t))
 m=dict(pairs);order=list(set(m)-set(m.values()))
 for _ in range(63):order.append(m[order[-1]])
 assert len(set(order))==64
 return order
def build(t):
 sofar=[]; calls=[]
 for i in range(8):
  p='The 64 events form a single timeline. X < Y means X occurred immediately before Y. The links are shuffled.\n'+facts(t)+'\n'
  if i==0:p+='Start at the unique event with no predecessor. List the first 8 events in chronological order.'
  else:p+='Timeline so far, earliest first:\n'+' '.join(sofar)+f'\nContinue with the next 8 events in chronological order, starting with the immediate successor of {sofar[-1]}.'
  p+=' Output only 8 event IDs separated by spaces. No explanation.'
  r=ask(p,'none',64);calls.append(dict(prompt=p,**r))
  ids=re.findall(r'E\d\d',r['answer'])
  if not ids:break
  sofar+=ids[:8]
 return dict(t=t,order=sofar,calls=calls)
def present(t,order):
 p=base[t]['prompt'].split('\nDid')[0]+'\nA proposed timeline, earliest to latest:\n'+' '.join(order)+'\nDid '+base[t]['prompt'].split('\nDid ')[1]
 return dict(t=t,prompt=p,**ask(p,'none',6))
if __name__=='__main__':
 run('lists',[f'{i:02d}-0' for i in range(1,33)],build,12)
 orders={r['t'][:2]:r['order'] for r in map(json.loads,open(root/'lists.jsonl'))}
 print('perfect orders',sum(o==trueorder(w+'-0') for w,o in orders.items()),'of',len(orders),flush=True)
 run('replay',list(base),lambda t:present(t,orders[t[:2]]),12)
