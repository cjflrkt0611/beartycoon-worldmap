"""다리 끝·건물 12칸 안: 걷던 땅(전 높이 고름)이 4칸↑ 꺼진 열. 인공물에서 가장 가까운 거리."""
from 공통 import *
for t in ('바람','새벽'):
    ks=[k for k in B if k[:2]==t]; d=np.load(TMP/f'{t}_땅.npz'); H0,H1=d['H0'],d['H1']; X0,Z0=int(d['x0']),int(d['z0']); A=np.zeros(H0.shape,bool)
    for k in ks:
        V=get(k,'전'); y0=Y[k][0]; h=topy(sol(V)&~art(V)); a=art(V); yy=np.arange(V.shape[0])[:,None,None]; A[B[k][2]-Z0:B[k][3]-Z0,B[k][0]-X0:B[k][1]-X0]|=(a&(yy>=h-3)).any(0)&(h+y0>(100 if t=='바람' else 60))
    di=ndi.distance_transform_edt(~A); flat=(ndi.maximum_filter(H0,5)-ndi.minimum_filter(H0,5)<=4)&(H0>(120 if t=='바람' else 65)); m=flat&(H0-H1>=4)&(di<12); lb,k=ndi.label(ndi.binary_dilation(m)); sz=np.bincount((lb*m).ravel()); sz[0]=0; print(t,'걷던 땅이 꺼진 열',int(m.sum()),k)
    for j in np.argsort(sz)[::-1][:14]:
        if not sz[j]: break
        q=m&(lb==j); z,x=np.nonzero(q); i=np.argmin(di[z,x]); print('  ',int(sz[j]),'열 최단',round(float(di[z[i],x[i]]),1),'깊이',int((H0-H1)[q].max()),(int(x[i]+X0),int(H0[z[i],x[i]]+1),int(z[i]+Z0)))
