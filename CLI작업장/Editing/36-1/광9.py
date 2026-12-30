"""광9 거대 버섯: 낮은 둔덕을 이끼 바위 언덕으로 돋우고, 큰 버섯이 갱도 위를 지붕처럼 덮음"""
from 틀 import *
O=(1820,-35,4415); A=rdw(1820,1925,4415,4520,-35,50); V=A.copy(); l=L_(V,O,1868,-5,4467,'east'); r=np.random.default_rng(9); n3=noise((85,100,100),2,10); N=lambda u,h,v:n3[(h+30)%85,(v+50)%100,(u+50)%100]
터(l,lambda u,h,v:'moss_block' if N(u,0,v)>0 else 'grass_block',-10,10,21,top=10,slope=.7)
n2=noise((100,100),3.2,11)
def hill(u,v):
    d=((u/17.)**2+((v-6)/(9.5 if v<6 else 15.))**2)
    return 13.2*(1-d**1.25)+1.5*n2[v+50,u+50]
for u in range(-22,23):
    for v in range(-3,24):
        H=hill(u,v)
        if abs(u)<=8 and v<0: continue
        for h in range(-3,int(np.floor(H))+1):
            if l.soft(u,h,v): l.s_(u,h,v,'stone')
for u in range(-23,24):                                  # 언덕 겉: 윗면은 이끼·풀, 옆면은 바위
    for v in range(-4,25):
        for h in range(-2,17):
            i=l.idx(u,h,v)
            if l.g(u,h,v) in('stone','grass_block','dirt') and V[i]!=A[i]:
                if l.soft(u,h+1,v): l.s_(u,h,v,'moss_block' if N(u,h,v)>-.1 else 'grass_block')
                elif any(l.soft(u+a,h,v+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))): l.s_(u,h,v,'mossy_cobblestone' if N(u,h,v)>.65 else 'andesite' if N(u,h,v)<-.9 else 'stone')
def 버섯(base,cap,R,H,rs,kind,seed,lean=(0,0),flat=.52):
    """base=(u,h,v) 밑, 갓 가운데 높이 cap, 갓 반지름 R, 갓 두께 H, 대 굵기 rs"""
    n=noise((60,60),2,seed); b=np.array(base,float); t=np.array([base[0]+lean[0],cap,base[2]+lean[1]],float)
    for h in range(int(base[1])-3,int(cap+H*flat)+2):
        k=np.clip((h-base[1])/(cap+H*flat-base[1]),0,1); c=b+(t-b)*k; c[0]+=np.sin(k*np.pi)*.8*np.sign(lean[0] or 1); rr=rs*(1.35-.55*min(k*2.2,1)+.25*max(k-.75,0)*4)
        for u in range(int(c[0]-rr-2),int(c[0]+rr+3)):
            for v in range(int(c[2]-rr-2),int(c[2]+rr+3)):
                if np.hypot(u-c[0],v-c[2])<=rr and l.soft(u,h,v): l.s_(u,h,v,'mushroom_stem')
    Q=int(R+2)
    for du in range(-Q,Q+1):
        for dv in range(-Q,Q+1):
            d=np.hypot(du,dv)/R
            if d>1.02: continue
            up=cap+H*np.sqrt(max(1-d*d,0))-.12*R*d**6; lo=cap+H*flat*np.sqrt(max(1-(d*1.0)**2,0))-.34*H*d**3-1.1; 
            for h in range(int(np.floor(lo)),int(np.floor(up))+1):
                u,v=int(t[0]+du),int(t[2]+dv)
                if not l.soft(u,h,v): continue
                inner=h<up-1.4 and d<.9; a=np.degrees(np.arctan2(dv,du)); 
                l.s_(u,h,v,'mushroom_stem' if inner and h<=lo+1 else kind)
    k=0                                                    # 흰 점
    for a,d in((20,.42),(95,.55),(170,.45),(245,.5),(310,.62),(60,.82),(135,.84),(205,.8),(275,.86),(345,.84),(0,0)):
        cu,cv=t[0]+np.cos(np.radians(a))*d*R,t[2]+np.sin(np.radians(a))*d*R; s=R*(.13 if d<.7 else .10)
        for u in range(int(cu-s-1),int(cu+s+2)):
            for v in range(int(cv-s-1),int(cv+s+2)):
                if np.hypot(u-cu,v-cv)<=s:
                    h=next((h for h in range(int(cap+H)+1,int(cap)-4,-1) if l.g(u,h,v)==kind),None)
                    if h: l.s_(u,h,v,'mushroom_stem' if kind!='mushroom_stem' else 'white_wool'); l.g(u,h-1,v)==kind and l.s_(u,h-1,v,'mushroom_stem')
    for i in range(10):                                    # 갓 밑 불빛
        a=i*36+10; u,v=int(round(t[0]+np.cos(np.radians(a))*R*.55)),int(round(t[2]+np.sin(np.radians(a))*R*.55))
        h=next((h for h in range(int(cap)-6,int(cap+H)) if l.g(u,h,v) in(kind,'mushroom_stem')),None)
        if h and i%2==0: l.s_(u,h,v,'shroomlight')
버섯((-1,11,6),21,14,6.5,2.9,'red_mushroom_block',1,(1,-3))
버섯((-19,1,0),9,5.6,3.6,1.5,'brown_mushroom_block',2,(-1,-2))
버섯((20,1,2),12,6.6,4.0,1.7,'brown_mushroom_block',3,(1,-2))
버섯((13,-1,-6),4,3.0,2.2,.9,'red_mushroom_block',4,(0,0))
버섯((-13,-1,-5),4,3.2,2.2,.9,'red_mushroom_block',5,(0,0))
갱도틀(l,dict(post='stripped_mangrove_log',beam='mangrove_log',plank='mangrove',foot='mossy_cobblestone',bed='gravel',floor=['packed_mud','moss_block','mud'],rock=['mossy_cobblestone','stone','packed_mud','copper_ore']),seed=9)
for u in range(-22,23):
    for v in range(-13,22):
        h=ground(l,u,v,17,-6); q=r.random(); i=l.idx(u,h,v)
        if l.g(u,h,v) in('moss_block','grass_block') and V[i]!=A[i] and l.air(u,h+1,v): 
            if q<.10: l.s_(u,h+1,v,'red_mushroom' if q<.04 else 'brown_mushroom')
            elif q<.38: l.s_(u,h+1,v,'moss_carpet' if q<.2 else 'fern' if q<.27 else 'short_grass')
for u,v in((-7,-6),(-7,-7),(-8,-6)): l.s_(u,0,v,'barrel',facing='up',open='false') if l.soft(u,0,v) else None
등기둥(l,((-6,-11),(6,-13),(-5,-18),(10,-17)),'stripped_mangrove_log','lantern')
if __name__=='__main__': 마무리(l,V,A,O,'광9','거대버섯',views=[('시안 · 멀리서',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,22,0),(-10,16,3),(10,16,3)],(26,36),(20,28),(0,12,0),76),('시안 · 정면',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,22,0),(-10,16,3),(10,16,3)],(17,23),(0,9),(0,10.5,0),96),('시안 · 비스듬히',[(0,9,-3),(-6,5,-3),(6,5,-3),(0,3,0),(0,22,0),(-10,16,3),(10,16,3)],(18,28),(-38,14),(1,11,0),86)])
