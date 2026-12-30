from run import *
def control(i):
 for r in generate(i):
  d=r['depth']
  if r['mode']!='forward' or d<3:continue
  pos=r['path_pos']
  text=r['prompt'].splitlines()
  rev=pos[1:-1][::-1]
  t=text.copy()
  for j,k in zip(pos[1:-1],rev):t[j+1]=text[k+1]
  yield dict(r,mode='interior',prompt='\n'.join(t),path_pos=[pos[0]]+rev+[pos[-1]])
if __name__=='__main__':main(sys.argv[1],80,7,gen=control,tag='-inner')
