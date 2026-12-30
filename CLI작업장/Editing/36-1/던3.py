"""던3 모래 왕묘: 황금사장 무덤 맨 안쪽 방, 금 제단 뒤 끝벽. 활짝 열린 왕의 돌문과 금 가면을 쓴 왕의 파수꾼 석상 둘"""
from 틀 import *
O=(4938,-4,3380); A=rdw(4938,4998,3380,3450,-4,42); V=A.copy(); l=L_(V,O,4968,6,3407,'south'); r=np.random.default_rng(3); G='gold_block'; SS='smooth_sandstone'; CS='cut_sandstone'; CH='chiseled_sandstone'; BL='blue_terracotta'; CY='cyan_terracotta'; OR='orange_terracotta'
for v in range(-1,10):                                     # 문 안 굴
    W=4; H=10
    for u in range(-W-1,W+2):
        for h in range(-1,H+2):
            if abs(u)<=W and 0<=h<=H: l.s_(u,h,v,'air')
            elif v>0: l.s_(u,h,v,CS if h==-1 else SS if (h+v)%5 else CH)
    if v>5: l.s_(0,-1,v,G) if v==7 else None
for u in range(-4,5):
    for h in range(0,11): l.s_(u,h,10,BL if abs(u)==4 or h==10 else 'black_terracotta')
for u in range(-4,5):                                      # 제단 윗면과 문턱을 잇는 단
    for h in(-2,-1): l.s_(u,h,-2,CS); l.s_(u,h,-1,CS)
    l.s_(u,-1,0,CS)
for sg in(-1,1): l.st(sg*5,-2,-2,'sandstone_stairs','left' if sg>0 else 'right')
for h in range(0,15):                                      # 문틀: 두 단으로 물러나는 큰 기둥
    for u in range(-7,8):
        q=abs(u)
        if h<=10 and q<=4: continue
        if q<=5 and h<=11: d=-1; n=G if (q==5 and h in(0,11)) else SS
        elif q<=6 and h<=12: d=-1; n=BL if h%3==0 else SS if h<12 else CH
        elif q<=7 and h<=13: d=-2; n=CS if h%4 else CH
        elif h==14: d=-2; n=SS
        else: continue
        for v in range(d,2): l.s_(u,h,v,n) if v>=-1 or q>=5 or h>10 else None
for u in range(-8,9): l.s_(u,15,-2,SS); l.s_(u,15,-1,SS); l.st(u,15,-3,'smooth_sandstone_stairs','inn','top')
# 날개 달린 해: 문 위
for u in range(-8,9):
    for h in range(11,16):
        q=abs(u); c=np.hypot(u,h-13)
        if c<=1.6: l.s_(u,h,-3,G if c<1.5 else OR); l.s_(u,h,-4,G) if c<=1 else None
        elif 2<=q<=8 and 12.6-.0*q<=h<=14.6-(q-2)*.12 and not(q>=7 and h<13): l.s_(u,h,-3,(BL,CY,OR,'yellow_terracotta')[(q+h)%4])
# 돌문 두 짝: 안쪽으로 활짝 열림
def 문짝(sg,ang):
    d=np.array([-np.cos(ang)*sg,np.sin(ang)]); seen=set()
    for t in np.linspace(0,4.2,22):
        for w in(0,.5):
            p=np.array([sg*4.0,.6])+d*t+np.array([d[1],-d[0]])*w*(1 if sg>0 else -1)*-1; u,v=np.round(p).astype(int)
            if abs(u)<2 or v<0 or (u,v) in seen: continue
            seen.add((u,v)); [l.s_(u,h,v,G if h in(0,10) or t>3.3 and h in(4,5) else BL if h in(2,8) else 'orange_terracotta' if h in(3,7) else 'terracotta') for h in range(0,11)]
문짝(1,np.radians(80)); 문짝(-1,np.radians(80))
# 지키는 석상: 두건과 금 가면(곰 형태 금지, 품질 규칙 B35)
def 석상(c):
    f=-2
    for h in range(-2,0): [l.s_(c+u,h,v,CS if h==-2 else SS) for u in range(-2,3) for v in range(-5,1)]
    for h in range(0,4): [l.s_(c+u,h,v,SS) for u in(-2,-1,1,2) for v in range(-3,-0) if not(h==3 and v==-3 and 0)]
    for u in(-1,1): l.s_(c+u,0,-4,SS); l.s_(c+2*u,0,-4,SS)
    for h in range(3,6): [l.s_(c+u,h,v,(BL if (u+9)%2 else G) if h==4 and v==-3 else SS) for u in range(-2,3) for v in range(-3,0)]
    for h in range(4,9): [l.s_(c+u,h,v,SS) for u in range(-2,3) for v in range(-3,0)]
    for sg in(-1,1):
        for h in range(4,9): l.s_(c+sg*3,h,-2,SS); l.s_(c+sg*3,h,-1,SS)
        for q in(1,2): l.s_(c+sg*q,6+(q==1),-4,G if q==2 else SS)          # 엇갈린 팔
    w=c-3*int(np.sign(c)); [l.s_(w,h,-4,'stripped_dark_oak_log',axis='h') if h<11 else l.s_(w,h,-4,G) for h in range(-2,13)]; l.s_(w,5,-3,SS) # 창은 안쪽 손에
    for h in range(9,13):                                                  # 두건과 머리
        for u in range(-2,3):
            for v in range(-3,0): l.s_(c+u,h,v,CS if abs(u)<2 and v==-3 else (BL if (h%2) else G))
    for h in range(9,13):                                                  # 얼굴 대신 민무늬 금 가면, 가는 눈금 하나(귀·코 없음)
        for u in(-1,0,1): l.s_(c+u,h,-3,'black_terracotta' if h==11 and u else G if h<12 else BL)
    l.s_(c,8,-4,BL); l.s_(c,7,-4,BL)                                       # 턱 밑으로 곧게 늘인 왕의 수염
    for sg in(-1,1):                                                       # 어깨까지 내려온 두건 자락
        for h in range(7,11): l.s_(c+sg*2,h,-4 if h<9 else -3,BL if h%2 else G)
    for u in(-1,0,1): l.s_(c+u,13,-2,SS)
    l.s_(c,13,-3,G); l.s_(c,14,-3,G)                                       # 이마 장식
석상(-9); 석상(9)
for sg in(-1,1): l.lamp(sg*3,10,1,True); l.s_(sg*5,0,-3,'sandstone_wall',up='true',north='none',south='none',east='none',west='none',waterlogged='false') if 0 else None
for q in(-4,4): l.lamp(q,0,8,False); l.lamp(q,10,8,True)
PO=None; POT=l.w(0,0,7)
if __name__=='__main__': 던마무리(l,V,A,O,'던3','왕의문',[('시안 · 방에 들어서서',눈(l,1,.0,-27),눈(l,0,6,0),62),('시안 · 정면',눈(l,0,1.0,-15),눈(l,0,6.4,0),88),('시안 · 비스듬히',눈(l,-8,.2,-14),눈(l,2.5,6,0),86)],True,PO)
