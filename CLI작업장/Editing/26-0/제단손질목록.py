"""정본(=제단4) → 제단5 목록"""
from 공통 import *
b=BOX['신전']; A=C.load_box(Path(L.AR),*b); a,V=load('제단4')[0],load('제단5')[0]; assert (A==a).all(),'정본이 제단4와 다름'
y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); n=len(y); np.savez_compressed(ED/'26-0_하늘제단손질.npz',c=np.c_[x+b[0],y+b[4],z+b[2]].astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[k] for k in u])); print('목록',n)
