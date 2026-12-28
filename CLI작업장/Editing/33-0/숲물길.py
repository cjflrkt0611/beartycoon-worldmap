"""33-0 숲마을을 가로지르는 둘째 물길: 서쪽 절벽 폭포 → 통나무 굴 밑 → 큰길 다리 → 동쪽 호수. 북문 굴 턱도 고침. → 합_숲물길.npz"""
from 도구 import *; import random; from scipy.interpolate import splprep, splev
R=random.Random(33); rg=np.random.default_rng(33); b_=(1312,1476,2680,2816,-40,74); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); B=Bd(A,O); V=B.V; X0,Y0,Z0=O; H,Z,X=V.shape
zz,xx=np.mgrid[b_[2]:b_[3],b_[0]:b_[1]].astype(np.float32); n0=names(A)
S=lambda x,y,z,n,**p: B.s(int(x),int(y),int(z),n,**p); G=lambda x,y,z: nx(V[int(y)-Y0,int(z)-Z0,int(x)-X0])
NAT={'grass_block','dirt','coarse_dirt','rooted_dirt','podzol','stone','andesite','tuff','gravel','moss_block','sand','clay','mud','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','diorite','granite','dirt_path'}
nat=np.isin(n0,list(NAT)); top=np.where(nat[:42].any(0),41-np.argmax(nat[:42][::-1],0),0)+Y0
# 땅 높이는 -9 둘레 층만(위 층 집 바닥이 땅으로 잡히지 않게 아래부터 이어진 높이)
g=np.zeros((Z,X),int)
for i in range(Z):
    for j in range(X):
        y=-12-Y0
        if not nat[y,i,j]: g[i,j]=-30; continue
        while y+1<H and nat[y+1,i,j]: y+=1
        g[i,j]=y+Y0
WAY=[(1337,2738),(1341,2736.5),(1347,2733.8),(1354,2733.2),(1362,2735),(1369,2738),(1373.5,2743.5),(1378,2749),(1385,2748.6),(1391,2745),(1397,2742.6),(1403,2741.2),(1409,2739.6),(1415,2736.8),(1421,2734.6),(1427,2735),(1432,2737.4),(1440,2739.5)]
tck,_=splprep(np.array(WAY).T,s=1.5); t=np.linspace(0,1,900); px,pz=splev(t,tck); seg=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))]
wob=ND.gaussian_filter1d(rg.normal(0,1,900),28); wob/=np.abs(wob).max(); hw=1.75+.55*wob; hw[seg<9]+=1.3*(1-seg[seg<9]/9); 
d2=(xx[...,None]-px)**2+(zz[...,None]-pz)**2 if False else None
D=np.full((Z,X),99.,np.float32); I=np.zeros((Z,X),int)
for q in range(0,900,2):
    e=np.hypot(xx-px[q],zz-pz[q]); m=e<D; D[m]=e[m]; I[m]=q
W_=hw[I]; lev=np.full(900,-9); lx=np.array(px)
for x_,l in((1425.5,-10),(1428,-11),(1430.5,-12),(1433,-13)): lev[(lx>x_)&(t>.5)]=l
LV=lev[I]; ns=ND.gaussian_filter(rg.normal(0,1,(Z,X)),2.2); ns/=np.abs(ns).max()
house=np.zeros((Z,X),bool); bad=TT['art'][A]&~nat|np.isin(n0,['oak_planks','spruce_planks'])
lg=np.char.endswith(n0,'_log')|np.char.endswith(n0,'_wood')
WOOD=lg[-10-Y0:-2-Y0].any(0); 
lake=np.char.startswith(n0,'water')[-14-Y0]&(xx>1432)
ch=D<=W_+ns*.35; ch&=~(lake); ban=D-W_-ns*.35
# 1) 둑 깎기: 물가에서 한 칸 멀어질 때마다 한 칸 오름(좁은 곳은 두 칸)
KEEP=lambda n: n.endswith(('_log','_wood','_planks','_stairs','_door','_fence','_glass','_pane','_trapdoor','_leaves','_wall','_bed','_terracotta','_wool')) or n in('lantern','shroomlight','barrel','chest')
cut=0
for i,j in np.argwhere((ban<9)&(g>-20)&~lake):
    x,z=j+X0,i+Z0; L=LV[i,j]; b=ban[i,j]; T=L if b<=0 else L+int(np.ceil(max(0,b)*(1.0+.35*ns[i,j])))
    if b>0 and g[i,j]<=T: continue
    if b>0 and WOOD[i,j]: continue
    y1=max(g[i,j],T)
    for y in range(T+1,y1+1):
        if not KEEP(G(x,y,z)): S(x,y,z,'air'); cut+=1
    # 위의 풀·소품 치우기
    for y in range(y1+1,y1+3):
        nm=G(x,y,z)
        if nm!='air' and TT['plant'][V[y-Y0,i,j]]: S(x,y,z,'air')
        elif b<=.6 and nm in('oak_leaves','azalea_leaves','flowering_azalea_leaves','stone_brick_wall','mossy_cobblestone_wall','pumpkin','jack_o_lantern','hay_block'): S(x,y,z,'air')
    if b>0: S(x,T,z,R.choice(['grass_block']*5+['moss_block']*2+['coarse_dirt']) if b>1.2 else R.choice(['mossy_cobblestone','moss_block','stone','gravel','grass_block','cobblestone','rooted_dirt']))
# 2) 물과 바닥
wat=np.zeros((Z,X),bool)
for i,j in np.argwhere(ch&(g>-20)):
    x,z=j+X0,i+Z0; L=LV[i,j]
    if WOOD[i,j] and G(x,L,z).endswith(('_log','_wood')) : 
        if not(1362<=x<=1374 and 2730<=z<=2746): continue        # 집 뿌리는 그대로, 통나무 굴 밑만 지남
    dep=2 if ban[i,j]<-1.1 else 1
    for y in range(L-dep-1,L-dep+1): S(x,y,z,R.choice(['gravel','gravel','stone','mossy_cobblestone','sand','clay','moss_block','cobblestone']) if y==L-dep else 'stone')
    for y in range(L-dep+1,L+1): S(x,y,z,'water')
    if G(x,L+1,z) in NAT: S(x,L+1,z,'air')
    wat[i,j]=1
print('깎은 칸',cut,'물 열',int(wat.sum()))
# 3) 폭포: 절벽 중턱 바위틈에서 떨어짐
yt=19; 
for z in range(2735,2741):
    w=abs(z-2737.6)
    for x in range(1326,1338):
        solid=lambda y: G(x,y,z) not in('air','cave_air') and 'water' not in G(x,y,z)
        # 굴 입
        for y in range(yt,yt+5):
            if w+abs(y-yt-1.2)*.55<=2.4+ns[z-Z0,x-X0] and x>=1326 and solid(y): S(x,y,z,'air')
fx={}
for z in range(2736,2740):
    # 물이 떨어질 앞자리: 절벽 앞면 바로 앞 칸
    x=1337
    ys=[y for y in range(-8,yt+1)]
    face=[max([x_ for x_ in range(1322,1345) if G(x_,y,z) not in('air','cave_air') and 'water' not in G(x_,y,z) and not TT['plant'][V[y-Y0,z-Z0,x_-X0]]] or [1322]) for y in ys]
    fx[z]=max(face[3:])+1
F=min(max(fx.values()),1336); print('폭포 앞면',fx,F)
for z in range(2736,2740):
    for x in range(1327,F+1):
        S(x,yt-1,z,'stone') if G(x,yt-1,z) in('air','cave_air') and x<F else None
        if x<F or True:
            for y in range(yt+1,yt+3): S(x,y,z,'air') if G(x,y,z) in NAT else None
        S(x,yt,z,'water',level='0')
    for y in range(-8,yt): S(F,y,z,'water',level='8')
    for x in range(F+1,1342):
        for y in range(-8,yt+1):
            if G(x,y,z) in NAT: S(x,y,z,'air')
# 폭포 양옆 바위(물길 턱) 받침
for z,dz in((2735,-1),(2740,1)):
    for x in range(1327,F+1):
        for y in range(-9,yt+2+int(ns[z-Z0,x-X0]*2)):
            if x>=F and y>-6 and (ns[(y*3+x)%Z,(z*7+y)%X]>-.12): continue
            if G(x,y,z) in('air','cave_air') or TT['plant'][V[y-Y0,z-Z0,x-X0]]: S(x,y,z,R.choice(['stone']*5+['andesite','mossy_cobblestone','tuff','cobblestone']))
for y in range(yt-1,-9,-1):          # 물 뒤 절벽 앞면을 물에 붙임
    for z in range(2736,2740):
        for x in range(F-1,1322,-1):
            if G(x,y,z) in('air','cave_air'): S(x,y,z,R.choice(['stone']*6+['tuff','andesite','mossy_cobblestone']))
            else: break
# 웅덩이와 물보라 돌
for i,j in np.argwhere((np.hypot(xx-1339.5,(zz-2737.5)*.8)<4.2)|((xx>=F)&(xx<1340)&(zz>=2736)&(zz<2740))):
    x,z=j+X0,i+Z0
    if x<F: continue
    for y in range(-8,-4):
        if G(x,y,z) in NAT and not(x==F and 2736<=z<2740): S(x,y,z,'air')
    S(x,-11,z,'gravel'); S(x,-12,z,'stone'); S(x,-10,z,'water'); S(x,-9,z,'water'); wat[i,j]=1
for (x,z) in((1342,2734),(1343,2741),(1340,2733),(1338,2742)):
    for y in range(-11,-7+(x%2)): S(x,y,z,R.choice(['mossy_cobblestone','stone','andesite']))
    wat[z-Z0,x-X0]=0
# 물길 안에 남은 말뚝·땅등
for i,j in np.argwhere(ban<=1.2):
    x,z=j+X0,i+Z0; L=LV[i,j]
    if xx[i,j]>=1424 and lake[i,j]: continue
    for y in range(L-1,L+4):
        nm=G(x,y,z)
        if nm.endswith('_fence') or nm in('shroomlight','lantern') or nm.endswith('_wall'):
            S(x,y,z,'water' if y<=L and wat[i,j] else 'air')
# 4) 새는 곳 막기
isw=lambda: np.char.startswith(names(V),'water')
for it in range(4):
    w=isw(); so=~(TT['air']|TT['plant'])[V]; fix=0
    for y,z,x in np.argwhere(w[-13-Y0:-7-Y0]&~np.char.startswith(n0,'water')[-13-Y0:-7-Y0]):
        y+=-13-Y0
        if x+X0>=1424 and y+Y0>LV[z,x]: continue
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            if not so[y,z+a,x+c]:
                if (x+X0>=1424) and ch[z+a,x+c]: continue        # 아래 층계로 떨어지는 물
                V[y,z+a,x+c]=b_id if (b_id:=B.id(R.choice(['mossy_cobblestone','moss_block','stone','cobblestone']))) else 0; fix+=1
        if not so[y-1,z,x]: V[y-1,z,x]=B.id('stone'); fix+=1
    print('새는 곳 막음',fix)
    if not fix: break
np.savez('_숲물길_중간.npz',ban=ban,LV=LV,g=g,wat=wat)
# 5) 큰길 다리: 두꺼운 통나무 보 둘에 널, 끝마다 등
def bridge(p,q,h,wd,deck='spruce_planks',beam='dark_oak_log',lamp=True):
    p,q=np.array(p,float),np.array(q,float); L=np.hypot(*(q-p)); u=(q-p)/L; v=np.array([-u[1],u[0]]); ax='x' if abs(u[0])>abs(u[1]) else 'z'; ends=[]
    for i,j in np.argwhere(np.hypot(xx-(p+q)[0]/2,zz-(p+q)[1]/2)<L):
        c=np.array([j+X0,i+Z0],float)-p; s,w=c@u,c@v
        if -.6<=s<=L+.6 and abs(w)<=wd+.5:
            x,z=j+X0,i+Z0
            for y in range(h+1,h+4):
                if G(x,y,z) in NAT or TT['plant'][V[y-Y0,i,j]]: S(x,y,z,'air')
            if G(x,h,z) in('air','water','cave_air') or ban[i,j]<4:
                e=abs(w)>wd-.5; S(x,h,z,beam if e else deck if (int(s)%5) else 'stripped_spruce_log',**({'axis':ax} if e else {} if int(s)%5 else {'axis':'z' if ax=='x' else 'x'}))
                if e and G(x,h-1,z) in('air',): S(x,h-1,z,'spruce_trapdoor',half='top',open='false',facing='north') if False else None
    if lamp:
        for s in(0,L):
            for w in(-wd-1,wd+1):
                ROAD={'cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','andesite','stone','spruce_planks','coarse_dirt','gravel'}
                for k in range(7):          # 길 밖 첫 칸
                    x,z=np.round(p+u*s+v*(w+np.sign(w)*k)).astype(int); yy=[q for q in range(h-3,h+2) if G(x,q,z) not in('air','water') and not TT['plant'][V[q-Y0,z-Z0,x-X0]]]; 
                    if yy and G(x,max(yy),z) in('grass_block','moss_block','dirt') and max(yy)<=h: break
                else: continue
                y=max(yy)+1; h1=y-1; S(x,y,z,'dark_oak_fence'); S(x,y+1,z,'dark_oak_fence'); S(x,y+2,z,'lantern'); continue
                while G(x,y,z) in('air','water') and y>h-6: S(x,y,z,'dark_oak_log',axis='y'); y-=1
                S(x,h+1,z,'dark_oak_fence'); 
                if (s==0)==(w<0): S(x,h+2,z,'lantern')
bridge((1404.5,2735.5),(1410.5,2744.5),-6,2.5)
# 통나무 하나 걸친 다리: 동쪽(집 뒤 두렁길), 굴 앞
def logb(p,q,h):
    p,q=np.array(p,float),np.array(q,float); L=np.hypot(*(q-p)); u=(q-p)/L; ax='x' if abs(u[0])>abs(u[1]) else 'z'
    for s in np.linspace(0,L,int(L*3)):
        for w in(-.5,.5):
            x,z=np.round(p+u*s+np.array([-u[1],u[0]])*w).astype(int); S(x,h,z,'stripped_dark_oak_log' if R.random()<.3 else 'dark_oak_log',axis=ax)
            for y in(h+1,h+2):
                if G(x,y,z) in NAT or TT['plant'][V[y-Y0,z-Z0,x-X0]]: S(x,y,z,'air')
logb((1421,2730),(1421,2739),-7); logb((1382,2744),(1383,2753),-7)
# 6) 북문 굴 끝: 두 칸 턱을 완만한 흙 경사로
for z in range(2744,2752):
    h=-7-(z-2744)//2-0
    for x in range(1364,1373):
        w=abs(x-1368)-(z-2744)*.12
        if w>3.6: continue
        hh=h-(1 if w>2.6 else 0)
        if hh<=-9: continue
        if x in range(1366,1371) and z==2744: continue
        for y in range(-9,hh+1):
            if G(x,y,z) in('air','grass_block','dirt','moss_carpet','short_grass') or TT['plant'][V[y-Y0,z-Z0,x-X0]] or y==hh and G(x,y,z) in NAT: S(x,y,z,'dirt' if y<hh else R.choice(['mossy_cobblestone','cobblestone','stone_bricks','mossy_stone_bricks','coarse_dirt']) if w<=1.8 else 'grass_block')
        for y in range(hh+1,hh+4):
            if TT['plant'][V[y-Y0,z-Z0,x-X0]]: S(x,y,z,'air')
# 물가 풀
w=isw()
for i,j in np.argwhere((ban>0)&(ban<2.6)&(xx<1434)):
    y=[k for k in range(-13,2) if G(j+X0,k,i+Z0) in('grass_block','moss_block') and G(j+X0,k+1,i+Z0)=='air']
    if not y or R.random()>.34: continue
    y=y[-1]; x,z=j+X0,i+Z0; adj=any(w[y-Y0,i+a,j+c] for a,c in((1,0),(-1,0),(0,1),(0,-1)))
    if adj and R.random()<.25:
        for k in range(1,R.randint(2,4)): S(x,y+k,z,'sugar_cane')
    else: S(x,y+1,z,R.choice(['fern','short_grass','fern','lily_of_the_valley','blue_orchid','moss_carpet']))
for i,j in np.argwhere(wat):
    if R.random()<.05 and G(j+X0,LV[i,j]+1,i+Z0)=='air' and LV[i,j]==-9: S(j+X0,-8,i+Z0,'lily_pad')
N=orphan(V,A); V[:]=N
chg=V!=A; print('이음',connect(V,chg),'받침',support(V,chg))
w=np.char.startswith(names(V),'water'); op=(TT['air']|TT['plant'])[V]; nw=w&~np.char.startswith(n0,'water'); lv=np.zeros(V.shape,int); kk=np.array([ 'level=8' in k or any(f'level={q}' in k for q in range(1,8)) for k in io.REG.keys]+[False]); src=nw&~kk[V]
side=sum(int((src[1:-1,1:-1,1:-1]&np.roll(op,(a,c),(1,2))[1:-1,1:-1,1:-1]).sum()) for a,c in((1,0),(-1,0),(0,1),(0,-1))); bel=int((src[1:]&op[:-1]).sum()); print('샘물 옆 빈칸(층계 폭포 자리 포함)',side,'아래 빈칸',bel)
q=np.argwhere(src[1:-1,1:-1,1:-1]&(np.roll(op,1,1)|np.roll(op,-1,1)|np.roll(op,1,2)|np.roll(op,-1,2))[1:-1,1:-1,1:-1])+1; print([(int(x+X0),int(y+Y0),int(z+Z0)) for y,z,x in q][:20])
lst('합_숲물길',A,V,O); topmap(np.where(np.char.endswith(names(V),'_leaves'),AIR,V),O,'_숲물길위.png',8,20)
eyes(V,O,[('폭포와 못',(1349,-6,2735),(1335,4,2737.5),85),('굴 밑을 지나는 물',(1362,-4.5,2731),(1372,-8,2742),85),('큰길 다리',(1398,-3.4,2734),(1409,-7,2741),85),('다리 위에서 서쪽',(1407,-3.4,2740),(1390,-8,2745),85),('동쪽 호수로',(1441,-6,2745),(1426,-9,2735),80),('북문 굴 앞',(1372,-5,2758),(1368,-5,2744),75)],'_숲물길.png')
