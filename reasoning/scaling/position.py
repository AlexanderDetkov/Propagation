import run,measured,re,sys
original=run.generate
def shifted(w,tail):
 n=512
 k=(w,n,24)
 r=original(w)[k]
 lines=r['prompt'].splitlines()
 edges=[s.split(' < ') for s in lines[1:-1]]
 links=dict(edges)
 ids=list(set(links)-set(links.values()))
 for i in range(511):ids.append(links[ids[-1]])
 a,b=sorted([r['first'],r['second']],key=ids.index)
 left=ids.index(a)
 shift=511-tail-24-left
 new=ids[-shift:]+ids[:-shift]
 assert new.index(b)==511-tail and new.index(a)==511-tail-24
 changed=next((i for i,(v,u) in enumerate(edges) if u==new[0]))
 edges[changed]=[ids[-1],ids[0]]
 lines[-1]=f'Did {b} happen before {a}? Answer only Y or N.'
 r.update(first=b,second=a,gold='N',tail=tail,prompt='\n'.join([lines[0]]+[' < '.join(e) for e in edges]+[lines[-1]]))
 return {k:r}
if __name__=='__main__':
 tail=int(sys.argv[1])
 run.generate=lambda w:shifted(w,tail)
 run.ask=measured.ask
 run.main('high',20,10,tag='_tail'+str(tail))
