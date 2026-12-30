"""광7 푸른 빙벽: 언 강가 바위벽. 갱도를 감싼 얼어붙은 폭포와 기울어 솟은 얼음 기둥"""
from 틀 import *
O=(4000,-34,455); A=rdw(4000,4100,455,555,-34,60); V=A.copy(); l=L_(V,O,4054,-14,505,'west'); r=np.random.default_rng(7); n3=noise((90,90,90),2,8); N=lambda u,h,v:n3[(h+20)%90,(v+45)%90,(u+45)%90]
터(l,lambda u,h,v:'snow_block',-9,9,10,top=16,slope=1.2)
벽채움(l,lambda u,h,v:'packed_ice' if N(u,h,v)>.1 else 'stone',9,13,14)
ice=lambda u,h,v:'blue_ice' if N(u,h//2,v)>.35 else 'packed_ice'
nz=noise((90,3),(1.1,0),9)
top=lambda u:24-.045*u*u+2.2*nz[u+45,0]
for u in range(-19,20):                                  # 얼어붙은 폭포: 골이 진 세로 물결
    for h in range(-1,27):
        if h>top(u): continue
        fl=3.0*np.exp(-max(h,0)/4.)+1.3*np.sin(u*1.15+.4*np.sin(h*.18))+.5*nz[u+45,1]
        f=int(round(-.6-fl*.75+max(abs(u)-13,0)*.5))
        if abs(u)<=7 and h<=10: f=max(f,0)
        q=next((v for v in range(f,14) if not l.soft(u,h,v)),14)
        for v in range(f,min(q+1,14)):
            if (abs(u)>3 or h>6 or v>13) and (l.soft(u,h,v) or 땅인가(l.g(u,h,v))): l.s_(u,h,v,ice(u,h,v))
for u in range(-8,9):                                    # 고드름: 지붕 위로 길이가 제각각
    ln=2+int(3.2*abs(nz[u+45,2]))+(u%3==0)*2; top0=15
    for v,k in((-1,0),(-2,2)):
        for h in range(top0-ln+k,top0+3+k): 
            if h>=11 and l.soft(u,h,v) and (u+v)%2==0: l.s_(u,h,v,ice(u,h,v))
for b,d,ln,rr in(((-13,-3,-3),(-.32,1,-.18),19,2.7),((-17,-3,-6),(-.55,1,-.25),12,2.0),((-10,-3,-6.5),(-.15,1,-.35),9,1.5),((13,-3,-3),(.30,1,-.15),22,2.9),((18,-3,-5),(.6,1,-.2),12,2.0),((11,-3,-8),(.25,1,-.3),7,1.4),((-21,-3,-3),(-.7,1,.1),9,1.6)):
    결정(l,b,d,ln,rr,lambda t,x,u,h,v:'blue_ice' if t<.45+.15*N(u,h,v) and x>.35 else 'packed_ice')
갱도틀(l,dict(post='stripped_spruce_log',beam='spruce_log',plank='spruce',foot='polished_andesite',bed='gravel',floor=['packed_ice','stone','snow_block'],rock=['packed_ice','blue_ice','stone','coal_ore'],roof='top',lamp='soul_lantern'),seed=7)
for u in range(-7,8):
    for v in range(-3,0):
        if l.soft(u,10,v): l.s_(u,10,v,'snow',layers=str(int(r.integers(2,6))))
for u,v in((-7,-6),(-8,-6),(-7,-7)): l.s_(u,0,v,'barrel',facing='up',open='false') if l.soft(u,0,v) else None
l.lamp(-7,1,-6,False,'soul_lantern') if l.soft(-7,1,-6) else None
등기둥(l,((-6,-11),(6,-12)),'stripped_spruce_log','soul_lantern')
if __name__=='__main__': 마무리(l,V,A,O,'광7','푸른빙벽',views=[('시안 · 멀리서',-9,-27,(0,9,0),78),('시안 · 정면',0,-20,(0,9,0),88),('시안 · 비스듬히',-14,-14,(1,8,0),88)])
