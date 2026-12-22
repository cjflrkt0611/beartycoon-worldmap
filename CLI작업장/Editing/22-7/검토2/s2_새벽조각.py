"""새벽녘: 마루에서 걸어서 떨어진 조각과 드러난 물의 밑 낙차."""
from 공통 import *
d=np.load(TMP/'새벽_합.npz'); H0,H1=d['H0'],d['H1']
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
def comp(H):
    n=H.size; ix=np.arange(n).reshape(H.shape); f,t=[],[]
    for a,b in ((np.s_[:-1,:],np.s_[1:,:]),(np.s_[:,:-1],np.s_[:,1:])): m=np.abs(H[a]-H[b])<=1; f.append(ix[a][m]); t.append(ix[b][m])
    f,t=np.concatenate(f),np.concatenate(t); return cc(coo_matrix((np.ones(len(f)),(f,t)),shape=(n,n)),directed=False)[1].reshape(H.shape)
C0,C1=comp(H0),comp(H1); big=lambda C,H:np.bincount(C[H>65]).argmax(); m0,m1=big(C0,H0),big(C1,H1); print('마루에서 이어진 열 전/후',int((C0==m0).sum()),int((C1==m1).sum()))
q=(C0==m0)&(C1!=m1)&(H1==H0)&(H0>60); L,k=ndi.label(q); sz=np.bincount(L.ravel()); sz[0]=0
for j in np.argsort(sz)[::-1][:10]:
    if sz[j]<10: break
    z,x=np.nonzero(L==j); r=ndi.binary_dilation(L==j,iterations=3)&(L!=j); print('조각',int(sz[j]),'열 가운데',(int(x.mean()+2400),int(H1[L==j].max()+1),int(z.mean()+2640)),'둘레 틈 바닥이 낮은 정도',np.percentile(H1[L==j].mean()-H1[r],[50,90]).round(1))
