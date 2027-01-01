import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
av=sys.argv[:]; from 놓기 import *
for a in av[1:]:
    x,z,st,r=map(int,a.split(',')); P=판(x-r-4,x+r+4,z-r-4,z+r+4,-60,70); print('\nx     '+' '.join(f'{i%1000:4d}' for i in range(x-r,x+r+1,st)))
    for k in range(z-r,z+r+1,st):
        o=[]
        for i in range(x-r,x+r+1,st):
            a_,j,l=P.ix(i,0,k); c=P.V[:,j,l]; f=np.nonzero(TT['fluid'][c])[0]; o.append(f"{P.h[j,l]+P.O[1]:3d}"+('~' if len(f) and f.max()>P.h[j,l] else 'T' if P.trunk[j,l] or P.leaf[j,l] else '#' if P.art[j,l] else ' '))
            if len(f) and f.max()>P.h[j,l]: W=int(f.max())+P.O[1]
        print(k,' '.join(o))
    print('수면',locals().get('W'))
