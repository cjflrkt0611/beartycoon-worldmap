exec(open('검토/검3_공.py',encoding='utf8').read())
six=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
def expo(V,N,ch,B,names_,side=True):
    a=TT['air'][V]|TT['plant'][V]; r=np.zeros(V.shape,bool)
    for ax,s in(((1,1),(1,-1),(2,1),(2,-1)) if side else ((0,-1),)): r|=np.roll(a,s,ax)
    return np.isin(N,names_)&r
for n in map(int,sys.argv[1:]):
    O,V,B,ch=싣기(n,30); N=names(V); NB=names(B); W=lambda q:(int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2]); D=['dirt','coarse_dirt','rooted_dirt','grass_block','podzol','mud']
    e=expo(V,N,ch,B,D)&~(expo(B,NB,ch,B,D)&(V==B)); u=expo(V,N,ch,B,['dirt','coarse_dirt','rooted_dirt'],False)&~(expo(B,NB,ch,B,['dirt','coarse_dirt','rooted_dirt'],False)&(V==B)); q=np.argwhere(e); print(f'== 던{n} 새로 드러난 흙 옆면',len(q),collections.Counter(N[e]),[W(k) for k in q[:6]],'맨 흙 윗면',int(u.sum()),[W(k) for k in np.argwhere(u)[:4]])
    if len(q): l_,m=ND.label(e,np.ones((3,3,3))); print('   큰 덩이',[(int((l_==i).sum()),W(np.argwhere(l_==i)[0]),W(np.argwhere(l_==i)[-1])) for i in sorted(range(1,m+1),key=lambda i:-(l_==i).sum())[:4]])
    # 새 면 가운데 한 재료로 평평한 큰 네모(같은 재료 옆면이 6x6 이상)
    if n==9:
        L=np.isin(N,['pearlescent_froglight'])&ch; a=TT['air'][V]; b=L&np.roll(a,1,1); k=np.argwhere(b); print('   북쪽으로 드러난 빛 블록',len(k),W(k[0]),W(k[-1]),sorted({W(i) for i in k})); s=L&np.roll(a,-1,1); print('   남쪽으로 드러난',int(s.sum())); g=[(y,z,x) for y,z,x in k]; print('   그 뒤(북쪽) 칸이 전에 무엇',collections.Counter(NB[y,z-1,x] for y,z,x in g),'빛 블록 총',int(L.sum())); print('   새 블록 최고 y',max(W(i)[1] for i in np.argwhere(ch&~a)),'짓기 전 운석 최고',max(W(i)[1] for i in np.argwhere(~TT['air'][B]&np.isin(NB,['blackstone','obsidian','crying_obsidian'])&ND.binary_dilation(ch,iterations=2))))
        for p in((2885,-20,1620),):
            q0=(p[1]-O[1],p[2]-O[2],p[0]-O[0]); print('   뜬 응회암 둘레',{str(d):(N[tuple(np.add(q0,d))],NB[tuple(np.add(q0,d))]) for d in six}); f=np.argwhere(N[q0[0]-1:q0[0]+2,q0[1]-1:q0[1]+2,q0[2]-1:q0[2]+2]=='tuff_slab')+np.array(q0)-1; print('   반블록',[(W(i),{str(d):(N[tuple(np.add(i,d))],NB[tuple(np.add(i,d))]) for d in six}) for i in f])
    if n==3:
        for zz in(3403,3404,3405,3406,3407,3408): 
            print('  z',zz)
            for y in range(22,3,-1): print('   ',y,' '.join({'air':'..','smooth_sandstone':'ss','sandstone':'sa','cut_sandstone':'cs','chiseled_sandstone':'ch','gold_block':'GG','blue_terracotta':'bl','black_terracotta':'BB','yellow_terracotta':'YY','stripped_dark_oak_log':'WW','lantern':'ll','orange_terracotta':'or'}.get(N[y-O[1],zz-O[2],x-O[0]],N[y-O[1],zz-O[2],x-O[0]][:2]) for x in range(4950,4968)))
    if n==8:
        for xx in(1734,): 
            for y in range(78,61,-1): print('   ',y,' '.join(N[y-O[1],zz-O[2],xx-O[0]][:3] for zz in range(4838,4857)))
    if n==2:
        c=np.argwhere((N=='cobweb')&ch); w=걸(V,O); lo_=[W(i) for i in c if W(i)[1]<=-4]; print('   낮은 거미줄(y≤-4)',len(lo_),lo_[:30]); cc=np.argwhere(np.isin(N,['white_wool','light_gray_wool'])&ch); l_,m=ND.label(np.isin(N,['white_wool','light_gray_wool'])&ch); print('   고치',[(int((l_==i).sum()),W(np.argwhere(l_==i).min(0)),W(np.argwhere(l_==i).max(0))) for i in range(1,m+1)])
        iso=[W(i) for i in c if all(TT['air'][V[tuple(np.add(i,d))]] for d in six)]; print('   외톨이 거미줄',iso)
