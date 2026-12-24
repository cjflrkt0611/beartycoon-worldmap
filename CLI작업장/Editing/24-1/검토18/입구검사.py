"""입구 칸 목록 검사(정본 읽기만). 인자: 번호들"""
import sys,json,collections; from pathlib import Path; H=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(H)); a=[int(v) for v in sys.argv[1:]]; sys.argv=['x']
import os; os.chdir(H); import 입구쓰기 as I; import numpy as np; from scipy import ndimage as ND
io=I.io; nn=np.array([q.split(':')[-1] for q in io.REG.names]); K=io.REG.keys; KI={k:i for i,k in enumerate(K)}
def key(n):
    if n not in KI: KI.update({k:i for i,k in enumerate(io.REG.keys)})
    return KI[n]
for k in a:
    M=I.ga('파랑',I.SITE[k][3]); L=json.load(open(H/f'입구_{k}.json',encoding='utf8')); sx,sy,sz,_=I.SITE[k]; N=48; Y0,Y1=30,50; A=I.C.load_box(I.L.AR,sx-N,sx+N+1,sz-N,sz+N+1,sy-Y0,sy+Y1); B=A.copy(); mis=0; nn=np.array([q.split(':')[-1] for q in io.REG.names])
    for c in L:
        q=(c['y']-sy+Y0,c['z']-sz+N,c['x']-sx+N); mis+=io.REG.keys[A[q]]!=c['전']; B[q]=key(c['후'])
    nn=np.array([q.split(':')[-1] for q in io.REG.names]); NA,NB=nn[A],nn[B]; ch=A!=B
    grp=lambda S,f:np.isin(S,[n for n in np.unique(S) if f(n)])
    log=lambda n:n.endswith(('_log','_wood','_stem','_hyphae')) or 'mushroom_block' in n; leaf=lambda n:n.endswith('_leaves'); water=lambda n:n in('water','lava','seagrass','kelp','kelp_plant'); built=lambda n:n.endswith(('planks','_stairs','_slab','bricks','_fence','_wall','_pane','_door','_carpet','_wool','_concrete','_glass','lantern','torch','_bed','chest','sign','copper','barrel','banner')) or n in('cobblestone','bookshelf','crafting_table','furnace','dirt_path','command_block','barrier','structure_block','spawner') 
    print('──',k,(sx,sy,sz),'칸',len(L),"'전' 불일치",mis); 
    for t,f in(('통나무',log),('잎',leaf),('물·용암',water),('지은 것·길',built)):
        g=grp(NA,f)&ch; print('  바뀌는',t,int(g.sum()),dict(collections.Counter(NA[g]).most_common(6)), '원래 상자 안 전체',int(grp(NA,f).sum())) if g.any() else None
    air=lambda S:np.isin(S,('air','cave_air','light','void_air')); pl=lambda n:n in('short_grass','tall_grass','fern','large_fern','bush','wildflowers','vine','snow','leaf_litter','dead_bush','firefly_bush','pink_petals','short_dry_grass','tall_dry_grass','cactus','moss_carpet','pale_moss_carpet','sugar_cane','sweet_berry_bush','torchflower','cornflower','poppy','dandelion','allium','lily_of_the_valley','azure_bluet','oxeye_daisy','blue_orchid','brown_mushroom','red_mushroom','hanging_roots','glow_lichen') or n.endswith('_tulip')
    so=lambda S:~air(S)&~grp(S,pl)&~np.isin(S,('water','lava'))
    sA,sB=so(NA),so(NB)
    def loose(S):
        lb,n=ND.label(S,np.ones((3,3,3))); sz_=np.bincount(lb.ravel()); ed=set(np.unique(lb[0]))|set(np.unique(lb[:,0]))|set(np.unique(lb[:,-1]))|set(np.unique(lb[:,:,0]))|set(np.unique(lb[:,:,-1])); return lb,[i for i in range(1,n+1) if i not in ed],sz_
    lb,fl,zs=loose(sB); lA,fA,_=loose(sA); FA=np.isin(lA,fA); new=[i for i in fl if (~FA[lb==i]).any()]
    print('  새로 뜬 덩이',len(new),[(int(zs[i]),[int(v) for v in (np.argwhere(lb==i)[0]-[Y0,N,N])[[2,0,1]]],collections.Counter(NB[lb==i]).most_common(2)) for i in new[:6]]) if new else None
    # 풀이 허공
    P=grp(NB,pl)&(NB!='vine')&(NB!='glow_lichen')&(NB!='hanging_roots'); ho=P[1:]&air(NB)[:-1]; hoA=(grp(NA,pl)&(NA!='vine')&(NA!='glow_lichen')&(NA!='hanging_roots'))[1:]&air(NA)[:-1]; q=ho&~hoA; print('  허공에 뜬 풀',int(q.sum()),(np.argwhere(q)[:3]+[1-Y0,-N,-N]).tolist()) if q.any() else None
    # 잎: 원래 줄기 이어짐은 생략. 줄기 밑이 빈 것
    # 땅 높이: 자연 땅
    gr=lambda n:n in('grass_block','dirt','coarse_dirt','podzol','stone','andesite','gravel','moss_block','rooted_dirt','tuff','sand','red_sand','snow_block','mud','packed_mud','mycelium','deepslate','sandstone','red_sandstone','granite','diorite','cobbled_deepslate','smooth_basalt','basalt','blackstone','calcite','magma_block','clay','packed_ice','ice') or n.endswith('terracotta')
    def top(S): g=grp(S,gr); return len(S)-1-np.argmax(g[::-1],0)
    ff=np.zeros((2*N+1,2*N+1),bool); o=N-M.X; ff[o:o+2*M.Z+1,o:o+2*M.X+1]=(M.V[M.Y0:]!=I.AIR).any(0); ff=ND.binary_dilation(ff)
    tA,tB=top(NA),top(NB); z,x=np.mgrid[-N:N+1,-N:N+1]
    def steps(t): return np.maximum(np.pad(abs(np.diff(t,axis=0)),((0,1),(0,0))),np.pad(abs(np.diff(t,axis=1)),((0,0),(0,1))))
    a_,b_=steps(tA),steps(tB); near=ND.binary_dilation(tA!=tB); w=near&~ff&(b_>=3)&(b_>a_); print('  지형 바뀐 열',int(((tA!=tB)&~ff).sum()),'새로 생긴 3칸 이상 턱',int(w.sum()),'가장 큰 턱',int(b_[near&~ff].max()) if (near&~ff).any() else 0,'(전',int(a_[near&~ff].max()) if (near&~ff).any() else 0,')',[(int(x[c]),int(z[c]),int(a_[c]),int(b_[c])) for c in map(tuple,sorted(np.argwhere(w).tolist(),key=lambda c:-b_[tuple(c)])[:5])], '깎은 최대',int((tA-tB)[~ff].max()),'돋운 최대',int((tB-tA)[~ff].max()))
    # 원판·돌아올 자리·앞길
    p=I.자리(k,M); g=lambda X,Y,Z:NB[int(np.floor(Y))-sy+Y0,int(np.floor(Z))-sz+N,int(np.floor(X))-sx+N]
    print('  원판 아래/발/눈',[str(g(p[0],p[1]+d,p[2])) for d in(-1,0,1)],'돌아올 자리',[round(v,1) for v in p[3:6]],[str(g(p[3],p[4]+d,p[5])) for d in(-1,0,1)])
    # 걷기: 1칸 오르고 3칸 내림(양쪽 다 되는 1칸만)
    slab=np.char.endswith(NB.astype(str),'_slab')&sB; full=sB|grp(NB,lambda n:n in('cactus',)); 
    def stands(zz,xx): return [y+(.5 if slab[y,zz,xx] else 1) for y in range(Y0-14,Y0+30) if full[y,zz,xx] and not full[y+1,zz,xx] and not full[y+2,zz,xx] and NB[y+1,zz,xx] not in('water','lava')]
    H_={}; st=lambda c:H_.setdefault(c,stands(*c))
    s0=(int(np.floor(p[5]))-sz+N,int(np.floor(p[3]))-sx+N); q0=[h for h in st(s0) if abs(h-(p[4]-sy+Y0))<=.6]; S={(*s0,h) for h in q0}; Qd=list(S); dr=set()
    while Qd:
        zz,xx,h=Qd.pop()
        if zz<5 or xx<5 or zz>2*N-5 or xx>2*N-5: dr.add('북' if zz<5 else '남' if zz>2*N-5 else '서' if xx<5 else '동'); continue
        for u,v in((0,1),(1,0),(0,-1),(-1,0)):
            for t in st((zz+u,xx+v)):
                if abs(t-h)<=1 and (zz+u,xx+v,t) not in S: S.add((zz+u,xx+v,t)); Qd.append((zz+u,xx+v,t))
    pc=(int(np.floor(p[2]))-sz+N,int(np.floor(p[0]))-sx+N); print('  돌아올 자리에서 설 수 있음',bool(q0),'원판까지 걸어감',any((c[0],c[1])==pc for c in S),'밖으로 이어지는 쪽',sorted(dr)); fr=[int((NB[Y0+1:Y0+4,pc[0]+7:pc[0]+13,N-2:N+3]!='air').sum())]; print('  앞마당(원판 앞 7~12칸, 폭 5) 막는 칸',fr[0],collections.Counter(NB[Y0+1:Y0+4,pc[0]+7:pc[0]+13,N-2:N+3].ravel()).most_common(4))
    sys.stdout.flush()
