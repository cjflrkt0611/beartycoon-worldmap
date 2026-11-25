import sys, os; sys.path.insert(0, sys.argv[1]); import blk, numpy as np
from collections import Counter
S=sys.argv[1]; a_,b_=sys.argv[2],sys.argv[3]; X1,Y1,Z1,X2,Y2,Z2=map(int,sys.argv[4:10])
a=blk.box(os.path.join(S,a_,'r.6.6.mca'),X1,Y1,Z1,X2,Y2,Z2); b=blk.box(os.path.join(S,b_,'r.6.6.mca'),X1,Y1,Z1,X2,Y2,Z2)
d=a!=b; print('diff', int(d.sum()))
if d.any():
    ys,zs,xs=np.nonzero(d); print('range x',xs.min()+X1,xs.max()+X1,'y',ys.min()+Y1,ys.max()+Y1,'z',zs.min()+Z1,zs.max()+Z1)
    print(Counter((blk.name(a[y,z,x]).split('[')[0],blk.name(b[y,z,x]).split('[')[0]) for y,z,x in zip(ys,zs,xs)).most_common(8))
