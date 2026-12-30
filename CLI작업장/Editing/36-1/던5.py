"""던5 천공 신전: 하늘제단 북쪽 단 위에 위가 하늘로 열린 흰 돌 고리"""
from 틀 import *
O=(5020,192,1735); A=rdw(5020,5105,1735,1820,192,250); V=A.copy(); l=L_(V,O,5062,208,1772,'north'); r=np.random.default_rng(5); n3=noise((60,60,60),1.8,5); N=lambda u,h,v:n3[(h+20)%60,(v+30)%60,(u+30)%60]
C=5.6; Q='smooth_quartz'
W_=lambda u,h,v:'calcite' if N(u,h,v)>.55 else 'polished_diorite' if N(u,h,v)<-1.1 else Q
for u in range(-12,13):
    for h in range(-2,18):
        for v in range(-2,3):
            R=np.hypot(u,h-C); a=np.degrees(np.arctan2(u,h-C)); g=abs(a)
            if g<27: continue                                              # 하늘로 열린 틈
            th=1.7+.8*np.clip((g-27)/153,0,1); out=7.2+th; k=abs(v)
            if 5.9<=R<=out and k<=1:
                if h<-1: continue
                nm='chiseled_quartz_block' if 0 else W_(u,h,v)
                if k==1 and 6.6<R<7.6 and min(abs(g-q) for q in(45,72,99,122))<4.3: nm='sea_lantern'
                if h==-1: nm=Q
                l.s_(u,h,v,nm) if (h>=0 or not l.soft(u,h,v)) else l.s_(u,h,v,nm)
for sg in(-1,1):                                                           # 고리 끝: 위로 갈라져 뻗는 뿔
    for t in np.linspace(0,1,30):
        x=sg*(3.7+.6*t+1.6*t*t); y=C+6.5+6.2*t; R=1.5*(1-t)+.4
        for du in(-1,0,1):
            for dh in(-1,0,1):
                for dv in(-1,0,1):
                    q=np.round([x+du,y+dh,dv]).astype(int)
                    if np.linalg.norm(q-[x,y,0])<=R: l.s_(*q,W_(*q))
    l.s_(int(round(sg*5.9)),int(round(C+13.6)),0,'end_rod',facing='up') if not l.soft(int(round(sg*5.9)),int(round(C+12.6)),0) else None
    for u in range(5,10):                                                  # 고리를 받치는 돌
        for h in range(0,2):
            for v in range(-2,3):
                if np.hypot(sg*u,h-C)>5.9 and h<2-(abs(v)==2)-(u==9)+(0) and l.soft(sg*u,h,v): l.s_(sg*u,h,v,'polished_andesite' if N(u,h,v)>.2 else 'tuff_bricks' if N(u,h,v)>-.8 else 'mossy_stone_bricks')
for u in range(-10,11):                                                    # 바닥에 새긴 하늘 무늬(발에 걸리지 않음)
    for v in range(-9,4):
        R=np.hypot(u,v); 
        if l.soft(u,-1,v) or not l.soft(u,0,v): continue
        a=np.degrees(np.arctan2(u,v)); 
        if 4.4<=R<5.3 : l.s_(u,-1,v,Q)
        elif R<1.5: l.s_(u,-1,v,'chiseled_quartz_block')
        elif R<4.4 and (min(abs(u),abs(v))<.5 or abs(abs(u)-abs(v))<.5): l.s_(u,-1,v,'calcite')
for u in range(-2,3):                                                      # 뒤 돌기둥과 사이를 비움
    for v in range(-1,3): 
        for h in range(0,9): l.s_(u,h,v,'air') if l.g(u,h,v)=='vine' else None
for sg in(-1,1):
    for v in(-5,):
        if l.soft(sg*7,0,v) and not l.soft(sg*7,-1,v): l.s_(sg*7,0,v,'polished_andesite'); l.s_(sg*7,1,v,Q); l.lamp(sg*7,2,v,False)
PO=((5062,208+3.9,1772),2.8,3.8,(.45,.8,1.),'z'); POT=l.w(0,0,0)
if __name__=='__main__': 던마무리(l,V,A,O,'던5','하늘고리',[('시안 · 멀리서',눈(l,5,-1.3,-30),눈(l,0,6,0),62),('시안 · 정면',눈(l,0,-1.3,-20),눈(l,0,7,0),74),('시안 · 비스듬히',눈(l,-14,-1.3,-15),눈(l,1,6.5,0),76)],False,PO)
