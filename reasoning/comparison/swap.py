from replay import *
def new(t):
 x=base[t]; seq=trueorder(t)
 a,b=sorted([seq.index(x[k]) for k in ('first','second')])
 assert b-a==32
 radius=min(6,a,63-b)
 left,right=seq[a-radius:a+radius+1],seq[b-radius:b+radius+1]
 o=seq[:a-radius]+right+seq[a+radius+1:b-radius]+left+seq[b+radius+1:]
 assert len(set(o))==64 and len(o)==64 and radius>=1
 assert abs(o.index(x['first'])-o.index(x['second']))==32
 assert (o.index(x['first'])<o.index(x['second']))==(x['gold']=='N')
 old=facts(t).splitlines()
 links=[f'{p} < {q}' for p,q in zip(o,o[1:])]
 new_edges=[line for line in links if line not in old]
 rng=random.Random('swap'+t);rng.shuffle(new_edges)
 edits=len(new_edges)
 changed=[line if line in links else new_edges.pop() for line in old]
 assert edits in [3,4] and set(changed)==set(links)
 assert all(all(id not in line for id in [x['first'],x['second']]) for line in set(changed)^set(old))
 prompt=x['prompt'].replace(facts(t),'\n'.join(changed))
 return prompt,radius,edits
def task(item):
 t,eff=item.split('/')
 p,r,e=new(t)
 return dict(t=item,prompt=p,radius=r,edits=e,**ask(p,eff,4096 if eff=='high' else 6))
if __name__=='__main__':
 ids=[t+'/'+m for t in base if t.endswith('-5') for m in ['none','high']]
 run('swap',ids,task,10)
