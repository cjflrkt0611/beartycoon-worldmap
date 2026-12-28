import sys; sys.path.insert(0,'../../26-0'); from 공통 import *
BK=WS/'백업/15-1/31-0_뜬것_전/region'
def sh(d,x0,x1,z0,z1,y0,y1):
    V=C.load_box(d,x0,x1,z0,z1,y0,y1); K=np.array(io.REG.names)
    for y in range(y1-y0): print('y',y+y0); [print('  z',z0+z,' '.join(K[V[y,z]].tolist())) for z in range(z1-z0)]
sh(BK,1314,1317,2815,2827,-12,-9); print('--지금'); sh(Path(L.AR),1314,1317,2816,2818,-12,-9)
