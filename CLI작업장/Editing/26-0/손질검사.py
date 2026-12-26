from 공통 import *; import heapq
x0,x1,z0,z1,y0,y1=BOX['쌍둥이']; T=None
import sys
for n in sys.argv[1:] or ('두산오름','두산손질'):
    V=load(n)[0]; T=C.tables(); G=ground(V)+y0; W=T['water'][V[-14-y0]]&(G<0)|T['water'][V[50-y0:70-y0]].any(0); N=np.where(W,-14,G).astype(int); S=snap('쌍둥이'); dn=(V!=S).any(0)
    zz,xx=np.mgrid[z0:z1,x0:x1]; Z=(zz>3562)&(zz<4038)&(xx>1562)&(xx<2038); F=np.full(N.shape,9999); q=[]; e=~Z|W; F[e]=N[e]
    for z,x in np.argwhere(e&ndi.binary_dilation(~e)): heapq.heappush(q,(int(F[z,x]),int(z),int(x)))
    while q:
        h,z,x=heapq.heappop(q)
        if h>F[z,x]: continue
        for a,b in ((z+1,x),(z-1,x),(z,x+1),(z,x-1)):
            if 0<=a<N.shape[0] and 0<=b<N.shape[1]:
                v=max(N[a,b],h-1)
                if v<F[a,b]: F[a,b]=v; heapq.heappush(q,(int(v),a,b))
    tr=Z&~W&(F>N)&~T['tree'][V].any(0); print(n,'갇히는 자리(바뀐 땅)',int((tr&dn).sum()),'(전부)',int(tr.sum()))
    g=lambda a,b,c,d:G[c-z0:d+1-z0,a-x0:b+1-x0]
    for t,a,b,c,d in (('1 구덩이',1814,1817,3883,3886),('8a',1683,1697,3843,3856),('8b',1720,1733,3788,3798),('9a',1639,1645,3734,3745),('9b',1687,1692,3671,3674),('11a',1777,1780,3787,3793),('11b',1816,1820,3860,3871)): m=tr[c-z0:d+1-z0,a-x0:b+1-x0]; print('  ',t,'높이',int(g(a,b,c,d).min()),'~',int(g(a,b,c,d).max()),'갇힘',int(m.sum()))
    print('   여울 z3854~58 x1755~1795'); [print('    ',z,[int(v) for v in g(1756,1794,z,z)[0]]) for z in (3854,3856,3858)]
    for t,ln in (('3 벼랑 x방향 한 칸 낙차 최대(z3782~3817)',np.abs(np.diff(G[3782-z0:3818-z0,1670-x0:1700-x0].astype(int),axis=1))),): print('  ',t,int(ln.max()),'최대 자리 x',sorted(set((ln.argmax(1)+1670).tolist())))
    c5=(np.maximum(np.abs(np.diff(G.astype(int),axis=0,prepend=G[:1])),np.abs(np.diff(G.astype(int),axis=1,prepend=G[:,:1])))>=5)&dn
    print('   5칸↑ 벼랑 칸',int(c5.sum()))
    A=T['air'][V]; yy=np.arange(y0,y1)[:,None,None]; print('   바닥 밑 빈 칸',int((A&(yy<G[None])&(yy<=-8)&(Z&(np.hypot(xx-1770,zz-3853)<90))[None]).sum()),'방해석',int(((V==R('calcite'))&(V!=S)).sum()))
a,b=load('두산손질' if n!='두산손질' else '두산오름')[0],load(n)[0]; T=C.tables(); d=a!=b; print('벚나무·연못 물 바뀐 칸',int((d&(T['tree'][a]|T['tree'][b]|T['fluid'][a]|T['fluid'][b])).sum()),'인공',int((d&T['art'][a]).sum()),{io.REG.names[i] for i in np.unique(a[d&T['art'][a]])})
