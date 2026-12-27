import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
import numpy as np, collections; from 공통 import C,L,Path,io
BX=dict(서=(4320,4700,1760,2130),북서=(4580,4860,1335,1650),북동=(5270,5590,1335,1720),남동=(5265,5600,1930,2310),남=(4870,5270,2080,2410),가운데=(4670,5430,1520,2070))
if __name__=='__main__':
    n=sys.argv[1]; b=(*BX[n],100,300 if n=='가운데' else 230); V=C.load_box(Path(L.AR),*b); u,i=np.unique(V,return_inverse=True); np.savez_compressed(f'지금_{n}.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]),o=np.array((b[0],100,b[2])))
    c=np.bincount(V.ravel()); print(n,V.shape,{io.REG.names[i]:int(c[i]) for i in np.argsort(-c)[:45] if c[i]})
