"""27-0 피라미드 겉모습 시안 '빛받이'(세계에 쓰지 않음). 겉_지금.npz → 겉_새.npz. 한 면을 (u: 옆, w: 가운데에서 바깥, y)로 짜서 네 면에 돌려 놓음.
면 색은 속 바닥 색줄과 같음: 남 청록, 서 파랑, 북 주황, 동 노랑."""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
E2=Path(__file__).resolve().parent; _d=np.load(E2/'겉_지금.npz'); V=ids(_d['keys'])[_d['v']]; A0=V.copy(); WL='false'; nm=lambda i: io.REG.names[i]
DIR={'S':dict(o='south',i='north',r='east',l='west'),'E':dict(o='east',i='west',r='north',l='south'),'N':dict(o='north',i='south',r='west',l='east'),'W':dict(o='west',i='east',r='south',l='north')}
XZ={'S':lambda u,w:(u,w),'E':lambda u,w:(w,-u),'N':lambda u,w:(-u,-w),'W':lambda u,w:(-w,u)}; COLR={'S':'cyan','W':'blue','N':'orange','E':'yellow'}; SD='SENW'
AIR,SS,CUT,CHI,SMO,QZ,GO,RG,OCH,PEA=[R(n) for n in('air','sandstone','cut_sandstone','chiseled_sandstone','smooth_sandstone','smooth_quartz','gold_block','raw_gold_block')]+[R('ochre_froglight',axis='y'),R('pearlescent_froglight',axis='y')]; WAT=R('water',level='0'); CQ=R('chiseled_quartz_block')
def P(s,u,w,y,t): x,z=XZ[s](int(u),int(w)); V[y+64,z+250,x+250]=t
def G(s,u,w,y): x,z=XZ[s](int(u),int(w)); return V[y+64,z+250,x+250]
def B(s,u0,u1,w0,w1,y0,y1,t):
    (a,b),(c,d)=XZ[s](u0,w0),XZ[s](u1,w1); V[y0+64:y1+65,min(b,d)+250:max(b,d)+251,min(a,c)+250:max(a,c)+251]=t
ST=lambda m,s,f,h='bottom': R(m+'_stairs',facing=DIR[s][f],half=h,shape='straight',waterlogged=WL)
SL=lambda m,t='bottom': R(m+'_slab',type=t,waterlogged=WL); TN={'S':'prismarine_bricks','W':'lapis_block','N':'orange_terracotta','E':'yellow_terracotta'}; TC=lambda s: R(TN[s])
SI='smooth_sandstone'; QI='smooth_quartz'
gz,gx=np.mgrid[-250:251,-250:251]; MM=np.maximum(abs(gx),abs(gz))
# ---------- 0) 옛 겉 걷기: 단(Y25) 위의 옛 비탈 바깥 것·문틀·귀퉁이 탑·꼭대기
for y in range(26,160):
    a=V[y+64]; a[(MM>max(0,min(98,124-y)))&(MM<=136)]=AIR
for y in range(103,160): V[y+64][MM<=60]=AIR
for s in SD:
    B(s,-16,16,126,138,4,60,AIR)                                   # 옛 문 네 곳
    B(s,-16,16,126,135,24,25,SMO)
    B(s,-22,-12,154,161,-13,20,AIR); B(s,12,22,154,161,-13,20,AIR) # 옛 돌바늘
# ---------- 1) 몸통: 세 비탈과 네 소벽
def hull(y):
    if y<=32: return 100
    if y<=47: return 130-y
    if y<=54: return 83
    if y<=68: return 128-y
    if y<=75: return 60
    if y<=97: return 124-y
    return 27
for y in range(26,103):
    p=hull(y); a=V[y+64]; o=min(98,124-y); a[(MM<=p)&(MM>=o-1)]=SS
    if (33<=y<=47) or (55<=y<=68) or (76<=y<=97):
        m=QI if y>=76 else (SI if y%7 else 'sandstone')
        for s in SD:
            for u in range(-p,p+1): P(s,u,p,y,ST(m,s,'i'))
        a[(MM==p)&(np.minimum(abs(gx),abs(gz))>=p-1)]=(GO if y>=76 and y%6==0 else QZ)
        if y>=76: a[(MM<p)&(MM>=p-2)]=QZ
def socle(y0,y1,p,m=CUT,back=SMO,gap=8):
    for s in SD:
        for u in range(-p,p+1):
            k=abs(u)%gap; edge=abs(u)>p-3; pil=edge or k<=1 or k==gap-1
            for y in range(y0,y1+1):
                if y==y0: P(s,u,p,y,CHI if pil else m)
                elif y<=y1-3:
                    if pil: P(s,u,p,y,CHI if (y==y1-3 and k==0) else m)
                    elif not edge:
                        P(s,u,p,y,AIR); P(s,u,p-1,y,back)
                        if k==gap//2: P(s,u,p-1,y,TC(s))
                elif y==y1-2: P(s,u,p,y,GO if k==0 else TC(s) if k%2==0 else m)
                elif y==y1-1: P(s,u,p,y,m)
                else: P(s,u,p,y,back)
        for u in range(-p-1,p+2): P(s,u,p+1,y1-1,ST(QI if back==QZ else SI,s,'i','top')); P(s,u,p+1,y1,back)
socle(26,32,100); socle(48,54,83); socle(69,75,60); socle(98,102,27,QZ,QZ)
for y0,y1,a,b in((33,54,0,0),):
    pass
# 단 바닥(소벽 위) 깔개
for y,p,q in((32,101,97),(54,84,73),(75,61,48),(102,28,20)):
    a=V[y+64]; a[(MM<=p)&(MM>=q)]=QZ if y==102 else SMO; a[MM==p-2]=CUT
# 비탈의 세로 골격(24칸마다 도드라진 갈비)
def rib(s,u,y0,y1,f,m):
    for y in range(y0,y1+1):
        for d in(-1,0,1): P(s,u+d,f(y),y,SMO); P(s,u+d,f(y)+1,y,ST(m,s,'i'))
for s in SD:
    for k in(24,48,72):
        for u in(-k,k):
            if k<=72: rib(s,u,33,47,hull,QI)
            if k<=48: rib(s,u,55,68,hull,QI)
        if k==24:
            for u in(-16,16): rib(s,u,76,97,hull,SI) if False else None
# ---------- 2) 가운데 큰 계단(단 → 둘째 단 → 사당) + 난간 색줄·빛
def flight(s,y0,y1,c):
    for y in range(y0,y1+1):
        w=c-y
        for u in range(-7,8):
            q=w
            while q>10 and nm(G(s,u,q-1,y)) in('air',) or nm(G(s,u,q-1,y)).endswith('_stairs'): q-=1; P(s,u,q,y,CUT if abs(u)==7 else SS)
            for h in range(1,9): P(s,u,w,y+h,AIR) if w<=hull(y+h)+1 and abs(u)<=7 else None
            if abs(u)<=4: P(s,u,w,y,ST(QI,s,'i'))
            else:
                P(s,u,w,y,CUT); P(s,u,w,y+1,(OCH if y%5==0 else TC(s)) if abs(u)==6 else ST(QI,s,'i'))
for s in SD:
    flight(s,26,54,139); flight(s,55,75,137)
    for u in(-6,6):                                                # 계단참·머리의 기둥 등
        for w,y in((112,27),(84,55),(60,76)):
            B(s,u-1,u+1,w,w+1 if y!=76 else w,y,y+1,CHI); P(s,u,w,y+2,OCH); P(s,u,w,y+3,SL(QI))
# ---------- 3) 사당 넷(Y75 단 위, 큰 계단 머리): 속의 방 하나씩을 앞면에 새김
def disc(s,u0,w,y0,r,wing=0,t=GO):
    for a in range(-r,r+1):
        for b in range(-r,r+1):
            if a*a+b*b<=r*r+1: P(s,u0+a,w,y0+b,t)
    for k in range(r+1,wing+1):
        n=max(0,3-(k-r-1)*3//max(1,wing-r))
        for b in range(0,n+1): P(s,u0+k,w,y0+1-b,(TC(s),R('orange_terracotta' if s!='N' else 'yellow_terracotta'),QZ,GO)[min(3,b)]); P(s,u0-k,w,y0+1-b,(TC(s),R('orange_terracotta' if s!='N' else 'yellow_terracotta'),QZ,GO)[min(3,b)])
def shrine(s):
    B(s,-10,10,44,58,76,88,AIR); B(s,-10,10,38,47,76,87,QZ); B(s,-9,-8,48,57,76,84,CUT); B(s,8,9,48,57,76,84,CUT)
    for u in(-9,-5,5,9):
        for w in(57,58): 
            for y in range(76,85): P(s,u,w,y,CHI if y in(76,83) else TC(s) if y in(78,81) else QZ); 
        P(s,u-1,58,84,QZ); P(s,u+1,58,84,QZ)
    B(s,-10,10,48,58,84,84,QZ); B(s,-10,10,48,58,85,87,QZ); B(s,-7,7,48,56,84,84,SMO)
    for u in range(-10,11): P(s,u,59,87,ST(QI,s,'i','top')); P(s,u,59,88,QZ); P(s,u,58,85,TC(s) if u%2 else GO)
    B(s,-10,10,46,58,88,88,QZ); disc(s,0,59,87,2,8)
    for w in range(48,58): P(s,-11,w,87,ST(QI,s,'r','top')); P(s,-11,w,88,QZ); P(s,11,w,87,ST(QI,s,'l','top')); P(s,11,w,88,QZ)
    pic={'S':["..ggg..",".ggggg.","ggggggg","ggggggg","ggggggg",".ggggg.","..ggg.."],'W':["b.b.b.b",".b.b.b.","ccccccc","bcbcbcb","ccccccc","bbbbbbb","lllllll"],'E':["...g...","..ggg..","...g...","w.....w","wwwwwww",".wwwww.","bbbbbbb"],'N':["l..q..l",".l.q.l.","..qqq..","qqqqqqq","..qqq..",".l.q.l.","l..q..l"]}[s]
    if s=='N': SM_=R('brown_terracotta')
    else: SM_=SMO
    CH={'g':GO,'b':R('blue_terracotta'),'c':R('cyan_terracotta'),'l':R('lapis_block'),'w':R('stripped_acacia_log',axis='y'),'q':QZ,'.':SM_}
    if s=='W': CH.update(b=R('lapis_block'),c=R('prismarine'),l=R('dark_prismarine'))
    B(s,-4,4,47,47,76,84,CHI)
    for j,r in enumerate(pic):
        for i,c in enumerate(r): P(s,i-3,47,83-j,CH[c])
    B(s,-2,2,49,50,76,76,CUT); P(s,0,49,77,OCH); 
    for u in(-7,7):
        for w in(50,54): P(s,u,w,82,OCH)
    # 빛길: 사당 지붕에서 꼭대기까지
    for y in range(89,98):
        w=hull(y)
        for u,t in((0,OCH if y%2 else GO),(1,GO),(-1,GO),(2,TC(s)),(-2,TC(s)),(3,QZ),(-3,QZ)): P(s,u,w,y,t); P(s,u,w-1,y,QZ)
        for u in(-3,3): P(s,u,w+1,y,ST(QI,s,'i'))
    for y in range(98,102):
        for u,t in((0,OCH if y%2 else GO),(1,GO),(-1,GO),(2,TC(s)),(-2,TC(s))): P(s,u,27,y,t)
    # 사당 양옆에서 꼭대기로 오르는 좁은 계단
    for u0 in(-13,13):
        for u in range(u0-1,u0+2):
            for y in range(76,103):
                w=124-y; P(s,u,w,y,ST(SI,s,'i'))
                if y>=97:
                    for h in range(1,7): P(s,u,w,y+h,AIR)
                    for q in range(w+1,30): P(s,u,q,y,AIR)
        for u in(u0-2,u0+2):
            for y in range(76,103):
                w=124-y; P(s,u,w,y,QZ); P(s,u,w+1,y,SMO if y<98 else QZ) if y<98 else None
for s in SD: shrine(s)
# ---------- 4) 꼭대기 '빛받이': 기둥 정자 속 빛 결정 + 금 머릿돌
a=V[103+64]; a[MM<=20]=QZ; a=V[104+64]; a[MM<=18]=QZ; a[MM==14]=GO; a[MM<=5]=CHI
for s in SD:
    for u in range(-20,21): P(s,u,20,103,ST(QI,s,'i'))
    for u in range(-18,19): P(s,u,18,104,ST(QI,s,'i'))
    for u in(-15,-9,-3,3,9,15):
        for d in(0,1):
            for e in(0,1): B(s,u-d if u<0 else u+d,u-d if u<0 else u+d,15+e,15+e,105,111,QZ)
    for u in range(-18,19): P(s,u,18,112,ST(QI,s,'i','top'))
for s in SD:
    for u in(-15,-9,-3,3,9,15):
        for d in(0,1): q=u-d if u<0 else u+d; P(s,q,16,105,CHI); P(s,q,16,108,TC(s)); P(s,q,16,111,GO)
V[112+64][MM<=17]=QZ; V[113+64][MM<=18]=QZ
for s in SD:
    for u in range(-18,19): P(s,u,18,113,GO if u%4==0 else TC(s) if u%2==0 else QZ)
for y in range(114,131):
    p=130-y; a=V[y+64]; a[MM<=p]=GO; a[(MM==p)&(np.minimum(abs(gx),abs(gz))==p)]=RG if y<128 else GO
    if y in(117,121,125): a[MM==p]=RG
V[130+64,250,250]=OCH; V[131+64,250,250]=R('end_rod',facing='up')
for y in range(105,112):
    r=4-abs(y-108); a=V[y+64]; D=abs(gx)+abs(gz); a[(D<=r+1)]=R('white_stained_glass'); a[D<=r]=PEA; a[MM<=1]=OCH
# ---------- 5) 넓은 단(Y25)
F_=V[25+64]; ring=(MM>=101)&(MM<=134); F_[ring]=SMO
for q,t in((103,CUT),(108,CUT),(127,CUT),(132,CUT)): F_[MM==q]=t
for s in SD:
    for u in range(-134,135):
        for w in(105,130):
            if abs(u)<=w: P(s,u,w,25,TC(s) if abs(u)%4 else CHI); 
            if abs(u)<=w and abs(u)%12==0: P(s,u,w,25,OCH)
    B(s,-4,4,113,134,25,25,QZ)
    for u in(-5,5): B(s,u,u,113,134,25,25,TC(s))
    for w in range(114,134,4): P(s,0,w,25,GO)
    # 난간과 처마
    for u in range(-136,137):
        k=abs(u)%8
        if abs(u)<=135: P(s,u,135,24,CUT); P(s,u,135,25,SMO); P(s,u,135,26,SMO)
        if abs(u)<=20: continue
        P(s,u,136,24,ST(SI,s,'i','top')); P(s,u,136,25,GO if k==0 else TC(s) if k%2==0 else CUT); P(s,u,136,26,SMO)
        if k in(0,1,7): P(s,u,136,27,CUT)
        if k==0: P(s,u,136,28,SL(SI))
    for u in [q for q in range(-137,138) if abs(q)>20]: P(s,u,137,26,ST(SI,s,'i','top'))
def palm(s,u,w,y,h=8,ln=0):
    q=u
    for k in range(h):
        P(s,q,w,y+k,R('jungle_log',axis='y'))
        if ln and k in(3,6): q+=ln; P(s,q,w,y+k,R('jungle_log',axis='y'))
    L=R('jungle_leaves',distance='1',persistent='true',waterlogged=WL); t=y+h
    P(s,q,w,t,L)
    for du,dw in((1,0),(-1,0),(0,1),(0,-1)):
        for r,dy in((1,0),(2,0),(3,0),(3,-1),(4,-1),(4,-2)): P(s,q+du*r,w+dw*r,t+dy,L)
    for du in(1,-1):
        for dw in(1,-1):
            for a_,b_,dy in((1,1,0),(2,1,0),(2,2,0),(2,2,-1),(3,2,-1),(3,3,-1),(3,3,-2)): P(s,q+du*a_,w+dw*b_,t+dy,L)
def planter(s,u,w,h,ln):
    B(s,u-2,u+2,w-2,w+2,26,26,CUT); B(s,u-1,u+1,w-1,w+1,26,26,R('sand')); palm(s,u,w,27,h,ln)
for s in SD:
    for a in(-1,1):
        u0,u1=sorted((a*40,a*72)); B(s,u0,u1,112,122,26,26,CUT); B(s,u0+1,u1-1,113,121,26,26,WAT); B(s,u0+1,u1-1,113,121,25,25,TC(s)); B(s,u0+3,u1-3,115,119,25,25,R('light_blue_terracotta'))
        for u in(u0,u1):
            for w in(112,122): P(s,u,w,26,CHI); P(s,u,w,27,OCH); P(s,u,w,28,SL(QI))
        for u in range(u0+4,u1-2,8):
            P(s,u,114,26,WAT); P(s,u+1,115,27,R('lily_pad')); P(s,u+3,119,27,R('lily_pad'))
        planter(s,a*33,117,9,a); planter(s,a*79,117,8,-a); planter(s,a*56,128,7,0); planter(s,a*90,117,9,a)
        for u in(24,44,68,92): P(s,a*u,128,26,CHI); P(s,a*u,128,27,CUT); P(s,a*u,128,28,OCH); P(s,a*u,128,29,SL(QI))
# 귀퉁이 작은 피라미드 넷
for sx in(-1,1):
    for sz in(-1,1):
        m=np.maximum(abs(gx-sx*121),abs(gz-sz*121)); V[26+64][m<=12]=SMO; 
        for y in range(27,50):
            p=11-(y-27)//2
            if p<0: break
            t=CUT if y<=29 else QZ if y<43 else GO; V[y+64][m<=p]=t
            if y==30: V[y+64][m==p]=[TC(k) for k in 'SN'][sz<0]
            if y==29: V[y+64][m==p]=CHI
            if y==42: V[y+64][m==p]=OCH
# ---------- 6) 주랑: 기둥 고리를 같은 높이로, 바깥 줄은 굵게, 벽 띠는 무늬로
def side_of(x,z): return ('E' if x>0 else 'W') if abs(x)>abs(z) else ('S' if z>0 else 'N')
base=A0[4+64]; cols=[(x,z) for z in range(-134,135) for x in range(-134,135) if 104<=max(abs(x),abs(z))<=134 and nm(base[z+250,x+250])=='chiseled_sandstone' and nm(base[z+250,x+251])=='air' and nm(base[z+250,x+249])=='air' and nm(base[z+251,x+250])=='air']
def XB(x0,x1,z0,z1,y0,y1,t): V[y0+64:y1+65,z0+250:z1+251,x0+250:x1+251]=t
for x,z in cols: XB(x-2,x+2,z-2,z+2,4,23,AIR)
for x,z in cols:
    s=side_of(x,z)
    if min(abs(x),abs(z))<=22 and max(abs(x),abs(z))>=126: continue
    out=max(abs(x),abs(z))>=126
    for y in range(4,24):
        t=CHI if y in(4,20) else TC(s) if y in(7,18) else GO if y==19 and out else CUT
        if out and y<=21:
            for a_,b_ in((0,0),(1,0),(-1,0),(0,1),(0,-1)): V[y+64,z+b_+250,x+a_+250]=t
            if y in(4,): XB(x-1,x+1,z-1,z+1,y,y,CHI)
        else: V[y+64,z+250,x+250]=t
    XB(x-1,x+1,z-1,z+1,22,22,SMO); XB(x-2,x+2,z-2,z+2,23,23,SMO)
for s in SD:
    for u in range(-98,99):
        k=abs(u)%8
        for y in range(4,24):
            if nm(G(s,u,98,y))=='air': continue
            t=CHI if k==0 else CUT if y<=6 else SMO
            if y in(13,17): t=TC(s) if k else GO
            if y in(14,15,16): t=TC(s) if abs(k-4)==(y-14) else (GO if k==4 and y==15 else QZ) if k else CHI
            if y==22: t=TC(s) if k%2 else GO
            P(s,u,98,y,t)
# ---------- 7) 네 문: 기운 두 탑, 날개 해, 깃대. 탑 속 계단으로 단 위에 오름
def wing(s,y0):
    """날개 달린 해: 가운데 금 원반(속은 빛), 양옆으로 세 겹 날개"""
    for a_ in(-1,1):
        for k in range(2,8):
            top=y0+2-(k>5); n=5-(k-2)*2//3
            for b in range(n): P(s,a_*k,137,top-b,(GO,TC(s),QZ,TC(s),GO)[b])
    for a in range(-3,4):
        for b in range(-3,4):
            q=a*a+b*b
            if q<=10: P(s,a,137,y0+b,OCH if q<=1 else GO if q<=5 else RG)
def gate(s):
    for y in range(-13,47):
        k=max(0,(y-4)//10); uo=20-k; wo=138-k
        if y<4: 
            for u in range(-20,21):
                if 6<=abs(u)<=20:
                    for w in range(130,139):
                        if nm(G(s,u,w,y))=='air' or nm(G(s,u,w,y)).endswith('_stairs'): P(s,u,w,y,SS if w<138 else CUT)
            continue
        for a_ in(-1,1):
            for u in range(6,uo+1):
                for w in range(126,wo+1):
                    f=(w==wo or u==uo or w==126 or u==6); P(s,a_*u,w,y,(CHI if y in(4,45) else CUT if (y%5 or not f) else SMO) if f else SS)
        if 17<=y<=33: B(s,-5,5,127,135,y,y,CUT)
    for a_ in(-1,1):                                                 # 탑 처마
        for u in range(5,18):
            P(s,a_*u,135,45,ST(SI,s,'i','top')); P(s,a_*u,125,45,ST(SI,s,'o','top')); B(s,a_*u,a_*u,125,135,46,46,SMO); P(s,a_*u,134,44,GO if u%4==3 else TC(s) if u%2 else CUT) if u>5 else None
        for w in range(126,135): P(s,a_*17,w,45,ST(SI,s,'l' if a_>0 else 'r','top')); P(s,a_*5,w,45,ST(SI,s,'r' if a_>0 else 'l','top'))
        for u in(9,16):                                                # 깃대 홈과 깃발
            for y in range(4,53):
                k=max(0,(y-4)//10); 
                if y<=44: P(s,a_*u,138-k,y,AIR)
                P(s,a_*u,138,y,R('stripped_spruce_log',axis='y')) if y>4 else P(s,a_*u,138,y,CHI)
            for y in range(46,52):
                for d in range(1,5 if y>46 else 4): P(s,a_*u+d*a_,138,y,R(COLR[s]+'_wool') if y not in(48,) else R('white_wool'))
            P(s,a_*u,138,53,GO)
            for y in(12,22,32,42):                                      # 깃대 물림쇠
                k=(y-4)//10
                for w in range(138-k,138): P(s,a_*u,w,y,GO)
        for y in range(8,40):                                          # 탑 앞면 새김 기둥
            k=(y-4)//10; w=138-k
            for u in(11,12,13,14):
                t=CHI if y in(8,39) else (TC(s) if u in(12,13) and (y//2)%3!=0 else GO if u in(12,13) else SMO); P(s,a_*u,w,y,t) if y%10!=3 or True else None
    for u in range(-5,6): P(s,u,136,33,ST(SI,s,'i','top')); P(s,u,136,34,SMO); P(s,u,135,32,GO if u%3==0 else TC(s))
    B(s,-5,5,127,135,34,34,SMO); B(s,-5,5,135,135,16,16,CHI); B(s,-5,5,127,134,16,16,CUT); B(s,-5,5,136,136,18,31,CUT); wing(s,24)
    # 탑 속 계단: 안쪽 기둥 둘레로 돌아 Y25 단으로
    for a_ in(-1,1):
        r_='r' if a_>0 else 'l'; l_='l' if a_>0 else 'r'
        B(s,a_*8,a_*16,128,134,4,29,AIR); B(s,a_*10,a_*14,130,132,4,29,CUT)
        for y in range(6,29,5):
            for u,w in((12,130),(12,132),(10,131),(14,131)): P(s,a_*u,w,y,OCH)
        y=3; tread=[]
        seq=[('u',range(10,15),(128,129),r_),('c',(15,16),(128,129)),('w',range(130,133),(15,16),'o'),('c',(15,16),(133,134)),('u',range(14,9,-1),(133,134),l_),('c',(8,9),(133,134)),('w',range(132,129,-1),(8,9),'i'),('c',(8,9),(128,129))]
        for q in seq*2:
            if y>=25: break
            if q[0]=='c': [P(s,a_*u,w,y,CUT) for u in q[1] for w in q[2]]
            else:
                for k_ in q[1]:
                    if y<25: y+=1; t=ST(SI,s,q[3])
                    else: t=SMO
                    for j in q[2]: P(s,a_*(k_ if q[0]=='u' else j),(j if q[0]=='u' else k_),y,t); 
                    for j in q[2]: P(s,a_*(k_ if q[0]=='u' else j),(j if q[0]=='u' else k_),y-1,CUT) if y-1>3 else None
        B(s,a_*15,a_*16,133,134,25,25,SMO); B(s,a_*15,a_*16,133,134,26,28,CUT)
        for u in range(6,17): P(s,a_*u,126,44,GO if u%4==3 else TC(s) if u%2 else CUT)
        disc(s,a_*11,126,35,3); P(s,a_*11,126,35,OCH)
        B(s,a_*8,a_*9,126,127,4,6,AIR); B(s,a_*17,a_*20,131,132,26,28,AIR); B(s,a_*17,a_*20,131,132,25,25,SMO)
for s in SD: gate(s)
# ---------- 8) 곰 석상(앉은 곰, 해 관) · 돌바늘 · 계단 받침
def bear(s,u0,w0,y0,k=1.,body=SMO):
    """앉은 곰: 줄무늬 머리쓰개와 해 관"""
    H=int(33*k)+2; b,a,c=np.mgrid[0:H,-int(9*k)-2:int(9*k)+3,-int(9*k)-2:int(11*k)+3]; Y=b/k; X=abs(a)/k; Z=c/k; e=.5/k if k<1 else .5
    se=lambda x,z,y,rx,rz,ry,p=3.2:(abs((X-x)/rx)**p+abs((Z-z)/rz)**p+abs((Y-y)/ry)**p)<=1
    bx=lambda x0,x1,z0,z1,y0,y1:(X>=x0-e)&(X<=x1+e)&(Z>=z0-e)&(Z<=z1+e)&(Y>=y0-e)&(Y<=y1+e)
    col=np.full(X.shape,-1,np.int64)
    def put(m,t): col[m]=t
    put(bx(0,8,-7,9,0,0),CUT)
    put(se(0,-2,8,6.2,5.4,9),body); put(se(5.6,-.5,4.4,3.2,6.2,4.6),body)
    put(bx(6,8,3,8,1,3),body); put(bx(6,8,9,9,1,3),CUT); put(bx(7,7,9,9,2,2),TC(s))
    put(bx(2,4,3,5,1,12),body); put(bx(2,4,6,7,1,2),body); put(bx(2,4,7,7,1,1),CUT)
    ch=(Y>=13-e)&(Y<=15+e)&(X<=6)&(Z>=1)&se(0,-1,14,6.4,5.6,4); put(ch,TC(s)); put(ch&(Y<=13+e),GO); put(ch&(X<=.6)&(Y>=15-e),GO)
    cl=(se(0,-2.5,17,7.6,4.2,8.5)&(Y>=9)&(Z<=1.2)); put(cl,GO); put(cl&(b%2==0),TC(s))
    put(se(0,.4,20,5.4,5,4.7),body); put(bx(0,2,4,7,17,19),body); put(bx(0,1,7,7,19,19)|bx(0,0,7,7,18,18),R('polished_blackstone'))
    f=col!=-1; fr=f&~np.concatenate([f[:,:,1:],np.zeros_like(f[:,:,:1])],2); put(fr&(Z>=2)&(abs(X-3)<=e)&(abs(Y-21)<=e),R('polished_blackstone'))
    band=se(0,.4,20,5.6,5.2,4.9)&(abs(Y-23)<=e); put(band,GO)
    put(bx(4,7,0,2,23,27)&~((X>6.6)&((Y>26.6)|(Y<23.4)))&~((X<4.4)&(Y>26.6)),body); put(bx(5,6,2,2,24,26),TC(s))
    d=(a/k)**2+(Y-28.5)**2; m=(abs(Z+.5)<=e)&(d<=3.2**2); put(m,GO); put(m&(d<=1.2),OCH)
    for j_,i_,q in np.argwhere(col!=-1): P(s,u0+a[j_,i_,q],w0+c[j_,i_,q],y0+j_,col[j_,i_,q])
def oblisk(s,u,w,y0,h):
    B(s,u-3,u+3,w-3,w+3,y0-4,y0,CUT); B(s,u-2,u+2,w-2,w+2,y0+1,y0+2,CHI)
    for y in range(y0+3,y0+h):
        p=1; B(s,u-p,u+p,w-p,w+p,y,y,CUT)
        c=TC(s) if (y-y0)%6 in(1,2,3) else CHI
        for a_,b_ in((0,1),(0,-1),(1,0),(-1,0)): P(s,u+a_,w+b_,y,c)
    B(s,u-1,u+1,w-1,w+1,y0+h,y0+h+1,GO); P(s,u,w,y0+h+2,GO); P(s,u,w,y0+h+3,OCH)
for s in SD:
    for a_ in(-1,1):
        bear(s,a_*15,116,26,.62); oblisk(s,a_*43,158,-13,40)
        u=a_*27                                                          # 앞 계단 양옆 받침과 큰 곰
        for y in range(-14,6):
            for uu in range(u-9,u+10):
                for w in range(134,154):
                    if nm(G(s,uu,w,y)) in('air','sand') or nm(G(s,uu,w,y)).endswith('_stairs'):
                        if y<4 or w>=137: P(s,uu,w,y,SS)
        for y in range(-13,6):
            for uu in range(u-9,u+10):
                f=(w:=153) and True; k=abs(uu-u); P(s,uu,153,y,CHI if y in(5,-9) else TC(s) if y==3 else (SMO if k%4==2 and -8<y<2 else CUT)); P(s,uu,153,y,GO) if y==3 and k%4==0 else None
            for w in range(137,154):
                for uu in(u-9,u+9):
                    if nm(G(s,uu,w,y))=='sandstone' and w<153: P(s,uu,w,y,CHI if y==5 else TC(s) if y==3 else CUT)
        B(s,u-9,u+9,137,153,5,5,SMO); B(s,u-9,u+9,153,153,5,5,CHI); B(s,u-9,u+9,137,137,4,4,CUT)
        bear(s,u,144,6,1.)
    # 앞 계단 바탕의 갈비
    for u in(-126,-98,-70,70,98,126)+(-48,48):
        for y in range(-11,4):
            for d in(-1,0,1): P(s,u+d,139-y,y,SMO); P(s,u+d,140-y,y,ST(QI,s,'i'))
        P(s,u,136,4,CHI); P(s,u,136,5,OCH); P(s,u,136,6,SL(QI))
# ---------- 9) 바닥에 박은 빛(밤에 어두운 자리 없게)
def inlay(s,u,w,y):
    if nm(G(s,u,w,y)) in('smooth_sandstone','cut_sandstone','sandstone','smooth_quartz','chiseled_sandstone') and nm(G(s,u,w,y+1))=='air' and nm(G(s,u,w,y+2))=='air': P(s,u,w,y,OCH)
for s in SD:
    for y,p,g,ws in((54,84,8,(82,)),(75,61,8,(59,51)),(102,28,8,(26,)),(32,101,8,(99,))):
        for w in ws:
            for u in range(-(w//g)*g,w+1,g): inlay(s,u,w,y)
    for w in(104,116,128):
        for k in range(-9,10): 
            if abs(k*14)<=w: inlay(s,k*14,w,3)
    for w in(107,125):
        for u in range(-104,105,16): inlay(s,u,w,25)
    for u in(-110,110):
        for w in(110,132): inlay(s,u,w,25)
    for u in(-134,-122,122,134): inlay(s,u,135,26)
    for u in(-22,22): inlay(s,u,134,3)
    for u,w,y in((0,119,25),(29,117,25),(83,117,25),(96,117,25),(35,135,3),(15,118,26),(109,116,26),(116,109,26)): inlay(s,u,w,y); inlay(s,-u,w,y)
    for u in range(-12,13,8): inlay(s,u,17,104); inlay(s,u,9,104)
# ---------- 10) 독립 검토 고침: 옛 돌바늘 구덩이 메움, 단 가장자리 난간, 계단 귀퉁이 모양, 받침·턱 빛
for s in SD:
    for a_ in(-1,1):
        U0,U1=range(a_*17-7,a_*17+8),range(152,165); h=np.full((len(U0),len(U1)),np.nan)
        for i,u in enumerate(U0):
            for j,w in enumerate(U1):
                if 12<=abs(u)<=22 and 154<=w<=161: continue
                y=next((y for y in range(12,-40,-1) if nm(G(s,u,w,y)) not in('air','dead_bush','short_dry_grass','tall_dry_grass','cactus')),-14); h[i,j]=y if nm(G(s,u,w,y)) in('sand','sandstone','smooth_sandstone','cut_sandstone') else np.nan
        k=np.isnan(h); h[k]=np.nanmedian(h)
        for _ in range(400): m=(np.pad(h,1,'edge')[:-2,1:-1]+np.pad(h,1,'edge')[2:,1:-1]+np.pad(h,1,'edge')[1:-1,:-2]+np.pad(h,1,'edge')[1:-1,2:])/4; h[k]=m[k]
        for i,u in enumerate(U0):
            for j,w in enumerate(U1):
                if 12<=abs(u)<=22 and 154<=w<=161:
                    for y in range(-16,int(round(h[i,j]))+1):
                        if nm(G(s,u,w,y))=='air' or nm(G(s,u,w,y)).startswith(('chis','cut_')): P(s,u,w,y,R('sand') if y>h[i,j]-3 else SS)
    for y,p,m,skip in((55,84,SMO,lambda u:abs(u)<=7),(76,61,SMO,lambda u:abs(u)<=7),(103,28,QZ,lambda u:11<=abs(u)<=15)):
        for u in range(-p,p+1):
            if not skip(u) and nm(G(s,u,p,y))=='air' and nm(G(s,u,p,y-1))!='air': P(s,u,p,y,m)
    for u,w,y in((20,139,5),(34,139,5),(20,151,5),(34,151,5),(109,121,26),(133,121,26),(109,133,26),(133,109,26),(121,109,26)): inlay(s,u,w,y); inlay(s,-u,w,y)
_D={'south':(1,0),'north':(-1,0),'east':(0,1),'west':(0,-1)}; _O={'south':'north','north':'south','east':'west','west':'east'}; _C={'north':'west','west':'south','south':'east','east':'north'}
_st=np.isin(V,[i for i,n in enumerate(io.REG.names) if n.endswith('_stairs')])
def _at(y,z,x): return io.REG.props[V[y,z,x]] if _st[y,z,x] else None
def shp(y,z,x):
    p=_at(y,z,x); f,h=p['facing'],p['half']; d=_D[f]; can=lambda e:(lambda q:q is None or q['facing']!=f or q['half']!=h)(_at(y,z+_D[e][0],x+_D[e][1]))
    for k,n in((1,'outer'),(-1,'inner')):
        q=_at(y,z+k*d[0],x+k*d[1])
        if q and q['half']==h and _D[q['facing']][0]*d[0]+_D[q['facing']][1]*d[1]==0 and can(_O[q['facing']] if k==1 else q['facing']): return n+('_left' if q['facing']==_C[f] else '_right')
    return 'straight'
_fx=[]
for y,z,x in np.argwhere(_st&(V!=A0)):
    if 0<z<500 and 0<x<500:
        e=shp(y,z,x); p=io.REG.props[V[y,z,x]]
        if p['shape']!=e: _fx.append((y,z,x,R(nm(V[y,z,x]),**{**p,'shape':e})))
for y,z,x,t in _fx: V[y,z,x]=t
print('귀퉁이 계단',len(_fx))
u_,i_=np.unique(V,return_inverse=True); np.savez_compressed(E2/'겉_새.npz',v=i_.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u_])); print('바뀐 칸',int((V!=A0).sum()),'블록 종류',len(u_))
