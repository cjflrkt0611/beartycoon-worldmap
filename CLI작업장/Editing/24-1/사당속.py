"""젤다 사당에서 배운 내부 짜임: 빛기둥으로 내려오는 방 + 계단 위 제단. 인자: 도착|제단"""
from 빛그림 import *
m=M(X=18,Z=30,Y0=4,Y1=22,ground=False); x,y,z=m.x,m.y,m.z; HW,ZL,CH=13,24,16
F=m.f; dark,tan,trim,blue,pol=R('smooth_basalt'),R('smooth_sandstone'),R('polished_tuff'),R('light_blue_stained_glass'),R('polished_deepslate'); ban=lambda n,**k:R(n,**k)
F(np.ones_like(x,bool),R('deepslate_tiles')); F((np.abs(x)<=HW)&(np.abs(z)<=ZL)&(y>=0)&(y<CH),AIR)
# 바닥: 큰 판 5×5, 줄눈
fl=(y==-1); F(fl,R('polished_andesite')); F(fl&((x%5==3)|(z%5==0)),R('andesite')); F(fl&(np.abs(x)<=2)&(z>-6)&(z<14)&((x+z)%2==0),R('chiseled_tuff'))
# 벽: 짙은 큰 판과 무늬 돌판이 번갈아, 아래 두른 턱
for ax,co,lim in((x,z,HW),(z,x,ZL)):
    w=np.abs(ax)==lim+1; k=(co+30)%12; F(w,dark); F(w&(k>=8),tan)
    c=np.hypot(k-9.5,(y%5)-2); F(w&(k>=8)&(np.abs(c-1.6)<.45),R('chiseled_sandstone')); e=np.abs(ax)==lim; F(e&(y==0)&(np.abs(x)<=HW)&(np.abs(z)<=ZL),trim); F(e&(y==1)&(np.abs(x)<=HW)&(np.abs(z)<=ZL)&(co%2==0),ban('tuff_brick_slab',type='bottom',waterlogged='false'))
# 천장: 들보와 틈으로 새는 빛
F((y==CH)&(np.abs(x)<=HW),pol); F((y==CH-1)&(z%12==0)&(np.abs(x)<=HW),pol); F((y==CH)&(np.abs(np.abs(x)-8)<1)&(z%12>3)&(z%12<9),R('cyan_stained_glass')); F((y==CH+1)&(np.abs(np.abs(x)-8)<1),R('sea_lantern'))
# 벽 별자리(주황)
def stars(side,pts):
    for a,b in zip(pts,pts[1:]):
        for t in np.linspace(0,1,14): m.p(side*(HW+1),a[1]+(b[1]-a[1])*t,a[0]+(b[0]-a[0])*t,R('resin_bricks'))
    for a in pts: m.p(side*(HW+1),a[1],a[0],R('shroomlight'))
for s in(-1,1): stars(s,[(9,4),(12,7),(10,11),(15,13)]); stars(s,[(-9,5),(-5,9),(-8,12)])
# 도착 자리: 빛기둥, 꽃받침 지붕, 네 발톱
ez=17; d=np.hypot(x,z-ez); F(fl&(d<=5.4),pol); F(fl&(d<=3.4)&(d>2.4),blue); F(fl&(d<=1),blue); F((y>=0)&(y<10)&(np.abs(d-2.7)<.42)&((np.round(np.arctan2(x,z-ez)*4)%2)==0),R('light_blue_stained_glass_pane',north='false',south='false',east='false',west='false',waterlogged='false'))
sq=np.maximum(np.abs(x),np.abs(z-ez)); F((y==10)&(sq<=4),trim); F((y==10)&(sq==4)&((x+z)%2==0),blue); F((y==11)&(sq<=5),trim); F((y==12)&(sq<=5)&(sq>=4),R('tuff_bricks')); F((y>=12)&(sq<=3)&(y<CH),pol); F((y==10)&(d<=2.4),blue)
for a in(-1,1):
    for b in(-1,1):
        for i,(o,h) in enumerate(((5,11),(6,11),(6,12),(6,10))): m.p(a*o,h,ez+b*o,trim)
        for o,h in((4,0),(4,1),(5,0)): m.p(a*o,h,ez+b*o,tan)
        m.p(a*4,2,ez+b*4,ban('smooth_sandstone_slab',type='bottom',waterlogged='false'))
# 제단: 계단, 단상, 푸른 장막, 글자 띠 지붕, 등불 둘
az=-23; F((np.abs(x)<=6)&(z<=-13)&(z>=-ZL)&(y>=0)&(y<=5),R('tuff_bricks')); F((np.abs(x)<=6)&(z<=-13)&(z>=-ZL)&(y==5),trim); F((z==-13)&(np.abs(x)<=6)&(y==4),blue)
for i in range(6):
    F((np.abs(x)<=2)&(z==-7-i)&(y>=0)&(y<i),pol); F((np.abs(x)<=2)&(z==-7-i)&(y==i),ban('polished_deepslate_stairs',facing='north',half='bottom',shape='straight',waterlogged='false'))
    F((np.abs(x)==3)&(z==-7-i)&(y>=0)&(y<=i+1),trim); F((np.abs(x)==3)&(z==-7-i)&(y==i),tan)
F((np.abs(x)==3)&(z==-6)&(y<=1)&(y>=0),tan); F((np.abs(x)==3)&(z==-6)&(y==2),R('polished_tuff_slab',type='bottom',waterlogged='false'))
F((np.abs(x)==5)&(y>=6)&(y<=12)&(z<=-15)&(z>=-23),blue); F((z==-23)&(np.abs(x)<=5)&(y>=6)&(y<=12),blue); F((z==-24)&(np.abs(x)<=5)&(y>=6)&(y<=12)&((x%3)==0),R('sea_lantern'))
F((np.abs(x)<=6)&(z<=-14)&(z>=-24)&(y==13),pol); F((np.abs(x)<=5)&(z<=-15)&(z>=-23)&(y==13)&((x+z)%3!=0),blue); F((np.abs(x)<=7)&(z<=-13)&(y==14)&(z>=-24),trim); F((z==-13)&(np.abs(x)<=7)&(y==13),trim); F((z==-13)&(np.abs(x)<=6)&(y==13)&(np.isin(np.abs(x),(1,2,4,5))),blue)
for s in(-1,1): m.p(s*7,12,-13,trim); m.p(s*8,13,-13,trim); m.p(s*8,14,-13,trim); m.p(s*7,15,-13,trim)
for s in(-1,1):
    for h,b in((0,tan),(1,ban('tuff_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')),(2,ban('tuff_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')),(3,trim),(4,R('sea_lantern')),(5,blue)): m.p(s*8,h,-9,b)
# 단상 위 앉은 돌곰
B,N_=R('andesite'),R('polished_deepslate'); 
for X in(-1,0,1):
    for Zz in(-19,-20):
        for Y in(6,7,8): m.p(X,Y,Zz,B)
    for Y in(9,10): 
        for Zz in(-18,-19): m.p(X,Y,Zz,B)
for s in(-1,1): m.p(s,11,-19,B); m.p(s,6,-18,B); m.p(s*2,6,-19,B); m.p(s*2,7,-19,ban('andesite_stairs',facing='west' if s>0 else 'east',half='bottom',shape='straight',waterlogged='false')); m.p(s,10,-18,N_)
m.p(0,9,-17,ban('polished_andesite_slab',type='bottom',waterlogged='false')); m.p(0,6,-16,R('chiseled_sandstone')); m.p(0,7,-16,R('ochre_froglight',axis='y'))
k=sys.argv[1]; eye,look=(((-8.5,5.5,-3),(1.5,5.6,17)),((3.2,4.6,8),(0,6.8,-16)))[k=='제단']
shot(m,eye,look,size=(700,640),fov=68,sunc=(0,0,0),amb=(.10,.155,.17),glow=.85,fog=((.05,.2,.25),45,.55)).save(W/f'Preview/24-1/속_{k}.png')
