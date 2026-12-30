"""광4 묻힌 태양 신전: 모래벼랑에 반쯤 묻힌 사암 신전 문 + 공통 갱도 틀. python 광4.py → 새_광4.npz, 그림"""
from 틀 import *
O=(4900,-40,2790); A=np.load('_광4.npz')['V']; A=rdw(4900,5060,2790,2950,-40,60); V=A.copy(); l=L_(V,O,4974,-5,2865,'south'); r=np.random.default_rng(4)
SS=['smooth_sandstone','smooth_sandstone','sandstone','smooth_sandstone']; n1=noise((40,60,60),(2.5,3,3),5)
def stone(h,u,v): return 'cut_sandstone' if h%5==4 else SS[int((n1[(h+8)%40,(v+20)%60,(u+30)%60]*2+9)%4)]
def fill(u,h,v,n):
    l.s_(u,h,v,n)
def base(u,v):
    for h in range(-1,-7,-1):
        if l.soft(u,h,v): l.s_(u,h,v,'sandstone')
# 신전 몸: 벼랑까지 속을 채움. 왼쪽 탑문은 온전, 오른쪽은 비스듬히 부서짐
brk=lambda u,v:19.5-2.1*(u-3.6)+.9*n1[5,(v+20)%60,int(u+30)%60]     # 오른쪽 부서진 선
for sg in(-1,1):
    for q in range(5,12):
        for h in range(0,21):
            out=10.6-h*.15; front=-2+int(h*.11)
            if q>out: continue
            for v in range(front,14):
                if sg>0 and h>brk(q,v): continue
                if h>14 and v<front+1 and False: continue
                if v>front+1 and not l.soft(sg*q,h,v): break
                fill(sg*q,h,v,stone(h,q,v)); base(sg*q,v)
for u in range(-4,5):                       # 문 위 벽
    for h in range(8,19):
        for v in range(0,14):
            if u>0 and h>brk(u+.5,v)+1.3: continue
            if v>1 and not l.soft(u,h,v): break
            fill(u,h,v,stone(h,u+3,v) if h!=18 else 'cut_sandstone')
for u in range(-4,5):                       # 틀 옆 벽
    for h in range(0,8):
        for v in range(0,3):
            if abs(u)==4: fill(u,h,v,stone(h,u,v))
# 처마: 온전한 왼쪽에만 내밀고 오른쪽으로 끊김
for u in range(-9,4):
    a,b=(21,0) if u<-4 else (19,0)
    if u<-7 and a==19: continue
    l.st(u,a-(0 if u<-4 else 0),b-1,'smooth_sandstone_stairs','inn','top')
    for v in range(b,b+7): l.s_(u,a,v,'smooth_sandstone') if v<b+5 or l.soft(u,a,v) else None
    l.st(u,a+1,b,'smooth_sandstone_stairs','inn'); [l.sl(u,a+1,v,'smooth_sandstone_slab') for v in range(b+1,b+5) if l.soft(u,a+1,v)]
갱도틀(l,dict(post='stripped_dark_oak_log',beam='dark_oak_log',plank='dark_oak',foot='cut_red_sandstone',bed='gravel',floor=['sandstone','smooth_sandstone','sandstone','red_sandstone'],rock=['red_sandstone','terracotta','sandstone','orange_terracotta','raw_copper_block']),seed=4)
# 반쯤 묻힌 해: 지붕 위로 떠오르는 반원과 좌우 같은 햇살 다섯 줄
RAY={(0,15),(0,16),(3,14),(4,15),(4,12)}
for u in range(-4,5):
    for h in range(10,18):
        d=np.hypot(u,h-11)
        if l.soft(u,h,0): continue
        if d<=1.5: l.s_(u,h,0,'ochre_froglight',axis='v')
        elif d<=3.6: l.s_(u,h,0,'waxed_cut_copper'); l.s_(u,h,-1,'waxed_cut_copper')
        elif (abs(u),h) in RAY: l.s_(u,h,0,'cut_red_sandstone')
# 왼쪽 탑문에 새긴 세로 홈과 햇살 줄, 등
for h in range(3,18):
    for q in(-7,7):
        f=-2+int(h*.11)
        if not l.soft(q,h,f): l.s_(q,h,f,'cut_red_sandstone')
for q,h in((-7,2),(7,2)):
    f=-3; l.s_(q,0,f,'smooth_sandstone'); l.s_(q,1,f,'smooth_sandstone'); l.s_(q,2,f,'campfire',facing='out',lit='true',signal_fire='false',waterlogged='false'); base(q,f)
    for d in(-1,1): l.st(q+d,0,f,'smooth_sandstone_stairs','left' if d>0 else 'right'); base(q+d,f)
# 앞마당 포석: 가장자리는 모래에 묻힘
nz=noise((60,60),4,9)
for u in range(-9,11):
    for v in range(-13,-1):
        g=ground(l,u,v,4)
        if -3<=g<=1 and abs(u*.9)+abs(v+3)*.62+nz[v+30,u+30]*2.4<8.2 and l.g(u,g,v) in('sand','red_sand','sandstone'):
            if abs(u)<=4 and v>-7:
                for h in range(0,g+1): l.s_(u,h,v,'air')
                for h in range(min(g+1,-1),-1): l.s_(u,h,v,'sandstone')
                g=-1
            l.s_(u,g,v,['smooth_sandstone','cut_sandstone','smooth_sandstone','sandstone'][int(r.integers(4))])
# 오른쪽 부서진 돌과 밀려온 모래
for u in range(5,17):
    for v in range(-9,2):
        t=4.6*np.exp(-((u-11.5)/3.6)**2-((v+1.0)/3.4)**2)+.5*nz[v+30,u+20]; g=ground(l,u,v,3)
        if v<-7 and u<9: continue
        for h in range(max(g+1,-3),int(round(t))):
            if l.soft(u,h,v): l.s_(u,h,v,'sandstone' if h<int(round(t))-1 else 'sand')
def drum(u0,v0,ln,rr=1):
    g=max(ground(l,u0+i,v0,4) for i in range(ln))
    for i in range(ln):
        for a in range(-rr,rr+1):
            for b in range(0,2*rr+1):
                if a*a+(b-rr)**2<=rr*rr+.3:
                    l.s_(u0+i,g+b,v0+a,'cut_sandstone' if i in(0,ln-1) else 'smooth_sandstone')
drum(10,-7,4)
for u,v,a in((8,-6,2),(13,-4,1),(14,-7,2),(7,-5,1)):
    g=ground(l,u,v,6); l.s_(u,g+1,v,'cut_sandstone'); 
    if a>1 and ground(l,u+1,v,6)==g: l.st(u+1,g+1,v,'smooth_sandstone_stairs','left')
# 왼쪽 발굴 자리: 그늘막과 짐
g0=int(np.median([ground(l,u,v,4) for u in range(-12,-7) for v in range(-9,-4)]))
for u in range(-12,-7):
    for v in range(-9,-4):
        for h in range(ground(l,u,v,4)+1,g0+1): l.s_(u,h,v,'sand')
        for h in range(g0+1,g0+6): l.s_(u,h,v,'air')
for u in(-12,-8):
    for v in(-9,-5): [l.s_(u,h,v,'dark_oak_fence') for h in range(g0+1,g0+4+(v==-5))]
for u in range(-13,-6):
    for v in range(-9,-4):
        hh=g0+4+(v>=-6); l.s_(u,hh,v,['orange_wool','white_wool'][(u+13)//2%2]) 
for u,v,n,p in((-11,-6,'barrel',dict(facing='up',open='false')),(-10,-6,'barrel',dict(facing='out',open='false')),(-11,-5,'barrel',dict(facing='out',open='false')),(-9,-6,'crafting_table',{}),(-10,-8,'orange_carpet',{}),(-9,-8,'orange_carpet',{}),(-10,-9,'orange_carpet',{})): l.s_(u,g0+1,v,n,**p)
l.s_(-11,g0+2,-6,'barrel',facing='out',open='false'); l.lamp(-10,g0+2,-6,False)
# 짐 부리는 자리의 광석 더미
for u,v,h in((5,-7,0),(6,-7,0),(7,-7,0),(6,-6,0),(6,-7,1)):
    if l.soft(u,h,v) and not l.soft(u,h-1,v): l.s_(u,h,v,'raw_copper_block' if (u+h)%2 else 'terracotta')
V[:]=np.where(TT['plant'][V]&False,V,V); V[:]=orphan(V,A)
뜬것걷기(V,A,O); np.savez_compressed('새_광4.npz',V=V); f=뜬것(V,A,O); print('바뀐 칸',int((V!=A).sum()),'뜬 것',len(f),f[:12])
PO=((4974,-2.0,2863),2.1,3.0,빨강,'z')
if __name__=='__main__': 찍기(V,O,[('들에서',(4988,-3.4,2900),(4974,3.5,2865),62),('정면',(4974,-3.4,2888),(4974,4,2865),75),('왼쪽에서',(4954,-2.4,2885),(4976,3,2866),68),('오른쪽에서',(4995,0,2888),(4974,3,2866),68)],'_광4새눈.png',PO)
