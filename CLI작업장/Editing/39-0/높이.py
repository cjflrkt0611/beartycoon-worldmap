import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.']; from 공용 import *
x0,x1,z0,z1,s=map(int,sys.argv[1:6]); V=rdw(x0,x1,z0,z1,60,150); h=hmap(V,(x0,60,z0)); N=np.array(io.REG.names+['?']).astype(str); t=np.take_along_axis(V,(h-60)[None],0)[0]
print('      '+' '.join(f'{x%1000:3d}' for x in range(x0,x1,s)))
for z in range(z0,z1,s): print(z,' '.join(f'{h[z-z0,x-x0]:3d}'+('' if N[t[z-z0,x-x0]] in('grass_block','dirt','coarse_dirt') else '*') for x in range(x0,x1,s)))
