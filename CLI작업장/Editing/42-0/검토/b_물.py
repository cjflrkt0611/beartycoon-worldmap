from 읽기 import *
from collections import Counter
from scipy import ndimage as ND
for k in (sys.argv[1:] or KEYS):
    p=P(k); nm=p.nm; lvl=np.array([int(q.get('level',-1)) if n=='water' else (0 if WT(n,q) or q.get('waterlogged')=='true' else -1) for n,q in zip(nm,p.pr)])
    isA=p.T(lambda n,q:n in AIR); pas=p.T(lambda n,q:(n in AIR or PL(n)) and not WT(n,q)); wtr=lvl>=0
    V,N=p.V,p.N; ch=V!=N; near=ND.binary_dilation(ch,np.ones((3,3,3)))
    for t,A in(('전',V),('후',N)):
        s=lvl[A]==0; w=wtr[A]; pa=pas[A]; lg=lvl[A]
        L=np.zeros_like(s); D=np.zeros_like(s); D[1:]=s[1:]&pa[:-1]
        for ax,d in((1,1),(1,-1),(2,1),(2,-1)):
            r=np.roll(pa,d,ax); i=[slice(None)]*3; i[ax]=0 if d==1 else -1; r[tuple(i)]=False; L|=s&r
        L&=near; D&=near
        print(k,t,'고인물',int((s&near).sum()),'옆 빔',int(L.sum()),p.xyz(np.argwhere(L))[:5],'밑 빔',int(D.sum()),p.xyz(np.argwhere(D))[:5])
    s=lvl[N]==0; w=wtr[N]; lg=lvl[N]
    # 단 차이: 수면(위가 물 아님) 이웃 열 비교
    H,Z,X=N.shape; y=np.arange(H)[:,None,None]; wat=p.F['wat']; LV=p.F['LV']-p.O[1]
    top=np.zeros_like(w); top[:-1]=s[:-1]&~w[1:]; top&=near; t2=np.where(top.any(0),H-1-np.argmax(top[::-1],0),-1)
    print('  수면 높이들',Counter((t2[t2>=0]+p.O[1]).tolist()).most_common(14)); print('  기록 LV와 다름',int((wat&(t2!=LV)).sum()),p.xyz([(int(LV[a,b]),a,b) for a,b in np.argwhere(wat&(t2!=LV))[:4]]))
    st=[]
    for ax in(0,1):
        a=t2[:-1] if ax==0 else t2[:,:-1]; b=t2[1:] if ax==0 else t2[:,1:]; m=(a>=0)&(b>=0)&(a!=b); 
        for q in np.argwhere(m): st.append((abs(int(a[tuple(q)])-int(b[tuple(q)])),(int(q[1])+p.O[0],int(q[0])+p.O[2])))
    print('  바로 이웃 수면 단차',Counter(x[0] for x in st),[x for x in st if x[0]==1][:4])
    fl=lg>0; print('  흐르는 물',int((fl&near).sum()),Counter(lg[fl&near].tolist()),'바뀐 것 중',int((fl&ch).sum()))
    # 흐르는 물 밑/옆 빔 (level 1~7 은 퍼짐, 8 은 밑으로)
    for q in np.argwhere(fl&near)[:0]: pass
    d=np.zeros_like(fl); d[1:]=fl[1:]&isA[N][:-1]; print('  흐르는 물 밑 공기',int((d&near).sum()),p.xyz(np.argwhere(d&near))[:5])
    # 물 속 빈 칸: 위가 물인 공기
    u=np.zeros_like(fl); u[:-1]=isA[N][:-1]&w[1:]; print('  위가 물인 빈칸',int((u&near).sum()),p.xyz(np.argwhere(u&near))[:5])
    # 물 바닥 아래 빈 칸(바닥 두께)
    cols=np.argwhere(wat); thin=[]; air=~(p.T(lambda n,q:not(n in AIR or PL(n) or WT(n,q)or n=='lava')))[N]
    for a,b in cols:
        h=int(LV[a,b]); 
        while h>=0 and w[h,a,b]: h-=1
        for j in range(1,4):
            if h-j>=0 and air[h-j,a,b]: thin.append((j,b+p.O[0],h-j+p.O[1],a+p.O[2])); break
    print('  바닥 밑 3칸 안 빈칸 열',len(thin),thin[:6])
    # 깊이
    dep=np.zeros((Z,X),int); h=LV.clip(0).copy(); ok=wat.copy()
    for j in range(40):
        hh=np.clip(LV-j,0,H-1); v=np.take_along_axis(w,hh[None],0)[0]&ok; dep+=v; ok=v
    print('  깊이 분포',Counter(dep[wat].tolist()).most_common(12),'기록 dep와 다름',int((dep!=p.F['dep'])[wat].sum()))
    g=p.T(lambda n,q:n in('gravel','sand','red_sand') or n.endswith('concrete_powder'))[N]; f=np.zeros_like(g); f[1:]=g[1:]&(pas|wtr)[N][:-1]; print('  밑 빈 자갈·모래',int((f&near).sum()),p.xyz(np.argwhere(f&near))[:5])
