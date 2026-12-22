"""다리(고원 사이 허공 위 인공 상판)에서 양쪽 고원 가운데까지 점프 1칸으로 걸어지는지 전/후."""
from 공통 import *
from PIL import Image
d=np.load(TMP/'바람_합.npz'); X0,Z0=int(d['x0']),int(d['z0']); g=np.load(TMP/'바람_땅.npz'); K=d['K']
AR=np.zeros(K.shape,bool)
def comp(H):
    n=H.size; ix=np.arange(n).reshape(H.shape); from_=[]; to=[]
    for a,b in ((np.s_[:-1,:],np.s_[1:,:]),(np.s_[:,:-1],np.s_[:,1:])):
        m=(np.abs(H[a]-H[b])<=1)&K[a]&K[b]; from_.append(ix[a][m]); to.append(ix[b][m])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    f,t=np.concatenate(from_),np.concatenate(to); return cc(coo_matrix((np.ones(len(f)),(f,t)),shape=(n,n)),directed=False)[1].reshape(H.shape)
Hs=[d['H0'],d['H1']]; Gs=[g['H0'],g['H1']]; Cs=[comp(H) for H in Hs]
deck=(Hs[1]-Gs[1]>=8)&(Hs[1]>110); lb,k=ndi.label(ndi.binary_dilation(deck,iterations=2)); names={'서':(4480,1950),'북서':(4690,1480),'북동':(5420,1500),'남':(5060,2230),'남동':(5430,2130),'가운데':(4900,1900)}
main=[]
for C_,H in zip(Cs,Hs):
    u,c=np.unique(C_[(H>120)&K],return_counts=True); main.append(set(u[c>1500].tolist())); print('넓은 걷기 구역(1500열↑)',sorted(c[c>1500].tolist())[::-1])
for j,s in enumerate(ndi.find_objects(lb),1):
    m=deck&(lb==j); 
    if m.sum()<120: continue
    z,x=np.nonzero(m); print('인공 상판',int(m.sum()),'x%d~%d z%d~%d'%(x.min()+X0,x.max()+X0,z.min()+Z0,z.max()+Z0))
    ends=[(x==x.min()),(x==x.max())] if np.ptp(x)>np.ptp(z) else [(z==z.min()),(z==z.max())]
    for e in ends:
        cx,cz=int(np.median(x[e])),int(np.median(z[e])); r=[]
        for C_,H in zip(Cs,Hs):
            w=np.s_[max(cz-9,0):cz+10,max(cx-9,0):cx+10]; u,c=np.unique(C_[w],return_counts=True); # 끝 둘레에서 상판 높이와 비슷한 칸의 구역 크기
            near=np.abs(H[w]-H[cz,cx])<=5; best=0
            for q in np.unique(C_[w][near]): best=max(best,int((C_==q).sum()))
            r.append(best)
        print('   끝',cx+X0,int(Hs[1][cz,cx])+1,cz+Z0,'둘레에서 이어진 가장 넓은 구역 전/후',r)
# 길 재질: 전에는 가운데와 이어졌는데 후에는 끊긴 고른 윗면
cut=(Hs[0]>120)&np.isin(Cs[0],list(main[0]))&~np.isin(Cs[1],list(main[1]))&K; keep=cut&(Hs[1]==Hs[0]); L,k=ndi.label(keep); sz=np.bincount(L.ravel()); sz[0]=0
print('높이는 그대로인데 고원에서 떨어져 나간 윗면',int(keep.sum()),[(int(sz[j]),)+(lambda p:(int(p[1]+X0),int(Hs[1][tuple(p)]+1),int(p[0]+Z0)))(np.argwhere(L==j)[sz[j]//2]) for j in np.argsort(sz)[::-1][:12] if sz[j]])
