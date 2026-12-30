"""던1 이끼 동굴: 이끼 홀 북쪽 벽에 뿌리가 움켜쥔 돌문. python 던1.py → 새_던1.npz, 그림"""
from 틀 import *
O=(3350,55,3070); A=rdw(3350,3480,3070,3215,55,115); V=A.copy(); l=L_(V,O,3411,74,3148,'south'); r=np.random.default_rng(11); K=lambda a:a[int(r.integers(len(a)))]
n1=noise((60,70,70),(1.6,1.6,1.6),3); N=lambda u,h,v:n1[int(h)%60,(int(v)+35)%70,(int(u)+35)%70]; nz=noise((80,80),3.2,8)
STONE=lambda u,h,v:'mossy_stone_bricks' if N(u,h,v)>-.35 else 'stone_bricks' if N(u,h,v)>-1.1 else 'cracked_stone_bricks'
ROCK=lambda u,h,v:'mossy_cobblestone' if N(u,h,v)>.5 else 'stone' if N(u,h,v)>-.7 else 'tuff'
# 문 안 파기: 폭 9, 높이 9의 둥근 굴이 안으로 갈수록 좁아짐
arch=lambda u,h,R,S:(abs(u)<=R and h<=S) or (h>S and np.hypot(u,h-S)<=R+.35)
for v in range(-3,10):
    R=4 if v<=2 else 4-(v-2)*.34; 
    for u in range(-6,7):
        for h in range(1,11):
            if arch(u,h,R+(.5*N(u,h,v) if v>2 else 0),5 if v<=2 else 5-(v-2)*.3): l.s_(u,h,v,'air')
    for u in range(-6,7):
        if v>=0: l.s_(u,0,v,'moss_block' if N(u,30,v)>.1 or v>4 else 'mossy_stone_bricks'); l.s_(u,-1,v,'stone')
# 굴 안쪽 벽은 이끼 낀 돌
for v in range(1,12):
    for u in range(-8,9):
        for h in range(1,13):
            if l.g(u,h,v) in('stone','dirt','andesite','granite','diorite') and any(l.soft(u+a,h+b,v+c) for a,b,c in((1,0,0),(-1,0,0),(0,-1,0),(0,0,-1))): l.s_(u,h,v,'moss_block' if N(u,h,v)>.45 else 'mossy_cobblestone' if N(u,h,v)>-.4 else 'tuff')
# 둥근 돌 문틀: 두께 2~3, 가운데 쐐기돌이 튀어나옴. 벽에서 앞으로 나와 있음
for v in range(-2,2):
    for u in range(-9,10):
        for h in range(0,14):
            o=6.2 if v>-2 else 5.6
            if arch(u,h,o,5) and not arch(u,h,4,5): 
                if u>4 and h>8 and v<0 and N(u,h,v)<-.8: continue
                l.s_(u,h,v,STONE(u,h,v))
for u in(-1,0,1):
    for h in range(10,13): l.s_(u,h,-3,'chiseled_stone_bricks' if u==0 and h==11 else 'mossy_stone_bricks')
for sg in(-1,1):                                       # 문설주 받침과 턱
    for q in range(4,8):
        for v in range(-4,2):
            for h in range(0,3-(v==-4)-(q==7)):
                if not(q==4 and h>0): l.s_(sg*q,h,v,STONE(sg*q,h,v))
    for q in(5,6): l.st(sg*q,6,-3,'mossy_stone_brick_stairs','inn','top'); l.sl(sg*q,7,-3,'mossy_stone_brick_slab')
# 문틀 뒤를 홀 벽까지 바위로 이음
for v in range(-1,6):
    for u in range(-12,13):
        for h in range(0,17):
            if l.soft(u,h,v) and not arch(u,h,6.2,5) and v>=1:
                if np.hypot(u*.92,h-3)<11.2+1.3*N(u,h,v)+v*.8 : l.s_(u,h,v,ROCK(u,h,v))
# 굵은 뿌리: 천장·바위에서 내려와 문을 움켜쥐고 바닥으로 퍼짐. 끝으로 갈수록 가늘어짐
def root(P,a,b,seed,bark='oak_wood'):
    P=np.array(P,float); T=np.linspace(0,len(P)-1,len(P)*26); from scipy.interpolate import CubicSpline; C_=CubicSpline(range(len(P)),P)(T); w=noise((len(T),3),(9,0),seed)
    for i,c in enumerate(C_):
        k=i/len(T); R=a*(1-k)**.8+b; c=c+w[i]*.35; m=int(np.ceil(R))
        for du in range(-m,m+1):
            for dh in range(-m,m+1):
                for dv in range(-m,m+1):
                    q=np.round(c+[du,dh,dv]).astype(int); d=np.linalg.norm(q-c)
                    if d<=R+.12:
                        if abs(q[0])<=3 and 1<=q[1]<=8 and q[2]>-4: continue     # 드나드는 자리는 비움
                        if q[1]<-1: continue
                        l.s_(*q,bark,axis='h')
BK='oak_wood'
root([(-13,17,2),(-8.6,14.6,-1.2),(-3,13.6,-2.4),(2.5,13.2,-2.7),(6.9,10.6,-3),(8,6,-3.4),(8.6,2,-4.4),(10.4,.2,-7.4),(12.4,-.6,-10.5)],1.15,.35,1,BK)
root([(-11,16,.5),(-9.6,11.5,-2.2),(-8.2,6.6,-3.0),(-8.4,2.6,-4.0),(-9.6,.3,-7.2),(-8.8,-.5,-11.5),(-10.4,-.8,-14)],1.05,.3,2,BK)
root([(5,18,1),(4.6,15.4,-1.8),(8,12.4,-2.4),(10.4,8.2,-2),(11.0,3.6,-2.4),(12.6,.4,-4.6),(13.6,-.7,-7)],.95,.3,3,BK)
root([(-4,14.6,-2.0),(-6.3,11.4,-3.0),(-6.2,7.6,-3.4),(-7.0,3.6,-4.0),(-6.0,.6,-5.6),(-6.6,-.6,-9)],.6,.2,4,BK)
root([(1.5,13.8,-2.8),(5.2,11.6,-3.4),(6.2,8,-3.5),(6.6,4,-4.2),(6.2,.6,-6.2),(7.6,-.6,-9)],.55,.2,5,BK)
root([(-9,15.5,-1),(-11.6,11,-1.6),(-12.2,6,-1.8),(-13.4,1.6,-2.6),(-15.4,-.6,-5)],.7,.25,6,BK)
root([(-1,14.2,-2.2),(-3.4,12.4,-3.2),(-5.6,10.0,-3.2),(-5.4,7.2,-3.2)],.5,.1,7,BK)
# 앞 계단과 돌길: 세 칸 폭 넓은 단 하나, 홀 가운데 쪽으로 돌이 흩어짐
for u in range(-5,6):
    for v in range(-3,0):
        if l.g(u,0,v) not in('oak_wood',): l.s_(u,0,v,'mossy_stone_bricks' if N(u,30,v)>-.5 else 'stone_bricks'); 
        l.s_(u,-1,v,'stone')
    if abs(u)<=4 and l.g(u,0,-4)!='oak_wood': l.st(u,0,-4,'mossy_stone_brick_stairs' if N(u,31,0)>-.6 else 'stone_brick_stairs','inn')
for v in range(-22,-4):
    c=.9*np.sin(v*.33)
    for u in range(-6,7):
        if l.soft(u,0,v) and not l.soft(u,-1,v) and abs(u-c)<2.4-.05*abs(v)+.7*nz[v+40,u+40] and nz[v+30,u+60]>-1.0: l.s_(u,-1,v,['mossy_cobblestone','stone_bricks','mossy_stone_bricks','mossy_cobblestone'][int((N(u,33,v)*2+9)%4)]); l.s_(u,0,v,'air')
# 이끼 언덕: 문 양옆
for u in range(-19,14):
    for v in range(-12,2):
        if abs(u)<6: continue
        t=3.1*np.exp(-((abs(u)-11)/4.2)**2-((v-.5)/4.2)**2)+.45*nz[v+30,u+30]-.35
        for h in range(0,int(round(t))):
            if l.soft(u,h,v) and not l.soft(u,h-1,v): l.s_(u,h,v,'moss_block')
# 물 고인 자리: 왼쪽 뿌리 밑, 둘레가 막힌 한 칸 깊이
for u in range(-17,-10):
    for v in range(-15,-8):
        if ((u+13.6)/2.7)**2+((v+11.6)/2.3)**2+.25*nz[v+30,u+30]<1 and all(not l.soft(u+a,-1,v+b) or l.g(u+a,-1,v+b)=='water' for a in(-1,0,1) for b in(-1,0,1)) and not l.soft(u,-2,v) and l.soft(u,0,v): l.s_(u,-1,v,'water',level='0'); l.s_(u,0,v,'air')
for u,v in((-14,-12),(-13,-11)):
    if l.g(u,-1,v)=='water': l.s_(u,0,v,'lily_pad')
# 등: 문설주 위와 길가 돌기둥, 이끼 속 은은한 빛
for sg in(-1,1): l.lamp(sg*5,3 if l.soft(sg*5,3,-3) else 4,-3,False)
for u,v in((-5,-9),(5,-11),(-6,-17),(4,-19),(-2,-23)):
    if l.soft(u,0,v): l.s_(u,0,v,'mossy_stone_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false'); l.s_(u,1,v,'mossy_stone_brick_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false'); l.lamp(u,2,v,False)
for u,h,v in((-2,9,7),(2,9,5)):
    q=next((y for y in range(3,13) if not l.soft(u,y,v)),None)
    if q: l.s_(u,q,v,'verdant_froglight',axis='h')
for u,v in((-9,-2),(10,-1),(13,-3)):
    h=ground(l,u,v,8)
    if l.g(u,h,v)=='moss_block': l.s_(u,h,v,'verdant_froglight',axis='h')
# 뿌리 윗면과 바위 턱에 이끼를 덩이로 얹음
for u in range(-17,16):
    for v in range(-14,4):
        for h in range(0,20):
            if l.g(u,h,v) in('oak_wood','stone','tuff','mossy_cobblestone','mossy_stone_bricks') and l.soft(u,h+1,v) and V[l.idx(u,h,v)]!=A[l.idx(u,h,v)] and N(u,h*2+7,v)>(.25 if h>1 else .9): l.s_(u,h,v,'moss_block') if not(abs(u)<5 and h<2) else None
# 풀: 이끼 깔개·진달래·고사리, 매달린 발광 열매 덩굴과 뿌리
W_=V.copy()
for u in range(-20,15):
    for v in range(-15,3):
        h=ground(l,u,v,12,-3); nm=l.g(u,h,v)
        if h<0 and abs(u)<5: continue
        if not l.soft(u,h+1,v) or not l.air(u,h+1,v): continue
        q=r.random()
        if nm=='moss_block': n=('flowering_azalea' if q<.035 else 'azalea' if q<.07 else 'moss_carpet' if q<.30 else 'fern' if q<.42 else 'short_grass' if q<.55 else None); n and l.s_(u,h+1,v,n)
        elif nm in('oak_wood','mossy_stone_bricks','stone_bricks') and h>2 and q<.42: l.s_(u,h+1,v,'moss_carpet')
for u in range(-9,10):
    for v in(-4,-3,-2,0,2,4):
        for h in range(8,18):
            if not l.soft(u,h,v) and l.air(u,h-1,v) and l.air(u,h-2,v) and l.g(u,h,v)!='lantern' and r.random()<(.42 if v<0 else .25):
                ln=int(r.integers(1,4)) if abs(u)>2 else 1; 
                if h-ln<(9 if abs(u)<=3 else 3): ln=max(1,h-9) if abs(u)<=3 else 1
                k=0
                while k<ln and l.air(u,h-1-k,v): k+=1
                for z in range(k): l.s_(u,h-1-z,v,'cave_vines_plant' if z<k-1 else 'cave_vines',**({'berries':str((z+u)%2==0).lower()} if z<k-1 else {'berries':'true','age':'25'}))
                break
V[:]=np.where((V!=A)|~TT['plant'][A],V,A); print('걷은 뜬 조각',뜬것걷기(V,A,O),뜬것걷기(V,A,O)); np.savez_compressed('새_던1.npz',V=V); f=뜬것(V,A,O); print('바뀐 칸',int((V!=A).sum()),'뜬 것',len(f),f[:12])
PO=((3411,79.0,3146),2.7,3.8,파랑,'z')
GD.EM['cave_vines']=(.55,.30,.07); GD.EM['verdant_froglight']=(.30,.62,.32)
if __name__=='__main__': 찍기(V,O,[('홀 가운데에서',(3403,76,3176),(3411,80,3148),66),('정면',(3411,75.8,3167),(3411,80.5,3148),80),('왼쪽에서',(3394,76,3163),(3412,79.5,3148),72),('오른쪽에서',(3427,76,3164),(3410,79.5,3148),72)],'_던1새눈.png',PO,cave=True)
