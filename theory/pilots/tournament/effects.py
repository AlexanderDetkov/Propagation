from analyze import *
F=[r for r in H if r['depth'] and r['finish']=='stop']
def within(g):
 """slopes of tokens on depth and steps after removing each family's mean"""
 by=collections.defaultdict(list)
 for r in g:by[r['family']].append(r)
 X=[];y=[]
 for v in by.values():
  m=[st.mean(r[k] for r in v) for k in('depth','steps','reasoning')]
  for r in v:X.append([r['depth']-m[0],r['steps']-m[1]]);y.append(r['reasoning']-m[2])
 return ols(X,y)[0][1:]
b=within(F);print('within family, joint: tokens per extra depth %.0f, per extra step %.0f'%tuple(b),'95% depth',[round(x) for x in ci(F,lambda g:within(g)[0],600)],'steps',[round(x) for x in ci(F,lambda g:within(g)[1],600)])
tok={(r['family'],r['label']):r['reasoning'] for r in H}
for a,b in(('4n','inf'),('4w','inf'),('1','inf'),('inf','und')):
 d=[tok[f,b]-tok[f,a] for f in range(48)];print(a,'->',b,'median diff',st.median(d),'higher in',sum(x>0 for x in d),'/48')
d=[r for r in D if r['label'] not in('0','und')]
for z in('upset','equal','favourite'):
 g=[r for r in d if r['stratum']==z];print('direct, derived answers',z,round(st.mean(r['ok'] for r in g),3),[round(x,2) for x in ci(g)],len(g))
print('direct derived overall',round(st.mean(r['ok'] for r in d),3),[round(x,3) for x in ci(d)],len(d),'| high entailed',sum(r['ok'] for r in H if r['label']!='und'),sum(r['label']!='und' for r in H))
print('direct: depth 1 minus depth 4, paired by family',round(st.mean(r['ok'] for r in D if r['label']=='1')-st.mean(r['ok'] for r in D if r['label'] in('4n','4w')),3),[round(x,2) for x in ci([r for r in D if r['label'] in('1','4n','4w')],lambda g:st.mean(r['ok'] for r in g if r['label']=='1')-st.mean(r['ok'] for r in g if r['label']!='1'))])
