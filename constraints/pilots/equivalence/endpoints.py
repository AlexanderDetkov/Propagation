from control import *
def ends(i):
 for r in [list(generate(i))[5],list(control(i))[-1]]:
  assert r['depth']==5
  p=r['path_pos'];a,b=p[0]+1,p[-1]+1
  L=r['prompt'].splitlines();L[a],L[b]=L[b],L[a]
  yield dict(r,mode='endpoints' if r['mode']=='forward' else 'path_reverse',prompt='\n'.join(L),path_pos=[p[-1]]+p[1:-1]+[p[0]])
if __name__=='__main__':main(sys.argv[1],80,8,gen=ends,tag='-ends')
