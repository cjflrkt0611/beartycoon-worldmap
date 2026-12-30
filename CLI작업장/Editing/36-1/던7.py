"""던7 가라앉은 진주 신전: 바닷가 조개 문 → 배로 건너는 나무다리(+물에서 오르는 사다리) → 넓힌 선창 속, 큰 가리비 앞 포탈 자리"""
from 틀 import *
O=(2830,-34,4530); A=rdw(2830,2925,4530,4600,-34,24); V=A.copy(); l=L_(V,O,2908,-5,4568,'east'); r=np.random.default_rng(7)
n3=noise((60,70,95),1.7,7); NA=names(A); so=TT['air'][A]; wa=TT['fluid'][A]
D_=np.array([.8736,-.4866]); D_/=np.linalg.norm(D_); P_=np.array([-D_[1],D_[0]]); C_=np.array([2866.,4568.])
i_=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); g_=lambda x,y,z:io.REG.names[int(V[i_(x,y,z)])]
def S(x,y,z,n,**p): V[i_(x,y,z)]=io.REG.get(n,**p)
def tk(x,z): q=np.array([x,z],float)-C_; return q@D_,q@P_
HULL=np.isin(NA,['waxed_exposed_copper','waxed_exposed_cut_copper','waxed_weathered_copper','brown_terracotta','granite','terracotta','spruce_planks','dark_oak_planks','stripped_spruce_wood'])
cells=[(x,z)+tuple(tk(x,z)) for x in range(2832,2905) for z in range(4535,4595)]
def 폭(y):                                                 # 배 겉판의 안쪽 폭(길이 방향 자리마다)
    a=np.full(60,np.nan); b=a.copy()
    for x,z,t,k in cells:
        if -20<t<34 and any(HULL[i_(x,q,z)] for q in(y-1,y,y+1,y+2)):
            j=int(round(t))+20
            if k<-2.5: a[j]=np.nanmin([a[j],k])
            if k>4: b[j]=np.nanmax([b[j],k])
    q=np.arange(60); f=lambda s:ND.gaussian_filter1d(np.interp(q,q[~np.isnan(s)],s[~np.isnan(s)]),1.2); return f(a),f(b)
LO,HI=폭(-16); KC=lambda t:float((np.interp(t+20,range(60),LO)+np.interp(t+20,range(60),HI))/2); HW=lambda t:float((np.interp(t+20,range(60),HI)-np.interp(t+20,range(60),LO))/2)
T0,T1=10.4,25.0; SK=4.5; rm=np.random.default_rng(77); MX=lambda:['waxed_exposed_copper','waxed_exposed_cut_copper','terracotta','brown_terracotta','granite','smooth_sandstone','waxed_weathered_copper'][int(rm.choice(7,p=[.32,.22,.17,.12,.08,.07,.02]))]; PL=lambda x,y,z:'spruce_planks' if n3[(y+34)%60,z-O[2],x-O[0]]>-.45 else 'dark_oak_planks'
CK=2.0                                                     # 선실 가운데 줄
for x,z,t,k in cells:                                      # 선창: 물 위 바닥을 깔고 갑판을 걷어 선실과 하나로
    kc=KC(t); w=HW(t)-.9
    if not(T0-1<=t<=T1+1) or abs(k-kc)>HW(t)+.4: continue
    inn=abs(k-kc)<=w and T0<=t<=T1
    if abs(k-kc)<=HW(t)+.2: S(x,-18,z,PL(x,-18,z) if inn else 'dark_oak_planks')
    if not inn:                                            # 겉판 빈틈과 앞뒤 칸막이
        for y in range(-17,-12):
            if so[i_(x,y,z)] : S(x,y,z,PL(x,y,z) if t<T0 or t>T1 else MX())
        continue
    for y in range(-17,-13): S(x,y,z,'air')
    if abs(k-CK)<=3.4:                                     # 선실 폭만큼은 위까지 트임
        for y in range(-14,-8):
            if y<=-12 or abs(k-CK)<=3.0: S(x,y,z,'air')
        for y in(-8,-7):
            if y==-7 or so[i_(x,y,z)]: 
                if g_(x,y,z)=='air' and y==-7: S(x,y,z,MX())
    else:
        for y in(-13,): 
            if g_(x,y,z)=='air' or g_(x,y,z)=='water': S(x,y,z,PL(x,y,z))
for x,z,t,k in cells:                                      # 트인 가장자리의 선실 벽 이음
    if T0<=t<=T1+.8 and (3.0<abs(k-CK)<=4.2 or t>T1-.2 and abs(k-CK)<=4.2 ):
        for y in range(-12,-7):
            if g_(x,y,z)=='air': S(x,y,z,MX())
        if t>T1-.2: [S(x,y,z,'dark_oak_planks') for y in range(-14,-11) if g_(x,y,z)=='air']
# 선실 앞문과 선창으로 내려가는 계단
for x,z,t,k in cells:
    if 9.0<=t<T0+1 and abs(k-SK)<=1.35:                     # 앞문: 다리가 닿는 남쪽 모서리
        for y in range(-12,-8): S(x,y,z,'air')
        if g_(x,-13,z) in('air','water'): S(x,-13,z,'spruce_planks')
    if T0-.8<=t<T0+.7 and 1.35<abs(k-SK)<=2.3: [S(x,y,z,'stripped_dark_oak_log',axis='y') for y in range(-12,-8)]
    if T0-.8<=t<T0+.7 and abs(k-SK)<=2.3: S(x,-8,z,'stripped_dark_oak_log',axis='x')
    if T0<=t<=T0+7.4 and abs(k-SK)<=1.35:                     # 한 칸 가면 반 칸씩 내려감
        h=-12-(t-T0)*.72; q=np.floor(h*2)/2; y=int(np.ceil(q))-1
        if q>-17:
            half=abs(q-np.ceil(q))>.1
            S(x,y,z,'spruce_slab',type='bottom' if half else 'double',waterlogged='false')
            for yy in range(y-1,-18,-1): S(x,yy,z,PL(x,yy,z))
            for yy in range(y+1,y+5): 
                if yy<-8: S(x,yy,z,'air')
# 큰 가리비: 포탈 뒤를 부채꼴로 감쌈
TS=22.6; BASE=-17
for x,z,t,k in cells:
    for y in range(BASE,-8):
        d=np.hypot(k-CK,y-(BASE-.4)); a=np.degrees(np.arctan2(k-CK,y-(BASE-.4))); rib=int(np.floor((a+94)/13)); cur=TS+.9-.035*d*d*.35
        R=7.6+.35*(rib%2); 
        if d<=R and abs(a)<=92 and abs(t-(TS+1.2-.012*d*d))<=.72 and T0+8<t<=T1+.4 and abs(k-KC(t))<=HW(t)-.9 and (y<=-14 or abs(k-CK)<=3.0) and g_(x,y,z)=='air':
            S(x,y,z,'cherry_planks' if rib%2 and d>2 else 'white_terracotta' if d>R-1.6 or rib%2 else 'smooth_quartz')
# 진주와 등, 선창 살림
def 진주(x,y,z,s=False): S(x,y,z,'pearlescent_froglight',axis='y')
W2=lambda t,k:tuple(np.round(C_+D_*t+P_*k).astype(int))
def 놓(t,k,y,n,**p):
    x,z=W2(t,k)
    if g_(x,y,z)=='air' and g_(x,y-1,z) not in('air','water'): S(x,y,z,n,**p); return True
for sg in(-1,1):
    for t,k in((20.4,3.7),):
        if 놓(t,CK+sg*k,-17,'prismarine_bricks'): 놓(t,CK+sg*k,-16,'pearlescent_froglight',axis='y')
for t,k in((18.5,-5.2),(17.4,-5.4),(19.6,5.0)): 놓(t,k+.6,-17,'barrel',facing='up',open='false')
for t,k,n in((16.6,-3.8,'tube_coral_block'),(21.2,-4.6,'dead_brain_coral_block'),(16.8,4.9,'dead_bubble_coral_block')): 놓(t,k,-17,'prismarine' if 1 else n)
for t in(13.5,18.0):                                       # 선실 천장 등
    x,z=W2(t,CK); 
    for y in(-9,-10):
        if g_(x,y+1,z)!='air' and g_(x,y,z)=='air': S(x,y,z,'lantern',hanging='true',waterlogged='false'); break
# 나무다리: 바닷가 문에서 배 허리 갑판까지. 가운데가 조금 처지고 말뚝이 받침
ZB=4568; XA,XB=2905,2879; deckY=-12.0; topY=-5.0
def BY(x): s=(XA-x)/(XA-XB); return topY+(deckY-topY)*s-1.1*np.sin(np.pi*s)*(1-s*.3)
prev=None
for x in range(XA,XB-1,-1):
    q=np.round(BY(x)*2)/2; q=min(q,prev) if prev is not None else q; q=max(q,prev-.5) if prev is not None else q; prev=q; y=int(np.ceil(q))-1; half=abs(q-np.ceil(q))>.1
    for z in range(ZB-1,ZB+2):
        S(x,y,z,'spruce_slab' if x%7 else 'dark_oak_slab',type='bottom' if half else 'double',waterlogged='false'); [S(x,yy,z,'air') for yy in range(y+1,y+4) if g_(x,yy,z) not in('air',)]
    for z in(ZB-2,ZB+2):
        post=(x-XB)%6==0
        if post:
            for yy in range(y+1,-34,-1):
                if yy<=y-1 and g_(x,yy,z) not in('air','water'): break
                S(x,yy,z,'stripped_dark_oak_log',axis='y')
            S(x,y+2,z,'dark_oak_fence',north='false',south='false',east='true',west='true',waterlogged='false')
            if (x-XB)%12==0: S(x,y+3,z,'lantern',hanging='false',waterlogged='false')
        else:
            if g_(x,y,z) in('air','water'): S(x,y,z,'dark_oak_slab',type='bottom' if half else 'double',waterlogged='false')
            S(x,y+1,z,'dark_oak_fence',north='false',south='false',east='true',west='true',waterlogged='false')
yE=int(np.ceil(prev))
for x in range(XB-3,XB):                                   # 배 난간을 터서 갑판으로 이음
    for z in range(ZB-1,ZB+2):
        for yy in range(yE,yE+4): 
            if HULL[i_(x,yy,z)] and tk(x,z)[0]>8.9 and tk(x,z)[1]>3.2: S(x,yy,z,'air')
        if tk(x,z)[0]>8.2 and g_(x,yE-1,z) in('air','water'): S(x,yE-1,z,'spruce_planks')
print('다리 끝 발 높이',yE,'선창 폭',[round(HW(t),1) for t in(10,14,18,22,25)],[round(KC(t),1) for t in(10,14,18,22,25)])
# 물에서 오르는 사다리: 배 북쪽 옆구리에 댄 나무 틀
BX,BZ=2868,None
for z in range(4545,4570):
    if HULL[i_(BX,-11,z)] or HULL[i_(BX,-12,z)]: BZ=z; break
top=max(y for y in range(-18,-6) if HULL[i_(BX,y,BZ)])
for dx in(-1,0,1):
    for y in range(-20,top+1): 
        if dx: S(BX+dx,y,BZ-1,'stripped_dark_oak_log',axis='y')
        elif g_(BX,y,BZ-1) in('air','water'): S(BX,y,BZ-1,'spruce_planks')
    S(BX+dx,top+1,BZ-1,'air')
for y in range(-18,top+1): S(BX,y,BZ-2,'ladder',facing='north',waterlogged=str(y<=-18).lower())
for dx in(-1,1): S(BX+dx,top+1,BZ-1,'dark_oak_fence',north='false',south='false',east='false',west='false',waterlogged='false'); S(BX+dx,top+2,BZ-1,'lantern',hanging='false',waterlogged='false')
for z in range(BZ,BZ+3):
    for y in range(top+1,top+4): S(BX,y,z,'air')
print('사다리',(BX,BZ-2),'윗단 발 높이',top+1)
# 바닷가 조개 문
터(l,lambda u,h,v:'sand' if 0 else 'smooth_sandstone' if (u*u+v*v)%5 else 'sandstone',-4,4,2,top=9,slope=1.2,fk=3,ck=4)
QZ='smooth_quartz'
for u in range(-9,10):
    for h in range(-2,13):
        for v in range(-1,2):
            a=np.degrees(np.arctan2(u,h-1.0)); d=np.hypot(u,h-1.0); rib=int(np.floor((a+97.5)/15)); R=8.3+(.55 if rib%2==0 else 0)
            if abs(u)<=2 and h<=5 or np.hypot(u,h-3.6)<2.9 and h>=0: 
                if h>=0: l.s_(u,h,v,'air')
                continue
            if h>=1 and d<=R-abs(v)*1.0 and d>3.2: l.s_(u,h,v,'cherry_planks' if rib%2 else ('white_terracotta' if d>R-1.7 else QZ))
            elif h<1 and 3<=abs(u)<=6-(h==0)*0 and l.soft(u,h,v): l.s_(u,h,v,'prismarine_bricks')
for sg in(-1,1):
    for u in(3,4): l.s_(sg*u,1,-1,'prismarine_bricks'); l.s_(sg*u,1,1,'prismarine_bricks')
    l.s_(sg*6,0,-1,'prismarine_bricks') if l.soft(sg*6,0,-1) else None; l.s_(sg*5,1,-2,'pearlescent_froglight',axis='h') if 0 else None
for du,dh in np.ndindex(3,3):                              # 문 위의 큰 진주
    if (du,dh) in((0,0),(0,2),(2,0),(2,2)): 
        l.s_(du-1,dh+7,-2,'white_terracotta'); continue
    l.s_(du-1,dh+7,-2,'pearlescent_froglight',axis='h')
for v in range(-1,4):
    for u in range(-2,3):
        if l.soft(u,-1,v): l.s_(u,-1,v,'smooth_sandstone')
흙옆면(l,V,A)
px,pz=C_+D_*20.4+P_*CK; PO=((px,BASE+3.7,pz),2.6,3.6,(.25,.85,.85),tuple(D_)); POT=(int(round(px)),BASE,int(round(pz)))
E7=lambda t,k,y:(float((C_+D_*t+P_*k)[0]),y,float((C_+D_*t+P_*k)[1]))
if __name__=='__main__':
    sg=TT['air'][V]; GT=[np.array(l.w(*q),float)+.5 for q in((0,7,-3),(-5,5,-2),(5,5,-2),(0,3,-2),(-7,3,-2),(7,3,-2),(0,9,-2))]; GB=(-1,None)
    for gx in range(2915,2924):
        for gy in range(-4,8):
            for gz in range(4552,4588,2):
                e=np.array([gx,gy,gz])+.5; c=0
                if not sg[gy-O[1]-1:gy-O[1]+2,gz-O[2]-1:gz-O[2]+2,gx-O[0]-1:gx-O[0]+2].all(): continue
                for q in GT:
                    n=np.linalg.norm(q-e); P=np.floor(e+(q-e)*np.arange(.3,n-1.2,.35)[:,None]/n).astype(int)-O; c+=sg[P[:,1],P[:,2],P[:,0]].all()
                c=c-abs(gy)*.05-abs(gz-4566)*.02
                if c>GB[0]: GB=(c,(float(gx),float(gy),float(gz)))
    GE=GB[1]; print('조개 문 볼 자리',GB)
    던마무리(l,V,A,O,'던7','진주신전_바깥',[('시안 · 바다 위에서',(2890,-4,4594),(2884,-10,4566),84),('시안 · 바닷가 조개 문',GE,(2908,-.5,4568),84),('시안 · 다리에서 본 조개 문',(2894,-5.6,4566.5),(2907,-.5,4568),80),('시안 · 다리에서 배로',(2902,-2.6,4568),(2874,-11,4566),72),('시안 · 북쪽 옆구리 사다리',(2862,-13,4546),(2869,-12,4560),74),('시안 · 배 위에서',(2872,-3,4582),(2878,-10,4565),84)],False,PO)
    if sys.argv[-1]!='검사': 던마무리(l,V,A,O,'던7','진주신전_선창',[('시안 · 선실 문에서',E7(11.7,SK-.9,-10.3),E7(21.5,CK-.6,-13.6),92),('시안 · 정면',E7(13.2,CK-1.2,-15.3),E7(22,CK,-12.9),98),('시안 · 비스듬히',E7(14.6,CK-4.6,-15.3),E7(21.5,CK+1,-13.4),98)],True,PO)
