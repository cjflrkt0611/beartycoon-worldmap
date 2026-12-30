"""광3 고목 뿌리 광산: 벼랑 밑에 남은 거대한 고목 밑동 속으로 갱도가 들어감"""
from 틀 import *
O=(1070,-30,2440); A=rdw(1070,1200,2440,2565,-30,60); V=A.copy(); l=L_(V,O,1136,-8,2523,'north'); r=np.random.default_rng(3); n3=noise((70,80,80),2,4); N=lambda u,h,v:n3[(h+9)%70,(v+40)%80,(u+40)%80]
터(l,lambda u,h,v:'podzol' if N(u,0,v)>.4 else 'grass_block',-8,9,11,top=14)
for u in range(-9,10):                                   # 틀 앞을 가리는 나무 조각 비움
    for v in range(-11,0):
        for h in range(0,13):
            if TT['tree'][int(V[l.idx(u,h,v)])]: l.s_(u,h,v,'air')
벽채움(l,lambda u,h,v:'stone' if N(u,h,v)>-.4 else 'andesite',8,11,14)
C_=(0,4)                                                # 밑동 가운데 (u,v)
def rad(th,h): return 12.6-.17*max(h,0)+5.2*np.exp(-max(h,0)/3.4)*(.62+.38*np.sin(5*th+.8)+.25*np.sin(8*th+2))+.55*np.sin(9*th)+.35*np.sin(17*th+1)
top=lambda u,v:20+3.6*np.sin(u*.4+1)+1.5*N(u,40,v)-(.55*(u-2) if u>2 else 0)
def tree(u,h,v):
    du,dv=u-C_[0],v-C_[1]; R=np.hypot(du,dv); th=np.arctan2(dv,du); return h<=top(u,v) and R<=rad(th,h) and v<14 and not(v<-6 and abs(u)<8)
def bark(u,h,v):
    du,dv=u-C_[0],v-C_[1]; R=np.hypot(du,dv); th=np.arctan2(dv,du)
    if R<rad(th,h)-1.6: return 'stripped_dark_oak_wood' if int(R)%3 else 'dark_oak_planks'
    return 'moss_block' if N(u,h*2,v)>1.05 and h>1 else 'dark_oak_wood'
for u in range(-21,22):
    for h in range(-3,28):
        for v in range(-15,14):
            if l.soft(u,h,v) and tree(u,h,v):
                n=bark(u,h,v); l.s_(u,h,v,n,**({'axis':'h'} if n.endswith('wood') else {}))
# 땅 위로 뻗은 뿌리
KO=lambda u,h,v:(abs(u)<=6 and v<0) or (-12<v<-6 and u<10 and u>-1 and False)
for i,(P,a) in enumerate((([(-12,5,-2),(-15,2.6,-6),(-18,.8,-9),(-22,-.4,-13)],2.0),([(-9,4.5,-4),(-10.5,2,-8),(-10,.4,-12),(-13,-.8,-16)],1.5),([(12,5,-2),(16,2.4,-4),(20,.8,-7),(25,-.8,-9)],2.0),([(10,4,-4),(13,1.6,-6),(16,.3,-10),(17,-.8,-15)],1.4),([(12,4,4),(17,2,3),(21,.4,1),(25,-.8,1)],1.2))): 줄기(l,P,a,.45,'dark_oak_wood',i+1,keepout=KO)
for u in range(-7,8):                                   # 밑동에 난 큰 아치
    for v in range(-15,1):
        for h in range(0,11):
            if h<=10.4-.045*u*u*(1+abs(u)*.05) and not TT['fluid'][int(V[l.idx(u,h,v)])]: l.s_(u,h,v,'air')
for i,(P,a) in enumerate((([(-10,14,-5),(-7.6,12,-7),(-7.7,8,-7.5),(-8.4,3,-8),(-9,-1,-9)],1.3),([(9,16,-5),(7.8,12.5,-7),(8.2,8,-7.3),(8.6,3,-7),(9.6,-1,-8)],1.3),([(-10,12,-5),(-4,12.6,-7),(2,11.6,-7),(9,13,-6)],1.0))): 줄기(l,P,a,.55,'dark_oak_wood',i+11)   # 틀을 감싼 뿌리
갱도틀(l,dict(post='stripped_oak_log',beam='oak_log',plank='oak',foot='mossy_cobblestone',bed='gravel',floor=['rooted_dirt','podzol','coarse_dirt'],rock=['rooted_dirt','mossy_cobblestone','stone','copper_ore']),seed=3)
for u in range(-3,4):                                    # 굴 벽에 드러난 뿌리결
    for v in range(1,9):
        for h in range(0,8):
            pass
# 선반버섯과 옹이 불빛
for u,h,s in((-7,8,2),(-8,11,1),(7,12,2),(8,9,1),(-6,14,1)):
    v=next((v for v in range(-9,6) if not l.soft(u,h,v)),None)
    if v is not None:
        for a in range(-s,s+1):
            for b in range(1,s+2):
                if a*a+b*b<=(s+.6)**2 and l.soft(u+a,h,v-b): l.s_(u+a,h,v-b,'brown_mushroom_block')
for u,h in((-7,5),(7,6),(1,15)):
    v=next((v for v in range(-9,8) if not l.soft(u,h,v)),None)
    if v is not None: l.s_(u,h,v,'shroomlight')
for u in range(-12,13):                                   # 늘어진 덩굴과 뿌리
    for h in range(9,20):
        for v in range(-6,3):
            if l.g(u,h,v)=='brown_mushroom_block' and l.air(u,h-1,v) and r.random()<.35: l.s_(u,h-1,v,'hanging_roots',waterlogged='false')
for u in range(-22,26):
    for v in range(-17,4):
        h=ground(l,u,v,22,-4); n=l.g(u,h,v); q=r.random()
        if not l.air(u,h+1,v): continue
        if n in('dark_oak_wood','moss_block') and q<.3: l.s_(u,h+1,v,'moss_carpet')
        elif n in('grass_block','podzol') and V[l.idx(u,h,v)]!=A[l.idx(u,h,v)] and q<.35: l.s_(u,h+1,v,'fern' if q<.15 else 'short_grass')
        elif n=='podzol' and abs(u)>7 and q<.42: l.s_(u,h+1,v,'brown_mushroom')
for u,v in((-8,-7),(-8,-8),(-9,-7)): 
    h=ground(l,u,v,5); l.s_(u,h+1,v,'barrel',facing='up',open='false')
POT=l.w(0,0,2)
등기둥(l,((-6,-11),(6,-13)),'stripped_oak_log','lantern')
if __name__=='__main__': 마무리(l,V,A,O,'광3','고목뿌리',tree=True,views=[('시안 · 멀리서',2,-25,(0,10,0),80),('시안 · 정면',-1,-18,(0,9,0),92),('시안 · 비스듬히',-13,-18,(0,8,0),80)])
