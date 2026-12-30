exec(open('검토/검3_공.py',encoding='utf8').read())
m=sys.argv[1]
if m=='8':
    s_=open('검토/검3_던8길3.py',encoding='utf8').read().split('mode=int')[0].replace("a=w.snap((1731,63,4847)) if","global W0; W0=w; a=w.snap((1731,63,4847)) if").replace("w.go((1760,-9,4937),3.5,900000)","(w.snap((1760,-9,4937)),{})"); exec(s_); run(V,'지금',1,1,1); import heapq
    s=W0.snap((1760,-9,4937)); a=W0.snap((1731,63,4847)); C={s:0}; P={s:None}; q=[(0,s)]
    while q:
        d,k=heapq.heappop(q)
        if k==a: break
        if d>C[k]: continue
        for t,dr in W0.nb(k):
            if dr>3.5: continue
            r=max(abs(t[0]-k[0]),abs(t[1]-k[1])); c=d+(1 if r<2 else 1000)
            if c<C.get(t,1e9): C[t]=c; P[t]=k; heapq.heappush(q,(c,t))
    L=[];k=a
    while k: L.append(k); k=P[k]
    L=L[::-1]; print('가장 적은 건너뛰기',C[a]//1000,'걸음',C[a]%1000,[(tuple(map(float,p)),tuple(map(float,t))) for p,t in zip(L,L[1:]) if max(abs(p[0]-t[0]),abs(p[1]-t[1]))>1])
if m=='x':
    O,V,B,ch=싣기(3,20); N=names(V); ab={'air':'..','smooth_sandstone':'ss','sandstone':'sa','cut_sandstone':'cs','chiseled_sandstone':'ch','gold_block':'GG','blue_terracotta':'bl','black_terracotta':'BB','stripped_dark_oak_log':'WW','lantern':'ll','yellow_terracotta':'YY'}
    for z in(3409,3410,3411): print('z',z); [print('  ',y,' '.join(ab.get(N[y-O[1],z-O[2],x-O[0]],N[y-O[1],z-O[2],x-O[0]][:2]) for x in range(4953,4965))) for y in range(21,3,-1)]
    O,V,B,ch=싣기(5,40,30,25); N=names(V); a=TT['air'][V]; f=np.zeros(V.shape,bool); 
    for ax,s in((1,1),(1,-1),(2,1),(2,-1)): f|=np.roll(a,s,ax)
    y0=210-O[1]; g=np.isin(N,['bone_block','mushroom_stem','andesite','tuff','diorite','calcite','polished_diorite','polished_andesite','mossy_cobblestone','stone','polished_tuff','tuff_bricks','stone_bricks','cobblestone','smooth_stone','quartz_block'])&f; g[:y0]=False
    for t,q in(('새 기둥',g&ch),('옛 기둥',g&~ch)): c=collections.Counter(N[q]); s=sum(c.values()); print('던5',t,s,[(k,round(v/s,2)) for k,v in c.most_common(9)])
    O,V,B,ch=싣기(7,20); N=names(V); q=np.argwhere(np.char.startswith(N,'waxed')&~ch); q=[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in q if 2911<=x+O[0]<=2930 and 4560<=z+O[2]<=4576]; print('바닷가 문 앞 옛 구리 잔해',len(q),q and (np.min(q,0).tolist(),np.max(q,0).tolist()))
    fr=[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in np.argwhere((N=='pearlescent_froglight')&ch)]; print('던7 진주빛',fr)
    O,V,B,ch=싣기(2,20); N=names(V); u=np.zeros(V.shape,bool); a=TT['air'][V]|TT['plant'][V]; u[:-1]=a[1:]; C=np.isin(N,['coarse_dirt','rooted_dirt','dirt'])&u&ch; print('던2 새 맨흙 윗면(새로 놓은 것)',int(C.sum()))
    k=ND.uniform_filter(C.any(0).astype(float),9)*81; i=np.unravel_index(k.argmax(),k.shape); print('   9x9 창 최대',round(k.max()),(i[1]+O[0],i[0]+O[2]))
if m=='g':
    exec(open('검토/검3_그림2.py',encoding='utf8').read().split('VW={',1)[0]); 
    for n,L in((2,[('던2 동쪽 비탈',(1036,-4.4,2914),(1044,-5,2905),85)]),(9,[('던9 뜬 조각',(2889,-22,1625),(2885,-19.5,1620.5),60)])):
        O,V,B,ch=싣기(n); 찍기(V,O,L,f'검3_던{n}_라.jpg',None,1,(900,570),False,1)
