"""광10 별빛 결정궁: 호수 북쪽 바위 테두리. 갱도 뒤로 별처럼 뻗은 보랏빛 결정 무리"""
from 틀 import *
O=(2810,-25,1310); A=rdw(2810,2912,1310,1412,-25,55); V=A.copy(); l=L_(V,O,2861,-3,1370,'north'); r=np.random.default_rng(10); n3=noise((80,90,90),2,12); N=lambda u,h,v:n3[(h+30)%80,(v+45)%90,(u+45)%90]
터(l,lambda u,h,v:'grass_block',-9,9,10,top=12)
for u in range(-10,11):
    for v in range(-10,0):
        for h in range(0,14):
            if TT['tree'][int(V[l.idx(u,h,v)])] or l.g(u,h,v).endswith('_fence'): l.s_(u,h,v,'air')
벽채움(l,lambda u,h,v:'stone' if N(u,h,v)>-.3 else 'tuff',9,12,14)
def cm(t,x,u,h,v): return 'amethyst_block' if t<.50+.12*N(u,h,v) else 'calcite' if t<.90 else 'quartz_block'
C0=(0,6.5,1.5)
for a,ln,rr,z in((90,24,3.3,2),(66,19,2.8,1),(114,18,2.8,1.5),(42,17,2.6,0),(138,17,2.6,0),(18,15,2.2,-1),(162,14,2.2,-1)):    # 별살 일곱
    d=(np.cos(np.radians(a)),np.sin(np.radians(a)),-.16); 결정(l,(C0[0]+d[0]*4,C0[1]+d[1]*3,C0[2]+z),d,ln,rr,cm)
for b,d,ln,rr in(((-11,-2,-3),(-.35,1,-.25),11,1.9),((-14,-2,-6),(-.6,1,-.35),7,1.4),((-9.5,-2,-6),(-.1,1,-.3),5,1.0),((11,-2,-3),(.35,1,-.2),12,2.0),((15,-2,-5),(.65,1,-.3),8,1.5),((10,-2,-7),(.1,1,-.3),4.5,1.0),((-19,-2,-2),(-.5,1,-.2),7,1.4),((20,-2,-1),(.5,1,-.2),8,1.5)): 결정(l,b,d,ln,rr,cm)
DB=lambda u,h,v:'deepslate_tiles' if N(u*2,h*2,v)>.5 else 'deepslate_bricks'
for u in range(-9,10):                                   # 짙은 돌 문벽
    for h in range(0,12):
        if (abs(u)>=4 or h>=7) and h<=11.4-.07*u*u*.6: [l.s_(u,h,v,DB(u,h,v)) for v in(0,1)]
for q in(-8,8):
    for h in range(0,9): l.s_(q,h,-1,'polished_deepslate' if h in(0,8) else 'deepslate_bricks')
    l.s_(q,9,-1,'amethyst_block'); l.s_(q,10,-1,'amethyst_cluster',facing='up',waterlogged='false')
갱도틀(l,dict(post='stripped_dark_oak_log',beam='dark_oak_log',plank='dark_oak',foot='polished_deepslate',bed='gravel',floor=['deepslate_tiles','stone','polished_deepslate'],rock=['amethyst_block','calcite','stone','tuff']),seed=10)
for v in(3,6,7,10):                                      # 굴 안 벽에도 작은 결정
    for q in(-1,1):
        u=next((u for u in range(1,8) if not l.soft(q*u,2+v%3,v)),None)
        if u: l.s_(q*u,2+v%3,v,'amethyst_block'); l.s_(q*(u-1),2+v%3,v,'amethyst_cluster',facing='left' if q>0 else 'right',waterlogged='false') if l.air(q*(u-1),2+v%3,v) else None
AM=[(u,h,v) for u in range(-22,23) for h in range(-1,30) for v in range(-10,8) if l.g(u,h,v)=='amethyst_block' and l.soft(u,h+1,v)]
for i in r.permutation(len(AM))[:26]: u,h,v=AM[i]; l.air(u,h+1,v) and l.s_(u,h+1,v,'amethyst_cluster',facing='up',waterlogged='false')
for u,v in((-7,-5),(-7,-6),(-6,-6)): l.s_(u,0,v,'barrel',facing='up',open='false') if l.soft(u,0,v) else None
등기둥(l,((-6,-11),(6,-13)),'stripped_dark_oak_log','lantern')
if __name__=='__main__': 마무리(l,V,A,O,'광10','별빛결정궁',tree=True,views=[('시안 · 멀리서',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,26,1),(-14,18,0),(14,18,0),(-12,5,-4),(12,5,-4)],(20,34),(0,50),(0,12,0),84),('시안 · 정면',1,-16,(0,11,0),104),('시안 · 비스듬히',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,26,1),(-14,18,0),(14,18,0),(-12,5,-4),(12,5,-4)],(17,26),(-45,18),(0,11,0),92)])
