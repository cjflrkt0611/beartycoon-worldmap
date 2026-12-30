"""광1 물레방아 광산: 우물 밑 동굴 남쪽 벽. 웅덩이 물에 도는 큰 물레방아가 갱도 옆에 붙음"""
from 틀 import *
O=(3190,70,3185); A=rdw(3190,3300,3185,3290,70,130); V=A.copy(); l=L_(V,O,3241,90,3240,'north'); r=np.random.default_rng(1); n3=noise((60,60,60),1.6,2); N=lambda u,h,v:n3[(h+9)%60,(v+30)%60,(u+30)%60]
wall=lambda u,h,v:'mossy_cobblestone' if N(u,h,v)>.7 else 'cobblestone' if N(u,h,v)>-.1 else 'stone' if N(u,h,v)>-1 else 'andesite'
터(l,lambda u,h,v:'stone',-8,8,10,top=10)
WC=(15,6,-3)     # 물레방아 가운데
for u in range(6,25):                                   # 바퀴 둘레 공간
    for h in range(0,16):
        for v in range(-7,0):
            if np.hypot(u-WC[0],h-WC[1])<8.3+.4*N(u,h,v) and 땅인가(l.g(u,h,v)): l.s_(u,h,v,'air')
for u in range(-9,10):                                  # 돌로 쌓은 앞벽
    for h in range(0,11):
        for v in range(0,3):
            if abs(u)>=4 or h>=7:
                if h<=10.4-abs(u)*.12+.5*N(u,h,0): l.s_(u,h,v,wall(u,h,v))
for q in(-8,8):
    for h in range(0,9): l.s_(q,h,-1,'stone_bricks' if h%4 else 'mossy_stone_bricks')
    l.st(q,9,-1,'stone_brick_stairs','inn')
갱도틀(l,dict(post='stripped_spruce_log',beam='spruce_log',plank='spruce',foot='mossy_stone_bricks',bed='gravel',floor=['stone','cobblestone','andesite'],rock=['cobblestone','stone','andesite','iron_ore','coal_ore']),seed=1,rail_u=-2,out=9)
# 물길: 바퀴 밑 한 칸 깊이, 돌 테두리
for u in range(7,25):
    for v in range(-6,0):
        if ((u-WC[0])/6.4)**2+((v+3)/2.5)**2<1:
            for h in range(-2,-5,-1): l.s_(u,h,v,'stone') if l.soft(u,h,v) else None
            l.s_(u,-1,v,'water',level='0'); [l.s_(u,h,v,'air') for h in(0,1)]
        elif ((u-WC[0])/8.2)**2+((v+3)/3.9)**2<1 and v<0 and u>7: l.s_(u,-1,v,'mossy_cobblestone' if N(u,0,v)>0 else 'cobblestone'); l.s_(u,-2,v,'stone') if l.soft(u,-2,v) else None
for u in range(6,25):
    for v in range(-6,0):
        if l.g(u,-1,v)=='water':
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if l.soft(u+a,-1,v+b) and l.g(u+a,-1,v+b)!='water': l.s_(u+a,-1,v+b,'cobblestone')
# 바퀴: 앞뒤 테 두 줄(폭 1칸 남짓), 곧은 살 여덟, 테 사이 물받이 열여섯
for u in range(5,26):
    for h in range(-1,16):
        du,dh=u-WC[0],h-WC[1]; R=np.hypot(du,dh); th=np.degrees(np.arctan2(dh,du))%360
        for v in(-4,-3,-2):
            if v!=-3 and 5.1<=R<=6.6: l.s_(u,h,v,'dark_oak_planks')
            elif v!=-3 and R<5.3 and (round(du)==0 or round(dh)==0 or abs(abs(du)-abs(dh))<1.1): l.s_(u,h,v,'stripped_spruce_log',axis='v')
            elif v==-3 and 4.9<=R<=7.6 and min(th%30,30-th%30)*np.pi/180*R<.8: l.s_(u,h,v,'spruce_planks')
for u in range(-1,2):
    for h in range(-1,2): l.log(WC[0]+u,int(WC[1])+h,-4,'dark_oak_log','v')
cx,ch=WC[0],int(round(WC[1]))
for v in range(-6,3): l.log(cx,ch,v,'spruce_log','v')
for h in range(0,ch): l.s_(cx,h,-6,'spruce_fence',north='false',south='false',east='false',west='false',waterlogged='false') if l.g(cx,h,-6)!='water' and l.soft(cx,h,-6) else None
for h in range(-1,ch): l.log(cx,h,-6,'stripped_spruce_log')
l.st(cx-1,ch-1,-6,'spruce_stairs','right','top'); l.st(cx+1,ch-1,-6,'spruce_stairs','left','top')
# 바퀴 축에서 지붕으로 이어지는 이음대와 기어
for u in range(5,cx): l.log(u,ch,1,'stripped_spruce_log','u') if l.soft(u,ch,1) else None
l.chain(cx,ch+7,-6) if l.soft(cx,ch+7,-6) else None
for u,v in((-8,-5),(-9,-4),(-8,-4)): l.s_(u,0,v,'barrel',facing='up',open='false')
l.s_(-8,1,-4,'barrel',facing='out',open='false'); l.lamp(-8,1,-5,False)
for u,v,h in((-6,-4,0),(-6,-5,0),(-7,-5,0),(-6,-4,1)): l.s_(u,h,v,'raw_iron_block' if (u+v)%2 else 'stone')
for u in range(-10,20):
    for v in range(-11,1):
        h=ground(l,u,v,9)
        if l.g(u,h,v) in('mossy_cobblestone','cobblestone','stone','moss_block') and l.air(u,h+1,v) and N(u,7,v)>.75 and not(abs(u)<4): l.s_(u,h+1,v,'moss_carpet')
for q in(-8,8): l.lamp(q,10,-1,False) if l.soft(q,10,-1) else None
POT=l.w(0,0,2)
if __name__=='__main__': 마무리(l,V,A,O,'광1','물레방아',cave=True,views=[('시안 · 우물 쪽에서',6,-24,(6,5,0),80),('시안 · 정면',7,-18,(7,5.5,0),92),('시안 · 비스듬히',-13,-14,(6,5,0),84)])
