from 공통 import *
import heapq, collections, sys
def pits(H):
    h_,wd=H.shape; g=H.ravel().tolist(); f=[-1]*len(g); q=[]
    for k in set(range(wd))|set(range((h_-1)*wd,h_*wd))|set(range(0,h_*wd,wd))|set(range(wd-1,h_*wd,wd)): f[k]=g[k]; q.append((g[k],k))
    heapq.heapify(q)
    while q:
        l,k=heapq.heappop(q); x=k%wd
        for n,ok in ((k-1,x>0),(k+1,x<wd-1),(k-wd,k>=wd),(k+wd,k<(h_-1)*wd)):
            if ok and f[n]<0: f[n]=v=max(g[n],l); heapq.heappush(q,(v,n))
    return np.array(f).reshape(H.shape)-H
def lst(m,val=None,n=6,dil=1,info=None):
    """m 2D → 덩어리 목록"""
    lb,k=ndi.label(ndi.binary_dilation(m,iterations=dil) if dil else m); lb=lb*m; sz=np.bincount(lb.ravel()); sz[0]=0; o=[]
    for j in np.argsort(sz)[::-1][:n]:
        if not sz[j]: break
        z,x=np.nonzero(lb==j); i=len(z)//2; o.append((int(sz[j]),'x%d~%d z%d~%d'%(x.min()+X0,x.max()+X0,z.min()+Z0,z.max()+Z0),'예 %d,%d,%d'%(x[i]+X0,H1[z[i],x[i]]+Y0,z[i]+Z0),None if val is None else int(val[lb==j].max())))
    return k,o
for n in sys.argv[1:]:
    X0,X1,Z0,Z1=B[n]; Y0,Y1=Y[n]; A,N=get(n,'전'),get(n,'후'); T=C.tables(); nm=np.array(io.REG.names); D=A!=N; dc=D.any(0)
    print('=====',n,'다른 칸',int(D.sum()),'열',int(dc.sum()))
    aA,aN=art(A),art(N)
    print('인공 전/후 변경',int((D&aA).sum()),int((D&aN).sum()),'유체',int((D&T['fluid'][A]).sum()),int((D&T['fluid'][N]).sum()),'나무',int((D&T['tree'][A]).sum()),int((D&T['tree'][N]).sum()))
    print('걷은 것',collections.Counter(nm[A[D]]).most_common(16)); print('놓은 것',collections.Counter(nm[N[D]]).most_common(16))
    S0,S1=sol(A),sol(N); H0,H1=topy(S0),topy(S1)
    # 물 새기: 새로 빈칸이 된 자리 옆/위 유체
    fl=T['fluid'][N]; na=T['air'][N]|T['plant'][N]; ga=D&na&~(T['air'][A]|T['plant'][A]); nb=np.zeros_like(fl); nb[:-1]|=fl[1:]; nb[:,1:]|=fl[:,:-1]; nb[:,:-1]|=fl[:,1:]; nb[:,:,1:]|=fl[:,:,:-1]; nb[:,:,:-1]|=fl[:,:,1:]
    lk=ga&nb; print('새 빈칸 옆 유체',int(lk.sum()),[(int(x+X0),int(y+Y0),int(z+Z0)) for y,z,x in np.argwhere(lk)[:5]])
    # 유체와 1칸 안 변경
    # 뜬 덩어리(6방향, 나무 포함 연결)
    def fl_(S):
        lb,k=ndi.label(S); g=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); m=np.ones(k+1,bool); m[g]=False; m[0]=False; return m[lb],lb
    for t,(sa,sb) in {'땅':(S0,S1),'땅+나무':(S0|T['tree'][A],S1|T['tree'][N])}.items():
        f0,_=fl_(sa); f1,lb=fl_(sb); new=f1&~f0; q=np.unique(lb[new]); print('뜬 덩어리('+t+') 전',int(f0.sum()),'후',int(f1.sum()),'새',len(q),'덩어리',int(new.sum()),'칸')
        for j in q[:6]:
            p=np.argwhere(lb==j); c=p[len(p)//2]; print('   ',len(p),'칸',c[2]+X0,c[0]+Y0,c[1]+Z0,nm[N[tuple(c)]])
    del f0,f1,lb,new
    # 받침 잃은 식물·떨어질 블록
    pl=T['plant'][N]&~T['tallp'][N]; np_=(pl[1:]&(T['air'][N[:-1]]))&~(pl[1:]&T['air'][A[:-1]]&(A[1:]==N[1:])); fa=T['fall'][N][1:]&T['nonsol'][N[:-1]]&~(T['fall'][A][1:]&T['nonsol'][A[:-1]]); print('받침 잃은 식물',int(np_.sum()),'떨어질 모래·자갈',int(fa.sum()),[(int(x+X0),int(y+Y0+1),int(z+Z0)) for y,z,x in np.argwhere(np_|fa)[:5]])
    # 처마
    o0,o1=S0[1:]&~S0[:-1],S1[1:]&~S1[:-1]; no=o1&~o0; print('밑이 빈 바위 전',int(o0.sum()),'후',int(o1.sum()),'새',int(no.sum())); 
    q=np.argwhere(no); lb,k=ndi.label(ndi.binary_dilation(no,iterations=2)); sz=np.bincount(lb[no],minlength=k+1)
    for j in np.argsort(sz)[::-1][:5]:
        if sz[j]:
            p=q[lb[no]==j]; g=[]
            for y,z,x in p:
                r=y
                while r>=0 and not S1[r,z,x]: r-=1
                g.append(y-r)
            c=p[len(p)//2]; print('   ',sz[j],'칸',c[2]+X0,c[0]+Y0+1,c[1]+Z0,'밑 틈',max(g))
    # 바늘·얇은 벽 (높이판): 반지름 2 밖 여덟 방향
    def thin(H,d,r):     # 양쪽 r칸 안에서 d칸 넘게 낮아지는 방향 수
        o=np.zeros(H.shape,int)
        for a,b in ((1,0),(0,1),(1,1),(1,-1)):
            l=np.zeros(H.shape,bool); m=l.copy()
            for i in range(1,r+1): l|=np.roll(H,(i*a,i*b),(0,1))<H-d; m|=np.roll(H,(-i*a,-i*b),(0,1))<H-d
            o+=l&m
        return o
    for d,r,t in ((5,1,'한 칸 폭(양옆 5칸 넘게 낮음)'),(5,2,'두 세 칸 폭'),(10,2,'2~3칸 폭 10칸 낮음')):
        a,b=thin(H0,d,r),thin(H1,d,r)
        for u,nn in ((1,'벽'),(4,'바늘')):
            m=(b>=u)&~(a>=u)&dc; print(t,nn,'전',int((a>=u).sum()),'후',int((b>=u).sum()),'새',int(m.sum()),*[str(v) for v in lst(m,n=3)[1]])
    # 한 칸 튀어나온 옆면(수평단면): 네 옆 중 셋이 빈 새 바위
    hp=np.zeros(S1.shape,np.int8); hp[:,1:]+=~S1[:,:-1]; hp[:,:-1]+=~S1[:,1:]; hp[:,:,1:]+=~S1[:,:,:-1]; hp[:,:,:-1]+=~S1[:,:,1:]
    print('옆 셋 이상 빈 바위 칸(후)',int((S1&(hp>=3)&(D|dc[None])).sum()))
    # 구덩이
    P0,P1=pits(H0),pits(H1)
    for d in (2,3,5): 
        m=(P1>=d)&(P1>P0+1); k,o=lst(m,P1,n=6 if d==2 else 8); print('갇힌 구덩이',d,'칸↑ 새',int(m.sum()),'열',o)
    # 위로 덮인 빈 공간(높이판이 못 보는 것) : 새 빈칸 중 위에 단단한 칸
    rf=np.logical_or.accumulate(S1[::-1],0)[::-1]; cv=ga&rf; print('지붕 밑 새 빈칸',int(cv.sum()))
    # 윗면 재질
    same=(H0==H1); ii=np.indices(H0.shape); t0,t1=A[H0,ii[0],ii[1]],N[H1,ii[0],ii[1]]; print('높이 같은데 윗면 재질 바뀜',int((same&(t0!=t1)).sum()))
    ch=(H0!=H1); print('높이 바뀐 열',int(ch.sum()),'낮아짐',int((H1<H0).sum()),'높아짐',int((H1>H0).sum()),'윗면',collections.Counter(nm[t1[ch]]).most_common(8))
    print('  같은 열 전 윗면',collections.Counter(nm[t0[ch]]).most_common(8))
    side=np.zeros_like(S1); 
    for r_ in ((1,0),(-1,0),(0,1),(0,-1)): side|=S1&np.roll(~S1,r_,(1,2))
    side0=np.zeros_like(S1)
    for r_ in ((1,0),(-1,0),(0,1),(0,-1)): side0|=S0&np.roll(~S0,r_,(1,2))
    dc1=ndi.binary_dilation(dc,iterations=1); top=np.zeros_like(S1); top[:-1]=S1[:-1]&~S1[1:]; dn=np.isin(N,np.nonzero(np.isin(nm,['dirt','coarse_dirt','rooted_dirt']))[0]); d0=np.isin(A,np.nonzero(np.isin(nm,['dirt','coarse_dirt','rooted_dirt']))[0])
    s1=side&dc1[None]&~top; s0=side0&dc1[None]; print('벽 옆면 재질',collections.Counter(nm[N[s1]]).most_common(9)); nd=side&dn&~(side0&d0)&dc1[None]; print('흙 옆면 전',int((side0&d0&dc1[None]).sum()),'후',int((side&dn&dc1[None]).sum()),'새',int(nd.sum()),lst(nd.any(0),nd.sum(0),n=4)[1]); nt=top&dn&~d0; nt2=top&dn&dc[None]; print('흙 윗면(바뀐 열)',int(nt2.sum()),lst(nt2.any(0),n=3)[1])
    g=np.isin(N,np.nonzero(nm=='grass_block')[0]); print('덮인 잔디 새',int((g[:-1]&S1[1:]&D[1:]).sum()), '눈밑 초록',int(((N[1:]==io.REG.get('snow',layers='1'))&(N[:-1]==io.REG.get('grass_block',snowy=False))&(D[:-1]|D[1:])).sum()))
    np.savez(TMP/f'{n}_h.npz',H0=H0+Y0,H1=H1+Y0,dc=dc,a=aA.any(0),fl=fl.any(0),tr=T['tree'][A].any(0))
