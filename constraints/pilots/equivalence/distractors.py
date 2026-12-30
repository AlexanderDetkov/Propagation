from endpoints import *
def background(i):
 F=list(generate(i))
 x=F[5];p=x['path_pos']
 for j,label in [(17,'other_reverse'),(11,'other_random')]:
  q=F[j]['prompt'].splitlines()
  for k in p:q[k+1]=x['prompt'].splitlines()[k+1]
  yield dict(x,mode=label,prompt='\n'.join(q))
if __name__=='__main__':main(sys.argv[1],80,8,gen=background,tag='-background')
