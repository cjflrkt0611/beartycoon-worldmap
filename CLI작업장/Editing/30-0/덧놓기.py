"""덧놓을 칸 목록(얼음 칼날·옛 나무·새 가문비·등불 돌기둥·썰매 터·온천 쉼터) → 덧칸.npz, 덧엔티티.json"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json,random; from concurrent.futures import ProcessPoolExecutor
X0,NX,NZ=3400,2500,1500; D=np.load('계획_땅.npz'); m,H,rig,dyc,nat,water,bl,sled,pond=[D[k] for k in('m','H','rig','dyc','nat','water','bl','sled','pond')]; bdy=dict(zip(D['bk'].tolist(),D['bv'].tolist())); OV={}; CL=set(); BE=[]
hgt=lambda x,z:int(H[z,x-X0])
def put(x,y,z,s): OV[(int(x),int(y),int(z))]=s if s.startswith('minecraft:') else 'minecraft:'+s
def blades(a):
    rx,rz=a; V=C.load_box(Path('바탕리전'),rx*512,rx*512+512,rz*512,rz*512+512,-40,240); N=np.array(io.REG.names+['']); T=np.isin(N,['ice','packed_ice','blue_ice'])[V]; sn=(N=='snow')[V]; o=[]
    for z,x in np.argwhere(MASK[rz*512:rz*512+512,rx*512-3072:rx*512-3072+512]): 
        c=T[:,z,x]; ys=np.flatnonzero(c); 
        if len(ys): o.append((x+rx*512,z+rz*512,[(int(y)-40,io.REG.keys[V[y,z,x]]) for y in ys],[int(y)-40 for y in np.flatnonzero(sn[:,z,x])]))
    return o
MASK=np.zeros((1536,3072),bool); _b=np.zeros((NZ,NX),bool)
for k in bdy: _b|=(bl==k)
MASK[:NZ,X0-3072:X0-3072+NX]=_b
if __name__=='__main__':
    B=[]
    with ProcessPoolExecutor(6) as ex:
        for o in ex.map(blades,[(x,z) for x in range(6,12) for z in range(3) if MASK[z*512:z*512+512,(x-6)*512:(x-6)*512+512].any()]): B+=o
    fill=0
    for x,z,cs,sn in B:
        if rig[z,x-X0]: continue
        dy=bdy[int(bl[z,x-X0])]; n0=int(nat[z,x-X0]); h=hgt(x,z); up=[c for c in cs if c[0]>n0-8]
        if not up or up[-1][0]<=n0+1: continue
        for y,s in up: CL.add((x,y,z))
        for y in sn:
            if y>n0: CL.add((x,y,z))
        lo=up[0][0]+dy
        for y,s in up:
            if y+dy>h-6: put(x,y+dy,z,s)
        if lo>h-2 and lo-(h-2)<40:   # 땅까지 얼음으로 잇기(원래 밑이 떠 있던 처마는 그대로)
            under=all((x,y,z) not in OV for y in(lo-1,)); und=up[0][0]-n0
            if und<=3:
                for y in range(h-2,lo): put(x,y,z,'packed_ice'); fill+=1
    print('칼날 열',len(B),'칸',len(OV),'밑 이은 칸',fill)
    # 옛 나무: 덩이째 새 땅 높이로
    TRK=set(); T=np.load('나무칸.npz'); q=T['q'].astype(int)[:, [2,0,1]]; lab=T['lab']; K=T['keys']; ki=T['i']; o=np.argsort(lab,kind='stable'); s=np.searchsorted(lab[o],np.arange(lab.max()+2)); mv=ly=0; TB=[]
    for i in range(lab.max()+1):
        j=o[s[i]:s[i+1]]; c=q[j]; x,z=c[:,0]-X0,c[:,2]; ok=(x>=0)&(x<NX)&(z<NZ)
        if not ok.all() or not m[z,x].any(): continue
        nm=[str(K[k]) for k in ki[j]]; wd=np.array(['_wood' in n or '_log' in n for n in nm]); b=c[wd]; 
        if rig[b[:,2],b[:,0]-X0].mean()>.4: continue
        lo=b[b[:,1]==b[:,1].min()]; bx,bz=lo[0,0]-X0,lo[0,2]; 
        if water[bz,bx]>-900 or sled[bz,bx]:
            if m[bz,bx]:
                for a,t in zip(c,nm): CL.add(tuple(a.tolist()))
                continue
        if not m[bz,bx]: dy=0
        elif any('stripped' in n for n in nm):
            cm={}
            for a in b: cm[(a[0],a[2])]=min(cm.get((a[0],a[2]),999),a[1])
            dy=int(np.percentile([hgt(a,e)+1-y for (a,e),y in cm.items()],80)); ly+=1
            for (a,e),y in cm.items():
                for yy in range(hgt(a,e)+1,min(y+dy,hgt(a,e)+4)):
                    if y+dy-hgt(a,e)-1<=2 and m[e,a-X0]: put(a,yy,e,'snow_block')
        else: dy=int(H[bz,bx])+1-int(lo[0,1]) if int(lo[0,1])>int(nat[bz,bx]) else int(H[bz,bx])-int(nat[bz,bx]); TB.append((lo[0,0],lo[0,2]))
        for a,t in zip(c,nm): CL.add(tuple(a.tolist()))
        for a,t in zip(c,nm):
            k_=(int(a[0]),int(a[1]+dy),int(a[2]))
            if ('_log' in t or '_wood' in t): TRK.add(k_)
            elif k_ in TRK: continue
            put(*k_,t)
        mv+=1
    print('옮긴 옛 나무·쓰러진 통나무',mv,'(통나무',ly,')')
    # 새 가문비
    rg=random.Random(30); S='spruce_leaves[distance=%d,persistent=true,waterlogged=false]'; no=np.zeros((NZ,NX),bool); no|=(rig>0)|sled|pond|(water>-900)|~m; no=ndi.binary_dilation(no,iterations=6); no|=ndi.binary_dilation(_b,iterations=7)|(D['bank']<11)
    for x,z in TB: no[max(z-4,0):z+5,max(x-X0-4,0):x-X0+5]=1
    def spruce(x,z,t):
        y0=hgt(x,z)+1; put(x,y0-1,z,'dirt'); R_=min(1.6+t*.17,4.4); base=rg.choice((2,2,3)) if t>11 else 1; cells={}
        for y in range(t): put(x,y0+y,z,'spruce_log[axis=y]'); TRK.add((x,y0+y,z))
        tier=rg.choice((2,3)); 
        for y in range(base,t+2):
            u=(y-base)/(t+1-base); r=R_*(1-u)**.85; ph=(y-base)%tier; r=r-(.0 if ph==0 else .75*ph)
            r=0 if y>=t else max(r,1.0)
            for a in range(-5,6):
                for b in range(-5,6):
                    d=np.hypot(a,b)
                    if (a or b or y>=t) and d<=r+.25 and not(d>r-.35 and r>1.5 and rg.random()<.28): cells[(a,y,b)]=max(1,min(6,int(abs(a)+abs(b))))
        for (a,y,b),d in cells.items():
            if a+x-X0<0 or not(0<=b+z<NZ) or y0+y<=int(H[z+b,x+a-X0]): continue
            (x+a,y0+y,z+b) in TRK or 'log' in OV.get((x+a,y0+y,z+b),'') or 'wood' in OV.get((x+a,y0+y,z+b),'') or put(x+a,y0+y,z+b,S%d)
        for (a,y,b) in cells:
            if (a,y+1,b) not in cells and not(a==0 and b==0 and y<t) and rg.random()<.3 and OV.get((x+a,y0+y,z+b),'').startswith('minecraft:spruce_leaves'): put(x+a,y0+y+1,z+b,f'snow[layers={rg.choice((1,1,1,2))}]') if (x+a,y0+y+1,z+b) not in OV else None
    nt=0; NEW=[]
    for x,z,t in np.load('나무자리.npy').tolist():
        if no[z,x-X0]: continue
        h=H[z-1:z+2,x-X0-1:x-X0+2]
        if np.ptp(h)>2: continue
        no[z-2:z+3,x-X0-2:x-X0+3]=1; spruce(x,z,int(t+rg.choice((0,0,2)))); nt+=1; NEW.append((x,z))
    print('새 가문비',nt)
    # 금빛 등불 돌기둥: 둘레에서 가장 높은 자리
    LP=[(3888,650),(3856,622),(3838,520),(4082,842),(4196,812),(4262,768),(4370,745),(4470,735),(4566,752),(4688,694),(4745,690),(4900,680),(5018,742),(5072,808),(5186,842),(4400,440),(4330,390),(4240,330),(4205,250),(4180,170),(4700,1040),(4790,1060),(4905,1075),(5000,1105),(5120,1110),(3790,300)]; at=[]
    rd=np.load('지도_설원.npz'); W=np.s_[0:NZ,X0-2048:X0-2048+NX]; tn=rd['names'][rd['top'][W]]; bad=np.isin(tn,['dirt_path','coarse_dirt','water','stone_bricks'])&~m; bad=ndi.binary_dilation(bad|(rd['hf'][W]-64>=rd['hg'][W]-64)&~m,iterations=5)|(rd['tree'][W]>0)&~m|(rig>0)|sled|(water>-900)|(rd['art'][W]>0)&~m
    occ=np.zeros((NZ,NX),bool)
    for x,z in NEW+TB: occ[max(z-4,0):z+5,max(x-X0-4,0):x-X0+5]=1
    for n_,(x,z) in enumerate(LP):
        bst=None
        for b in range(-12,13):
            for a in range(-12,13):
                u,v=x+a,z+b; w=np.s_[v-2:v+3,u-X0-2:u-X0+3]
                if bad[w].any() or occ[w].any() or np.ptp(H[w])>1: continue
                sc=H[v,u-X0]-.12*np.hypot(a,b)
                if bst is None or sc>bst[0]: bst=(sc,u,v)
        if not bst: print('등불 자리 없음',x,z); continue
        _,x,z=bst; y=hgt(x,z); k=n_%4; at.append((x,y+1,z)); r=random.Random(n_)
        def lowfill(a,b,s,h=1):
            g_=hgt(x+a,z+b)
            for q_ in range(g_+1,y+1): put(x+a,q_,z+b,'stone_bricks')
            for q_ in range(h): put(x+a,y+1+q_,z+b,s)
        put(x,y,z,'stone_bricks'); 
        for a,b,f_ in((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
            if r.random()<.85: lowfill(a,b,f'{r.choice(("stone_brick_stairs","stone_brick_stairs","mossy_stone_brick_stairs"))}[facing={f_},half=bottom,shape=straight,waterlogged=false]')
        for a in(-1,1):
            for b in(-1,1):
                if r.random()<.45: lowfill(a,b,r.choice(('cobblestone_slab[type=bottom,waterlogged=false]','andesite_slab[type=bottom,waterlogged=false]','stone_brick_slab[type=bottom,waterlogged=false]')))
        put(x,y+1,z,'chiseled_stone_bricks'); sh=('stone_bricks','polished_andesite','cracked_stone_bricks')
        if k in(0,2):   # 금빛 머리등
            t=3 if k==0 else 4
            for q_ in range(2,t+1): put(x,y+q_,z,r.choice(sh))
            put(x,y+t+1,z,'ochre_froglight[axis=y]'); put(x,y+t+2,z,'stone_brick_slab[type=bottom,waterlogged=false]')
            for a,b,f_ in((1,0,'east'),(-1,0,'west'),(0,1,'south'),(0,-1,'north')): put(x+a,y+t+1,z+b,f'spruce_trapdoor[facing={f_},half=bottom,open=true,powered=false,waterlogged=false]')
        elif k==1:      # 부러진 기둥 위 등불, 옆에 쓰러진 토막
            for q_ in(2,3): put(x,y+q_,z,r.choice(sh))
            put(x,y+4,z,'lantern[hanging=false,waterlogged=false]'); g_=hgt(x+2,z+1); put(x+2,g_+1,z+1,'polished_andesite')
            if hgt(x+3,z+1)==g_: put(x+3,g_+1,z+1,'cracked_stone_bricks')
        else:           # 팔 달린 기둥에 매단 등불
            for q_ in(2,3,4): put(x,y+q_,z,r.choice(sh))
            d_=r.choice(((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south'))); put(x,y+5,z,'stone_bricks'); put(x+d_[0],y+5,z+d_[1],f'stone_brick_stairs[facing={d_[2]},half=top,shape=straight,waterlogged=false]'); put(x+d_[0],y+4,z+d_[1],'lantern[hanging=true,waterlogged=false]'); put(x,y+6,z,'stone_brick_slab[type=bottom,waterlogged=false]')
    print('등불 돌기둥',len(at),at)
    json.dump(at,open('등불자리.json','w'))
    # 썰매 터: 두 기둥 문과 통(배), 내려앉는 강가 등불
    SL=D['SL']; lo=D['lo']; x,z=[int(v) for v in SL[0]]; 
    for a,b in((-6,-1),(6,-1)):
        u,v=x+a,z+b; y=hgt(u,v)
        for q_ in range(1,6): put(u,y+q_,v,'spruce_log[axis=y]')
        put(u,y+6,v,'spruce_slab[type=bottom,waterlogged=false]'); s_=1 if a<0 else -1; put(u+s_,y+5,v,f'spruce_stairs[facing={"west" if a<0 else "east"},half=top,shape=straight,waterlogged=false]'); put(u+s_,y+4,v,'lantern[hanging=true,waterlogged=false]')
    u,v=x-8,z-2; y=hgt(u,v); put(u,y+1,v,'barrel[facing=up,open=false]'); BE.append(['barrel',u,y+1,v,[['spruce_boat',1]]*6]); put(u,y+1,v+1,'spruce_fence[east=false,north=true,south=false,waterlogged=false,west=false]') ; put(u,y+2,v+1,'lantern[hanging=false,waterlogged=false]')
    print('썰매 터',(x,hgt(x,z)+1,z),'배 통',(u,y+1,v))
    # 온천 쉼터: 물 밑 빛·거품, 바위 틈 모닥불(김), 통나무 긴 의자, 기울어진 지붕
    lv=int(D['lv']); wq=np.argwhere(water>-900); rr=random.Random(5); lit=[]
    for zz_,xx_ in wq:
        x,z=xx_+X0,zz_; y=int(water[zz_,xx_]); put(x,y-2,z,rr.choice(('gravel','tuff','smooth_basalt','andesite'))); put(x,y-1,z,'water[level=0]'); put(x,y,z,'water[level=0]')
        if (x*2+z*3)%7==0: put(x,y-2,z,'shroomlight'); lit.append((x,z))
        elif rr.random()<.07:
            put(x,y-2,z,'soul_sand'); put(x,y-1,z,'bubble_column[drag=false]'); put(x,y,z,'bubble_column[drag=false]')
    cf=[]; rm=np.argwhere(D['rim']); rr.shuffle(rmL:=rm.tolist())
    for zz_,xx_ in rmL:
        x,z=xx_+X0,zz_
        if all(np.hypot(x-a,z-b)>6 for a,b in cf) and len(cf)<4:
            y=hgt(x,z); put(x,y+1,z,'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); BE.append(['campfire',x,y+1,z,[]]); cf.append((x,z))
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if water[z+b,x+a-X0]<-900 and hgt(x+a,z+b)<=y: 
                    for q_ in range(hgt(x+a,z+b)+1,y+2): put(x+a,q_,z+b,rr.choice(('tuff','andesite','cobblestone','mossy_cobblestone')))
    bx,bz=4836,1064; y=hgt(bx,bz)
    print('온천 물칸',len(wq),'김',cf)
    BE.append(['chest',4521,31,931,[]])   # 유적 상자: 정본에도 엔티티가 없던 것
    # 옮긴 유적의 네모 잔디 판: 절반 넘게 눈으로
    zz_g,xx_g=np.mgrid[0:NZ,X0:X0+NX]; top_=tn; ga=(rig>1)&(top_=='grass_block'); da_=ndi.distance_transform_edt(~((rd['art'][W]>0))); r_=np.random.default_rng(77); ns_=ndi.gaussian_filter(r_.standard_normal((NZ,NX)),1.6); ns_/=ns_.std(); ga&=(ns_>-.55)|(da_>4); ga&=da_>=1; c_=0
    PL_=C.load_box
    for z,x in np.argwhere(ga):
        X=int(x)+X0; y=hgt(X,z); put(X,y,z,'snow_block'); c_+=1
        if rd['art'][W][z,x]==0: put(X,y+1,z,'air'); put(X,y+2,z,'air')
    print('잔디 판을 눈으로',c_); c_=0
    q=(xx_g>=3538)&(xx_g<=3605)&(zz_g>=678)&(zz_g<=752)&np.isin(top_,['grass_block','podzol','dirt','coarse_dirt','stone'])&~m&(da_>=2)&((top_=='grass_block')|(ns_>.2))
    for z,x in np.argwhere(q):   # 사당 11호 상자 안 맨 풀밭도 눈으로(사람 손 칸 옆은 그대로)
        X=int(x)+X0; y=hgt(X,z); 
        if rd['tree'][W][z,x]==0: put(X,y,z,'snow_block'); put(X,y+1,z,'air'); put(X,y+2,z,'air'); c_+=1
    print('사당 11호 풀밭을 눈으로',c_); c_=0
    for z,x in np.argwhere((D['bank']<3.6)&~m&np.isin(top_,['snow_block','snow'])): put(int(x)+X0,hgt(int(x)+X0,z),z,'packed_ice'); put(int(x)+X0,hgt(int(x)+X0,z)+1,z,'air'); c_+=1
    print('썰매 길 눈 블록',c_)
    k=list(OV); KS={}; o=np.array(k,np.int32); s=np.array([KS.setdefault(v,len(KS)) for v in OV.values()],np.int32); CLs=np.array([c for c in CL if c not in OV],np.int32).reshape(-1,3)
    io_ok=[ids([q])[0] for q in KS]; bad_=[q for q,i in zip(KS,io_ok) if io.REG.keys[i]!=q]; print('이름 순서 다른 상태',bad_[:5])
    np.savez_compressed('덧칸.npz',c=o,s=s,keys=np.array(list(KS)),clear=CLs); json.dump(BE,open('덧엔티티.json','w')); print('덧칸',len(o),'비울 칸',len(CLs),'상태',len(KS))
