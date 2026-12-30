"""Regenerate the experiment A summaries from the included model responses."""
from run import ROOT, read, MODEL
from solver import bounds, parse, distance
from collections import Counter,defaultdict
from statistics import mean,median
import csv, re
import numpy as np

def save(name, rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)

def main():
    responses=[r for name in ('responses','short-responses','numeric-responses','positions-responses','minimal-responses')
               for r in read(ROOT/(name+'.jsonl'))]
    by={r['id']:r for r in responses}
    assert len(by)==len(responses)==len({r['request_id']for r in responses})==3794
    print('Unique completions',len(by),'prompt and completion tokens',
          sum(r['prompt_tokens']for r in responses),sum(r['completion_tokens']for r in responses))
    assert all(r['finish']=='stop' and r['reasoning_tokens']==0 and r['model']==MODEL for r in responses)
    all_rows=[]
    for filename in ('core','short','numeric','minimal-new','positions-new'):
        for item in read(ROOT/(filename+'.jsonl')):
            k=item['id']
            r=by[k]
            num=k.startswith('num-')
            assert re.fullmatch('[0-9]{2}' if num else '[YN]',r['answer'])
            lines=item['prompt'].splitlines()[1:-1]
            task=item['task']
            F=list(map(parse,lines))
            x,y=item['x'],item['y']
            lo,hi=bounds(F,x,y)
            assert distance(F,x,y)==item['L']
            assert (item['L']-1).bit_length()==item['depth']
            gold=('Y' if lo>0 else 'N') if task=='order' else (str(max(-lo,hi)) if num else
                        ('Y' if max(-lo,hi)<=item['threshold'] else 'N'))
            assert item['gold']==gold
            setting='position' if filename=='positions-new' else ('full' if len(lines)==18 else 'short')
            answer=r['answer']
            result=dict(id=k,setting=setting,format='number' if num else 'binary',task=task,
                        family=item['family'],L=item['L'],depth=item['depth'],arm=item['arm'],
                        edit_index=item['edit']+1,n_facts=len(lines),threshold=item['threshold'],
                        gold=gold,answer=answer,correct=int(answer==gold),
                        abs_error=abs(int(answer)-int(gold)) if num else '',
                        derived_binary_correct=int((int(answer)<=item['threshold'])==(int(gold)<=item['threshold'])) if num else '',
                        prompt_tokens=r['prompt_tokens'],completion_tokens=r['completion_tokens'],reasoning_tokens=r['reasoning_tokens'],
                        model=r['model'],prompt=item['prompt'])
            all_rows.append(result)
    assert len(all_rows)==len({r['id'] for r in all_rows})==len(by)
    save('DeepSeek-A-trials.csv',all_rows)
    print('All answers and reference labels verified.')
    main=[r for r in all_rows if r['setting']=='full' and r['format']=='binary']
    short=[r for r in all_rows if r['setting']=='short' and (r['format']=='number' or r['task']=='order')]
    assert len(main)==2304 and len(short)==1152
    print('Original N count in numerical conditions',sum(r['answer']=='N' for r in main if r['task']!='order'))
    boot=np.random.default_rng(400).integers(0,32,(10000,32))
    def summary(label,task,axis,x,rows):
        assert len({r['family'] for r in rows})==32
        fam=np.array([mean(r['correct'] for r in rows if r['family']==i) for i in range(32)])
        lo,hi=np.quantile(fam[boot].mean(1),[.025,.975])
        errors=[r['abs_error'] for r in rows if r['abs_error']!='']
        return dict(study=label,task=task,group_by=axis,value=x,n=len(rows),
                    n_correct=sum(r['correct'] for r in rows),accuracy=round(float(fam.mean()),6),
                    low95=round(float(lo),6),high95=round(float(hi),6),
                    n_yes=sum(r['answer']=='Y' for r in rows) if not errors else '',
                    median_abs_error=median(errors) if errors else '',
                    within_two=sum(e<=2 for e in errors) if errors else '',
                    n_correct_derived_binary=sum(r['derived_binary_correct'] for r in rows) if errors else '')
    stats=[]
    for label,rows in [('main',main),('relevant_only',short)]:
        for task in ('order','signed','bound'):
            for axis,values in [('depth',[1,2,3,4]),('L',[2,3,4,5,8,9])]:
                vals=[]
                for value in values:
                    block=[r for r in rows if r['task']==task and r[axis]==value]
                    stats.append(summary(label,task,axis,value,block))
                    vals.append((stats[-1]['n_correct'],stats[-1]['n'],stats[-1]['median_abs_error']))
                print(label,task,axis,vals)
    for task in ('order','signed','bound'):
        for setting in ('full','short'):
            for form in (('binary',) if task=='order' else ('binary','number')):
                rows=[r for r in all_rows if r['task']==task and r['setting']==setting and r['format']==form and
                                    r['L']==2 and r['arm'][1]=='0']
                assert len(rows)==64
                stats.append(summary(setting+'_'+form,task,'matched_L',2,rows))
                print(task,setting,form,stats[-1]['n_correct'],'implied',stats[-1]['n_correct_derived_binary'])
    save('DeepSeek-A-summary.csv',stats)
    pos=[]
    for item in read(ROOT/'positions.jsonl'):
        a=by[item['source']]['answer']
        b=by[item['reuse'] or item['id']]['answer']
        pos.append(dict(family=item['family'],position=item['edit']+1,original=a,edited=b,
                        paired_correct=int(a=='Y' and b=='N'),baseline_id=item['source'],edited_id=item['reuse'] or item['id']))
    save('position-pairs.csv',pos)
    for j in (1,5,9):print('position',j,Counter(r['original']+r['edited']for r in pos if r['position']==j))
    pairs=[]
    for d in range(1,5):
        for t in ('order','signed','bound'):
            rows=[r for r in main if r['depth']==d and r['task']==t and r['arm'][0]=='0']
            outcomes=Counter(r['answer']+by[r['id'][:-2]+'1'+r['arm'][1]]['answer'] for r in rows)
            pairs.append(dict(depth=d,task=t,n=len(rows),both_correct=outcomes['YN'],both_wrong=outcomes['NY'],
                              both_yes=outcomes['YY'],both_no=outcomes['NN']))
    save('paired.csv',pairs)
if __name__=='__main__': main()
