# 새구조.py 가 끝에 불러 씀: 조명·기둥·장식. 이름은 새구조.py 것을 그대로 씀
CUT,CHI,SMO=R('cut_sandstone'),R('chiseled_sandstone'),R('smooth_sandstone'); CHAIN=R('iron_chain',axis='y',waterlogged='false'); WL='false'
LAN=lambda soul=0: R('soul_lantern' if soul else 'lantern',hanging='true',waterlogged='false'); OCH=R('ochre_froglight',axis='y'); PEA=R('pearlescent_froglight',axis='y')
isair=lambda y,z,x: io.REG.names[V[Q(y,z,x)]]=='air'
def put(x,y,z,t,only=True):
    if not only or isair(y,z,x): V[Q(y,z,x)]=t
def hang(x,z,y0,n=1,soul=0):
    """y0 높이에서 천장까지 올라가 사슬 n칸과 등을 매닮"""
    y=y0
    while isair(y+1,z,x): y+=1
    for k in range(n): put(x,y-k,z,CHAIN)
    put(x,y-n,z,LAN(soul))
def low(x,z,yl,soul=0):
    """천장에서 사슬을 내려 yl 높이에 등"""
    if not isair(yl,z,x): return
    y=yl
    while isair(y+1,z,x): y+=1
    for q in range(yl+1,y+1): put(x,q,z,CHAIN)
    put(x,yl,z,LAN(soul))
def col(x,z,y0,y1):
    for y in range(y0,y1+1): put(x,y,z,CHI if y in(y0,y1) else CUT)
TC=lambda n:R(n+'_terracotta')
# --- 빛의 우물
for o in (-15,-9,9,15):
    for q in (-20,20): col(o,q,F1,F2-1); col(q,o,F1,F2-1)
for o in range(-20,21):
    for q in (-20,20):
        for (x,z) in ((o,q),(q,o)): put(x,F2-1,z,R('smooth_sandstone_slab',type='bottom',waterlogged=WL)); put(x,F2+8,z,R('smooth_sandstone_slab',type='bottom',waterlogged=WL))
for x in range(-4,5):
    for z in range(-4,5):
        d=max(abs(x),abs(z))
        if d==3: V[Q(F3-2,z,x)]=OCH
        if d==4: V[Q(F3-2,z,x)]=CHI
for x,z in [(a,c) for a in(-1,0,1) for c in(-1,0,1)]+[(a*5,c*5) for a in(-1,1) for c in(-1,1)]: V[Q(F1-4,z,x)]=OCH
for a in(-1,1):
    for c in(-1,1): hang(a*7,c*7,55,7)
    hang(a*14,0,45,9); hang(0,a*14,45,9)
    for c in(-1,1):
        box(a*17-1,a*17+1,F1,F1,c*17-1,c*17+1,CHI); V[Q(F1+1,c*17,a*17)]=CUT; V[Q(F1+2,c*17,a*17)]=R('campfire',lit='true',facing='south',signal_fire='false',waterlogged=WL)
# 날개마다 바닥 색줄: 서=푸른, 북=주황, 동=노랑
def line(x,z,y,t):
    if not isair(y,z,x) and io.REG.names[V[Q(y,z,x)]].endswith('sandstone'): V[Q(y,z,x)]=t
for k in range(10,49):
    for o in(-2,2): line(-k,o,F1-1,TC('blue')); line(o,-k,F1-1,TC('orange')); line(k,o,F1-1,TC('yellow'))
for k in range(28,61):
    line(-k,16,F2-1,TC('blue')); line(k,16,F2-1,TC('yellow')); line(24,-k,F2-1,TC('orange'))
# --- 잇는 길 넷: 갈비 기둥과 등
for k in(25,32,39,46):
    for o in(-4,4): col(o,k,F1,F1+8)
    for o in range(-4,5): put(o,F1+9,k,CUT)
    for s_ in(-1,1):
        for o in(-3,3): col(s_*k,o,F1,F1+5); col(o,-k,F1,F1+5)
        for o in range(-3,4): put(s_*k,F1+6,o,CUT); put(o,F1+6,-k,CUT)
for k in(28,36,42): low(0,k,F1+5)
for k in(29,43):
    hang(-k,0,F1+2,1); hang(k,0,F1+2,1); hang(0,-k,F1+2,1)
# --- 동·서 전당: 기둥 두 줄, 가운데 전시물(서=물, 동=태양의 배), 안쪽 벽감
for a,tc in((-1,'blue'),(1,'yellow')):
    for x in(53,60,67,74,80):
        for z in(-9,8):
            for y in range(F1,F1+15):
                for dx in(0,1):
                    for dz in(0,1): put(a*(x+dx),y,z+dz,CHI if y in(F1,F1+14) else TC(tc) if (y-F1)%6==0 else CUT)
    for x in(51,58,65,72,79):
        for z in(-6,6): low(a*x,z,F1+7)
    for x in(56,70,83):
        for z in(-11,11): low(a*x,z,F1+6)
    for z in(-4,4): low(a*50,z,F1+6)
    low(a*83,0,F1+6)
    box(a*86,a*87,F1,F1,-2,2,CUT); box(a*87,a*87,F1+1,F1+1,-1,1,CHI); V[Q(F1+2,0,a*87)]=R('gold_block')
    for z in(-2,2): put(a*86,F1+1,z,R('candle',candles='4',lit='true',waterlogged=WL))
box(-81,-54,F1-1,F1-1,-4,4,CUT); box(-80,-55,F1-1,F1-1,-3,3,R('water',level='0')); box(-80,-55,F1-2,F1-2,-3,3,SMO)
for x,z in((-78,-2),(-77,2),(-73,-1),(-70,2),(-66,-2),(-63,1),(-59,-1),(-57,2),(-72,-3),(-61,3)): put(x,F1,z,R('lily_pad'))
for x in(-75,-67,-60): V[Q(F1-2,0,x)]=OCH
ac=R('acacia_planks'); ck=R('dark_oak_planks')
for q in range(-10,11):
    A_=abs(q); w=2 if A_<=6 else 1 if A_<=8 else 0; k=F1+1+(0 if A_<=6 else 1 if A_<=8 else 2); x=67+q
    for z in range(-w,w+1):
        V[Q(k,z,x)]=ck
        if abs(z)==w: V[Q(k+1,z,x)]=ac; V[Q(k+2,z,x)]=ac if A_>=7 else R('acacia_slab',type='bottom',waterlogged=WL)
    if A_ in(7,9):
        for z in range(-w,w+1): V[Q(k-1,z,x)]=ck
    if A_==10: V[Q(k+3,0,x)]=ac; V[Q(k+4,0,x)]=ac; V[Q(k+5,0,x)]=R('gold_block')
for q in(-6,0,6): box(67+q,67+q,F1,F1,-1,1,CUT)
for q in(-2,2):
    for z in(-1,1):
        for y in range(F1+2,F1+5): V[Q(y,z,67+q)]=R('stripped_acacia_log',axis='y')
box(64,70,F1+5,F1+5,-2,2,R('acacia_slab',type='bottom',waterlogged=WL)); box(65,69,F1+2,F1+2,0,0,R('yellow_wool'))
# --- 오름 계단 어귀와 계단
low(83,16,F1+4); low(-83,16,F1+4); hang(24,-83,F1+2,0)
for k in(3,10,17): hang(80-k,16,F1+k+3,0); hang(-80+k,16,F1+k+3,0); hang(24,-80+k,F1+k+3,0)
for k in(34,44,54): hang(k,16,F2+2,0); hang(-k,16,F2+2,0); hang(24,-k,F2+2,0)
# --- 발코니
for o in range(-27,28):
    if o%6!=3: continue
    for q in(-1,1):
        if not any(isair(F2+1,q*28,o+e) for e in(-1,0,1)): col(o,q*27,F2,F2+7)
        if not any(isair(F2+1,o+e,q*28) for e in(-1,0,1)): col(q*27,o,F2,F2+7)
for o in(-24,-12,0,12,24):
    for q in(-24,24):
        hang(o,q,F2+3,1)
        if abs(o)<24: hang(q,o,F2+3,1)
# --- 부장품 방 넷
POT=lambda f:R('decorated_pot',cracked='false',facing=f,waterlogged=WL)
for a in(-1,1):
    for c in(-1,1):
        hang(a*36,c*36,F2+3,1); hang(a*32,c*28,F2+2,0)
        for e in(30,42):
            for g in(30,42):
                if not any(isair(F2+1,c*g+q,a*e+w) and max(abs(a*e+w),abs(c*g+q))<30 for q in(-1,0,1) for w in(-1,0,1)): col(a*e,c*g,F2,F2+6)
rr=random.Random(5)
for k in range(32,41):                                          # 남서: 항아리 방
    for x,z,f in((-42,k,'east'),(-k,42,'north')):
        put(x,F2,z,SMO)
        if rr.random()<.75: put(x,F2+1,z,POT(f))
for x,z in((-37,35),(-35,37),(-36,36),(-38,38),(-39,35)): put(x,F2,z,POT(rr.choice(['north','east','south','west'])))
hb=lambda x,y,z,ax='y':put(x,y,z,R('hay_block',axis=ax))   # 남동: 곡식 방
for x,z,h in((40,40,3),(41,40,2),(40,41,2),(41,41,4),(39,41,1),(41,38,2),(41,37,1),(37,41,2),(36,41,1),(34,41,1)):
    for k in range(h): hb(x,F2+k,z,('y','x','z')[(x+z+k)%3])
for x,z in((33,38),(33,39),(34,37),(38,36),(41,34),(41,33)): put(x,F2,z,POT(rr.choice(['north','east','south','west'])))
box(-37,-35,F2,F2,-39,-34,CUT); box(-37,-35,F2+1,F2+1,-39,-34,R('smooth_quartz')); box(-36,-36,F2+2,F2+2,-38,-35,R('smooth_quartz_slab',type='bottom',waterlogged=WL))   # 북서: 왕비의 관
for x,z in((-39,-39),(-33,-39),(-39,-34),(-33,-34)): put(x,F2,z,CHI); put(x,F2+1,z,R('candle',candles='4',lit='true',waterlogged=WL))
for x in(-38,-37,-35,-34): put(x,F2,-42,SMO); put(x,F2+1,-42,POT('south'))
for i,(x,z) in enumerate([(33,-41),(36,-41),(39,-41),(41,-38),(41,-35),(41,-32)]):                    # 북동: 공물 방
    put(x,F2,z,CHI); put(x,F2+1,z,[R('gold_block'),R('raw_gold_block'),POT('south'),R('lapis_block'),R('waxed_oxidized_cut_copper'),R('raw_copper_block')][i])
for x,z in((37,-37),(38,-37),(37,-36)): put(x,F2,z,R('hay_block',axis='y'))
put(37,F2+1,-37,R('hay_block',axis='x'))
# --- 대회랑 둘
for a in(-1,1):
    hang(a*36,-22,F2+3,1); hang(a*30,-22,F2+3,1)
    for k in(2,10,18,26,34):
        hang(a*35,-19+k,F2+k+6,2)
        for x in(a*32,a*38): col(x,-19+k+3,F2+k+4,F2+k+3+8) if k<34 else None
    for x in(20,28,35): hang(a*x,23,F3+3,1)
hang(0,24,F3+3,1); hang(0,18,F3+3,0); hang(10,23,F3+3,1); hang(-10,23,F3+3,1)
# --- 왕의 방
for x in(-12,11):
    for z in(-6,2,10):
        for y in(F3,F3+6,F3+13): box(x,x+1,y,y,z,z+1,CHI)
for x in range(-9,10):
    for z in range(-9,10): V[Q(F3+17,z,x)]=TC('blue')
rs=random.Random(11); st_=[]
while len(st_)<13:
    x,z=rs.randint(-8,8),rs.randint(-8,8)
    if all(abs(x-a)+abs(z-c)>3 for a,c in st_): st_.append((x,z)); V[Q(F3+17,z,x)]=OCH
for x in range(-9,10): put(x,F3,-8,st('north'))
for x in range(-6,7): put(x,F3+1,-9,st('north'))
for x in range(-3,4): V[Q(F3+3,-13,x)]=R('gold_block') if abs(x)==2 else R('polished_blackstone')
box(-5,5,F3+2,F3+2,-12,-12,AIR); box(-3,3,F3+2,F3+3,-14,-12,R('polished_blackstone'))
for x in(-2,2): box(x,x,F3+3,F3+3,-14,-12,R('gold_block'))
for x in(-5,5): V[Q(F3+2,-13,x)]=CHI; V[Q(F3+3,-13,x)]=R('candle',candles='4',lit='true',waterlogged=WL)
put(0,F3,-6,CHI); put(0,F3+1,-6,R('amethyst_cluster',facing='up',waterlogged=WL))
for x,z in((14,-14),(-14,14),(14,14),(-15,-14)): put(x,F3,z,R('soul_campfire',lit='true',facing='south',signal_fire='false',waterlogged=WL))
for a in(-1,1):
    for c in(-1,1): low(a*7,c*5,F3+7)
# --- 숨은 별의 방: 큰곰자리 천장과 거울못
hang(-12,-20,F3+3,0,1); [hang(-10+k,-20,F3+k+3,0,1) for k in(6,13)]; hang(11,-19,F4+3,0,1); hang(11,-10,F4+3,0,1)
for x in range(-10,11):
    for z in range(-10,11):
        for y in(F4+5,F4+6,F4+7):
            n=io.REG.names[V[Q(y,z,x)]]
            if n.endswith('sandstone') or n.endswith('terracotta'): V[Q(y,z,x)]=TC('blue')
BEAR=[(-8,-5),(-5,-5),(-2,-3),(1,-2),(2,3),(7,3),(7,-2)]
for x,z in BEAR: V[Q(F4+7,z,x)]=PEA
for x in range(-3,4):
    for z in range(-3,4):
        d=max(abs(x),abs(z)); V[Q(F4-1,z,x)]=R('water',level='0') if d<=2 else CHI
        if d<=2: V[Q(F4-2,z,x)]=SMO
for a in(-1,1):
    for c in(-1,1): col(a*8,c*8,F4,F4+6)
# --- 그대로 둔 옛 방 셋과 남문 굴: 천장에 붙은 등을 아래로 늘여 바닥까지 밝힘
cntL=0
for x in range(-18,19):                                  # 수호자의 전당 옛 등(두 칸 치우침)을 걷고 좌우 맞춰 다시 닮
    for z in range(50,70):
        for y in range(6,19):
            if io.REG.names[V[Q(y,z,x)]] in('soul_lantern','iron_chain','lantern'): V[Q(y,z,x)]=AIR
for x in(-15,-5,5,15):
    for z in(52,60,67): low(x,z,F1+6)
for z in range(-80,-50,6):                               # 북쪽 성소 동쪽 기둥을 서쪽과 좌우 맞춤(한 칸 안으로)
    for zz in(z,z+1):
        for y in range(F1,F1+15): V[Q(y,zz,11)]=V[Q(y,zz,12)]; V[Q(y,zz,13)]=AIR
MU4=[TC(n) for n in('orange','yellow','blue','cyan')]     # 옛 방 둘의 벽 색띠 빈틈을 메움
for x0,x1,z0,z1 in((-19,19,49,70),(-21,21,-85,-48)):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if x in(x0,x1) or z in(z0,z1):
                for y in(8,17):
                    if io.REG.names[V[Q(y,z,x)]].endswith('sandstone') and any(isair(y,z+b_,x+a_) for a_,b_ in((1,0),(-1,0),(0,1),(0,-1))): V[Q(y,z,x)]=MU4[(x+z)%4]
for a,c in((-1,'blue'),(1,'yellow')):                      # 색줄을 오름 계단 어귀까지 이음
    for z in(3,4,5): line(a*49,z,F1-1,TC(c))
    for x in range(49,84): line(a*x,5,F1-1,TC(c))
    for z in range(5,17): line(a*83,z,F1-1,TC(c))
    line(a*49,2,F1-1,TC(c)); [line(a*x,16,F1-1,TC(c)) for x in(81,82)]
for x in range(2,9): line(x,-49,F1-1,TC('orange'))
for z in range(49,83): line(8,-z,F1-1,TC('orange'))
for x in range(8,25): line(x,-82,F1-1,TC('orange'))
line(24,-81,F1-1,TC('orange'))
for x0,x1,z0,z1,yb in((-20,20,-84,-49,10),):
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            ys=[y for y in range(12,19) if io.REG.names[V[Q(y,z,x)]]=='soul_lantern']
            if not ys: continue
            for y in range(yb+1,ys[0]+1): V[Q(y,z,x)]=CHAIN
            V[Q(yb,z,x)]=LAN(); cntL+=1
for z in(74,84,94): hang(0,z,F1+4,2)
print('낮춰 단 등',cntL)
# --- 어두운 데 더함: 못 둘레 돌 위 등, 우물 네 문 옆, 수호자의 전당 귀, 별의 방
STL=R('lantern',hanging='false',waterlogged='false')
for a in(-8,0,8):
    for c in(-8,0,8):
        if a or c: put(a,F1+1,c,STL)
for a in(-1,1):
    for c in(-1,1): put(a*18,F1+1,c*11,STL,False) if False else None
    for o in(-12,0,12):                                            # 발코니 밑 벽 앞 받침 등
        pass
for x,z in((-5,7),(5,7),(5,-7),(-8,1)): hang(x,z,F4+4,1,1)
for a in(-1,1):
    for o in(-12,12):
        for x,z in((a*19,o),(o,a*19)): put(x,F1,z,CHI); put(x,F1+1,z,STL)
for x,z in((-14,-2),(14,-2),(-14,-10),(14,-10),(-6,13),(6,13),(-14,6),(14,6)): low(x,z,F3+5)
for x,z in((-16,-53),(-8,-52),(0,-54),(8,-52),(16,-53),(0,71),(0,89)): low(x,z,F1+5)
low(54,0,F1+7)
low(0,56,F1+6)
for x in(-5,5):                                          # 잇는 길 색띠(Y9)가 전당 벽(Y8)으로 한 칸 튀어나온 것
    if io.REG.names[V[Q(9,49,x)]].endswith('terracotta'): V[Q(9,49,x)]=CUT
