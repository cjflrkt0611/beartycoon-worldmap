"""사당 던전 방 모형(메모리): 방1() 별조각 쌓기, 방2() 이어지는 촛불. 좌표는 도착 자리(0,0,0) 기준, +z(남쪽)로 나아감.
좌우 대칭축은 x=0.0(칸 경계). 놀이하는 사람의 왼쪽이 +x"""
from 빛그림 import *
class Room(M):
    def __init__(s,z1,y0=-13,y1=24):
        s.X,s.Z,s.Y0=15,12,-y0; s.V=np.full((y1-y0,z1+12,30),AIR); s.y,s.z,s.x=np.mgrid[y0:y1,-12:z1,-15:15]; s.ax=np.abs(s.x+.5); s.A=np.zeros(s.V.shape,bool); s.on=None
    def p(s,x,y,z,i): s.V[y+s.Y0,z+s.Z,x+s.X]=i
    def carve(s,w,z0,z1,h,y0=0): s.A|=(s.ax<w)&(s.z>=z0)&(s.z<=z1)&(s.y>=y0)&(s.y<h)
    def dress(s):
        A=s.A; x,y,z,ax=s.x,s.y,s.z,s.ax; f=s.f; sh=ND.binary_dilation(A,np.ones((3,3,3)),iterations=2)&~A; s.on=A|sh; f(sh,R('deepslate_tiles'))
        up=np.roll(A,-1,0); dn=np.roll(A,1,0); fl=sh&up; ce=sh&dn; wl=sh&~fl&~ce&(np.roll(A,1,1)|np.roll(A,-1,1)|np.roll(A,1,2)|np.roll(A,-1,2))
        f(fl,R('polished_andesite')); f(fl&((np.floor(ax)%5==4)|(z%5==0)),R('andesite')); f(fl&(ax<2)&((x+z)%2==0),R('chiseled_tuff'))
        co=np.where(np.roll(A,1,2)|np.roll(A,-1,2),z,np.floor(ax).astype(int)+2); k=co%12; f(wl,R('smooth_basalt')); f(wl&(k>=8),R('smooth_sandstone')); f(wl&(k>=8)&(np.abs(np.hypot(k-9.5,(y%5)-2)-1.6)<.45),R('chiseled_sandstone')); f(wl&(y==0),R('polished_tuff')); f(wl&(y==1)&(k<8),R('chiseled_tuff_bricks'))
        f(ce,R('polished_deepslate')); g=ce&(np.abs(ax-7.5)<1.1)&(z%12>2)&(z%12<10); f(g,R('cyan_stained_glass')); f(np.roll(g,1,0),R('sea_lantern')); return s
B=lambda n,**k:R(n,**k); blue,sea,pol,trim,sand=R('light_blue_stained_glass'),R('sea_lantern'),R('polished_deepslate'),R('polished_tuff'),R('smooth_sandstone')
PANE=B('light_blue_stained_glass_pane',north='false',south='false',east='false',west='false',waterlogged='false')
def glow(m,k): m.f(k,blue); m.f(np.roll(k,-1,0)&~m.A,sea)
def arrive(m):
    lights(m,[(s,3,k) for s in(-8,7) for k in(-9,8)])
    x,y,z,ax=m.x,m.y,m.z,m.ax; az=np.abs(z+.5); d=np.hypot(ax,az); sq=np.maximum(ax,az); fl=y==-1
    m.f(fl&(d<=5.4),pol); glow(m,fl&(d<=3.6)&(d>2.6)); glow(m,fl&(d<1)); m.f((y>=0)&(y<10)&(np.abs(d-3.54)<.3)&(ax>1)&(az>1),PANE)
    m.f((y==10)&(sq<4),trim); m.f((y==10)&(sq<4)&(sq>3)&((x+z)%2==0),blue); m.f((y==11)&(sq<5),trim); m.f((y==12)&(sq<5)&(sq>4),R('tuff_bricks')); m.f((y>=12)&(sq<3)&(y<14)&m.A,pol); m.f((y==10)&(d<2.4),blue); m.f((y==11)&(d<2.4),sea)
    m.f((ax>4)&(ax<6)&(az>4)&(az<6)&(y==11),trim); m.f((ax>5)&(ax<6)&(az>5)&(az<6)&(y>=10)&(y<=12),trim)
    m.f((ax>4)&(ax<5)&(az>4)&(az<5)&(y>=0)&(y<2),sand); m.f((ax>5)&(ax<6)&(az>4)&(az<5)&(y==0),sand); m.f((ax>4)&(ax<5)&(az>4)&(az<5)&(y==2),B('smooth_sandstone_slab',type='bottom',waterlogged='false'))
    # 나가는 자리: 붉은 판(북쪽 벽 앞)
    m.f((ax<2)&(z<=-8)&(z>=-9)&(y==-1),R('red_concrete')); m.f((ax>2)&(ax<3)&(z<=-8)&(z>=-9)&(y==-1),pol); m.f((ax<3)&(z==-7)&(y==-1),pol)
def altar(m,z0):          # z0: 계단 첫 칸. 깊이 17
    x,y,z,ax=m.x,m.y,m.z,m.ax; W=6.; z5=z0+6; ze=z0+15; q=(z>=z5)&(z<=ze)&(ax<W)
    m.f(q&(y>=0)&(y<=4),R('tuff_bricks')); m.f(q&(y==4),trim); m.f((z==z5)&(ax<W)&(ax>3)&(y==3),blue)
    for i in range(5):
        m.f((ax<2)&(z==z0+1+i)&(y>=0)&(y<i),pol); m.f((ax<2)&(z==z0+1+i)&(y==i),B('polished_deepslate_stairs',facing='south',half='bottom',shape='straight',waterlogged='false')); m.f((ax>2)&(ax<3)&(z==z0+1+i)&(y>=0)&(y<=i+1),trim)
    m.f((ax>2)&(ax<3)&(z==z0)&(y>=0)&(y<=1),sand); m.f((ax>2)&(ax<3)&(z==z0)&(y==2),B('polished_tuff_slab',type='bottom',waterlogged='false'))
    m.f((ax>5)&(ax<6)&(y>=5)&(y<=11)&(z>=z5+2)&(z<=ze),blue); m.f((z==ze)&(ax<6)&(y>=5)&(y<=11),blue); m.f((z==ze+1)&(ax<6)&(y>=5)&(y<=11)&~m.A&(np.floor(ax)%3==1),sea)
    m.f((ax<7)&(z>=z5+1)&(z<=ze)&(y==12),pol); m.f((ax<5)&(z>=z5+2)&(z<ze)&(y==12)&((x+z)%3!=0),blue); m.f((ax<8)&(z>=z5)&(z<=ze)&(y==13),trim); m.f((z==z5)&(ax<8)&(y==12),trim); m.f((z==z5)&(y==12)&(((ax>1)&(ax<3))|((ax>4)&(ax<6))),blue)
    m.f((ax>7)&(ax<8)&(z==z5)&((y==11)|(y==14)),trim)
    wall=B('tuff_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')
    for h,b in((0,sand),(1,wall),(2,wall),(3,trim),(4,sea),(5,blue)): m.f((ax>7)&(ax<8)&(z==z0+2)&(y==h),b)
    # 앉은 돌곰
    a,k=R('andesite'),R('polished_deepslate'); zb=z0+12
    m.f((ax<2)&(z>=zb)&(z<=zb+1)&(y>=5)&(y<=7),a); m.f((ax<2)&(z>=zb-1)&(z<=zb)&(y>=8)&(y<=9),a); m.f((ax>1)&(ax<2)&(z==zb)&(y==10),a); m.f((ax>1)&(ax<2)&(z==zb-1)&(y==9),k); m.f((ax>1)&(ax<3)&(z==zb-1)&(y==5),a); m.f((ax<1)&(z==zb-2)&(y==8),B('polished_andesite_slab',type='bottom',waterlogged='false')); m.f((ax>2)&(ax<3)&(z==zb)&(y<=6)&(y>=5),a)
    m.f((ax<1)&(z>=z0+8)&(z<=z0+9)&(y==4),B('pearlescent_froglight',axis='y'))       # 이 빛판에 서면 증표
def lights(m,pts,lv=14):
    for a in pts: m.p(*a,B('light',level=str(lv),waterlogged='false'))
def stars(m,side,pts,w):
    x0=w if side>0 else -w-1
    for a,b in zip(pts,pts[1:]):
        for t in np.linspace(0,1,16): m.p(x0,int(round(a[1]+(b[1]-a[1])*t)),int(round(a[0]+(b[0]-a[0])*t)),R('resin_bricks'))
    for a in pts: m.p(x0,a[1],a[0],R('shroomlight'))
PADS={'왼쪽':('light_blue_concrete',(1,2),(21,22)),'오른쪽':('cyan_concrete',(-3,-2),(21,22)),'돌리기':('yellow_concrete',(-1,0),(23,24)),'내리기':('orange_concrete',(-1,0),(19,20)),'가운데':('white_concrete',(-1,0),(21,22))}
BZ,BY=39,0        # 놀이판 z, 맨 아래 줄 y. 칸 c(왼쪽부터 0..9) → x=4-c
def 방1():
    m=Room(60); m.carve(11,-10,10,14); m.carve(3,11,14,7); m.carve(13,15,38,20,0); m.carve(13,28,38,20,-11); m.carve(12,41,57,16); m.A&=~((m.z>=15)&(m.z<=27)&(m.y<0)); m.dress(); x,y,z,ax=m.x,m.y,m.z,m.ax
    arrive(m); m.f((z==27)&(y>=-11)&(y<-1)&(ax<13),R('smooth_basalt'))
    # 놀이판 벽
    fr=(z>=39)&(z<=40)&(ax<13)&(y>=-11)&(y<20); m.f(fr,R('smooth_basalt')); m.f(fr&(z==39)&(ax<6)&(y>=BY-1)&(y<=BY+18),R('polished_deepslate')); m.f((z==39)&(ax<5)&(y>=BY)&(y<BY+18),AIR); m.f((z==40)&(ax<5)&(y>=BY)&(y<BY+18),R('black_concrete'))
    for s in(0,1): m.f((z==39)&(ax>6)&(ax<7)&(y>=BY-1)&(y<=BY+18)&(y%3!=0),blue); m.f((z==40)&(ax>6)&(ax<7)&(y>=BY-1)&(y<=BY+18)&(y%3!=0),sea)
    m.f((z==39)&(x>=-12)&(x<=-8)&(y>=9)&(y<=14),R('polished_deepslate')); m.f((z==39)&(x>=-11)&(x<=-8)&(y>=10)&(y<=13),AIR); m.f((z==40)&(x>=-11)&(x<=-8)&(y>=10)&(y<=13),R('black_concrete'))     # 다음 조각
    m.f((z==39)&(x>=8)&(x<=10)&(y>=BY)&(y<BY+14),R('polished_deepslate')); m.f((z==39)&(x==9)&(y>=BY+1)&(y<BY+13),R('redstone_lamp',lit='false'))                                         # 지운 줄 수 열둘
    m.f((z==38)&(ax<6)&(y>=BY)&(y<BY+18)&((x+y)%3==0),B('light',level='14',waterlogged='false')); m.f((z==38)&(x<=-8)&(x>=-11)&(y>=9)&(y<=14)&((x+y)%2==0),B('light',level='14',waterlogged='false'))
    # 놀이 단: 발판 다섯, 앞난간
    m.f((y==-1)&(z>=18)&(z<=25)&(ax<4),pol)
    for n,(b,xs,zs) in PADS.items(): m.f((y==-1)&(x>=xs[0])&(x<=xs[1])&(z>=zs[0])&(z<=zs[1]),R(b))
    m.f((z==27)&(y>=0)&(y<20)&(ax<13),R('barrier')); glow(m,(y==-1)&(z==26)&(ax<13)&(x%2==0))
    m.f((y==-12)&(z>=28)&(z<=38)&(ax<13)&((x*3+z)%7==0),R('sea_lantern')); altar(m,42); lights(m,[(s,5,k) for s in(-9,8) for k in(-6,4,18,24,46,52)]+[(0,5,12),(0,8,20),(0,3,46)]+[(s,4,16) for s in(-7,6)]+[(s,2,k) for s in(-10,9) for k in(43,48,53,57)]+[(s,8,50) for s in(-4,3)])
    for s in(-1,1): stars(m,s,[(4,3),(7,6),(5,9),(9,11)],11); stars(m,s,[(-9,4),(-5,7),(-8,10)],11)
    return m
def 판(): return [json.load(open(Path(__file__).parent/f'촛불판_{n}.json',encoding='utf8')) for n in('1_1','2_2','3_2')]
STG=[(18,20),(35,37),(54,56)]       # (방 시작 z, 판 첫 줄 z)
def cell(b,z0,c): return b['W']//2-1-c[0],z0+c[1]
def 방2():
    m=Room(96); D=판(); m.carve(11,-10,10,14); m.carve(3,11,17,7); ends=[]
    for i,(b,(a,z0)) in enumerate(zip(D,STG)): e=z0+b['H']+1; ends.append(e); m.carve(b['W']/2+4,a,e,9); m.carve(2,e+1,STG[i+1][0]-1 if i<2 else e+4,5)
    za=ends[-1]+5; m.carve(12,za,za+17,16); m.dress(); x,y,z,ax=m.x,m.y,m.z,m.ax; arrive(m)
    for i,(b,(a,z0)) in enumerate(zip(D,STG)):
        W,H=b['W'],b['H']; g=(ax<W/2)&(z>=z0)&(z<z0+H)&(y==-1); m.f(g,R('smooth_stone')); m.f(g&((x+z)%2==0),R('polished_diorite')); m.f((ax<W/2+1)&(z>=z0-1)&(z<=z0+H)&(y==-1)&~g,pol)
        for j,c in enumerate(b['막힘']):
            X,Zz=cell(b,z0,c)
            if (c[0]*5+c[1]*3)%3: m.p(X,-1,Zz,B('water',level='0')); m.p(X,-2,Zz,R('prismarine'))
            else: m.p(X,0,Zz,R('chiseled_tuff'))
        for k,t in enumerate(b['나무']):
            X,Zz=cell(b,z0,t['샘']); m.p(X,0,Zz,B(('campfire','soul_campfire')[k],facing='north',lit='true',signal_fire='false',waterlogged='false')); m.p(X,-1,Zz,R(('orange_concrete','light_blue_concrete')[k]))
            for c in t['목표']: X,Zz=cell(b,z0,c); m.p(X,-1,Zz,R(('orange_concrete','light_blue_concrete')[k])); m.p(X,0,Zz,B('white_candle',candles='4',lit='false',waterlogged='false'))
        e=ends[i]; m.f((ax<2)&(z==e+2)&(y>=0)&(y<5),B('light_blue_stained_glass')); m.f((ax<3)&(z==e)&(y==5)&~m.A,trim)          # 푸른 문
        s=int(W/2+2); m.f((ax>W/2+1.4)&(x>0)&(ax<W/2+3.6)&(z>=a)&(z<=a+1)&(y==-1),R('yellow_concrete'))                                        # 처음부터 다시 판(들어서서 왼쪽)
        lights(m,[(q,4,k) for q in(-int(W/2)-2,int(W/2)+1) for k in range(a+1,e,4)]+[(q,3,e-1) for q in(-int(W/2)-2,int(W/2)+1)],13); lights(m,[(q,5,k) for q in(-4,-1,3) for k in range(a+2,e,4)],11); lights(m,[(0,3,e+1),(0,3,e+4)],9)
    altar(m,za+1); lights(m,[(s,5,k) for s in(-9,8) for k in(-6,4,za+3,za+9)]+[(0,5,13),(0,3,za+6)]+[(s,2,za+k) for s in(-10,9) for k in(1,6,11,16)]+[(s,8,za+9) for s in(-4,3)])
    for s in(-1,1): stars(m,s,[(4,3),(7,6),(5,9),(9,11)],11); stars(m,s,[(-9,4),(-5,7),(-8,10)],11)
    m.za=za; m.ends=ends; return m
VIEW={'1a':(방1,(.2,2.2,-6.5),(0,3,20)),'1b':(방1,(0,1.62,20.5),(0,7,39)),'1c':(방1,(6,5,42.),(0,5.5,55)),'2a':(방2,(-3.4,6.2,18.7),(.4,-1.2,26)),'2b':(방2,(-5.4,7.2,35.7),(.6,-2,43.5)),'2c':(방2,(-6.4,7.7,54.7),(.6,-2.4,63))}
if __name__=='__main__':
    f,e,l=VIEW[sys.argv[1]]; m=f(); m.V=m.V.copy(); m.V[np.isin(m.V,[R('light',level=str(q),waterlogged='false') for q in range(16)]+[R('barrier')])]=AIR
    e=np.array(e)-[.5,0,.5]; l=np.array(l)-[.5,0,.5]; shot(m,e,l,size=(700,560),fov=80,sunc=(0,0,0),amb=(.13,.18,.19),glow=.8,fog=((.05,.2,.25),60,.45)).save(W/f'Preview/24-1/방_{sys.argv[1]}.png')
