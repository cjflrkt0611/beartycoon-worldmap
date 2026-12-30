"""던8 금지된 서고: 카리아 루아리아 본관 서쪽 곁방. 벽을 가리던 책장이 양옆으로 밀려나 드러난 숨은 문, 사슬로 묶인 큰 책"""
from 틀 import *
O=(1712,56,4826); A=rdw(1712,1772,4826,4872,56,84); V=A.copy(); l=L_(V,O,1731,63,4847,'east'); r=np.random.default_rng(8)
n3=noise((40,40,40),1.5,8); N=lambda u,h,v:n3[(h+9)%40,(v+20)%40,(u+20)%40]; DB=lambda u,h,v:'deepslate_bricks' if N(u,h,v)>-.6 else 'cracked_deepslate_bricks' if N(u,h,v)>-1.2 else 'deepslate_tiles'
for h in range(0,10):                                      # 원래 책장과 사다리를 걷음(밀려난 책장으로 다시 씀)
    for u in range(-2,3):
        for v in(-1,0): l.s_(u,h,v,'air')
arch=lambda u,h,R,S:(abs(u)<=R and h<=S) or (h>S and np.hypot(u,h-S)<=R+.35)
for v in range(0,3):                                       # 책장 뒤에 숨어 있던 검은 돌문
    for u in range(-6,7):
        for h in range(0,12):
            if arch(u,h,5.0,5) and not arch(u,h,3 if v<2 else -1,5): l.s_(u,h,v,DB(u,h,v) if v<2 else 'black_concrete')
    for u in range(-3,4): l.s_(u,-1,v,'polished_deepslate')
for u,h in((0,5),(0,4),(0,6),(-1,5),(1,5),(-2,6),(2,6),(-2,4),(2,4),(0,8),(0,2),(-1,7),(1,7),(-1,3),(1,3)): l.s_(u,h,2,'amethyst_block' if (u,h)!=(0,5) else 'pearlescent_froglight',**({} if (u,h)!=(0,5) else {'axis':'h'}))
for sg in(-1,1):                                           # 문틀 앞면 장식과 등
    for h in(0,4): l.s_(sg*4,h,0,'chiseled_deepslate')
    l.lamp(sg*3,6 if l.soft(sg*3,6,1) else 5,1,True,'soul_lantern')
for u in(-1,0,1): l.s_(u,9,-1,'chiseled_deepslate' if u==0 else 'polished_deepslate') 
for u in range(-9,10):                                     # 책장이 미끄러지는 홈(바닥)과 위 가로대
    l.s_(u,-1,-1,'polished_deepslate'); l.s_(u,-1,-2,'polished_deepslate') if abs(u)>=4 else None
    if abs(u)>=3: l.log(u,10,-1,'stripped_dark_oak_log','u'); l.log(u,10,-2,'stripped_dark_oak_log','u')
for u in range(-2,3): l.log(u,10,-1,'stripped_dark_oak_log','u')
F={'west':'north','east':'south'}
for sg in(-1,1):                                           # 양옆으로 밀려난 책장: 두 칸 두께
    for q in range(4,9):
        for h in range(0,10):
            for v in(-2,-1):
                u=sg*q
                if not l.soft(u,h,v): continue
                if q in(4,8): l.log(u,h,v,'stripped_spruce_log')
                elif h==9: l.s_(u,h,v,'spruce_planks')
                elif h==0: l.s_(u,h,v,'spruce_planks')
                elif v==-1: l.s_(u,h,v,'bookshelf')
                else:
                    if N(u,h,3)<-1.15: continue
                    l.s_(u,h,v,'bookshelf' if (h+q)%3 else 'chiseled_bookshelf',**({} if (h+q)%3 else dict(facing='out',**{f'slot_{i}_occupied':str(bool(r.random()<.7)).lower() for i in range(6)})))
    for h in range(0,9):                                   # 사다리는 책장 앞에
        if l.soft(sg*7,h,-3) and not l.soft(sg*7,h,-2): l.s_(sg*7,h,-3,'ladder',facing='out',waterlogged='false')
        else: break
# 사슬로 묶여 매달린 큰 책
for u in range(-3,4):
    for h in range(11,15):
        for v in(-3,-2,-1): 
            n='purple_terracotta' if v!=-2 else ('white_terracotta' if u<3 and 11<h<14 else 'purple_terracotta')
            if v==-3 and abs(u)==3 and h in(11,14): n='gold_block'
            if v==-3 and u==0 and h in(12,13): n='crying_obsidian' 
            l.s_(u,h,v,n)
for u in(-2,2): [l.chain(u,h,-4) for h in range(11,15)]
for u in range(-3,4): l.s_(u,12,-4,'iron_chain',axis='u',waterlogged='false') if abs(u)!=2 else None
for u,v in((-2,-6),(2,-6)):                                # 사슬 친 독서대
    if l.soft(u,0,v) and 0: pass
for sg in(-1,1):
    u=sg*4
    if l.soft(u,0,-4) and l.soft(u,1,-4): l.s_(u,0,-4,'chiseled_deepslate'); l.lamp(u,1,-4,False,'soul_lantern')
for u,h,v in((-3,0,-3),(3,0,-3),(3,1,-3)): l.s_(u,h,v,'bookshelf') if l.soft(u,h,v) and 0 else None
PO=((1731-.6,63+3.9,4847),2.6,3.7,(.72,.35,1.),'x'); POT=l.w(0,0,0)
if __name__=='__main__': 던마무리(l,V,A,O,'던8','숨은문',[('시안 · 정면',눈(l,0,1.7,-6.4),눈(l,0,7.6,0),116),('시안 · 북쪽에서 비스듬히',눈(l,8,1.7,-6),눈(l,-1.5,6,0),100),('시안 · 남쪽에서 비스듬히',눈(l,-6.5,1.7,-6),눈(l,2,7,-1),104)],True,PO)
