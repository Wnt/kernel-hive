"""findptr.py RUNDIR : from q1..q4.bin and mousepos, the 16.16 x,y pairs that follow the pointer -> ptr.addr (candidates, one per line)"""
import sys,os
import numpy as np
os.chdir(sys.argv[1]); a=int(open('mousepos').read().split()[0],16)
M=[np.fromfile(f'q{i}.bin',dtype=np.uint8) for i in (1,2,3,4)]
P=[(int.from_bytes(m[a:a+2],'big'),int.from_bytes(m[a+2:a+4],'big')) for m in M]; print(P); assert len(set(P))==4
A=[m.view('>i4').astype('i8')>>16 for m in M]; ok=np.ones(len(A[0])-1,bool)
for x,p in zip(A,P): ok&=(x[:-1]==p[0]+1)&(x[1:]==p[1]+1)
c=[int(i)*4 for i in np.nonzero(ok)[0]]; print([hex(i) for i in c]); open('ptr.addr','w').write('\n'.join(map(hex,c))+'\n')
