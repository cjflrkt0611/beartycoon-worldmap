from 도구 import *
x0,x1,z0,z1=1320,1500,2680,2860; V=rdw(x0,x1,z0,z1,-40,60); O=(x0,-40,z0); np.savez_compressed('_숲마을.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]),o=np.array(O))
topmap(V,O,'_숲위.png',5,20); W=V.copy(); W[TT['tree'][W]]=AIR; topmap(W,O,'_숲밑.png',5,20)
h=hmap(V,O); print(h[::12,::12])
