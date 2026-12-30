from control import *
lists=load('lists')
def guided(t):
 x=base[t]
 p=x['prompt'].split(' Answer only')[0]+'\nBefore answering, list all 64 event IDs in chronological order, starting with the unique event with no predecessor. Write only the space-separated IDs on the first line. On the second line write only Y or N.'
 z=ask(p,'none',384)
 a=z.pop('answer')
 m=re.search(r'\b([YN])\b[.!]?\s*$',a.strip())
 return dict(t=t,prompt=p,output=a,order=re.findall(r'E\d\d',a),answer=m.group(1) if m else '',**z)
def only(t):
 p='These 64 events occurred in a strict total order. Timeline, earliest to latest:\n'+' '.join(lists[t[:2]+'-0']['order'])+'\nDid '+base[t]['prompt'].split('\nDid ')[1]
 return dict(t=t,prompt=p,**ask(p,'none',6))
if __name__=='__main__':
 run('guided',list(base),guided,14)
 run('only',list(base),only,14)
