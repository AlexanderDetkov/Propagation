from guided import *
def indexed(t):
 return 'A proposed timeline, earliest to latest, with positions starting at 1:\n'+'\n'.join(f'{i+1}. {e}' for i,e in enumerate(lists[t[:2]+'-0']['order']))
def show(t):
 p=base[t]['prompt'].split('\nDid')[0]+'\n'+indexed(t)+'\nDid '+base[t]['prompt'].split('\nDid ')[1]
 return dict(t=t,prompt=p,**ask(p,'none',6))
def extract(t):
 x=base[t]
 p=indexed(t)+f"\nGive the position of {x['first']} and the position of {x['second']}, in that order. If absent use 0. Return only two integers separated by a space."
 z=ask(p,'none',12)
 return dict(t=t,prompt=p,**z)
def compare(t,ex):
 x=base[t]; a,b=x['first'],x['second']
 p=base[t]['prompt'].split('\nDid')[0]+'\n'+indexed(t)+f"\nPositions of {a} and {b} respectively (0 if absent): "+ex[t]['answer']+'\nDid '+x['prompt'].split('\nDid ')[1]
 return dict(t=t,prompt=p,**ask(p,'none',6))
if __name__=='__main__':
 run('indexed',list(base),show,16)
 run('extract',list(base),extract,16)
 ex=load('extract')
 run('compare',list(base),lambda t:compare(t,ex),16)
