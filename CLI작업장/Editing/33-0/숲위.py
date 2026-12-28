from 도구 import *; b=(1300,1500,2670,2850,-45,90); V=rdw(*b); O=(b[0],b[4],b[2]); np.save('_숲마을V.npy',V.astype(np.int32)); 
N=TT['tree'][V]; W=V.copy(); W[np.char.endswith(names(V),'_leaves')]=AIR; topmap(W,O,'_숲위.png',7,20)
n=names(V); w=np.char.startswith(n,'water'); G=hmap(V,O); T=np.where(w.any(0),V.shape[0]-1-np.argmax(w[::-1],0)+O[1],-99); lb,k=ND.label(w.any(0),np.ones((3,3))); sz=np.bincount(lb.ravel())
for i in range(1,k+1):
    if sz[i]>15: q=lb==i; z,x=np.nonzero(q); print(i,sz[i],'x',x.min()+b[0],x.max()+b[0],'z',z.min()+b[2],z.max()+b[2],'y',T[q].min(),T[q].max(),'가운데',int(np.median(T[q])))
print('땅 높이(16칸 간격)'); print('      '+' '.join(f'{x:>4}' for x in range(1310,1500,12)))
for z in range(2680,2850,10): print(z,' '.join(f'{int(G[z-b[2],x-b[0]]):>4}' for x in range(1310,1500,12)))
