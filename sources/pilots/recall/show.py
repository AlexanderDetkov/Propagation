import json,re,os,unicodedata
from collections import defaultdict
from labels import label
H=os.path.dirname(os.path.abspath(__file__));n=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',s or '').lower().replace('the lord of the rings','').replace('aluminium','aluminum').replace('sulphur','sulfur')).strip()
def ok(x):
    a,g=n(x['a']),n(x['gold'])
    if x['kind']!='next' :return a==g
    if x['set']=='presidents':return a.split()[-1:]==g.split()[-1:] and (len(set(a.split())&set(g.split()))>1 or 'adams' not in g and 'bush' not in g and 'roosevelt' not in g and 'harrison' not in g and 'johnson' not in g)
    return a.removeprefix('the ')==g.removeprefix('the ')
T={}
for m in('deepseek','kimi','hy4'):
    d=defaultdict(list);miss=defaultdict(list)
    for x in json.load(open(f'{H}/recall-{m}.json')):
        d[x['kind'],x['set'],x['k']].append(ok(x))
        if x['k']==0 and not ok(x) and x['kind']!='same group':miss[x['kind'],x['set']].append((x['gold'],x['a']))
    T[m]=(d,miss)
p=lambda v:'%3.0f'%(100*sum(v)/len(v))
print('KNOWS THE SINGLE FACTS (%)        deepseek kimi hy4')
for key in [k for k in T['deepseek'][0] if k[0] in('position','next','label')]:print('  %-9s %-11s n=%-3d'%(key[0],key[1],len(T['deepseek'][0][key])),*[p(T[m][0][key]) for m in T],'| kimi misses',T['kimi'][1][key[:2]][:4])
print('FROM MEMORY ONLY, two options')
for kind,sets in(('same group',('continents','cities','animals')),('order',('births','presidents','films','elements')),('counting',('presidents','elements','films','states'))):
    for s in sets:
        for m in T:print('  %-12s %-11s %-9s'%(label(kind),s,m),'  '.join(f'{k}:'+p(T[m][0][kind,s,k]) for k in((0,) if kind=='same group' else (1,2,3,4,5,7))))
