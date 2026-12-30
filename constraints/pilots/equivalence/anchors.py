from distractors import *
def anchors(i):
 r=list(generate(i))[5]
 base=r['prompt'].splitlines();edge={line.split(' = ')[1]:j for j,line in enumerate(base[1:-1],1)}
 for variant,mode in enumerate(['fixed_digits_reverse','fixed_digits_random']):
  L=base.copy()
  for value in '1234':
   if value==r['gold']:continue
   j=edge[value];indices=[]
   for _ in range(5):
    j=edge[base[j][0]];indices.append(j)
   assert indices==sorted(indices)
   seq=indices[::-1] if variant==0 else random.Random(f'fixed-{i}-{value}').sample(indices,5)
   for j,k in zip(indices,seq):L[j]=base[k]
  yield dict(r,mode=mode,prompt='\n'.join(L))
if __name__=='__main__':main(sys.argv[1],80,8,gen=anchors,tag='-anchors')
