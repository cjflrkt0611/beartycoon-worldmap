"""독립 검토 지적 고침 → 합_고침.npz (자리마다 상자를 읽어 고치고 한 목록으로)"""
from 틀 import *
B={'광1':(3215,3262,3225,3256,86,112),'광3':(1115,1160,2505,2540,-12,20),'광5':(1080,1126,1210,1250,38,76),'광6':(5010,5054,1980,2020,20,74),'광7':(4038,4070,476,527,-20,20),'광8':(3294,3340,5185,5234,-18,18),'광9':(1848,1900,4437,4495,-15,26)}
G=lambda n,**p:io.REG.get(n,**p); r=np.random.default_rng(36); R_=[]
for t,b in B.items():
    A=rdw(*b); V=A.copy(); O=(b[0],b[4],b[2]); at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); nm=lambda x,y,z:io.REG.names[int(V[at(x,y,z)])]; soft=lambda x,y,z:bool((TT['air']|TT['plant'])[V[at(x,y,z)]])
    def s(x,y,z,n,**p): V[at(x,y,z)]=G(n,**p)
    if t=='광5':     # 막음 앞 난간 한 단 더
        import 마무리도구 as MD
        print('난간',[(x,nm(x,43,1237),nm(x,44,1237)) for x in range(1098,1105)])
        for x in range(1099,1104):
            if nm(x,44,1237) in('air','cave_air') and nm(x,43,1237).endswith('_wall'): s(x,44,1237,'polished_blackstone_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')
        print('이음',MD.connect(V,V!=A))
    if t=='광7':
        for z,y0 in((519,-10),(520,-9),(521,-8),(522,-7)):
            top=max(y for y in range(-12,12) if any(not soft(x,y,z) for x in(4052,)) and any(not soft(x,y,z) for x in(4054,)))
            for y in range(y0-1,top+1):
                if soft(4053,y,z): s(4053,y,z,'packed_ice')
        for y in(-14,-13,-12):
            if soft(4046,y,518): s(4046,y,518,'packed_ice')
        for y in range(0,20):
            if not soft(4054,y,498): continue
            if sum(not soft(4054+a,y,498+c) for a,c in((1,0),(-1,0),(0,1),(0,-1)))>=3: s(4054,y,498,'packed_ice')
            else: break
    if t=='광3':
        for y in(-5,-4): s(1121,y,2522,'tuff') if soft(1121,y,2522) else None
    if t=='광1':
        for y in range(96,104): s(3230,y,3239,'iron_chain',axis='y',waterlogged='false') if soft(3230,y,3239) else print('사슬 자리 막힘',y,nm(3230,y,3239))
        print('사슬 위',nm(3230,104,3239),'사슬 밑',nm(3230,95,3239),nm(3230,94,3239))
        AR0=Path('../../../output/월드정본/BearTycoon_W07_건축배치_정본_20261230_1839/dimensions/minecraft/overworld/region'); A0=CC.C.load_box(AR0,*b)[:V.shape[0],:V.shape[1],:V.shape[2]]
        for c,(x,y,z) in(((3238,90,3241),(3232,90,3236)),((3239,90,3243),(3248,90,3235)),((3224,100,3231),(3246,90,3234))):   # 없어진 초를 가까운 벽 밑 바닥으로
            i=int(A0[at(*c)]); q=[(abs(a)+abs(d),x+a,z+d) for a in range(-5,6) for d in range(-5,6) if b[0]<=x+a<b[1] and b[2]<=z+d<b[3] and nm(x+a,90,z+d) in('air','cave_air') and nm(x+a,89,z+d) in('stone','andesite','tuff','cobblestone','moss_block','stone_bricks','mossy_cobblestone')]; print('초',io.REG.keys[i],min(q)[1:]); _,xx,zz=min(q); V[at(xx,90,zz)]=i
        so=(TT['air']|TT['plant']); d=np.isin(names(V),['dirt','coarse_dirt','rooted_dirt']); d[:,:, :3230-O[0]]=False; e=np.zeros(V.shape,bool); E=so[V]
        for sh,ax in((1,1),(-1,1),(1,2),(-1,2)): e|=np.roll(E,sh,ax)
        zz,xx=np.meshgrid(np.arange(b[2],b[3]),np.arange(b[0],b[1]),indexing='ij'); d&=e&((zz>=3241)&(zz<=3253)&(xx>=3232)&(xx<=3250))[None]; P=np.argwhere(d); print('굴 안 맨 흙',len(P)); [V.__setitem__(tuple(p),G('mossy_cobblestone' if r.random()<.3 else 'cobblestone' if r.random()<.4 else 'stone')) for p in P]
    if t=='광9':
        q=np.argwhere(names(V)=='mud'); c=0
        for y,z,x in q:
            if 1852<=x+O[0]<=1870 and abs(z+O[2]-4467)<=4 and y+O[1]==-6: V[y,z,x]=G('packed_mud'); c+=1
        print('굴 바닥 진흙',c)
    if t=='광6':      # 마당 밑 옹벽: 안산암·조약돌 섞고 발치에 돌비탈
        n3=noise(V.shape,1.7,5); n=names(V); E=(TT['air']|TT['plant'])[V]; face=np.zeros(V.shape,bool); face[:,:,1:]|=E[:,:,:-1]; face[:,:-1]|=E[:,1:]; m=(n=='stone')&face; yy,zz,xx=np.indices(V.shape); m&=(yy+O[1]>=34)&(yy+O[1]<=43)&(zz+O[2]>=2000)&(zz+O[2]<=2015)&(xx+O[0]>=5022)&(xx+O[0]<=5036); print('옹벽 겉',int(m.sum()))
        V[m&(n3>.1)]=G('andesite'); V[m&(n3<-1.1)]=G('cobblestone')
        for z in range(2001,2013):                      # 발치 돌비탈: 벽에서 멀어질수록 낮게
            fx=next((x for x in range(5020,5034) if not soft(x,42,z)),None)
            if fx is None: continue
            for k in range(1,5):
                x=fx-k; g=next((y for y in range(43,21,-1) if not soft(x,y,z)),None)
                if g is None: continue
                h=int(round(42-k*2-1.2*n3[20,z-O[2],x-O[0]]))
                for y in range(g+1,min(h,g+7)+1): s(x,y,z,'andesite' if n3[y-O[1],z-O[2],x-O[0]]>.1 else 'stone')
    if t=='광8':      # 남쪽 기둥 바깥면: 벽돌·이끼 돌 섞기
        n3=noise(V.shape,1.5,8); n=names(V); E=(TT['air']|TT['plant'])[V]; f=np.zeros(V.shape,bool); f[:,:-1]|=E[:,1:]; zz=np.indices(V.shape)[1]+O[2]; m=f&(n=='dark_prismarine')&(zz>=5221); print('해문 남쪽 겉',int(m.sum())); V[m&(n3>.25)]=G('prismarine_bricks'); V[m&(n3<-1.0)]=G('prismarine')
    m=V!=A; print(t,'고친 칸',int(m.sum()),collections.Counter(f'{a}→{c}' for a,c in zip(names(A[m]).tolist(),names(V[m]).tolist())).most_common(8),'뜬 것',len(뜬것(V,A,O)))
    np.savez('_고침'+t+'.npz',V=V) if 0 else None
    y,z,x=np.nonzero(m); R_+=[(int(c)+O[0],int(a)+O[1],int(b_)+O[2],int(A[a,b_,c]),int(V[a,b_,c])) for a,b_,c in zip(y,z,x)]
    if t in('광6','광8') and m.any(): PIC=globals().setdefault('PIC',[]); 찍기(V,O,[(t+' 고침',(5012.,34.,2016.),(5030.,42.,2004.),75) if t=='광6' else (t+' 고침',(3326.,-3.,5231.),(3311.,3.,5222.),80)],f'_고침{t}.png',cols=1)
    if t=='광6': r0,D0=걷기(A,O,(5011,28,2010),{}); r1,D1=걷기(V,O,(5011,28,2010),{'포탈':(5039,45,1999)}); print('광6 걸음',len(D0),len(D1),r1)
Q=np.array(R_); u,i=np.unique(Q[:,3:].T.ravel(),return_inverse=True); k=len(Q); np.savez_compressed('합_고침.npz',c=Q[:,:3].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[int(j)] for j in u])); print('합_고침',k)
