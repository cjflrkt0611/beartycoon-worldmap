"""광8 침수된 해문: 갯바위 벼랑 밑. 바다 돌로 쌓은 둥근 문의 한쪽 어깨가 무너지고 발치에 바닷물이 고임"""
from 틀 import *
O=(3265,-35,5160); A=rdw(3265,3365,5160,5260,-35,45); V=A.copy(); l=L_(V,O,3311,-7,5210,'east'); r=np.random.default_rng(8); n3=noise((80,90,90),2,9); N=lambda u,h,v:n3[(h+30)%80,(v+45)%90,(u+45)%90]
mt=lambda u,h,v:'basalt' if N(u,h,v)>.5 else 'tuff' if N(u,h,v)>-.4 else 'blackstone'
터(l,mt,-12,12,17,top=20,slope=.7)
벽채움(l,lambda u,h,v:'tuff' if N(u,h,v)>-.6 else 'blackstone',9,13,14)
PR=lambda u,h,v:'prismarine_bricks' if N(u*2,h*2,v*2)>-.55 else 'prismarine' if N(u*2,h*2,v*2)>-1.3 else 'mossy_stone_bricks'
CH=4.; R0,R1=10.6,14.
def gone(u,h,v): return np.hypot((u+10.),(h-14.5))<4.4+.9*N(u*2,h*2,0)       # 무너진 왼쪽 어깨
for u in range(-16,17):
    for h in range(-4,20):
        q=np.hypot(u,h-CH) if h>CH else abs(u)
        for v in range(-3,3):
            if R0<=q<=R1 and not gone(u,h,v):
                e=q>R1-1.0 or q<R0+.9; th=np.degrees(np.arctan2(max(h-CH,0),u)); key=abs((th%22.5)-11.25)<1.9
                if v==-3 and not e and not key: continue
                l.s_(u,h,v,'dark_prismarine' if e or key else PR(u,h,v))
            elif q<R0 and v>=0 and (abs(u)>=4 or h>=7) and h>=0: l.s_(u,h,v,PR(u,h,v) if v==0 else 'dark_prismarine')
            elif q<R1 and h>=0 and v>=1 and l.soft(u,h,v): l.s_(u,h,v,'tuff')
for th in(35,62,90,118):                                  # 테에 박힌 바다 등
    u,h=12.3*np.cos(np.radians(th)),CH+12.3*np.sin(np.radians(th)); u,h=int(round(u)),int(round(h)); l.s_(u,h,-3,'sea_lantern') if not gone(u,h,0) else None
for q in(-1,1):                                          # 문 밑 기둥 받침
    for u in range(9,16):
        for v in range(-4,3): [l.s_(q*u,h,v,'dark_prismarine') for h in range(-3,1)]; 
for c,rr,s in(((-15,.6,-8),2.5,1),((-11.5,.4,-11),1.7,2),((-18,.3,-5),1.6,3)):   # 떨어진 조각
    for u in range(int(c[0]-4),int(c[0]+5)):
        for v in range(int(c[2]-4),int(c[2]+5)):
            g=ground(l,u,v,6,-8)
            for h in range(g+1,g+6):
                p=np.array([u-c[0],h-c[1]-.5,v-c[2]]); a=.5*s; x=abs(p[0]*np.cos(a)+p[2]*np.sin(a)); z=abs(-p[0]*np.sin(a)+p[2]*np.cos(a))
                if x<=rr and z<=rr*.62 and h-g<=rr*1.05: l.s_(u,h,v,'dark_prismarine' if x>rr-.9 else PR(u,h,v))
갱도틀(l,dict(post='stripped_dark_oak_log',beam='dark_oak_log',plank='dark_oak',foot='dark_prismarine',bed='gravel',floor=['prismarine','tuff','prismarine_bricks'],rock=['prismarine','tuff','blackstone','copper_ore']),seed=8)
# 고인 바닷물: 길 양옆. 물 높이는 바닥과 같고 바닥은 한두 칸 깊이
pool=lambda u,v:(((u-9.5)/5.4)**2+((v+8)/4.6)**2<1+.18*N(u,5,v) and u>4) or (((u+8)/3.4)**2+((v+7)/3.2)**2<1+.18*N(u,5,v) and u<-4)
W=[(u,v) for u in range(-16,18) for v in range(-15,-4) if pool(u,v) and not l.g(u,-1,v) in('gravel','dark_oak_planks','dark_prismarine') and l.air(u,0,v)]
for u,v in W: 
    d=2 if (u+1,v) in W and (u-1,v) in W and (u,v+1) in W and (u,v-1) in W else 1
    for h in range(-1,-1-d,-1): l.s_(u,h,v,'water',level='0')
    l.s_(u,-1-d,v,'sand' if N(u,9,v)>0.2 else 'prismarine')
    if l.soft(u,-2-d,v): l.s_(u,-2-d,v,'tuff')
for u,v in W:
    for h in(-1,-2):
        if l.g(u,h,v)=='water':
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                if l.soft(u+a,h,v+b) and l.g(u+a,h,v+b)!='water': l.s_(u+a,h,v+b,'prismarine')
    if r.random()<.10: l.s_(u,-2,v,'sea_pickle',pickles='3',waterlogged='true') if l.g(u,-2,v)=='water' and l.g(u,-3,v) in('sand','prismarine') else None
for u in range(-15,16):                                  # 물이 찼던 높이까지 이끼·말미잘 자국
    for h in range(-1,4):
        for v in range(-4,3):
            if l.g(u,h,v) in('prismarine_bricks','dark_prismarine') and h<2.2+.9*N(u*2,0,v) and r.random()<.35: l.s_(u,h,v,'prismarine')
for u,v in((-6,-5),(-6,-4)): l.s_(u,0,v,'barrel',facing='up',open='false') if l.soft(u,0,v) else None
흙옆면.__defaults__=('brown_terracotta','terracotta')
등기둥(l,((-7,-12),(6,-13),(-13,-12),(14,-14)),'stripped_dark_oak_log','lantern')
if __name__=='__main__': 마무리(l,V,A,O,'광8','침수된해문',views=[('시안 · 멀리서',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,17,-3),(-12,6,-3),(12,6,-3),(-8,1,-8),(9,0,-8)],(24,36),(15,30),(0,8,0),74),('시안 · 정면',0,-17,(0,8,0),96),('시안 · 비스듬히',-12,-17,(0,7.5,0),92)])
