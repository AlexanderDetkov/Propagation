"""Real 'a comes before b' links from Wikidata -> links.json.   CONTACT=you@example.com python3 fetch.py"""
import json,os,time,urllib.parse,urllib.request,urllib.error
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
UA=f"OrderLinks/1.0 (mailto:{os.environ['CONTACT']}) python-urllib"
S="?a wikibase:sitelinks ?s. ?b wikibase:sitelinks ?t. "
YEARS=" OPTIONAL{?a wdt:P569 ?x} OPTIONAL{?b wdt:P569 ?y}"
Q=dict(
 teachers="{?b wdt:P1066 ?a} UNION {?b wdt:P184 ?a} UNION {?a wdt:P802 ?b} UNION {?a wdt:P185 ?b}. "+S+"FILTER(?s>25 && ?t>25)"+YEARS,
 rivers="?b wdt:P403 ?a. ?a wdt:P31 wd:Q4022. ?b wdt:P31 wd:Q4022. "+S+"FILTER(?s>12 && ?t>12)",
 owners="{?b wdt:P749 ?a} UNION {?b wdt:P127 ?a} UNION {?a wdt:P355 ?b}. "+S+"FILTER(?s>15 && ?t>15) FILTER NOT EXISTS{?a wdt:P31 wd:Q5} FILTER NOT EXISTS{?a wdt:P31 wd:Q6256}",
 spinoffs="?a wdt:P2512 ?b. "+S+"FILTER(?s>4 && ?t>4)",
 software="?b wdt:P144 ?a. ?b wdt:P31/wdt:P279* wd:Q7397. "+S+"FILTER(?s>5 && ?t>5)",
 places="?b wdt:P131 ?a. "+S+"FILTER(?s>90 && ?t>90)")
def get(z):
    n,w=z;q='SELECT DISTINCT ?a ?b ?aLabel ?bLabel ?s ?t ?x ?y WHERE { '+w+' SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } } LIMIT 12000'
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(q),headers={'User-Agent':UA,'Accept':'application/sparql-results+json'}),timeout=62))['results']['bindings']
    except urllib.error.HTTPError as e:return n,f'{e.code} '+e.read().decode(errors='replace')[:160]
    except Exception as e:return n,repr(e)[:120]
    v=lambda x,k:x[k]['value'] if k in x else None;yr=lambda d:None if not d or not d.lstrip('-')[:4].isdigit() else (-1 if d[0]=='-' else 1)*int(d.lstrip('-')[:4])
    return n,[dict(i=v(x,'a').split('/')[-1],j=v(x,'b').split('/')[-1],a=v(x,'aLabel'),b=v(x,'bLabel'),s=int(v(x,'s')),t=int(v(x,'t')),x=yr(v(x,'x')),y=yr(v(x,'y'))) for x in r]
import sys;Q={k:Q[k] for k in sys.argv[1:] or Q}
with ThreadPoolExecutor(2) as p:R=dict(p.map(get,Q.items()))       # two at a time, to be polite
json.dump({k:v for k,v in R.items() if isinstance(v,list)},open('links.json','w'),ensure_ascii=False)
for n,v in R.items():
    if isinstance(v,str):print(n,'FAILED',v);continue
    E=defaultdict(set)
    for l in v:
        if l['a']!=l['b'] and not(l['a'][1:].isdigit() or l['b'][1:].isdigit()):E[l['a']].add(l['b'])
    c=defaultdict(int)
    for a in list(E):
        D={a:0};todo=[a]
        for z in todo:
            for m in E.get(z,()):
                if m not in D:D[m]=D[z]+1;todo.append(m)
        for d in D.values():c[d]+=1
    print(f'{n:9} links {sum(map(len,E.values())):5}  pairs at 1-6 facts',[c[k] for k in range(1,7)],[(l['a'],l['b']) for l in v[:3]])
