"""광5 검은 용광로: 화산 남쪽 굴길 옆 바위 속에 새 방을 파고, 끝 벽에 거대한 용광로. 그 아궁이가 갱도"""
from 틀 import *
O=(1036,20,1190); A=rdw(1036,1136,1190,1268,20,90); V=A.copy(); l=L_(V,O,1110,43,1228,'west'); r=np.random.default_rng(5); n3=noise((80,80,120),2.2,6); N=lambda u,h,v:n3[(h+20)%80,(u+40)%80,(v+80)%120]
# 방: 앞쪽 가운데(v=-15), 남북 17·동서 17, 높이 21. 굴길로 이어지는 통로
def room(u,h,v): return ((u+.5*N(u,3,v))/16.5)**2+((v+14.5)/16.5)**2+(max(h,0)/27.)**2<1+.05*N(u,h,v)
def hall(u,h,v): c=-1.5*np.sin((v+30)/7); return -54<=v<=-26 and np.hypot((u-c)/5.4,max(h-1.5,0)/6.2)<1+.10*N(u,h,v)
fl=lambda u,v:-1
for u in range(-19,20):
    for v in range(-54,1):
        for h in range(0,30):
            if (room(u,h,v) or hall(u,h,v)) and 땅인가(l.g(u,h,v)): l.s_(u,h,v,'air')
mt=lambda u,h,v:'smooth_basalt' if N(u,h,v)>.55 else 'blackstone' if N(u,h,v)>-.2 else 'basalt' if N(u,h,v)>-1.1 else 'tuff'
for u in range(-21,22):
    for v in range(-52,2):
        for h in range(-1,31):
            if l.g(u,h,v) in('stone','andesite','tuff') and any(l.soft(u+a,h+b,v+c) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))): 
                n=mt(u,h,v) if h>=0 else ('blackstone' if N(u,h,v)>.3 else 'smooth_basalt'); l.s_(u,h,v,n,**({'axis':'h'} if n=='basalt' else {}))
# 용광로 몸: 위로 갈수록 좁아지는 검은 벽돌, 테 두른 띠, 굴뚝 셋
BR=lambda u,h,v:'polished_blackstone_bricks' if N(u*2,h*2,v*2)>-.9 else 'cracked_polished_blackstone_bricks'
hw=lambda h:12.4-.28*h
for h in range(-1,25):
    W=hw(h)-(.0); fr=-1+int(h*.16)
    for u in range(-13,14):
        if abs(u)>W: continue
        for v in range(fr,9):
            if abs(u)>=4 or h>=7:
                band=h in(8,23); l.s_(u,h,v,'polished_blackstone' if band else BR(u,h,v)) if l.soft(u,h,v) or v<4 else None
        if h in(8,23): l.s_(u,h,fr-1,'polished_blackstone'); 
for q in(-1,1):                                         # 버팀벽
    for k in(6,11):
        for h in range(0,17 if k==6 else 13):
            f=-2+int(h*.16); [l.s_(q*k+a,h,v,'polished_basalt' if a==0 else BR(q*k+a,h,v),**({'axis':'h'} if a==0 else {})) for a in((0,1*q) if k==11 else (0,)) for v in range(f,f+3)]
        l.st(q*k,17 if k==6 else 13,1,'polished_blackstone_brick_stairs','inn')
for u0,rr,tp in((0,2,33),(-6,1.5,31),(6,1.5,31)):
    for h in range(24,tp):
        for u in range(int(u0-rr-1),int(u0+rr+2)):
            for v in range(3,10):
                if np.hypot(u-u0,v-5.5)<=rr+.4 and (l.soft(u,h,v)): l.s_(u,h,v,BR(u,h,v))
# 가운데 불 창: 지붕 위로 보이는 큰 아치. 두 칸 들어간 안쪽에 마그마와 불빛(흐르는 용암은 쓰지 않음)
fz=lambda h:-1+int(h*.16)
for u in range(-6,7):
    for h in range(13,23):
        q=np.hypot(u,max(h-17,0)*1.2); f=fz(h)
        if q<=4.4 and h>12:
            for v in range(f-1,f+2): l.s_(u,h,v,'air')
            l.s_(u,h,f+2,'shroomlight' if np.hypot(u,(h-16)*1.1)<1.7+.9*N(u,h,0) else 'magma_block'); l.s_(u,h,f+3,'polished_blackstone_bricks')
        elif q<=5.7: [l.s_(u,h,v,'polished_blackstone') for v in range(f-1,f+3)]
for u in(-2,2):                                         # 창살 기둥 둘
    for h in range(13,22):
        if np.hypot(u,max(h-17,0)*1.2)<=4.4: l.s_(u,h,fz(h),'polished_blackstone_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')
for q in(-1,1):                                         # 옆 아궁이 둘
    for k in range(7,11):
        for h in range(1,7):
            f=fz(h); ins=k in(8,9) and h in(2,3,4,5)
            if ins: l.s_(q*k,h,f,'air'); l.s_(q*k,h,f-1,'air'); l.s_(q*k,h,f+1,'shroomlight' if h==3 else 'magma_block'); l.s_(q*k,h,f+2,'polished_blackstone_bricks')
            else: l.s_(q*k,h,f,'polished_blackstone'); l.s_(q*k,h,f+1,'polished_blackstone')
갱도틀(l,dict(post='polished_basalt',beam='polished_basalt',plank='polished_blackstone_brick',tie='polished_blackstone_bricks',foot='gilded_blackstone',bed='gravel',floor=['blackstone','smooth_basalt','polished_blackstone'],rock=['blackstone','magma_block','basalt','coal_ore']),seed=5)
# 쇳물 도랑: 양옆 바닥, 낮은 턱을 둘러 발을 들이지 않게
for q in(-1,1):
    for v in range(-22,-3):
        c=q*(11.2-.10*(abs(v+12)));
        for u in range(-17,18):
            d=abs(u-c)
            if d<=1.1 and v>-22 and v<-4: l.s_(u,-1,v,'lava',level='0'); l.s_(u,-2,v,'blackstone'); l.s_(u,0,v,'air')
            elif d<=2.2: 
                if l.g(u,-1,v)!='lava': l.s_(u,-1,v,'polished_blackstone_bricks'); l.s_(u,0,v,'polished_blackstone_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false')
for u in range(-17,18):
    for v in range(-24,-2):
        if l.g(u,-1,v)=='lava':
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if l.g(u+a,-1,v+b)!='lava' and l.soft(u+a,-1,v+b): l.s_(u+a,-1,v+b,'blackstone')
for u,v,h in((8,-13,0),(7,-13,0),(8,-14,0),(8,-13,1),(-7,-12,0),(-7,-13,0)): l.s_(u,h,v,'coal_block' if u>0 else 'raw_iron_block') if l.soft(u,h,v) else None
l.s_(-7,0,-14,'anvil',facing='right'); l.s_(-6,0,-16,'barrel',facing='up',open='false'); l.s_(-7,0,-16,'barrel',facing='up',open='false'); l.lamp(-7,1,-16,False)
for u,v in((-9,-20),(9,-20),(-4,-29),(4,-38),(-5,-46)):
    if l.soft(u,0,v): [l.s_(u,h,v,'polished_blackstone_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false') for h in(0,1)]; l.lamp(u,2,v,False)
for u,v,ln in((-5,-14,6),(5,-17,5)):
    h=next((h for h in range(5,32) if not l.soft(u,h,v)),None)
    if h: [l.chain(u,h-1-k,v) for k in range(ln)]; l.lamp(u,h-1-ln,v)
# 굴길 쪽 끝: 원래 바닥 높이에 맞춤
for u in range(-19,20):                                 # 담장끼리 잇기
    for v in range(-26,-1):
        if l.g(u,0,v)=='polished_blackstone_brick_wall': l.s_(u,0,v,'polished_blackstone_brick_wall',up='true',waterlogged='false',**{l.D[k]:('low' if l.g(u+a,0,v+b).endswith('_wall') else 'none') for k,a,b in(('right',1,0),('left',-1,0),('inn',0,1),('out',0,-1))})
POT=l.w(0,0,2)
if __name__=='__main__': 마무리(l,V,A,O,'광5','검은용광로',cave=True,views=[('시안 · 방에 들어서며',2,-33,(0,11,0),80),('시안 · 정면',0,-21,(0,11,0),94),('시안 · 비스듬히',-11,-19,(1,10,0),92)],now=('지금 · 이 바위 속에 새 방을 냄',(1047.,46.2,1229.),(1066.,47.,1227.),82))
