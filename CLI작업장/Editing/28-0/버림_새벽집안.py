"""새벽녘 시안: 길가 살림집·텃밭·장터·어귀 문. 정본 쓰기 0"""
from 짓기 import *; import 그림도구 as T, 지금그림 as J
J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215)); V,O=J.load('로비'); B=Bd(V,O); G0=B.gnd(); r=np.random.default_rng(7)
N0=NM[V]; surf=N0[G0-O[1],np.arange(G0.shape[0])[:,None],np.arange(G0.shape[1])[None]]
ROAD=np.isin(surf,['stone_bricks','cobblestone','andesite','cracked_stone_bricks','mossy_cobblestone','mossy_stone_bricks','stone_brick_slab','gravel'])
nat=np.isin(surf,['grass_block','dirt','stone','coarse_dirt','moss_block','podzol','sand','gravel','andesite','diorite','granite','tuff','deepslate','clay'])
# (x,z,앞,폭,깊이,층,지붕,박공앞)
H=[(3092,3160,'south',9,9,2,'벽돌',0),(3107,3159,'south',11,9,2,'가문비',1),(3098,3176,'north',9,8,1,'진흙',0),(3113,3177,'north',9,7,1,'너와',1),
 (3061,3172,'east',9,9,2,'청록',0),(3060,3186,'east',11,9,2,'벽돌',1),(3079,3181,'west',9,8,2,'석판',0),
 (2976,3175,'south',11,9,2,'너와',0),(2992,3174,'south',9,9,1,'벽돌',1),(3006,3180,'south',9,8,2,'진흙',0),
 (3046,3250,'west',9,9,2,'너와',1),(3046,3264,'west',11,8,1,'벽돌',0),(3026,3256,'east',9,9,2,'가문비',0),(3062,3247,'east',9,8,2,'진흙',1),(3084,3247,'west',9,8,1,'청록',0),
 (3100,3110,'west',9,8,1,'벽돌',0),(3114,3113,'west',9,9,2,'너와',1),
 (3104,3036,'south',9,9,2,'벽돌',1),(3119,3032,'south',11,9,1,'진흙',0),(3134,3034,'south',9,9,2,'석판',0),
 (3186,3196,'south',11,9,2,'벽돌',0),(3202,3194,'south',9,9,1,'너와',1),(3184,3250,'east',9,9,2,'가문비',0),(3186,3236,'east',9,9,1,'벽돌',1),(3214,3268,'north',11,9,2,'진흙',0),(3232,3270,'north',9,9,2,'석판',1)]
LANE=[[(3118,3146),(3128,3136),(3142,3130),(3160,3122),(3178,3110),(3198,3098),(3222,3092),(3240,3086)],[(3142,3130),(3150,3112),(3156,3096),(3150,3086)],[(3012,3294),(3000,3288),(2990,3278),(2988,3300),(2992,3320)],[(3000,3182),(2985,3180),(2965,3184)],[(3070,3165),(3070,3200)],[(3036,3246),(3036,3276)]]
def pts(L):
    o=[]
    for a,b in zip(L,L[1:]):
        n=max(abs(b[0]-a[0]),abs(b[1]-a[1])); o+=[(int(round(a[0]+(b[0]-a[0])*i/n)),int(round(a[1]+(b[1]-a[1])*i/n))) for i in range(n)]
    return o+[L[-1]]
lane=np.zeros(G0.shape,bool); LP=[pts(L) for L in LANE]
for L in LP:
    for x,z in wide(L,2): lane[z-O[2],x-O[0]]=1
RF=list(ROOF); H=[(h[0],h[1],h[2],h[3],h[4],h[5],h[6],h[7]) for h in H]
for L in LP:
    for i in range(2,len(L)-1,2):
        x,z=L[i]; a,b=L[max(0,i-4)],L[min(len(L)-1,i+4)]; t=np.array([b[0]-a[0],b[1]-a[1]],float)
        for sg in(1,-1):
            nx,nz=-t[1]*sg,t[0]*sg; f=('west' if nx>0 else 'east') if abs(nx)>abs(nz) else ('north' if nz>0 else 'south'); k=int(r.integers(4,7)); d=DI[f]; w=int(r.choice([9,9,11])); H.append((x-d[0]*k,z-d[1]*k,f,w,int(r.integers(8,10)),int(r.choice([1,2,2])),RF[r.integers(6)],int(r.random()<.45)))
occ=np.zeros(G0.shape,bool); door=[]; bad=0
for n,(x,z,f,w,l,fl,rf,ga) in enumerate(H):
    q=Fr(B,x,0,z,f); c=[q.w(u,v) for u in range(-w//2,w//2+2) for v in range(-2,l+1)]; ii=np.array([(b-O[2],a-O[0]) for a,b in c]); g=G0[ii[:,0],ii[:,1]]; y=int(np.percentile(g,40)); nb=int((~nat[ii[:,0],ii[:,1]]).sum()); 
    if lane[ii[:,0],ii[:,1]].any() or nb>6 or np.percentile(g,95)-np.percentile(g,5)>6.5 or occ[ii[:,0],ii[:,1]].any(): bad+=1; continue
    # 집터 나무 걷기 + 터 고르기
    for a,b in c:
        i,j=b-O[2],a-O[0]
        for h in range(y+1,y+26):
            if N0[h-O[1],i,j] in('oak_leaves','oak_log','oak_wood','spruce_leaves','dark_oak_leaves','spruce_log','grass_block','dirt','stone','short_grass','bush','dark_oak_wood','spruce_wood','azalea_leaves','flowering_azalea_leaves'): B.s(a,h,b,'air')
        for h in range(int(G0[i,j]),y+1): B.s(a,h,b,'dirt' if h<y else 'grass_block')
        if G0[i,j]>=y: B.s(a,y,b,'grass_block')
    house(B,x,y,z,f,w,l,fl,rf,bool(ga),n); occ[ii[:,0].min():ii[:,0].max()+1,ii[:,1].min():ii[:,1].max()+1]=1; d=q.w(0,-3); door.append((d,y))
print('집',len(door),'못 놓음',bad)
G=B.gnd()
for L in LP:
    lay(B,G,[q for q in wide(L,2) if not occ[q[1]-O[2],q[0]-O[0]]],r)
    for i in range(6,len(L),17): x,z=L[i][0]+3,L[i][1]+1; (lamp(B,x,int(G[z-O[2],x-O[0]]),z) if not occ[z-O[2],x-O[0]] and nat[z-O[2],x-O[0]] else None)
ROAD|=lane&~occ
block=occ|(~nat&~ROAD); block=ND.binary_dilation(block&~ROAD)
for (d,y) in door:
    block[d[1]-O[2]-1:d[1]-O[2]+2,d[0]-O[0]-1:d[0]-O[0]+2]=0
    p=route(B,G,d,ROAD,occ|(~nat&~ROAD)); lay(B,G,wide(p),r); 
    if not p: print('길 못 이음',d)
    if p and len(p)>4: lamp(B,p[len(p)//2][0]+2,int(G[p[len(p)//2][1]-O[2],p[len(p)//2][0]+2-O[0]]),p[len(p)//2][1])
# 광장: 두 고리 사이와 앞마당 바닥
cx,cz=3117,3219
for x in range(3040,3165):
    for z in range(3178,3262):
        i,j=z-O[2],x-O[0]; d=np.hypot(x-cx,z-cz); e=np.hypot(x-3068,z-3221)
        if (d<46 or 13<e<24 or (3068<x<3110 and abs(z-3219)<20)) and e>13 and surf[i,j] in('grass_block','dirt') and not occ[i,j] and abs(int(G[i,j])-89)<=1 and (d>33):
            ring=int(d)%9==0; lay(B,G,[(x,z)],r,('polished_andesite',) if ring else ('stone_bricks','stone_bricks','andesite','cobblestone','stone_bricks'))
for x,z,f,c in((3088,3197,'south','red'),(3096,3188,'south','yellow'),(3086,3242,'north','blue'),(3100,3254,'north','orange'),(3150,3245,'west','green')): 
    if occ[z-O[2]-4:z-O[2]+5,x-O[0]-4:x-O[0]+5].any(): continue
    y=int(G[z-O[2],x-O[0]]); stall(B,x,y,z,f,c)
cnt=0                                                       # 집 옆 텃밭: 빈 평지에
for _ in range(4000):
    if cnt>=9: break
    L=LP[r.integers(len(LP))]; x,z=L[r.integers(len(L))]; w,h=int(r.integers(8,13)),int(r.integers(7,11)); x0=x+int(r.integers(-28,18)); z0=z+int(r.integers(-28,18)); i0,j0=z0-O[2],x0-O[0]
    if i0<3 or j0<3 or i0+h+3>=G.shape[0] or j0+w+3>=G.shape[1]: continue
    q=np.s_[i0-2:i0+h+3,j0-2:j0+w+3]
    if occ[q].any() or ROAD[q].any() or not nat[q].all() or np.ptp(G[q])>3: continue
    garden(B,G,x0,x0+w,z0,z0+h,r); occ[q]=1; cnt+=1
print('텃밭',cnt)
y=int(G[3184-O[2],2962-O[0]]); arch(B,2962,y,3184,'west')
save('새벽안.npz',B); ch=B.V!=V; print('바뀐 칸',int(ch.sum()))
