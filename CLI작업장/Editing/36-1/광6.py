"""광6 쌍풍차(12/30 자리 옮김: 유성의 폭포 서쪽 굴 북쪽 50칸, 들에서 바로 보이는 벼랑 밑). 갱도 위 바위벽에 나무 집 둘을 달고 큰 날개를 하나씩"""
from 틀 import *
O=(4240,-35,1870); A=rdw(4240,4350,1870,1990,-35,75); V=A.copy(); l=L_(V,O,4310,-7,1928,'west'); r=np.random.default_rng(6); n3=noise((90,80,80),2,7); N=lambda u,h,v:n3[(h+20)%90,(v+40)%80,(u+40)%80]
OUT,SL,FK,CK=[float(q) for q in (sys.argv[-1].split(',') if ',' in sys.argv[-1] else (10,.8,8,99))]
터(l,lambda u,h,v:'grass_block' if N(u,0,v)>-.5 or v<-9 else 'andesite' if N(u,0,v)>-1.1 else 'coarse_dirt',-8,9,int(OUT),top=14,slope=SL,fk=FK,ck=CK)
for u in range(-11,13):                                  # 마당에 쌓인 옛 흙길 더미를 걷음
    for v in range(-13,1):
        for h in range(8,-1,-1):
            if l.g(u,h,v) in('dirt_path','cobblestone','mossy_cobblestone','moss_block','moss_carpet'): l.s_(u,h,v,'air')
        if l.g(u,-1,v) in('dirt_path','dirt') and l.soft(u,0,v): l.s_(u,-1,v,'grass_block')
벽채움(l,lambda u,h,v:'stone' if N(u,h,v)>-.4 else 'andesite',8,12,14)
for u in range(-9,10):                                   # 틀 뒤 돌쌓기
    for h in range(0,12):
        if abs(u)>=4 or h>=7: [l.s_(u,h,v,'stone_bricks' if N(u*2,h*2,v)>.2 else 'cobblestone' if N(u*2,h*2,v)>-.9 else 'mossy_cobblestone') for v in(0,1) if h<11-abs(u)*.15]
갱도틀(l,dict(post='stripped_spruce_log',beam='spruce_log',plank='spruce',foot='stone_bricks',bed='gravel',floor=['stone','andesite','cobblestone'],rock=['stone','andesite','coal_ore','iron_ore']),seed=6,rail_u=0)
def 풍차(c,hub,rot,col):
    B=hub-3; f=next((v for v in range(-2,9) if sum(not l.soft(c+a,h,v) for a in(-2,2) for h in(B,hub+3))>=2),2)
    for v in range(-4,f+3):                               # 나무 집 5×7
        for u in range(-2,3):
            for h in range(B,B+7):
                e=abs(u)==2 or v==-4 or h==B
                if e: l.s_(c+u,h,v,'spruce_planks' if h==B else 'stripped_spruce_log' if abs(u)==2 and v in(-4,0) else 'white_terracotta' if h>B+1 else 'cobblestone',**({'axis':'h'} if h>B and abs(u)==2 and v in(-4,0) else {}))
                elif l.soft(c+u,h,v): l.s_(c+u,h,v,'air')
        for k in range(0,4):                              # 박공지붕
            for q in(-1,1): l.st(c+q*(3-k),B+6+k,v,'dark_oak_stairs','left' if q>0 else 'right') if k<3 else None
            if k<3: [l.s_(c+u,B+6+k,v,'dark_oak_planks') for u in range(-(2-k),3-k)]
        l.sl(c,B+9,v,'dark_oak_slab')
    for q in(-2,2):                                      # 벼랑에서 뻗은 받침
        for k in range(0,6): 
            v=-3+k; h=B-1-k
            for vv in range(v,f+2): 
                if l.soft(c+q,h,vv) and (vv==v or k==0): l.log(c+q,h,vv,'spruce_log','v' if k==0 else 'h')
            if v+1>=f: break
        for vv in range(-4,f+3): l.log(c+q,B-1,vv,'spruce_log','v') if l.soft(c+q,B-1,vv) else None
    for v in(-5,-6,-7): l.log(c,hub,v,'dark_oak_log','v')
    for k in range(4):                                   # 날개 넷: 대 하나와 한쪽으로 붙은 돛
        a=np.radians(rot+90*k); d=np.array([np.cos(a),np.sin(a)]); s=np.array([-d[1],d[0]]); L=7.3
        for du in range(-10,11):
            for dh in range(-10,11):
                p=np.array([du,dh]); t=p@d; w=p@s
                if .4<=t<=L and abs(w)<.75: l.s_(c+du,hub+dh,-6,'stripped_spruce_log',axis='h' if abs(d[1])>abs(d[0]) else 'u')
                elif 1.9<=t<=L and .75<=w<3.2: l.s_(c+du,hub+dh,-6,col if 2.8<t<L-.7 and w<2.4 else 'spruce_planks') if l.soft(c+du,hub+dh,-6) else None
풍차(-9,18,0,'white_wool'); 풍차(9,18,0,'white_wool')
# 두 풍차 사이를 잇는 굴림대, 짐 끌어올리는 줄
for u in range(-7,8): l.log(u,18,-1,'stripped_dark_oak_log','u')
for q in(-7,7):
    for v in range(0,6): l.log(q,18,v,'spruce_log','v') if l.soft(q,18,v) else None
for h in range(12,18): l.chain(3,h,-1)
l.s_(3,11,-1,'barrel',facing='up',open='false')
for u,v in((-7,-5),(-8,-5),(-7,-6)): l.s_(u,0,v,'barrel',facing='up',open='false') if l.soft(u,0,v) else None
l.lamp(-7,1,-5,False)
등기둥(l,((-7,-10),(5,-12)),'stripped_spruce_log','lantern')
T_=[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(-9,17,-7),(9,17,-7),(-15,17,-7),(15,17,-7),(-9,23,-7),(9,23,-7),(-9,11,-7),(9,11,-7)]
if __name__=='__main__': 마무리(l,V,A,O,'광6','쌍풍차',views=[('새 자리 · 멀리서',T_,(34,52),(0,30),(0,11,-3),70),('새 자리 · 정면',T_,(20,30),(0,14),(0,10,-3),88),('새 자리 · 비스듬히',T_,(18,32),(-38,20),(0,10,-3),92)])
