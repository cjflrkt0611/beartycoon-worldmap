"""윗면으로 파고든 좁은 새 틈(폭 1~3칸, 깊이 6칸↑), 떨어진 조각 둘레 틈 폭·깊이, 다리 끝과의 거리."""
from 공통 import *
for t in ('바람','새벽'):
    g=np.load(TMP/f'{t}_땅.npz'); H0,H1=g['H0'],g['H1']; X0,Z0=int(g['x0']),int(g['z0']); lim=120 if t=='바람' else 65
    up=(H1>=H0-0)&(H1>lim); hole=(H0-H1>=6)&(H0>lim)&(ndi.maximum_filter(H0,5)-ndi.minimum_filter(H0,5)<=5)
    nar=np.zeros(H0.shape,bool)
    for ax in (0,1):
        for w in (1,2,3):
            for o in range(w): nar|=hole&np.roll(up,o+1,ax)&np.roll(up,-(w-o),ax)
    lb,k=ndi.label(ndi.binary_dilation(nar,np.ones((3,3)))); sz=np.bincount((lb*nar).ravel()); sz[0]=0; print(t,'좁은 틈 열',int(nar.sum()),'10열↑ 무리',int((sz>=10).sum()))
    for j in np.argsort(sz)[::-1][:12]:
        if sz[j]<10: break
        m=nar&(lb==j); z,x=np.nonzero(m); print('  ',int(sz[j]),'열 x%d~%d z%d~%d'%(x.min()+X0,x.max()+X0,z.min()+Z0,z.max()+Z0),'깊이 중간/최대',int(np.median((H0-H1)[m])),int((H0-H1)[m].max()))
    if t=='바람':
        s=np.s_[1886-Z0:1912-Z0,4726-X0:4768-X0]; print('서쪽 다리 앞(4726~4767, 1886~1911): . 그대로, 숫자 꺼진 깊이/10 올림, # 90↑')
        for i,r in enumerate((H0-H1)[s]): print(1886+i,''.join('.' if v<=0 else ('#' if v>=90 else str(-(-int(v)//10))) for v in r))
        for nme,(cx,cz) in {'5325,2073':(5325,2073),'5425,1384':(5425,1384)}.items():
            from collections import deque
            s0=(cz-Z0,cx-X0); L=np.abs(H1-H1[s0])<=4; lb,_=ndi.label(L&(H1==H0)|(L&(H1>lim)&(H0-H1<=1))); m=lb==lb[s0]; big=(lb!=lb[s0])&(lb>0)&(np.bincount(lb.ravel())[lb]>3000); d,ii=ndi.distance_transform_edt(~big,return_indices=True); q=np.where(m,d,1e9); p=np.unravel_index(q.argmin(),q.shape); b=ii[:,p[0],p[1]]; print(nme,'조각',int(m.sum()),'열, 마루까지 가장 좁은 틈',round(float(q[p]),1),(int(p[1]+X0),int(p[0]+Z0)),'틈 바닥',int(H1[(p[0]+b[0])//2,(p[1]+b[1])//2]),'윗면',int(H1[p]))
