import run,measured
original=run.generate
def reverse_queries(w):
 out={}
 for k,r in original(w).items():
  if r['gap']!=24:continue
  a,b=r['first'],r['second']
  r['first'],r['second']=b,a
  r['gold']='N' if r['gold']=='Y' else 'Y'
  r['prompt']=r['prompt'].replace(f'Did {a} happen before {b}?',f'Did {b} happen before {a}?')
  out[k]=r
 return out
if __name__=='__main__':
 run.generate=reverse_queries
 run.ask=measured.ask
 run.main('high',20,14,tag='_flip')
