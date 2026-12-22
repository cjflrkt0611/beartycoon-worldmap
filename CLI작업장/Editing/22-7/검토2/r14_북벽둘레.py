from 공통 import *
g=np.load(TMP/'바람_땅.npz'); H0,H1,D=g['H0'],g['H1'],g['D']; X0,Z0=int(g['x0']),int(g['z0']); q=np.load(WS/'Editing/22-7/끝난칸.npy'); dn=np.zeros(D.shape,bool); dn[q[:,1]-Z0,q[:,0]-X0]=True
d=ndi.distance_transform_edt(~dn); m=D&~dn&(d<=30); s=np.zeros(D.shape,bool); s[1500-Z0:1690-Z0,4787-X0:5277-X0]=True; m&=s; e=(H1-H0)[m]; print('확정 북벽 열 안 변경',int((D&dn).sum()),'북벽 30칸 안 새로 바뀐 열',int(m.sum()),'그중 얕은(1~4) 하강',int(((e<0)&(e>=-4)).sum()),'5칸↑ 하강',int((e<-4).sum()),'상승',int((e>0).sum()))
f=m&((H1-H0)<-4); z,x=np.nonzero(f); print('5칸↑ 하강 범위',(x.min()+X0,x.max()+X0,z.min()+Z0,z.max()+Z0) if len(x) else '-'); lb,k=ndi.label(ndi.binary_dilation(f,iterations=2)); sz=np.bincount((lb*f).ravel()); sz[0]=0
print([(int(sz[j]),)+(lambda p:(int(p[1]+X0),int(H1[tuple(p)]+1),int(p[0]+Z0)))(np.argwhere(f&(lb==j))[sz[j]//2]) for j in np.argsort(sz)[::-1][:8] if sz[j]])
