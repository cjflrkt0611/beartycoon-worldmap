"""사당 입구 겉모습 시안 ④~⑨(메모리에서만). 인자: 번호(없으면 모아 붙이기)"""
import sys; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(W/'Editing/23-1'),str(W/'Editing/22-8/검토')]
from lib import *; import 시안그림 as S; from PIL import Image,ImageDraw
R=lambda n,**k:io.REG.get(n,**k); N=26; D=10
st=lambda n,f,h='bottom':R(n,facing=f,half=h,shape='straight',waterlogged='false'); sl=lambda n,t='bottom':R(n,type=t,waterlogged='false')
_t=S.ns['tex']; S.ns['tex']=lambda n,top:_t(n.replace('smooth_quartz','quartz_block') if 'stairs' not in n and 'slab' not in n else 'quartz_block' if 'quartz' in n else n,top)
AIR=R('air'); BLK=R('black_concrete')
class M:
    def __init__(s):
        s.o=(0,0,0); s.V=np.full((D+30,2*N+1,2*N+1),AIR); s.V[:D-1]=R('dirt'); s.V[D-1]=R('grass_block',snowy='false'); s.sh=s.V.shape
    def p(s,x,y,z,i):
        if abs(x)<=N and abs(z)<=N and -D<=y<30: s.V[y+D,z+N,x+N]=i
    def g(s,x,y,z): return s.V[y+D,z+N,x+N]
def hs(x,y,z): return ((x*73856093)^(y*19349663)^(z*83492791))%100
def door(m,z,back,frame=None,h=4,w=1):
    for x in range(-w,w+1):
        for y in range(h):
            for k in range(back): m.p(x,y,z-k,AIR)
            m.p(x,y,z-back,BLK)
        m.p(x,-1,z,R('polished_deepslate'))
    if frame is not None:
        for y in range(h+1):
            for x in(-w-1,w+1): m.p(x,y,z,frame)
        for x in range(-w,w+1): m.p(x,h,z,frame)
def path(m,z0,z1,i,w=1):
    for z in range(z0,z1+1):
        for x in range(-w,w+1): m.p(x,-1,z,i)
def f4():  # 별이 꽂힌 돌기둥
    m=M(); a,b,l=R('deepslate_tiles'),R('polished_deepslate'),R('sea_lantern')
    for x in range(-9,10):
        for z in range(-9,10):
            r=(x*x+z*z)**.5
            if r<=9.3 and not(r>7.5 and hs(x,0,z)<35): m.p(x,-1,z,R('deepslate_bricks') if hs(x,1,z)<70 else R('cracked_deepslate_bricks'))
            if r<=6.4: m.p(x,0,z,b)
    for y in range(1,24):
        r=4 if y<8 else 3 if y<14 else 2 if y<19 else 1 if y<22 else 0
        for x in range(-r,r+1):
            for z in range(-r,r+1):
                if r>1 and abs(x)==r and abs(z)==r: continue
                m.p(x,y,z,b if y in(1,8,14,19) else a)
        if r>=2 and y not in(8,14):
            for s,t in((r,0),(-r,0),(0,r),(0,-r)): m.p(s,y,t,l if y%6 not in(0,) else b)
    for X,Z,h in((7,4,5),(-7,3,4),(5,-7,6),(-5,-6,3),(-8,-2,2)):
        for y in range(h): m.p(X,y,Z,a)
        m.p(X,h,Z,l if h>3 else sl('deepslate_tile_slab'))
    door(m,4,2,None)
    for y in range(1,5): m.p(-2,y,5,b); m.p(2,y,5,b)
    for x in range(-2,3): m.p(x,5,5,b)
    m.p(0,5,5,l)
    for y in range(1,5):
        for x in(-1,0,1): m.p(x,y,4,AIR); m.p(x,y,3,AIR); m.p(x,y,2,BLK); m.p(x,y,5,AIR)
    for x in(-1,0,1): m.p(x,0,6,st('polished_deepslate_stairs','north')); m.p(x,0,7,AIR); [m.p(x,0,z,b) for z in(2,3,4,5)]
    return m
def f5():  # 큰 고리 문
    m=M(); a,c,l=R('stone_bricks'),R('polished_andesite'),R('pearlescent_froglight',axis='y')
    for x in range(-9,10):
        for z in range(-5,10):
            if (x/9.4)**2+((z-2)/7.4)**2<=1: m.p(x,-1,z,a if hs(x,2,z)<75 else R('mossy_stone_bricks'))
    for x in range(-9,10):
        for y in range(-1,18):
            r=(x*x+(y-7.5)**2)**.5
            for z in(-1,0,1):
                if 6.3<r<=8.7: m.p(x,y,z,c if r>7.9 and z==0 else a if hs(x,y,z)<85 else R('cracked_stone_bricks'))
            if 5.4<r<=6.3: m.p(x,y,0,l if y>1 else a)
    for s in(-1,1):
        for y,w in((0,3),(1,2),(2,2),(3,1)):
            for k in range(w):
                for z in(-2,2): m.p(s*(6+k),y,z,a)
                m.p(s*(6+k),y,0,a)
        for z in(-2,2): m.p(s*6,4,z,st('stone_brick_stairs','south' if z<0 else 'north')); 
    for k in range(7):     # 고리 앞에서 안쪽 땅 밑으로 내려가는 계단
        for x in(-2,-1,0,1,2):
            z=5-k
            for y in range(-1-k,0): m.p(x,y,z,AIR)
            m.p(x,-1-k,z,st('stone_brick_stairs','south')); 
        for y in range(-1-k,0): m.p(-3,y,5-k,a); m.p(3,y,5-k,a)
    for x in range(-2,3):
        for y in range(-7,-1): m.p(x,y,-2,BLK)
    for x in range(-3,4): m.p(x,-1,-2,c)
    for x in(-3,3):
        for z in range(-1,6): m.p(x,0,z,sl('stone_brick_slab')) if abs(z)>2 else None
    return m
def f6():  # 뿌리가 감싼 돌문
    m=M(); w=R('dark_oak_wood',axis='y'); w2=R('oak_wood',axis='y'); s,ms=R('stone_bricks'),R('mossy_cobblestone'); lf=R('oak_leaves',distance='1',persistent='true',waterlogged='false'); l=R('verdant_froglight',axis='y')
    for x in range(-8,9):
        for z in range(-8,6):
            for y in range(0,8):
                r=(x/7.6)**2+((z+2)/6.6)**2+(y/7.2)**2
                if r<=1: m.p(x,y,z,R('grass_block',snowy='false') if r>.72 and hs(x,y,z)<62 else R('moss_block') if hs(x,y,z)<85 else ms)
    def root(pts,r=.9):
        for a,b in zip(pts,pts[1:]):
            n=int(max(abs(np.subtract(a,b)))*3)+1
            for k in range(n+1):
                q=np.add(a,np.multiply(np.subtract(b,a),k/n))
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        for dz in(-1,0,1):
                            if dx*dx+dy*dy+dz*dz<=r*r*1.3: m.p(round(q[0])+dx,round(q[1])+dy,round(q[2])+dz,w)
    for y in range(6,19):
        r=3.4 if y<8 else 2.8 if y<11 else 2.2
        for x in range(-4,5):
            for z in range(-6,3):
                if x*x+(z+2)**2<=r*r: m.p(x,y,z,w)
    root([(0,7,0),(-3,6.5,4),(-4,3,6),(-5,0,8),(-8,-1,10)]); root([(0,7,0),(3,6.5,4),(4,3,6),(6,0,7),(9,-1,8)]); root([(0,8,-2),(6,6,-1),(9,2,1),(12,-1,2)]); root([(0,8,-2),(-6,6,-2),(-9,2,-3),(-12,-1,-1)]); root([(1,8,-3),(5,5,-7),(7,0,-10)])
    root([(0,17,-2),(4,20,0),(7,21,2)],.6); root([(0,16,-2),(-5,19,-1),(-7,20,-3)],.6); root([(0,18,-2),(1,22,-5)],.6)
    for X,Y,Zz,r in((0,23,-2,5),(6,21,1,4),(-6,21,-2,4),(1,22,-6,4),(-1,22,4,3.6)):
        for x in range(-5,6):
            for y in range(-3,4):
                for z in range(-5,6):
                    if x*x+(y*1.5)**2+z*z<=r*r and hs(X+x,Y+y,Zz+z)<92 and m.g(X+x,min(Y+y,29),Zz+z)==AIR: m.p(X+x,Y+y,Zz+z,lf)
    for y in range(0,5):
        for x in range(-3,4):
            for z in range(1,6): m.p(x,y,z,s if hs(x,y,z)<70 else R('mossy_stone_bricks'))
    for x in range(-3,4): m.p(x,5,5,st('stone_brick_stairs','north')) 
    door(m,5,3,R('chiseled_stone_bricks')); m.p(-2,2,5,l); m.p(2,2,5,l); m.p(0,4,5,l); path(m,5,11,R('mossy_stone_bricks')); return m
def f7():  # 돌곰 머리
    m=M(); a,b,d,l=R('tuff_bricks'),R('polished_tuff'),R('polished_deepslate'),R('ochre_froglight',axis='y'); q=R('smooth_quartz')
    def ell(cx,cy,cz,rx,ry,rz,i,moss=False):
        for x in range(-N,N+1):
            for y in range(0,24):
                for z in range(-14,14):
                    if ((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2<=1: m.p(x,y,z,R('moss_block') if moss and hs(abs(x)//2,y//2,z//2)<14 and y>9 else i)
    for s in(-1,1): ell(s*7.5,15,-4,3.6,3.6,1.7,a); ell(s*7.5,15,-2.6,2.1,2.1,1.2,R('pink_terracotta'))
    ell(0,7,-4,10.3,9.4,8,a,True)
    for s in(-1,1): ell(s*7,4.5,-1,4,4.2,4.4,a)
    ell(0,7,3,5.4,3.3,5.6,b); ell(0,-.5,2,5.4,1.9,6,b)
    for x in range(-2,3):
        for y in(8,9,10):
            if abs(x)==2 and y==8: continue
            for z in(7,8): m.p(x,y,z,d)
    for x in range(-3,4):
        for y in range(0,5):
            for z in range(-1,14): m.p(x,y,z,AIR)
            m.p(x,y,-1,BLK)
    for x in range(-4,5):
        for y in range(1,4):
            for z in range(4,14): m.p(x,y,z,AIR)
    for x in(-3,3): m.p(x,4,6,q); m.p(x,3,6,sl('smooth_quartz_slab','top')); m.p(x,0,6,q); m.p(x,1,6,sl('smooth_quartz_slab'))
    for x in(-1,1): m.p(x,4,7,sl('smooth_quartz_slab','top'))
    for s in(-1,1):
        for x in(4,5):
            for y in(11,12):
                zz=max((z for z in range(-12,8) if m.g(s*x,y,z)!=AIR),default=0)
                m.p(s*x,y,zz,l if (x,y)!=(4,11) else d)
            zz=max((z for z in range(-12,8) if m.g(s*x,13,z)!=AIR),default=0); m.p(s*x,13,zz+1,sl('polished_deepslate_slab'))
    path(m,0,14,b,2); [m.p(x,-1,z,R('red_terracotta')) for x in(-1,0,1) for z in range(0,9)]; return m
def f8():  # 가라앉은 둥근 터
    m=M(); s,c,l=R('stone_bricks'),R('polished_diorite'),R('sea_lantern')
    for x in range(-13,14):
        for z in range(-13,14):
            r=(x*x+z*z)**.5
            if r>12.6: continue
            dep=0 if r>11 else min(7,int((11-r)//1)+1) if r>4.5 else 7
            for y in range(-dep,1): m.p(x,y,z,AIR)
            q=-dep-1; f=('north' if z<0 else 'south') if abs(z)>=abs(x) else ('west' if x<0 else 'east')
            m.p(x,q,z,(R('mossy_stone_bricks') if hs(x,3,z)<30 else s) if dep in(0,7) else st('stone_brick_stairs',f)); m.p(x,q-1,z,s)
    for x in range(-3,4):
        for z in range(-3,4):
            if x*x+z*z<=10: m.p(x,-8,z,c if (x+z)%2 else R('polished_andesite'))
    for k in range(8):
        t=k*np.pi/4+np.pi/8; X,Zz=round(12*np.cos(t)),round(12*np.sin(t)); h=(7,5,7,3,7,6,2,7)[k]
        for y in range(0,h): m.p(X,y,Zz,R('quartz_pillar',axis='y'))
        m.p(X,h,Zz,l if h>4 else sl('quartz_slab'))
    for x in(-2,2):
        for y in range(-7,-2): m.p(x,y,-4,c)
    for x in(-1,0,1):
        for y in range(-7,-3): m.p(x,y,-4,BLK); 
        m.p(x,-3,-4,c)
    m.p(-2,-2,-4,l); m.p(2,-2,-4,l); m.p(0,-3,-4,l); m.p(0,-8,0,l); return m
def f9():  # 큰 석등: 팔각 단 + 문이 난 몸돌 + 빛나는 불집 + 넓은 지붕돌
    m=M(); a,c,k=R('polished_andesite'),R('stone_bricks'),R('chiseled_stone_bricks'); l=R('ochre_froglight',axis='y'); ro=R('deepslate_tiles')
    oc=lambda x,z,r: max(abs(x),abs(z))<=r and abs(x)+abs(z)<=r*1.42
    def disc(y,r,i):
        for x in range(-13,14):
            for z in range(-13,14):
                if oc(x,z,r): m.p(x,y,z,i)
    disc(-1,10,c); disc(0,8,a); disc(1,7,c)
    for y in range(2,8): disc(y,5,a if y in(2,7) else c)
    disc(8,7,a); disc(9,6,c)
    for y in range(10,15):
        disc(y,5,c); disc(y,4,l)
        for t in range(-1,2):
            for s in(-1,1): m.p(t,y,5*s,l if y in(11,12,13) else k); m.p(5*s,y,t,l if y in(11,12,13) else k)
        for x in(-3,-4,3,4):
            for z in(-3,-4,3,4):
                if oc(x,z,5) and abs(x)+abs(z)>=7 and y in(11,12,13): m.p(x,y,z,c)
    for i,r in enumerate((9,8,6,4,3)): disc(15+i,r,ro if i else a)
    for x,z in((9,4),(9,-4),(-9,4),(-9,-4),(4,9),(-4,9),(4,-9),(-4,-9)): m.p(x,16,z,ro)
    disc(20,1,a); m.p(0,21,0,a); m.p(0,22,0,l)
    for x in(-1,0,1):
        for y in range(2,6):
            for z in(4,5): m.p(x,y,z,AIR)
            m.p(x,y,3,BLK)
        m.p(x,0,9,st('stone_brick_stairs','north')); m.p(x,1,8,st('stone_brick_stairs','north'))
    for y in range(2,7): [m.p(s*2,y,5,k) for s in(-1,1)]
    for x in(-1,0,1): m.p(x,6,5,k)
    m.p(-2,4,6,l); m.p(2,4,6,l); path(m,10,15,c); return m
Q={4:(f4,'④ 별이 꽂힌 돌기둥',(14,11,27),10,58),5:(f5,'⑤ 큰 고리 문',(12,12,25),6,56),6:(f6,'⑥ 뿌리가 감싼 돌문',(14,11,31),11,60),7:(f7,'⑦ 돌곰 머리',(10,11,27),7,54),8:(f8,'⑧ 가라앉은 둥근 터',(9,19,22),-3,62),9:(f9,'⑨ 큰 석등',(13,13,27),9,58)}
if len(sys.argv)>1:
    k=int(sys.argv[1]); f,t,e,y,fv=Q[k]; q=[S.render(f(),(N+.5+s*e[0],D+e[1],N+.5+e[2]),(N+.5,D+y,N+.5),size=(620,520),fov=fv,maxd=70) for s in(1,)]
    im=q[0]; ImageDraw.Draw(im).text((8,5),t,font=S.F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); im.save(W/f'Preview/24-1/입구_{k}.png')
else:
    c=Image.new('RGB',(3*624-4,2*524-4),'white'); [c.paste(Image.open(W/f'Preview/24-1/입구_{k}.png'),((k-4)%3*624,(k-4)//3*524)) for k in range(4,10)]; c.save(W/'Preview/24-1/입구시안2.png')
