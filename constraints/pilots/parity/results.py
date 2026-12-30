"""Score the experiment. Run locally without an API key. Requires numpy."""
from run import ROOT, read, MODEL
from make import verify, build, settings, N, LENGTHS
from collections import Counter
import csv
import numpy as np

STUDIES=['Strict order','Parity']
SET=list(settings)
def write(name,rows):
    with (ROOT/name).open('w',newline='') as file:
        out=csv.DictWriter(file, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def variance(x):
    # Last three axes are constraint, setting, depth.
    b=x.mean(-2).var(-2)
    w=x.var(-2).mean(-2)
    return b,w

def main():
    data=read(ROOT/'prompts.jsonl')
    verify(data)
    assert data==list(build())
    predictions=read(ROOT/'responses.jsonl')
    resp={v['id']:v for v in predictions}
    assert len(data)==len(resp)==len(predictions)
    assert all(v['answer'] in ('Y','N') and v['model']==MODEL and v['reasoning_tokens']==0 and v['finish']=='stop' for v in predictions)
    print('PASS model and response checks.',len(data),'completions,',sum(x['prompt_tokens'] for x in predictions),'input tokens')
    items=[dict(x,**{k:v for k,v in resp[x['id']].items()if k!='id'},correct=int(resp[x['id']]['answer']==x['gold'])) for x in data]
    for item in items:
        if item['constraint'] == 'Order':
            item['constraint'] = 'Strict order'
    write('Order-parity-trials.csv',items)
    tensor=np.full((N,2,5,5,2),np.nan)
    for x in items:
        tensor[x['family'],STUDIES.index(x['constraint']),SET.index(x['setting']),LENGTHS.index(x['L']),x['query']]=x['correct']
    assert np.isfinite(tensor).all()
    by_length=tensor.mean(-1)
    X=np.concatenate((by_length[...,:3],by_length[...,3:].mean(-1,keepdims=True)),axis=-1)
    rng=np.random.default_rng(62)
    weights=rng.multinomial(N,np.full(N,1/N),size=10000)/N
    means=X.mean(0)
    resampled=(weights@X.reshape(N,-1)).reshape(-1,2,5,4)
    print('Accuracy by depth, %')
    print(np.round(means*100,2))
    print('Mean over settings:',means.mean(1)*100)
    print('Mean by length:',by_length.mean((0,2))*100)
    print('Both complement questions right:',tensor.prod(-1).mean((0,2))*100)
    for c in STUDIES:
        for d in range(4):
            y=[x for x in items if x['constraint']==c and x['depth']==d]
            print(c,d,'N answers',sum(v['answer']=='N'for v in y),'of',len(y),'mean tokens',round(np.mean([v['prompt_tokens']for v in y]),2))
    rows=[]
    for name,axis in [('depth',range(4)),('L',LENGTHS)]:
        for value in axis:
            for c in STUDIES:
                for t in SET+['All']:
                    y=[x for x in items if x['constraint']==c and x[name]==value and t in (x['setting'],'All')]
                    rows.append(dict(group_by=name,value=value,constraint=c,setting=t,
                      n=len(y),correct=sum(x['correct']for x in y),accuracy=sum(x['correct']for x in y)/len(y),
                      n_yes=sum(x['answer']=='Y'for x in y),n_correct_yes=sum(x['correct'] for x in y if x['gold']=='Y')))
    write('accuracy.csv',rows)
    b,w=variance(means*100)
    bb,ww=variance(resampled*100)
    gap=100*(means[0]-means[1]).mean(0)
    bgap=100*(resampled[:,0]-resampled[:,1]).mean(1)
    def row(d,ix):
        nb,nw=b[ix].mean(),w[ix].mean()
        samples=(bb[:,ix]-ww[:,ix]).mean(axis=1)
        q=np.quantile(samples,[.025,.975])
        g=np.quantile(bgap[:,ix].mean(axis=1),[.025,.975])
        return dict(depth=d,between=nb,within=nw,ratio=nb/nw,difference=nb-nw,difference_low=q[0],difference_high=q[1],
                    gap_pp=gap[ix].mean(),gap_low=g[0],gap_high=g[1])
    stats=[row(str(d),[d]) for d in range(4)]+[row('1-3',[1,2,3])]
    write('variance.csv',stats)
    for line in stats:
        print(line['depth'],*[k+'='+str(round(float(v),3)) for k,v in line.items() if k!='depth'])
    # Sensitivity to the depth-0 starting point, on the scale introduced in the design.
    relative=(means-.5)/(means[...,:1]-.5)
    print('Normalized (cell by cell then averaged):',relative.mean(1))
    rb,rw=variance(relative)
    print('Ratio normalized:',rb[1:].mean()/rw[1:].mean())
    print('Mean gaps by setting, d 1-3:',100*(means[0,:,1:]-means[1,:,1:]).mean(-1))
    print('Omit d1, d2-3 only:',b[2:].mean()/w[2:].mean())
if __name__=='__main__': main()
