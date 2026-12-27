"""새벽녘 2차 시안: 집 대신 천막·노점. 광장 둘레 장터, 길가 노점, 잔치 천막과 야영 천막촌. 정본 쓰기 0"""
from 짓기 import *; import 지금그림 as J
J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215)); V,O=J.load('로비'); B=Bd(V,O); G=B.gnd(); r=np.random.default_rng(11)
N0=NM[V]; I_,J_=np.arange(G.shape[0])[:,None],np.arange(G.shape[1])[None]; surf=N0[G-O[1],I_,J_]
ROAD=np.isin(surf,['stone_bricks','cobblestone','andesite','cracked_stone_bricks','mossy_cobblestone','mossy_stone_bricks','stone_brick_slab','gravel']); soil=np.isin(surf,['grass_block','dirt','coarse_dirt','moss_block','podzol'])
up=np.stack([N0[np.clip(G-O[1]+k,0,V.shape[0]-1),I_,J_] for k in range(1,9)]); PL=['air','short_grass','tall_grass','bush','fern','dandelion','poppy','oxeye_daisy','cornflower','azure_bluet','leaf_litter','moss_carpet','large_fern','pink_petals','wildflowers','allium','orange_tulip','pink_tulip','white_tulip','red_tulip','lily_of_the_valley','firefly_bush','short_dry_grass']
free=soil&np.isin(up,PL).all(0); occ=~free
PAL=[('orange','white'),('pink','white'),('yellow','white'),('light_blue','white'),('red','white'),('orange','yellow'),('magenta','pink'),('cyan','white')]
GOOD={'과일':['melon','pumpkin','barrel','composter'],'꽃':['potted_poppy','potted_dandelion','potted_azure_bluet','potted_allium','flowering_azalea'],'그릇':['decorated_pot','flower_pot','decorated_pot','cauldron'],'천':['pink_wool','light_blue_wool','yellow_wool','lime_wool'],'빵':['hay_block','cake','barrel','smoker'],'책':['bookshelf','lectern','chiseled_bookshelf','bookshelf'],'장난감':['jack_o_lantern','note_block','target','slime_block']}
W=lambda c:c+'_wool'
def base(q,us,vs,floor=None):
    """바닥: 아래 흙 채움, 위 비움"""
    for u in us:
        for v in vs:
            for h in range(-4,0): q.p(u,v,h,'dirt')
            q.p(u,v,0,floor[(u+v)%len(floor)] if floor else 'grass_block')
            for h in range(1,9): q.p(u,v,h,'air')
def goods(q,H,k,v0=0):
    g=GOOD[list(GOOD)[k%7]]
    for u in range(-H+1,H):
        q.p(u,v0,1,'barrel' if (u+k)%3==0 else 'spruce_planks',**({'facing':'up','open':'false'} if (u+k)%3==0 else {}))
        if r.random()<.62: q.p(u,v0,2,g[r.integers(len(g))])
    for u in(-H+1,H-1): q.p(u,v0+2,1,g[r.integers(len(g))]); 
    if r.random()<.6: q.p(H-1,v0+2,2,g[r.integers(len(g))])
def nojeom(q,k,c,H=2):
    """노점: 앞 계산대, 줄무늬 차양. 모양 셋"""
    a,b=c; base(q,range(-H,H+1),range(0,4),['dirt_path','coarse_dirt','dirt_path']); sty=k%3; col=lambda u:W(a if u%2==0 else b)
    for u in(-H,H):
        for v in(0,3):
            for h in range(1,4+(sty==1 and v==3)): q.p(u,v,h,'stripped_spruce_log' if sty==2 else 'spruce_fence')
    if sty==0:                                             # 맞배 차양
        for u in range(-H-1,H+2):
            for v,h in((-1,4),(0,5),(1,6),(2,6),(3,5),(4,4)): q.p(u,v,h,col(u))
        for u in(-H,H): q.p(u,0,4,'spruce_fence'); q.p(u,3,4,'spruce_fence')
    elif sty==1:                                           # 앞으로 기운 차양
        for u in range(-H-1,H+2):
            for v,h in((-2,3),(-1,4),(0,4),(1,5),(2,5),(3,6)): q.p(u,v,h,col(u))
        for u in(-H,H): q.p(u,3,5,'spruce_fence')
    else:                                                  # 평평한 차양, 물결 끝단
        for u in range(-H-1,H+2):
            for v in range(-1,5): q.p(u,v,4,col(u))
            q.p(u,-1,3,W(a)) if u%2==0 else None
        for v in range(1,4,2): q.p(-H-1,v,3,W(b)); q.p(H+1,v,3,W(b))
    goods(q,H,k); q.p(0,1 if sty else 1,5 if sty==0 else 4 if sty==1 else 3,'lantern',hanging='true')
def tent(q,k,c,H=3,L=6):
    """맞배 천막: 앞이 트이고 안에 깔개·침낭"""
    a,b=c; T=H+2; base(q,range(-H,H+1),range(0,L),['coarse_dirt','dirt_path']); 
    for v in range(L):
        m=W(a if (v%3!=1) else b)
        for s in(-1,1):
            q.p(s*H,v,1,m); q.p(s*H,v,2,m)
            for i in range(1,H+1): q.p(s*(H-i),v,2+i,m)
    for v in(L-1,):
        for h in range(1,2+H):
            for u in range(-H+max(0,h-2)+0,H-max(0,h-2)+1): q.p(u,v,h,W(b))
    for h in range(1,2+H):                                 # 앞자락: 양옆만 드리움
        e=H-max(0,h-2)
        for u in range(-e,e+1):
            if abs(u)>=max(1.5,e-.5) or h>=4 and abs(u)>=1: q.p(u,0,h,W(b))
    for v in(-1,L): q.p(0,v,T,'dark_oak_fence') if v<0 else None
    q.p(0,-1,T-1,'lantern',hanging='true')
    for u in range(-H+1,H):
        for v in range(1,L-1): q.p(u,v,1,(a if (u+v)%2 else b)+'_carpet') if abs(u)<2 else None
    q.p(-H+1,L-2,1,'barrel',facing='up',open='false'); q.p(H-1,L-2,1,W('red')); q.p(H-1,L-3,1,W('white'))
def yurt(q,k,c,R=4):
    """둥근 천막: 흰 벽 + 무늬 띠 + 층진 고깔 지붕"""
    a,b=c; rg=range(-R-1,R+2); 
    for u in rg:
        for v in rg:
            d=np.hypot(u,v); v_=v+R
            if d<=R+.4:
                for h in range(-4,0): q.p(u,v_,h,'dirt')
                q.p(u,v_,0,'spruce_planks'); 
                for h in range(1,10): q.p(u,v_,h,'air')
                if d>R-.6:
                    t=int((np.arctan2(v,u)+np.pi)*R)%4
                    for h in(1,2,3): q.p(u,v_,h,'stripped_spruce_log' if t==0 else W('white') if h!=3 else W(a))
                else: q.p(u,v_,1,'white_carpet' if int(d)%2 else a+'_carpet')
            for h,q_ in((4,R+1),(5,R-.4),(6,R-1.8),(7,R-3)):
                if q_-1.7<d<=q_+.4 or (h==7 and d<=q_+.4): q.p(u,v_,h,W(a) if int((np.arctan2(v,u)+np.pi)/np.pi*4)%2 or h==7 else W('white'))
    for u in(-0,): 
        for h in(1,2,3): q.p(u,0,h,'air')
    q.p(-1,-1,3,'air'); q.p(0,R,8,'dark_oak_fence'); q.p(0,R,9,W(a)); q.p(0,R,1,'campfire',lit='false'); q.p(1,-1,1,'spruce_fence'); q.p(1,-1,2,'lantern'); q.p(-1,-1,1,'potted_poppy')
def big(q,c,R=11):
    """잔치 천막: 둥근 줄무늬 큰 천막, 옆은 걷어 올려 트임"""
    a,b=c; C0=R; M=16; 
    for u in range(-R-1,R+2):
        for v in range(-R-1,R+2):
            d=np.hypot(u,v); t=(np.arctan2(v,u)+np.pi)/(2*np.pi)*M; s=int(t)%2
            if d<=R+.4:
                for h in range(-5,0): q.p(u,v+C0,h,'dirt')
                q.p(u,v+C0,0,'spruce_planks' if d<R-3 and int(d)%4 else 'stripped_spruce_wood' if d<R-3 else 'dirt_path')
                for h in range(1,18): q.p(u,v+C0,h,'air')
            if d<=R+1.2:
                hh=6+9.5*(1-min(1,d/(R+1)))**1.35; h1=6+9.5*(1-min(1,(d+1)/(R+1)))**1.35 if d<R else hh
                for h in range(int(h1),int(hh)+1): q.p(u,v+C0,h,W(a if s else b))
                if d>R: 
                    if s: q.p(u,v+C0,5,W(a))
            if R-.6<d<=R+.4:
                if abs(t%2-1)<.16 or d>0 and (t%2)<.16:
                    for h in range(1,6): q.p(u,v+C0,h,'stripped_spruce_log')
                elif s and abs((np.degrees(np.arctan2(v,u))+90+180)%360-180)>40:
                    for h in range(1,6): q.p(u,v+C0,h,W(b)) if h>3 or d>0 else None
    for h in range(1,20): q.p(0,C0,h,'stripped_dark_oak_log')
    for i in range(4): [q.p(1+j,C0,19-i,W(a)) for j in range(4-abs(i-1)*1)]
    for n,(u,v) in enumerate(((-5,-3),(5,-3),(-5,4),(5,4),(0,6),(0,-6))):
        for k in(-1,0,1): q.p(u+k,v+C0,1,'spruce_slab',type='top'); q.p(u+k,v+C0-1,1,'spruce_stairs',facing='back'); q.p(u+k,v+C0+1,1,'spruce_stairs',facing='front')
        q.p(u,v+C0,2,['cake','lantern','potted_poppy'][n%3])
    for u,v in((-3,0),(3,0),(0,-3),(0,3)): q.p(u,v+C0,8,'lantern',hanging='true'); q.p(u,v+C0,9,'dark_oak_fence'); q.p(u,v+C0,10,'dark_oak_fence')
def cart(q,k,c):
    base(q,range(-2,3),range(0,3)); 
    for u in range(-1,2):
        for v in(0,1,2): q.p(u,v,2,'spruce_slab',type='bottom')
        q.p(u,1,3,GOOD['꽃'][r.integers(4)] if k%2 else ['melon','pumpkin','hay_block'][r.integers(3)])
    for u in(-1,1): q.p(u,-1+0,1,'spruce_trapdoor',facing='front',open='true'); q.p(u,3,1,'spruce_trapdoor',facing='back',open='true'); q.p(u,1,1,'stripped_spruce_log',axis='x')
    for h in(3,4): q.p(-1,0,h,'spruce_fence'); q.p(-1,2,h,'spruce_fence')
    for u in(-2,-1,0): [q.p(u,v,5,W(c[(v)%2])) for v in range(-1,4)]
    q.p(2,1,1,'spruce_fence')
def pole(x,z,c,h=7):
    i,j=z-O[2],x-O[0]
    if not free[i,j] and not ROAD[i,j] or occ[i,j] and not ROAD[i,j]: return
    y=int(G[i,j]); [B.s(x,y+k,z,'dark_oak_fence' if k>1 else 'cobblestone_wall') for k in range(1,h)]
    for k,w in((h-1,3),(h-2,2),(h-3,1)): [B.s(x+1+e,y+k,z,W(c)) for e in range(w)]
    B.s(x-1,y+h-2,z,'dark_oak_fence'); B.s(x-1,y+h-3,z,'lantern',hanging='true')
def fire(x,z):
    y=int(G[z-O[2],x-O[0]]); 
    for i in range(-5,6):
        for j in range(-5,6):
            d=np.hypot(i,j)+r.random()*.8; a=z+j-O[2],x+i-O[0]
            if d<4.6 and free[a]: B.s(x+i,int(G[a]),z+j,['dirt_path','coarse_dirt','gravel'][r.integers(3)] if d<3.9 else 'coarse_dirt'); B.s(x+i,int(G[a])+1,z+j,'air')
    B.s(x,y+1,z,'campfire')
    for a_,b_,ax in((3,0,'z'),(-3,0,'z'),(0,3,'x'),(0,-3,'x')): [B.s(x+a_+(k if ax=='x' else 0),int(G[z+b_-O[2],x+a_-O[0]])+1,z+b_+(k if ax=='z' else 0),'stripped_oak_log',axis=ax) for k in(0,1)]
    occ[z-5-O[2]:z+6-O[2],x-5-O[0]:x+6-O[0]]=1
CNT={}
def put(kind,x,z,f,k,c,**kw):
    """x,z=앞 가운데. 자리 되면 놓기"""
    H,L,rt={'노점':(kw.get('H',2)+1,5,2.2),'천막':(kw.get('H',3)+1,kw.get('L',6)+1,2.6),'둥근':(kw.get('R',4)+1,2*kw.get('R',4)+2,2.6),'잔치':(12,24,5.5),'수레':(3,4,2.2)}[kind]; q=Fr(B,x,0,z,f)
    c_=[q.w(u,v) for u in range(-H,H+1) for v in range(-1,L)]; ii=np.array([(b-O[2],a-O[0]) for a,b in c_])
    if (ii<1).any() or (ii>=np.array(G.shape)-1).any(): return False
    g=G[ii[:,0],ii[:,1]]
    if occ[ii[:,0],ii[:,1]].any() or np.ptp(np.percentile(g,[4,96]))>rt: return False
    y=int(np.median(g)); q.y=y
    for (a,b),h in zip(c_,g):                               # 터 고르기
        for t in range(int(h)+1,y): B.s(a,t,b,'dirt')
        if h!=y: B.s(a,y,b,'grass_block'); [B.s(a,t,b,'air') for t in range(y+1,int(h)+2)]
    {'노점':lambda:nojeom(q,k,c,kw.get('H',2)),'천막':lambda:tent(q,k,c,kw.get('H',3),kw.get('L',6)),'둥근':lambda:yurt(q,k,c,kw.get('R',4)),'잔치':lambda:big(q,c),'수레':lambda:cart(q,k,c)}[kind](); occ[ii[:,0].min():ii[:,0].max()+1,ii[:,1].min():ii[:,1].max()+1]=1; CNT[kind]=CNT.get(kind,0)+1; return True
face=lambda dx,dz:('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('south' if dz>0 else 'north')
OB=ND.binary_dilation(ROAD,iterations=1); occ|=OB
pk=lambda:PAL[int(r.integers(len(PAL)))]
# 1) 잔치 천막 + 야영 천막촌 둘
CAMP=[(3146,3122,True),(2994,3300,False)]
for cx,cz,bg in CAMP:
    if bg:
        ok=next(((x,z) for R in range(0,30,3) for a in range(0,360,30) for x,z in [(int(cx+R*np.cos(np.radians(a))),int(cz+R*np.sin(np.radians(a))))] if put('잔치',x,z,'south',0,('orange','white'))),None); print('잔치 천막 앞',ok)
        cs=[(ok[0]-22,ok[1]-2),(ok[0]+24,ok[1]-6),(ok[0]+2,ok[1]+18)] if ok else []
    else: cs=[(cx,cz)]
    for (fx,fz) in cs:
        i,j=fz-O[2],fx-O[0]
        if occ[i-3:i+4,j-3:j+4].any(): 
            o=next(((fx+a,fz+b) for R in range(2,16,2) for a in range(-R,R+1,2) for b in range(-R,R+1,2) if not occ[fz+b-3-O[2]:fz+b+4-O[2],fx+a-3-O[0]:fx+a+4-O[0]].any()),None)
            if not o: continue
            fx,fz=o
        fire(fx,fz); n=0
        for R in(8,9,11,14,17,20):
            for a in r.permutation(24)*15:
                if n>=7: break
                x,z=int(round(fx+R*np.cos(np.radians(a)))),int(round(fz+R*np.sin(np.radians(a)))); kind=['천막','둥근','천막','수레','천막','둥근'][n%6]
                if put(kind,x,z,face(fx-x,fz-z),n,pk(),**({'H':int(r.integers(2,4)),'L':int(r.integers(5,8))} if kind=='천막' else {'R':int(r.integers(3,5))} if kind=='둥근' else {})): n+=1
        pole(fx+5,fz-5,pk()[0])
# 2) 광장 둘레 장터: 못을 바라보는 노점
px,pz=3117,3219
for x in range(3040,3170):
    for z in range(3172,3268):
        i,j=z-O[2],x-O[0]; d=np.hypot(x-px,z-pz); e=np.hypot(x-3068,z-3221)
        if (33<d<43+2*np.sin(np.arctan2(z-pz,x-px)*5) or 13<e<21) and soil[i,j] and free[i,j] and abs(int(G[i,j])-89)<=1: B.s(x,int(G[i,j]),z,['stone_bricks','andesite','cobblestone','stone_bricks','gravel'][r.integers(5)]); B.s(x,int(G[i,j])+1,z,'air')
n=0
for R in(40,42,45,49,53,58):
    for a in range(0,360,4):
        x,z=int(round(px+R*np.cos(np.radians(a)))),int(round(pz+R*np.sin(np.radians(a))))
        occ_s=occ.copy() if 0 else None; k=n; w=int(r.choice([2,2,3])); kind='노점' if (R<50 or r.random()<.5) else '둥근'
        if put(kind,x,z,face(px-x,pz-z),k,pk(),**({'H':w} if kind=='노점' else {'R':3})): n+=1
print('광장 둘레',n)
for a in range(15,375,30): pole(int(px+36*np.cos(np.radians(a))),int(pz+36*np.sin(np.radians(a))),PAL[a//30%8][0])
# 3) 길가: 길을 바라보는 노점·천막
E=ROAD&~ND.binary_erosion(ROAD); c=np.argwhere(E); c=c[r.permutation(len(c))]; m=0; prev=[]
for i,j in c:
    if m>=46: break
    x,z=j+O[0],i+O[2]
    if not(2960<x<3300 and 3030<z<3330) or any(abs(x-a)+abs(z-b)<9 for a,b in prev): continue
    s=ROAD[max(0,i-3):i+4,max(0,j-3):j+4]; w=np.argwhere(s); 
    if len(w)<6: continue
    dz,dx=w.mean(0)-[min(i,3),min(j,3)]; 
    if abs(dx)+abs(dz)<.5: continue
    f=face(dx,dz); far=np.hypot(x-px,z-pz)>95; kind=(['천막','노점','둥근','수레','천막'] if far else ['노점','노점','수레','노점','천막'])[m%5]
    if put(kind,x-DI[f][0]*3,z-DI[f][1]*3,f,int(r.integers(9)),pk(),**({'H':int(r.integers(2,4))} if kind in('노점','천막') else {'R':int(r.integers(3,5))} if kind=='둥근' else {})): m+=1; prev.append((x,z))
print('길가',m)
for i,j in c[::max(1,len(c)//30)]: pole(j+O[0],i+O[2],PAL[(i+j)%8][0],6) if not ROAD[i-1:i+2,j-1:j+2].all() and 3000<j+O[0]<3260 else None
print(CNT); save('새벽안.npz',B); print('바뀐 칸',int((B.V!=V).sum()))
