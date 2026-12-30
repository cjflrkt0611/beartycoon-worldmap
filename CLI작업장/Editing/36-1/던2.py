"""던2 은빛 고목의 사냥터: 꾸벅할배나무 속 북쪽 벽. 은빛 뿌리가 둥글게 얽힌 문, 위에 뿔 달린 짐승 머리뼈, 양옆에 큰 활"""
from 틀 import *
O=(995,-14,2838); A=rdw(995,1055,2838,2905,-14,40); V=A.copy(); l=L_(V,O,1024,-6,2860,'south'); r=np.random.default_rng(2)
S1,S2='stripped_pale_oak_wood','pale_oak_wood'; C=5.5
clear=lambda u,h,v: h>=0 and (np.hypot(u,(h-C)*.94)<4.15 or (abs(u)<=2 and h<4))
def 가닥(P,a,b,mat,seed,wb=.0):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); T=np.linspace(0,len(P)-1,len(P)*22); Q=CubicSpline(range(len(P)),P)(T)
    for i,c in enumerate(Q):
        R=a+(b-a)*i/len(T); m=int(np.ceil(R))
        for d in np.ndindex(2*m+1,2*m+1,2*m+1):
            q=np.round(c+np.array(d)-m).astype(int)
            if np.linalg.norm(q-c)<=R+.1 and not clear(*q) and q[1]>=-1 and (l.soft(*q) or l.g(*q) in(S1,S2)): l.s_(*q,mat,axis='h')
for v in range(-3,3):                                     # 문 자리 바닥
    for u in range(-5,6): l.s_(u,-1,v,'pale_moss_block' if r.random()<.6 else 'dark_oak_planks')
for k,(mat,ph,R0,w) in enumerate(((S2,0,5.75,.95),(S1,2.1,5.65,.9),(S1,4.2,5.9,.8))):  # 세 가닥이 서로 감기며 도는 고리
    P=[]
    for t in np.linspace(0,2*np.pi,49): 
        q=t*5+ph; R=R0+.85*np.cos(q); P.append((R*np.cos(t-np.pi/2),C+R*1.04*np.sin(t-np.pi/2),-.2+1.0*np.sin(q)))
    가닥(P,w,w,mat,k)
for sg in(-1,1):                                           # 바닥과 벽으로 퍼지는 뿌리
    가닥([(sg*4.8,3.2,-.6),(sg*6.0,1.6,-1.6),(sg*7.0,.2,-3.6),(sg*8.6,-.3,-6.4)],1.15,.35,S1,3)
    가닥([(sg*3.6,1.4,-1),(sg*4.4,.3,-3),(sg*3.9,-.5,-6),(sg*5.2,-.7,-8.6)],.8,.3,S2,4)
    가닥([(sg*4.6,8.8,.2),(sg*5.8,11.5,1),(sg*6.4,14.8,1.6),(sg*5.4,19,2.4)],1.0,.55,S2,5)
    가닥([(sg*2.4,11.0,0),(sg*3.4,14,1),(sg*2.4,17.5,2),(sg*3.4,22,2.8)],.8,.55,S1,6)
B='bone_block'                                             # 머리뼈와 뿔
for u in range(-2,3):
    for h in range(9,14):
        for v in range(-4,0):
            q=abs(u); ok=(h>=12 and q<=2) or (h==11 and q<=2) or (h==10 and q<=1) or (h==9 and q<=1)
            if v==-4 and h>=12: ok=ok and q<=1
            if ok: l.s_(u,h,v,B,axis='v')
for sg in(-1,1):
    l.s_(sg*2,12,-4,'black_concrete') if 0 else None; l.s_(sg*1,11,-4,'black_concrete'); l.s_(sg*2,11,-4,'black_concrete'); l.s_(sg*2,12,-4,B,axis='v')
    가닥([(sg*2,13.4,-3),(sg*4.4,14.4,-3.2),(sg*7.0,16.4,-3.4),(sg*8.0,19.2,-3.2),(sg*7.0,22.2,-3)],.75,.56,B,8)
    가닥([(sg*4.6,14.6,-3.2),(sg*4.9,16.8,-3.4),(sg*4.2,19.4,-3.4)],.6,.54,B,9); 가닥([(sg*7.4,17.2,-3.3),(sg*9.2,18.0,-3.6),(sg*10.2,20.2,-3.6)],.6,.54,B,10)
l.s_(0,9,-5,'polished_blackstone_button',face='wall',facing='out',powered='false') if 0 else None
for sg in(-1,1):                                           # 벽에 기대 세운 큰 활
    for t in np.linspace(-1,1,60):
        h=int(round(5.5+5.6*t)); u=int(round(10-2.6*t*t)); 
        l.s_(sg*u,h,-5,'stripped_spruce_wood' if abs(t)>.2 else 'dark_oak_wood',axis='h')
    for h in range(1,11): 
        if l.soft(sg*7,h,-5): l.s_(sg*7,h,-5,'pale_oak_fence',north='false',south='false',east='false',west='false',waterlogged='false')
for sg in(-1,1):                                           # 등과 화살 통
    l.s_(sg*5,0,-5,'barrel',facing='up',open='false') if l.soft(sg*5,0,-5) else None
    l.lamp(sg*3,8 if not l.soft(sg*3,9,-1) else 8,-1,True,'soul_lantern') if not l.soft(sg*3,9,-1) else None
    for v in(-5,-12): l.log(sg*7,0,v,'pale_oak_log') if l.soft(sg*7,0,v) else None; l.lamp(sg*7,1,v,False,'soul_lantern') if l.soft(sg*7,1,v) else None
for u,v in((-4,-3),(4,-3),(-5,-9),(5,-9),(-8,-8),(8,-8),(-3,-15),(4,-15)):
    h=next((h for h in range(4,-2,-1) if not l.soft(u,h,v)),None)
    if h is not None and l.soft(u,h+1,v) and l.g(u,h,v)!='soul_lantern': l.lamp(u,h+1,v,False,'soul_lantern')
nz=noise((40,40),2.2,3)
for u in range(-9,10):                                     # 바닥에 번진 옅은 이끼
    for v in range(-15,3):
        d=np.hypot(u,v*.8)
        if l.soft(u,0,v) and not l.soft(u,-1,v) and nz[v+20,u+20]>-.5+d*.12:
            if l.g(u,-1,v) in('dark_oak_planks','stone_bricks','dirt'): l.s_(u,-1,v,'pale_moss_block')
            elif l.air(u,0,v) and abs(u)>3: l.s_(u,0,v,'pale_moss_carpet',bottom='true',north='none',south='none',east='none',west='none') if r.random()<.3 else None
PO=((1024,-6+C-.1,2860),2.9,3.6,(.45,.75,1.),'z'); POT=l.w(0,0,0)
if __name__=='__main__': 던마무리(l,V,A,O,'던2','은빛고목',[('시안 · 들어서서',눈(l,1,1.7,-21),눈(l,0,8.5,0),74),('시안 · 정면',눈(l,0,1.7,-11),눈(l,0,8.6,0),98),('시안 · 비스듬히',눈(l,-7,1.7,-16),눈(l,1.5,8.6,0),82)],True,PO)
