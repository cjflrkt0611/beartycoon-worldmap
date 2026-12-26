from 공통 import *; F0,F1,TG=sys.argv[1:4]
A=C.load_box(Path(L.AR),*BOX['쌍둥이']); a,b=load(F0)[0],load(F1)[0]; print('정본=앞 판 다른 칸',int((A!=a).sum())); assert (A==a).all(); y,z,x=np.nonzero(b!=A); u,i=np.unique(np.r_[A[y,z,x],b[y,z,x]],return_inverse=True); n=len(y)
np.savez_compressed(ED/f'{TG}.npz',c=np.c_[x+1440,y-40,z+3440].astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[k] for k in u])); print(n, (x.min()+1440,x.max()+1440,z.min()+3440,z.max()+3440))
