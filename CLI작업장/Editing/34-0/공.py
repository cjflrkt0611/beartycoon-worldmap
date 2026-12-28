import sys,os; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path[:0]=[os.path.join(H,'../33-0'),os.path.join(H,'../32-0')]
import 도구; from 도구 import *; from pathlib import Path; 도구.PV=PV=Path('../../Preview/34-0')
def put(V,O,fs,key='a'):
    """목록을 메모리에만 얹음"""
    for f in fs:
        d=np.load(f if f.endswith('.npz') else f'합_{f}.npz',allow_pickle=True); K=np.asarray(ids(d['keys'])); c=d['c']-np.array(O); H,Z,X=V.shape; ok=((c>=0)&(c<[X,H,Z])).all(1); V[c[ok,1],c[ok,2],c[ok,0]]=K[d[key][ok]]
    return V
