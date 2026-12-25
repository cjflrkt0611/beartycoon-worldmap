"""젤다 사당에서 배운 짜임으로 만든 사당 겉모습. 인자: 가|나  상태(주황|파랑) 시각(낮|밤)"""
from 빛그림 import *
sm_=lambda a: np.clip(a,0,1)
PAL={'언덕':('light_blue_stained_glass','sea_lantern','dripstone_block'),'들판':('lime_stained_glass','verdant_froglight','tuff'),
  '화산':('orange_stained_glass','shroomlight','granite'),'사막':('yellow_stained_glass','ochre_froglight','cut_sandstone'),'붉은사막':('yellow_stained_glass','ochre_froglight','cut_red_sandstone'),'고원':('white_stained_glass','sea_lantern','calcite'),'녹슨섬':('cyan_stained_glass','sea_lantern','waxed_weathered_cut_copper'),'황혼':('purple_stained_glass','pearlescent_froglight','polished_tuff'),
  '설원':('light_blue_stained_glass','sea_lantern','diorite'),'협곡':('light_blue_stained_glass','sea_lantern','smooth_red_sandstone'),'꽃섬':('pink_stained_glass','pearlescent_froglight','white_terracotta'),'엘프':('lime_stained_glass','verdant_froglight','mossy_cobblestone'),'버섯':('magenta_stained_glass','pearlescent_froglight','mossy_stone_bricks'),'쌍둥이':('blue_stained_glass','sea_lantern','andesite'),'개울':('light_blue_stained_glass','sea_lantern','prismarine_bricks'),'늪':('green_stained_glass','verdant_froglight','packed_mud')}
def ga(state='주황',pal='언덕'):   # 가: 항아리 모양 몸체 + 휘감는 새끼줄 무늬
    m=M(X=30,Z=30,Y1=36); LAMP=R(PAL[pal][1],axis='y') if 'froglight' in PAL[pal][1] else R(PAL[pal][1]); x,y,z=m.x,m.y,m.z; HT=27; zc=-5
    body,rope,seam,frame=R('smooth_basalt'),R(PAL[pal][2]),R(PAL[pal][0]),R('polished_deepslate')
    t=sm_(y/HT); r=5.0+7.4*(1-t)**1.7-np.clip(y-HT+1.2,0,9)*.7; r=np.where((y>=0)&(y<=HT),r,0.01); px,pz=np.abs(x)/r,np.abs(z-zc)/(r*.93); q=(px**3.4+pz**3.4)**(1/3.4); rad=q*r; dep=r-rad       # dep: 껍질 안쪽 깊이
    ins=(q<=1)&(y>=0)&(y<=HT); m.f(ins,body)
    th=np.arctan2(x,z-zc); uu=th*9.; front=z-zc>0
    dw=3.3-.16*y; ddoor=np.maximum(np.abs(x)-dw,y-9.2); ddoor=np.where(z>zc,ddoor,99)        # 문 둘레까지 거리
    # 무늬가 덮는 높이: 앞은 문 위로 솟고 옆·뒤는 낮음
    top=np.where(front,14.5-np.abs(uu)*.17,8+2*np.cos(th*3)); cov=(y<=top)&(y>=0)
    ridge=np.ones(x.shape,bool); shell=(dep>=0)&(dep<1.25)&ins
    m.f(shell&cov,rope); m.f((q>1)&(rad<=r+1.0)&(y>=0)&cov&(ddoor>0),rope)      # 굵은 줄 덩어리
    occ=m.V!=AIR
    def cut(ax,u,v):      # 앞(ax=0)·옆(±1) 면에서 본 자리(u,v)에 한 칸 홈을 파고 빛을 넣음
        u,v=int(round(u)),int(round(v))
        if not 0<=v<m.V.shape[0]-m.Y0: return
        if ax==0:
            c=[Z for Z in range(-3,25) if occ[v+m.Y0,Z+m.Z,u+m.X]]
            if c and ddoor[v+m.Y0,c[-1]+m.Z,u+m.X]>.2: Z=c[-1]; m.p(u,v,Z,AIR if occ[v+m.Y0,Z-1+m.Z,u+m.X] else seam); m.p(u,v,Z-1,seam); m.p(u,v,Z-2,LAMP)
        else:
            c=[X for X in range(2,28) if occ[v+m.Y0,u+m.Z,ax*X+m.X]]
            if c: X=c[-1]; m.p(ax*X,v,u,seam); m.p(ax*(X-1),v,u,LAMP)
    def spiral(ax,cu,cv,ro,turn,sg,a0):
        for k in np.arange(0,1.0001,.004):
            ra=.4+(ro-.4)*k; A=a0+sg*turn*2*np.pi*(k-1); cut(ax,cu+ra*np.cos(A),cv+ra*np.sin(A))
    for sd in(-1,1):
        a_=lambda t: t if sd>0 else np.pi-t
        spiral(0,sd*8.6,5.2,3.4,1.25,sd,a_(np.pi*.62)); spiral(0,sd*5.4,13.2,1.9,.9,-sd,a_(-np.pi*.35))
        for Y in np.arange(1,11,.4): cut(0,sd*(3.3-.16*Y+1.9),Y)                # 문설주를 따라 오르는 줄
        for k in np.arange(0,1.01,.03): cut(0,sd*(3.4*(1-k)),11.4+1.2*np.sin(k*np.pi/2))
        spiral(sd,zc+1,5.,3.6,1.3,-1,np.pi*.5); spiral(sd,zc-6,4.,2.4,1.,1,0)
    # 뒤쪽 홈은 빛나지 않음
    # 이마: 표식 없이 매끈하게, 꼭대기에 줄 두 겹만 두름
    for Y in(HT-2,HT-1):
        k=(y==Y)&(q>1)&(rad<=r+1.0); m.f(k,rope)
    m.f((y==HT-4)&(dep>=0)&(dep<1.2)&ins,seam); m.f((y==HT-4)&(dep>=1.2)&(dep<2.2)&ins,LAMP)
    # 문간: 안으로 겹겹이 좁아지는 틀
    for k in range(0,9):
        zz=round(zc+r[m.Y0+1,0,0])+1-k
        for Y in range(0,10):
            hw=3.3-.16*Y-(k//3)*.55
            for X in range(-4,5):
                if abs(X)<=hw and Y<=9-(k//3): m.p(X,Y,zz,AIR)
                elif k%3==0 and abs(X)<=hw+1.2: m.p(X,Y,zz,frame if k else rope)
        if k==8:
            for Y in range(0,8):
                for X in range(-3,4): m.p(X,Y,zz-1,R('deepslate_tiles')); 
            for Y in(2,3,4,5): m.p(0,Y,zz-1,seam)
            for X in(-1,1): m.p(X,4,zz-1,seam)
    zf=round(zc+r[m.Y0+1,0,0])
    # 둥근 단 셋과 빛나는 원판
    for h,ra,b in((0,8.2,'polished_andesite'),(1,6.6,'andesite')):
        k=(y==h)&(np.hypot(x,z-zf-1.5)<=ra)&(z>zc+2)&((m.V==AIR)|(np.abs(x)<4)); m.f(k,R(b))
    for X in range(-4,5):
        for Zz in range(zf-7,zf+7):
            d=np.hypot(X,Zz-zf-1.5)
            if d<=3.6: m.p(X,1,Zz,seam if 2.5<d<=3.4 or d<.6 else frame)
    for X in range(-3,4):
        for Zz in range(zf-8,zf-1): m.p(X,1,Zz,frame) if m.g(X,2,Zz)==AIR else None; 
    for s in(-1,0,1): m.p(s,0,zf+10,R('andesite_slab',type='bottom',waterlogged='false')); m.p(s,0,zf+9,R('andesite'))
    for X in(-1,0,1): m.p(X,1,zf+8,R('andesite_slab',type='bottom',waterlogged='false')); m.p(X,1,zf+9,AIR)
    m.zf=zf
    # 바닥으로 기어 나온 새끼줄
    def coil(cx,cz,s,n,r0,a0):
        for k in np.arange(0,n*2*np.pi,.08):
            ra=r0*(1-k/(n*2*np.pi)*.9)
            for a in(-.35,.35):
                X,Z=cx+s*(ra+a)*np.cos(k+a0),cz+(ra+a)*np.sin(k+a0); m.p(X,0,Z,rope); m.p(X,1,Z,rope) if k<n*1.6 else None
        for X in range(-5,6):
            for Z in range(-5,6):
                if X*X+Z*Z<r0*r0 and m.g(int(cx+X),0,int(cz+Z))==AIR: m.p(cx+X,-1,cz+Z,seam)
    coil(-14,zf+3,1,1.6,4.6,-.8); coil(14.5,zf+2,-1,1.6,4.6,-.8); coil(11,zf+9,-1,1.2,3.0,.2)
    return m
def na(state='주황'):   # 나: 우뚝 선 거친 바위 + 짐승 발톱 돌기둥 + 도는 빛 고리
    m=M(X=30,Z=30,Y1=38); x,y,z=m.x,m.y,m.z; rng=np.random.default_rng(5); n=ND.gaussian_filter(rng.normal(size=x.shape),1.6); n/=n.std(); zc=-4; HT=22
    t=sm_(y/HT); r=(8.6+1.6*np.sin(t*np.pi*.9))*np.sqrt(np.clip(1.02-(np.clip(t-.35,0,1)/.67)**2.3,0,2)); d=np.hypot(x-1.2*t,(z-zc+1.5*t)*1.08)-r-n*.55; b=(d<=0)&(y>=0)&(y<=HT-1)
    m.f(b,R('tuff')); m.f(b&(n>.55),R('andesite')); m.f(b&(n<-.75),R('cobbled_deepslate')); m.f(b&(ND.binary_erosion(m.V!=AIR)==0)&(n>1.2)&(y>6),R('moss_block'))
    g,c=(R('lime_stained_glass'),R('cyan_stained_glass')) if state=='주황' else (R('light_blue_stained_glass'),)*2; zf=6
    # 문: 타원 구멍 + 빛나는 테
    for X in range(-6,7):
        for Y in range(0,13):
            e=np.hypot(X/3.7,(Y-3.2)/6.2)
            for Zz in range(-3,12):
                if e<=1: m.p(X,Y,Zz,AIR)
                elif e<=1.27 and Zz<7 and m.g(X,Y,Zz)!=AIR: m.p(X,Y,Zz,g if Zz>4 else R('deepslate_tiles'))
            if e<=1.05: m.p(X,Y,-3,g if abs(np.hypot(X,Y-4)-2.6)<.5 or (abs(X)<1 and abs(Y-4)<1) else R('deepslate_tiles'))
    for X in range(-6,7):
        for Y in range(0,13):
            e=np.hypot(X/3.7,(Y-3.2)/6.2)
            if 1<e<=1.3: m.p(X,Y,6,g); m.p(X,Y,5,g)
            elif 1.3<e<=1.62:
                for Zz in(3,4,5): m.p(X,Y,Zz,R('tuff_bricks'))
    # 발톱 돌기둥 넷: 바깥으로 벌어져 위에서 안으로 굽음
    a,k_=R('polished_tuff'),R('chiseled_tuff_bricks')
    for s in(-1,1):
        for z0,h in((6,13),(-1,11)):
            for i in np.arange(0,1.001,.02):
                Y=i*h; X=s*(10.6+2.6*np.sin(i*np.pi*.75)-4.4*max(i-.6,0)*2.2); w=1.05-.55*i
                for dx in np.arange(-w,w+.1,.5):
                    for dz in np.arange(-w,w+.1,.5): m.p(X+dx,Y,z0+dz+1.5*i,k_ if int(Y)%5==4 else a)
            for dx in(-2,-1,0,1,2):
                for dz in(-2,-1,0,1,2): m.p(s*10.8+dx,0,z0+dz,R('tuff_bricks'))
        for i in np.arange(0,1.01,.02): m.p(s*(10.5-3*i),12.2+2.2*np.sin(i*np.pi/2),7.6,a); m.p(s*(10.5-3*i),12.2+2.2*np.sin(i*np.pi/2),8.4,a)
    # 원 바닥
    dd=np.hypot(x,z-zf-3); k=(y==-1)&(dd<=8.3); m.f(k,R('tuff_bricks')); m.f(k&(dd<=6.2)&(dd>5.0),c); m.f(k&(dd<=2.6)&(dd>1.6),c); m.f(k&(dd<=1),c); m.f(k&(np.abs(dd-3.8)<.6),R('polished_tuff'))
    # 도는 빛 고리(게임에서는 빛 가루가 돎)
    for r0,y0,h,cc,ph in((9.4,17,2.4,c,0.),(7.6,20.5,3.0,g,1.6),(9.2,24.5,3.0,g,3.0)):
        for i in np.arange(0,1.0,.004):
            A=ph+i*2*np.pi*1.15; m.p(1+(r0-1.8*i)*np.cos(A),y0+h*i,zc-1+(r0-1.8*i)*np.sin(A),cc)
    return m
if __name__=='__main__':
    k,st,tm=sys.argv[1:4]; m=(ga if k=='가' else na)(st); eye={'가':(12,9,43),'나':(14,9,46)}[k]
    kw=dict(sun=(.7,.55,.75)) if tm=='낮' else dict(sun=(-.5,.7,.6),sunc=(.10,.13,.2),amb=(.075,.095,.16),sky=((10,14,34),(42,58,92)),glow=1.25)
    shot(m,eye,(0,12.5 if k=='가' else 13,0),size=(700,640),fov=50,title=None,**kw).save(W/f'Preview/24-1/겉_{k}_{st}_{tm}.png')
