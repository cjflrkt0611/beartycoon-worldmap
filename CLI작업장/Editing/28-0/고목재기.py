"""고목: 줄기·가지·잎 칸과 크기(읽기만)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from collections import Counter
x0,x1,z0,z1=640,1360,2520,3180; V=C.load_box(Path(L.AR),x0,x1,z0,z1,-64,319); NM=np.array(io.REG.names+['?']); T=C.tables()
np.savez_compressed('지금_고목.npz',v=np.unique(V,return_inverse=True)[1].reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in np.unique(V)]))
N=NM[V]; wood=np.char.endswith(N,'_wood')|np.char.endswith(N,'_log'); leaf=np.char.endswith(N,'_leaves')
print('나무',Counter(N[wood]).most_common(8)); print('잎',Counter(N[leaf]).most_common(10))
lab,n=ndi.label(ndi.binary_dilation(wood&np.isin(N,['dark_oak_wood','dark_oak_log','oak_wood','oak_log','spruce_wood','spruce_log','stripped_dark_oak_wood','mangrove_roots','mangrove_wood']),np.ones((3,3,3)))); c=np.bincount(lab.ravel()); c[0]=0; 
for k in np.argsort(c)[::-1][:3]:
    p=np.argwhere((lab==k)&wood); print('덩어리',len(p),'x',p[:,2].min()+x0,p[:,2].max()+x0,'z',p[:,1].min()+z0,p[:,1].max()+z0,'y',p[:,0].min()-64,p[:,0].max()-64)
k=c.argmax(); W=(lab==k)&wood; np.save('_고목줄기.npy',np.packbits(W))
for y in range(-20,200,12):
    s=W[y+64]; l=leaf[y+64]; q=np.argwhere(s); print(y,'줄기칸',int(s.sum()),'가운데',(None if not len(q) else (int(np.median(q[:,1]))+x0,int(np.median(q[:,0]))+z0)),'잎',int(l.sum()), '잎범위' ,None if not l.any() else (np.argwhere(l)[:,1].min()+x0,np.argwhere(l)[:,1].max()+x0,np.argwhere(l)[:,0].min()+z0,np.argwhere(l)[:,0].max()+z0))
