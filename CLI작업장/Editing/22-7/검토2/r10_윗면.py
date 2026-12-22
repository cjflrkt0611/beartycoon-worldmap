"""고원 윗면(전 높이가 고르고 가장자리 안쪽)에서 바뀐 열: 길·흙 무리 포함."""
from 공통 import *
import collections
for n in [k for k in B if k[:2]=='바람']:
    A,N=get(n,'전'),get(n,'후'); nm=np.array(io.REG.names); h0,h1=topy(sol(A)),topy(sol(N)); i=np.indices(h0.shape); t0,t1=nm[A[h0,i[0],i[1]]],nm[N[h1,i[0],i[1]]]; x0,_,z0,_=B[n]; y0=Y[n][0]
    if n=='바람가운데':
        for a,b,c,d in ((5325,5343,1744,1756),(5335,5360,1765,1788)):
            s=np.s_[c-z0:d-z0,a-x0:b-x0]; print((a,b,c,d),'전',collections.Counter(t0[s].ravel().tolist()),'후',collections.Counter(t1[s].ravel().tolist()),'높이차',np.unique((h1-h0)[s]).tolist()[:9])
    hi=h0+y0>120; path=hi&np.isin(t0,['cobblestone','stone','andesite','gravel','tuff','stone_bricks','cracked_stone_bricks','mossy_cobblestone','dirt_path'])&(ndi.maximum_filter(h0,5)-ndi.minimum_filter(h0,5)<=2); q=path&(h1<h0-1); lb,k=ndi.label(ndi.binary_dilation(q,iterations=2)); sz=np.bincount((lb*q).ravel()); sz[0]=0
    print(n,'윗면에서 깎인 돌·길 열',int(q.sum()),'/',int(path.sum()),collections.Counter(t0[q].tolist()).most_common(4),[(int(sz[j]),)+tuple(int(v) for v in (lambda p:(p[len(p)//2][1]+x0,h0[tuple(p[len(p)//2])]+y0+1,p[len(p)//2][0]+z0))(np.argwhere(q&(lb==j)))) for j in np.argsort(sz)[::-1][:5] if sz[j]])
    flat=hi&(ndi.maximum_filter(h0,7)-ndi.minimum_filter(h0,7)<=5); m=flat&(h1<h0-1); print('   고른 윗면에서 깎인 열',int(m.sum()),'/',int(flat.sum()),'가장자리에서 가장 깊이 들어간 거리',round(float(ndi.distance_transform_edt(h0+y0>120)[m].max()),1))
