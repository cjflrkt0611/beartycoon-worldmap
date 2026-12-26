from 공통 import *
A=C.load_box(Path(L.AR),*BOX['쌍둥이']); a,b=load('두산오름')[0],load('두산손질')[0]; print('정본=두산오름 다른 칸',int((A!=a).sum())); assert (A==a).all(); y,z,x=np.nonzero(b!=A); u,i=np.unique(np.r_[A[y,z,x],b[y,z,x]],return_inverse=True); n=len(y)
np.savez_compressed(ED/'26-0_쌍둥이손질.npz',c=np.c_[x+1440,y-40,z+3440].astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[k] for k in u])); print(n, (x.min()+1440,x.max()+1440,z.min()+3440,z.max()+3440))
