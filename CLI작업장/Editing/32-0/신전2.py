"""32-0 용암의 신전 본채: _신전_굴.npz 위에. 정면 = 입 벌린 곰 얼굴(입이 문) → 기둥 큰 홀(용암 물길, 끊긴 다리) → 꺼지지 않는 불의 성소. → _신전_다.npz"""
from 도구 import *; import random; R=random.Random(77); t0=time.time()
V,O=rd('_신전_굴.npz'); B=Bd(V,O); V=B.V; b=B.id; X0,Y0,Z0=O; CZ=1095; lava=b('lava')
BR=lambda: R.choice(['polished_blackstone_bricks']*5+['cracked_polished_blackstone_bricks']*2+['blackstone','deepslate_tiles'])
def S(x,y,v,n,**p): B.s(x,y,CZ+v,n,**p)
def G(x,y,v): return V[y-Y0,CZ+v-Z0,x-X0]
def box(x0,x1,y0,y1,v0,v1,f):
    for y in range(y0,y1+1):
        for v in range(v0,v1+1):
            for x in range(x0,x1+1):
                n=f(x,y,v) if callable(f) else f
                if n: S(x,y,v,n)
FY=30      # 신전 바닥 칸
# 섬 앞마당(고른 바닥)
for x in range(806,894):
    for v in range(-30,31):
        if G(x,25,v)!=AIR and G(x,26,v)==AIR and (abs(v)<=9 or R.random()<.25) and x>880: S(x,25,v,BR() if abs(v)<=6 else R.choice(['blackstone','basalt','polished_blackstone','cobbled_deepslate']))
# 1) 받침단 3단
for k,(e,yb) in enumerate(((3,26),(2,27),(1,28),(0,29),(0,30))):
    for x in range(808,881+e):
        for v in range(-21-e,22+e):
            rnd=max(0,abs(v)-(17+e))+max(0,x-(877+e)); 
            if rnd>4: continue
            edge=abs(v)>=20+e or x>=880+e or rnd>=4
            if k==4 and edge: S(x,yb,v,'polished_blackstone'); continue
            S(x,yb,v,BR() if edge else 'blackstone' if k<4 else BR())
# 앞 계단 (x 880..887)
for i in range(6):
    x=886-i; y=25+i
    for v in range(-6,7):
        for h in range(26,y+1): S(x,h,v,BR())
        if y<FY+1: S(x,y+1,v,'polished_blackstone_brick_stairs' if abs(v)<6 else 'polished_blackstone_bricks',**({'facing':'west'} if abs(v)<6 else {}))
for h in range(FY+1,FY+2):
    for v in range(-6,7): S(880,h,v,'air')
for sg in(-1,1):      # 계단 옆 화로 받침
    for x in(881,885):
        y1=FY+1 if x==881 else 29
        box(x-1,x+1,26,y1,sg*8-1,sg*8+1,lambda *_:BR()); S(x,y1+1,sg*8,'magma_block'); S(x,y1+2,sg*8,'campfire'); 
        for a,c in((1,0),(-1,0),(0,1),(0,-1)): S(x+a,y1+1,sg*8+c,'polished_blackstone_brick_stairs',facing={(1,0):'west',(-1,0):'east',(0,1):'north',(0,-1):'south'}[(a,c)])
# 2) 본채 몸
HW=16; X1,X2=836,872      # 홀 x 범위(벽 포함), 정면 x=872
roof=lambda v:49+int((HW+1-abs(v))*.55)
for x in range(X1,X2+1):
    for v in range(-HW-1,HW+2):
        a=abs(v); wall=a>=HW-1
        for y in range(FY+1,roof(v)+1):
            top=roof(v)
            if wall: n=BR() if a<=HW else ('polished_basalt' if (x-X1)%6==0 else ('polished_blackstone_bricks' if y in(31,32,41,48) else None))
            elif y>=top-1: n='deepslate_tiles' if y==top else BR()
            else: n='air'
            if n: S(x,y,v,n)
        if a<=HW+1: S(x,roof(v),v,R.choice(['deepslate_tiles']*4+['cracked_deepslate_tiles','deepslate_bricks'])) 
        # 천장 활 모양
        if a<HW-1:
            c=FY+17-int((a/7.8)**2.2*1.6)
            for y in range(c,roof(v)-1): S(x,y,v,BR())
# 지붕 용마루 턱
for x in range(X1,X2+1,6):
    for v in range(-HW-1,HW+2): S(x,roof(v)+1,v,'polished_blackstone_bricks' if abs(v)<HW+1 else 'chiseled_polished_blackstone')
for x in range(X1+3,X2,6): S(x,roof(0)+1,0,'polished_blackstone_wall'); S(x,roof(0)+2,0,'lantern')
# 옆 창(빛나는 주황 유리)
for x in range(X1+3,X2-3,6):
    for sg in(-1,1):
        for y in range(35,42):
            for dx in(-1,0,1):
                if y==41 and dx: continue
                S(x+dx,y,sg*(HW-1),'orange_stained_glass' if (y+dx)%2 else 'red_stained_glass'); S(x+dx,y,sg*HW,'shroomlight' if dx==0 and y%2 else 'magma_block'); S(x+dx,y,sg*(HW+1),'orange_stained_glass')
        S(x,42,sg*(HW+1),'chiseled_polished_blackstone'); S(x,34,sg*(HW+1),'polished_blackstone_brick_stairs',facing='north' if sg>0 else 'south',half='top')
# 버팀벽
for x in range(X1,X2,6):
    for sg in(-1,1):
        for q in(2,3,4):
            for y in range(FY+1 if q<4 else 27,47-(q-2)*5): S(x,y,sg*(HW+q),'polished_basalt' if q==2 else BR())
        S(x,47,sg*(HW+2),'polished_blackstone_brick_slab'); S(x,42,sg*(HW+3),'polished_blackstone_brick_slab'); S(x,37,sg*(HW+4),'campfire')
# 3) 홀 안: 기둥, 용암 물길, 다리
box(X1+1,X2-3,FY,FY,-HW+2,HW-2,lambda x,y,v:'polished_deepslate' if (x+v)%2 and abs(v)<=3 else 'red_nether_bricks' if abs(v)==4 else BR())
for x in range(X1+2,X2-4):
    for sg in(-1,1):
        for q in(10,11,12): S(x,FY,sg*q,'lava'); S(x,FY-1,sg*q,'blackstone')
        for q in(9,13): S(x,FY,sg*q,'polished_blackstone')
        S(x,FY+1,sg*9,'polished_blackstone_brick_wall' if (x-X1)%6 not in(0,3) else 'polished_blackstone') 
for e in(X1+1,X2-4):
    for sg in(-1,1):
        for q in(10,11,12): S(e,FY,sg*q,'polished_blackstone_bricks')
for x in range(X1+3,X2-2,6):
    for sg in(-1,1):
        v=sg*7
        for y in range(FY+1,FY+16):
            r_=1 if y in(FY+1,FY+2,FY+13,FY+14,FY+15) else 0
            for a in(-1,0,1):
                for c in(-1,0,1):
                    if abs(a)+abs(c)<=1+r_*(y in(FY+1,FY+15)): S(x+a,y,v+c,'polished_basalt' if not r_ else ('gilded_blackstone' if y==FY+13 and a==0 else 'polished_blackstone_bricks'))
        S(x,FY+8,v-sg*2,'polished_blackstone_wall') ; S(x,FY+9,v-sg*2,'lantern') if False else None; S(x,FY+8,v-sg*2,'air')
        S(x,FY+7,v-sg*2,'lantern',hanging='true'); S(x,FY+8,v-sg*2,'polished_blackstone_brick_slab',type='top') if False else S(x,FY+8,v-sg*2,'polished_blackstone_brick_stairs',facing='south' if sg>0 else 'north',half='top')
# 매단 등
for x in range(X1+6,X2-4,6):
    c=FY+16
    while G(x,c,0)==AIR: c+=1
    for y in range(FY+11,c): S(x,y,0,'iron_chain',axis='y',waterlogged='false')
    for a,d in((0,0),(1,0),(-1,0),(0,1),(0,-1)): S(x+a,FY+10,d,'polished_blackstone' if (a,d)==(0,0) else 'lantern',**({} if (a,d)==(0,0) else {})) if (a,d)==(0,0) else S(x+a,FY+10,d,'lantern',hanging='false') if False else None
    S(x,FY+10,0,'shroomlight'); 
    for a,d in((1,0),(-1,0),(0,1),(0,-1)): S(x+a,FY+10,d,'polished_blackstone_brick_wall')
# 끊긴 바닥(용암 골) x 849..856
for x in range(849,857):
    for v in range(-8,9):
        nar=abs(v)<=2 and not(x in(852,853) and v==2) and not(x==851 and v==-2)
        if not nar:
            for y in range(18,FY+1): S(x,y,v,'air' if y>20 else 'lava')
            S(x,17,v,'blackstone')
        else:
            S(x,FY,v,BR()); S(x,FY-1,v,'polished_blackstone_bricks' if abs(v)<2 else 'blackstone')
            for y in range(18,FY-1):
                arch=abs(x-852.5)>1.5+ (FY-1-y)*.9 or y<=20 and False
                S(x,y,v,'air' if y>20 else 'lava')
    for sg in(-1,1):
        for y in range(18,FY+1): 
            if G(x,y,sg*9)==AIR: S(x,y,sg*9,BR())
        S(x,FY+1,sg*9,'air'); S(x,FY,sg*9,'polished_blackstone'); 
for v in range(-9,10):
    for x in(848,857):
        for y in range(17,FY): S(x,y,v,BR())
    if abs(v)>3 and abs(v)<9: S(848,FY+1,v,'polished_blackstone_brick_wall'); S(857,FY+1,v,'polished_blackstone_brick_wall')
for x in(845,861):
    for sg in(-1,1): pass
# 4) 정면
for x in range(870,874):
    for v in range(-19,20):
        a=abs(v); top=52-(max(0,a-11)*1 if a<17 else 0)+(4 if a<9 else 0); top=int(top) if a<17 else 56
        for y in range(FY+1,top+1):
            if a>=17: n='polished_basalt' if a==18 and y<54 and y not in(31,32,40,41) else 'polished_blackstone_bricks' if y not in(40,54) else 'gilded_blackstone'
            else: n=BR()
            if x==873 and a<17 and a not in(12,) and y not in(31,32,47): n=None
            if n: S(x,y,v,n)
for sg in(-1,1):      # 귀퉁이 탑 머리 화로
    box(869,875,57,57,sg*18-3,sg*18+3,lambda x,y,v:'polished_blackstone_bricks'); box(870,874,58,58,sg*18-2,sg*18+2,lambda x,y,v:'magma_block' if abs(x-872)<2 and abs(v-sg*18)<2 else 'polished_blackstone')
    S(872,59,sg*18,'campfire'); 
    for q in(16,20): 
        for x in(869,875): S(x,58,sg*18+(q-18),'polished_blackstone_wall') if abs(q-18)<=3 else None
    for y in range(26,FY+1): 
        for x in range(870,875):
            for v in range(sg*18-1,sg*18+2): S(x,y,v,BR())
# 곰 얼굴(회색 응회암) — 정면에서 앞(동쪽)으로 불룩
yy,vv,xx=np.mgrid[FY+1:64,-18:19,868:886].astype(np.float32)
n1=ND.gaussian_filter(np.random.default_rng(3).standard_normal(yy.shape).astype(np.float32),2); n1/=n1.std()
def el(cx,cy,cv,rx,ry,rv): return ((xx-cx)/rx)**2+((yy-cy)/ry)**2+((vv-cv)/rv)**2
head=el(871,45.5,0,6.6,12.5,13.5)<1; cheek=(el(873,40,8,5,7,6)<1)|(el(873,40,-8,5,7,6)<1); ear=(el(871.5,57,10,2.6,5,5)<1)|(el(871.5,57,-10,2.6,5,5)<1); muz=el(876.5,41.5,0,6.6,5.2,7.2)<1; brow=(el(876.2,51.2,5.8,2.4,1.9,4.2)<1)|(el(876.2,51.2,-5.8,2.4,1.9,4.2)<1); jaw=(el(875,31.5,0,7,2.8,8.5)<1)
H_=head|cheek|ear|muz|brow; mouth=(np.abs(vv)<=4.4-(np.maximum(yy-36,0))*.9)&(yy<=38.4)&(yy>FY)
side=jaw&(np.abs(vv)>4.6)
M=(H_|side)&~mouth
IDX=np.argwhere(M)
for y_,v_,x_ in IDX:
    x,y,v=x_+868,y_+FY+1,v_-18
    m='polished_tuff' if n1[y_,v_,x_]>.75 else 'tuff_bricks' if n1[y_,v_,x_]<-1 else 'tuff'
    if muz[y_,v_,x_] and x>=874: m='smooth_basalt' if n1[y_,v_,x_]<.2 else 'polished_tuff'
    if brow[y_,v_,x_]: m='deepslate_tiles'
    if abs(abs(v)-10)<=2 and 54<=y<=59 and x>=873: m='red_nether_bricks'
    S(x,y,v,m)
# 입 안을 비움(문 길), 잇몸·이빨·혀
for x in range(868,886):
    for v in range(-5,6):
        for y in range(FY+1,40):
            if abs(v)<=4.4-max(0,y-36)*.9 and y<=38: S(x,y,v,'air')
    for v in range(-3,4):
        if x<=881: S(x,FY,v,'red_nether_bricks' if abs(v)<3 else 'nether_bricks')
fx=[max([x for x in range(874,886) if (lambda q:q!=AIR)(G(x,40,v))] or [874]) for v in range(-6,7)]
for v in range(-4,5):      # 윗니
    x=fx[v+6]-1; L={4:4,3:3,2:1,1:1,0:1}[abs(v)]; y=38
    while y>FY+4 and G(x,y,v)!=AIR: y-=1
    for k in range(L if abs(v)>=3 else 1): S(x,y-k,v,'bone_block',axis='y') if abs(v)>=3 or v%2==0 else None
for sg in(-1,1):
    for x in(875,877,879): 
        S(x,FY+1,sg*5,'bone_block',axis='y') ; S(x,FY+2,sg*5,'bone_block',axis='y') if x!=877 else S(x,FY+2,sg*5,'quartz_slab')
# 코, 눈
nx_=max(x for x in range(874,886) if G(x,44,0)!=AIR)
for v in(-2,-1,0,1,2):
    for y in(43,44,45):
        if abs(v)==2 and y==43: continue
        x=max([x for x in range(874,886) if G(x,y,v)!=AIR] or [876]); S(x,y,v,'polished_blackstone' if (abs(v)!=1 or y!=43) else 'black_concrete')
for sg in(-1,1):
    for v in range(4,8):
        for y in(47,48,49):
            if (v in(4,7)) and y!=48: continue
            x=max([x for x in range(870,886) if G(x,y,sg*v)!=AIR] or [874]); S(x,y,sg*v,'orange_stained_glass' if v in(5,6) else 'black_concrete'); S(x-1,y,sg*v,'shroomlight'); 
            for q in(1,2): 
                if y<49 and G(x+q,y,sg*v)!=AIR and False: S(x+q,y,sg*v,'air')
# 5) 정면 양쪽 용암 폭포(현무암 홈통) → 받침단 웅덩이
for sg in(-1,1):
    v=sg*15
    for q in(-1,0,1):
        for x in range(875,879): S(x,FY,v+q,'lava'); S(x,FY-1,v+q,'blackstone')
        for x in(874,879): S(x,FY,v+q,'polished_blackstone')
    for x in range(874,880):
        for q in(-2,2): S(x,FY,v+q,'polished_blackstone'); S(x,FY+1,v+q,'polished_blackstone_brick_slab')
    for q in(-1,0,1): S(879,FY+1,v+q,'polished_blackstone_brick_slab')
    for x in range(872,876): S(x,49,v,'polished_blackstone_bricks'); S(x,49,v-1,'chiseled_polished_blackstone'); S(x,49,v+1,'chiseled_polished_blackstone'); S(x,48,v,'polished_blackstone_bricks'); S(x,50,v-1,'polished_blackstone'); S(x,50,v+1,'polished_blackstone'); S(x,51,v,'air')
    S(872,49,v,'polished_blackstone_bricks'); S(872,50,v,'lava'); S(871,50,v,'polished_blackstone'); 
    for x in(873,874,875): S(x,50,v,'lava')
    S(876,50,v,'lava',level='2'); 
    for y in range(FY+1,50): S(876,y,v,'lava',level='8')
# 정면 둘째 단 띠 장식
for v in range(-16,17):
    if G(873,33,v)==AIR: S(873,33,v,'polished_blackstone_brick_stairs',facing='west',half='top') if abs(v)>8 else None
print('정면',round(time.time()-t0,1))
# 6) 성소
cx,cr=824,11
zg,xg=np.mgrid[-15:16,808:840]
for v in range(-15,16):
    for x in range(808,840):
        d=np.hypot(x-cx,v)
        if d>cr+2.5: continue
        for y in range(27,FY+24):
            dome=FY+12+np.sqrt(max(0,(cr+.6)**2-d*d))*.75
            if y<=FY: n=BR()
            elif d<=cr+.4 and y<dome: n='air'
            elif d<=cr+2.5 and y<dome+2.2 and (y<FY+12.5 or np.sqrt(d*d+((y-FY-12)/.75)**2)<cr+3): n='polished_basalt' if (int(np.degrees(np.arctan2(v,x-cx))/22.5+.5+16)%2==0 and y<FY+12) else BR()
            else: continue
            if x>=X1+1 and abs(v)<HW-1 and n!='air': continue
            S(x,y,v,n)
# 홀과 성소 사이 문
for y in range(FY+1,FY+11):
    for v in range(-5,6):
        if abs(v)<=4-max(0,y-FY-7):
            for x in range(832,839): S(x,y,v,'air')
        elif G(836,y,v)==AIR or True:
            for x in(835,836): S(x,y,v,'polished_basalt' if abs(v)==5 else 'chiseled_polished_blackstone')
for y in range(FY+1,roof(0)):      # 홀 서쪽 막음벽
    for v in range(-HW+2,HW-1):
        if not(abs(v)<=5 and y<FY+11) and G(836,y,v)==AIR: S(836,y,v,BR()); 
for v in range(-15,16):
    for x in range(810,838):
        d=np.hypot(x-cx,v)
        if 8.2<=d<9.8 and not(x>cx and abs(v)<=2): S(x,FY,v,'lava'); S(x,FY-1,v,'blackstone')
        elif d<8.2: S(x,FY,v,'polished_blackstone_bricks' if d<5 else R.choice(['polished_deepslate','polished_blackstone','red_nether_bricks']))
for v in range(-12,13):      # 물길 둘레 새지 않게
    for x in range(812,837):
        if G(x,FY,v)==lava:
            for a,c in((1,0),(-1,0),(0,1),(0,-1)):
                if G(x+a,FY,v+c)==AIR: S(x+a,FY,v+c,'polished_blackstone')
# 제단
for k,rr in enumerate((4.6,3.6,2.6)):
    for v in range(-5,6):
        for x in range(cx-5,cx+6):
            d=np.hypot(x-cx,v)
            if d<=rr: S(x,FY+1+k,v,'polished_blackstone_bricks' if d<rr-1 else ('gilded_blackstone' if k==1 and (x+v)%3==0 else 'polished_blackstone'))
for k in range(3):      # 앞쪽 디딤
    for v in(-1,0,1): S(cx+5-k,FY+1+k,v,'polished_blackstone_brick_stairs',facing='west')
for v in(-1,0,1):
    for x in(cx-1,cx,cx+1): S(x,FY+4,v,'chiseled_polished_blackstone' if abs(v)+abs(x-cx)==2 else 'polished_blackstone' if (v,x)!=(0,cx) else 'lava')
S(cx,FY+3,0,'magma_block')
for a,c in((-1,-1),(-1,1),(1,-1),(1,1)): S(cx+a,FY+5,c,'campfire')
# 제단 뒤 앉은 곰 상
yy,vv,xx=np.mgrid[FY+1:FY+18,-8:9,811:822].astype(np.float32)
bd=el(814.5,FY+5,0,3.6,5.8,4.6)<1; hd=el(815,FY+12,0,3.3,3.2,3.6)<1; ea=(el(814.6,FY+15,2.7,1.3,1.5,1.5)<1)|(el(814.6,FY+15,-2.7,1.3,1.5,1.5)<1); mz=el(818,FY+11.2,0,1.9,1.5,1.7)<1; ar=(el(816.5,FY+5,4.4,3,2,1.5)<1)|(el(816.5,FY+5,-4.4,3,2,1.5)<1); lg=(el(817.5,FY+1.6,3.4,3.2,1.8,1.9)<1)|(el(817.5,FY+1.6,-3.4,3.2,1.8,1.9)<1)
for y_,v_,x_ in np.argwhere(bd|hd|ea|mz|ar|lg):
    x,y,v=x_+811,y_+FY+1,v_-8; q=mz[y_,v_,x_]; S(x,y,v,'polished_tuff' if q else R.choice(['tuff','tuff','tuff_bricks','polished_tuff']))
for sg in(-1,1): 
    x=max(x for x in range(811,822) if G(x,FY+13,sg*1)!=AIR); S(x,FY+13,sg*1,'shroomlight')
S(819,FY+12,0,'black_concrete') if G(819,FY+12,0)!=AIR or G(818,FY+12,0)!=AIR else None
# 성소 뒤 용암 줄기 둘
for sg in(-1,1):
    x,v=816,sg*8
    while G(x-1,FY+9,v)==AIR: x-=1
    for y in range(FY+1,FY+10): S(x,y,v,'lava',level='8')
    S(x,FY+10,v,'lava'); 
    for a,c in((1,0),(-1,0),(0,1),(0,-1)):
        if G(x+a,FY+10,v+c)==AIR: S(x+a,FY+10,v+c,'polished_blackstone_bricks')
    S(x,FY+11,v,'chiseled_polished_blackstone'); 
    if G(x,FY,v)!=lava: 
        S(x,FY,v,'lava'); S(x,FY-1,v,'blackstone')
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            if G(x+a,FY,v+c)==AIR: S(x+a,FY,v+c,'polished_blackstone')
# 돔 천창 빛
for a in range(0,360,45):
    x,v=int(round(cx+9.5*np.cos(np.radians(a+22.5)))),int(round(9.5*np.sin(np.radians(a+22.5)))); y=FY+12
    while G(x,y,v)==AIR and y<FY+24: y+=1
    S(x,y,v,'shroomlight')
# 7) 섬 위 서 있는·부러진 기둥, 곰 파수상 둘
for (x,v,h) in((889,17,9),(889,-17,5),(884,23,13),(884,-23,12),(868,25,7),(860,-25,11),(846,25,12),(838,-25,6)):
    if G(x,25,v)==AIR: continue
    y=26
    while G(x,y,v)!=AIR: y+=1
    for a in(-1,0,1):
        for c in(-1,0,1): S(x+a,y,v+c,'polished_blackstone_bricks')
    for k in range(1,h): S(x,y+k,v,'polished_basalt'); [S(x+a,y+k,v+c,'polished_basalt') for a,c in((1,0),(-1,0),(0,1),(0,-1))] if k<h-(R.random()<.5) else None
    if h>8: 
        for a in(-1,0,1):
            for c in(-1,0,1): S(x+a,y+h,v+c,'polished_blackstone')
        S(x,y+h+1,v,'campfire')
print('끝',round(time.time()-t0,1)); save('_신전_다.npz',B)
