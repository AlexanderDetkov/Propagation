from sample import *
def task(idx):
 t,mode=idx.split('/')
 x=base[t];p=x['prompt'].split('Did ')[0]
 p+=f"Which of {x['first']} and {x['second']} happened earlier? Provide a proof certificate for the comparison of these two events. Write comparisons in the form E01 < E02, one per line, using the actual event IDs. Include intermediate conclusions and the conclusion comparing the two requested events. Omit the given facts. Output only the comparisons."
 if mode=='rule':p+=' Each line must follow by one application of transitivity to two given or earlier lines. End with the requested comparison.'
 z=ask(p,'high',4096);z.pop('trace',None)
 return dict(t=idx,prompt=p,**z)
if __name__=='__main__':
 ids=[t+'/'+m for t in base if base[t]['depth'] in (3,4) for m in ['open','rule']]
 run('cert',ids,task,12)
