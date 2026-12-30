"""All offline. Each interval resamples the 120 matched prompt families."""
from client import read,MODEL,ROOT
from study import build,makeprompts,pipeline,combine
from steps import buildsteps
from context import build as fullquestions,join
from verify import verify
from matched import matched,finish
import csv,json,re
import numpy as np
from collections import Counter
from itertools import combinations
from study import candidates

def write(file,rows):
    with (ROOT/file).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def num(pair):return sorted(map(int,pair.split(',')))
def main():
    Q=read('worlds.jsonl')
    verify(Q)
    assert json.loads(json.dumps(list(build())))==Q
    assert makeprompts(Q)==read('prompts.jsonl')
    assert list(buildsteps(Q))==read('steps.jsonl')
    assert list(fullquestions(Q))==read('full.jsonl')
    assert matched(Q)==read('matched.jsonl')
    jobs=sum([read(f+'.jsonl')for f in ('prompts','extra','steps','full','full-extra','matched','matched-extra')],[])
    results=sum([read(f+'.jsonl')for f in ('responses','steps-results','full-results','matched-results')],[])
    J={j['id']:j for j in jobs}
    A={r['id']:r['answer']for r in results}
    assert set(J)==set(A) and len(jobs)==len(J)==len(results)
    assert all(r['reasoning']==0 and r['model']==MODEL and r['finish']=='stop' for r in results)
    print('PASS',len(results),'scored completions;',sum(r['input_tokens']for r in results),'input tokens;',sum(r['output_tokens']for r in results),'output tokens')
    E,L=pipeline(Q,A)
    F,C=join(Q,A,read('prompts.jsonl')+E)
    assert E==read('extra.jsonl') and L==read('links.jsonl') and F==read('full-extra.jsonl') and C==read('full-links.jsonl')
    T,M=finish(Q,A)
    assert T==read('matched-extra.jsonl') and M==read('matched-links.jsonl')
    data=[]
    for w,l,c,m in zip(Q,L,C,M):
        z=w['id'];y=w['gold']
        h,j,ans=A[z+'-steps'].split(';')
        d=dict(id=z,family=w['family'],kind=w['kind'],question=J[z+'-direct']['prompt'],gold=y,
               correct_sets=json.dumps(w['sets']),direct=int(A[z+'-direct']),rule=int(A[z+'-rule']),
               steps=int(ans),oracle=int(A[z+'-oracle']),steps_pairs=A[z+'-steps'],
               steps_exact_sets=int([num(h),num(j)]==w['sets']),steps_either_order=int(sorted([num(h),num(j)])==sorted(w['sets'])))
        for label,b in [('full',c),('split',l),('matched',m)]:
            state=b['state']
            d[label]=int(A[b['source']])if b['source'] else ''
            if b['source']:assert J[b['source']]['prompt']==combine(w,state)
            d[label+'_sets']=json.dumps(state)
            d[label+'_right_sets']=sum(s==t for s,t in zip(state,w['sets']))
            d[label+'_common']=json.dumps(b['intersection'])
            d[label+'_symbolic_ok']=int(b['intersection']==[y])
            d[label+'_final_id']=b['source'] or ''
        for k in ('direct','rule','steps','oracle','full','split','matched'):d[k+'_ok']=int(d[k]==y)
        data.append(d)
    write('Geometry-trials.csv',data)
    rng=np.random.default_rng(9)
    W=rng.multinomial(120,np.full(120,1/120),size=10000)/120
    def stats(x):
        v=np.array(x).reshape(120,-1).mean(1)
        return dict(accuracy_pct=float(v.mean()*100),lower_pct=float(np.quantile(W@v,.025)*100),upper_pct=float(np.quantile(W@v,.975)*100))
    rows=[]
    for k in ('direct','rule','steps','full','split','matched','oracle'):
        v=[r[k+'_ok']for r in data]
        row=dict(test=k,correct=sum(v),n=len(v),**stats(v),all_three_correct=int(np.prod(np.reshape(v,(-1,3)),axis=1).sum()),
             difference_difference=sum(r[k+'_ok']for r in data if r['kind']=='difference+difference'),
             sum_difference=sum(r[k+'_ok']for r in data if r['kind']=='sum+difference'),
             sum_sum=sum(r[k+'_ok']for r in data if r['kind']=='sum+sum'))
        rows.append(row);print(k,row['correct'],*[round(float(row[b]),1) for b in ['accuracy_pct','lower_pct','upper_pct']],row['all_three_correct'])
    for k in ('full','split','matched'):
        z=[r[k+'_right_sets'] for r in data]
        print(k,'correct sets',sum(z),'both correct',sum(v==2 for v in z),'1 common',sum(r[k]!='' for r in data),'common correct',sum(r[k+'_symbolic_ok']for r in data))
        for label,v in [('one_set',np.array(z)*.5),('both_sets',np.array(z)==2),('symbolic',[r[k+'_symbolic_ok']for r in data])]:
            n=720 if label=='one_set' else 360
            rows.append(dict(test=k+'_'+label,correct=int(round(np.mean(v)*n)),n=n,**stats(v)))
    print('Five-number output, both sets correct:',sum(r['steps_exact_sets']for r in data),'in either order:',sum(r['steps_either_order']for r in data),'both plus final:',sum(r['steps_exact_sets']*r['steps_ok']for r in data))
    print('direct VS rule correctness:',Counter((r['direct_ok'],r['rule_ok'])for r in data))
    print('Subquestion gain when routing:',stats([(r['matched_right_sets']-r['full_right_sets'])/2 for r in data]))
    print('Pipeline gain when routing:',stats([r['matched_ok']-r['full_ok']for r in data]))
    write('summary.csv',rows)
    print('Direct answer consistent with n of the two branches:',Counter(sum(d['direct'] in s for s in w['sets']) for d,w in zip(data,Q)))
    counts=Counter()
    for w,link in zip(Q,C):
        options=[candidates(a,b)for a,b in combinations(w['gaps'],2)]
        for i,p in enumerate(link['state']):
            counts['correct' if p==w['sets'][i] else 'other branch' if p==w['sets'][1-i] else 'cross' if p in options else 'no input pair']+=1
    print('Full context set accuracy diagnostic:',counts)
    print('FIRST TRIPLE',[(d['gold'],d['direct'],d['rule'],d['steps'],d['full'],d['matched'],d['oracle'])for d in data[:3]])
if __name__=='__main__':main()
