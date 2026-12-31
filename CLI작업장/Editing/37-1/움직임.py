"""37-9 움직임: 몸을 머리·팔·몸통·다리로 나눈 부품을 관절에서 돌림. 부품마다 게임 모형 하나(회전 중심 = 모형 한가운데).
clips(b,seed) → dict(일=[(틱,{부품:(앞뒤,돌림,옆[,위로])})…], 쉼=[…], 말=[…]). solve(b,frame) → 부품마다 옮김·회전"""
import numpy as np; from 몸 import Rot; from 몸모형 import FC,euler,pack
UP=['머리','몸','aR','aL','lR','lL','코','꼬리','돌']
def parts(b): return [p for p in dict.fromkeys(q['p'] for q in b.L)]
def merge(b,walk):   # 걷지 않으면 다리는 밑에 붙임, 상자 없는 부품은 뺌
    if not walk:
        for q in b.L:
            if q['p'] in('lR','lL'): q['p']='밑'
    have=set(parts(b))
    for k in [k for k in b.J if k not in have and k!='밑' and not any(j['up']==k for j in b.J.values())]: b.J.pop(k)
    return b
def quat(R):
    w=np.sqrt(max(0,1+R[0,0]+R[1,1]+R[2,2]))/2; x=np.sqrt(max(0,1+R[0,0]-R[1,1]-R[2,2]))/2; y=np.sqrt(max(0,1-R[0,0]+R[1,1]-R[2,2]))/2; z=np.sqrt(max(0,1-R[0,0]-R[1,1]+R[2,2]))/2
    return np.array([np.copysign(x,R[2,1]-R[1,2]),np.copysign(y,R[0,2]-R[2,0]),np.copysign(z,R[1,0]-R[0,1]),w])
def solve(b,fr):   # 부품마다 (관절이 옮겨 간 자리, 회전) — 몸 좌표
    W={}
    def go(k):
        if k in W: return W[k]
        j=b.J[k]; v=list(fr.get(k,(0,0,0)))+[0]; A,t=go(j['up']) if j['up'] else ((lambda e:(Rot(*e[:3]),np.array([0,e[3],0.])))(list(fr.get('온몸',(0,0,0)))+[0]) if k!='돌' else (np.eye(3),np.zeros(3)))
        D=j['R']@Rot(*v[:3])@j['R'].T; p=j['p']+np.array([0,v[3],0.]); W[k]=(A@D,t+A@(p-D@j['p'])); return W[k]
    return {k:(W[k][1]+W[k][0]@b.J[k]['p'],W[k][0]) for k in b.J if go(k)}
def models(b,name):   # 부품마다 모형 한 개, 그림은 한 장을 같이 씀
    D=np.diag([-1.,1,-1]); F={(i,f):q['F'][f] for i,q in enumerate(b.L) for f in q['F']}; S,P=pack(F); A=np.zeros((S,S,4),np.uint8); O={}
    for (i,f),(x,y) in P.items(): T=F[i,f][::-1] if f=='bot' else F[i,f]; a,c=T.shape[:2]; A[y-1:y+a+1,x-1:x+c+1]=np.pad(T,((1,1),(1,1),(0,0)),'edge')
    for p in parts(b):
        J=b.J[p]['p'] if p in b.J else np.zeros(3); Q=[(i,q) for i,q in enumerate(b.L) if q['p']==p]
        if p in('밑','돌'): lo=min((q['t']-q['h'])[1] for _,q in Q); hi=max((q['t']+q['h'])[1] for _,q in Q); J=np.array([0,(lo+hi)/2,0])
        r=max(abs(D@(q['t']-J)).__add__(q['h']).max() for _,q in Q); k=min(1.,23.9/r); E=[]
        for i,q in Q:
            c=8+k*(D@(q['t']-J)); h=k*q['h']; a=euler(D@q['R']); e={'from':[round(float(v),4) for v in c-h],'to':[round(float(v),4) for v in c+h]}
            if abs(a).max()>.01: e['rotation']=dict(origin=[round(float(v),4) for v in c],x=round(float(a[0]),4),y=round(float(a[1]),4),z=round(float(a[2]),4))
            e['faces']={FC[f]:dict(uv=[round(v*16/S,5) for v in (P[i,f][0],P[i,f][1],P[i,f][0]+F[i,f].shape[1],P[i,f][1]+F[i,f].shape[0])],texture='#0') for f in FC}; E.append(e)
        O[p]=(dict(textures={'0':f'bt_npc:item/{name}','particle':f'bt_npc:item/{name}'},elements=E),.9375/k,J)
    return O,A
# ── 동작
FIX={'올려봄','누움','물구나무','누워뜸','옆누워뜸','절'}
def look(b):   # 고개가 사람을 따라오는지
    m=b.meta; return '머리' in b.J and '코' not in b.J and not m.get('누움') and not m.get('머리위') and m.get('자세') not in FIX and '망원경' not in(m.get('R'),m.get('L')) and '피리' not in(m.get('R'),m.get('L')) and m.get('자세')!='이고서기'
def clips(b,seed,job=None):
    r=np.random.default_rng(seed+7); m=b.meta; po=m.get('자세','서기'); R,L,two=m.get('R'),m.get('L'),m.get('두손'); s=.85+.35*r.random(); T=lambda t: int(round(t*(.88+.3*tt)/2))*2; tt=r.random(); g=1 if r.random()<.5 else -1; hold2=two or po in('쓸기','기댐','짐지기','안기','합장','양반','맞바람') and R is not None; W=[]
    f=lambda t,**k: W.append((max(2,T(t)),k)); arms=lambda x,y=0,z=0:dict(aR=(x,y,z),aL=(x,y,z)); torso=lambda x,y=0,z=0:(x*s,y*s*g,z*s*g)
    J=b.J; job=job or m.get('일') or ('망치' if R in('망치','큰망치') else '쓸기' if po=='쓸기' or R=='빗자루' else '삽' if R=='삽' else '젓기' if R=='국자' else '솔' if R in('솔','톱') else '낚시' if R=='낚싯대' else '읽기' if R in('책','깃펜책','종이','지도','두루마리') and po in('읽기','꼬아앉','걸터앉','양반','들기') else '먹기' if R in('빵','그릇','잔','수박','주먹밥','접시만두') and m.get('앉') and not two else '종' if R=='종' else '깃발' if R=='깃발' or L=='깃발' else '공중' if m.get('뜸') and po!='누움' else {'손흔듦':'손짓','긁적':'긁기','가리킴':'가리킴','높이들기':'들어보임','물구나무':'버둥','절':'절','합장':'절','외발':'균형','학':'균형','기마':'균형','팔짱':'끄덕','허리손':'둘러봄','한손허리':'둘러봄','이고서기':'균형','어깨짐':'짐','짐지기':'짐','메기':'짐','안기':'짐','올려봄':'하늘','뛰기':'폴짝','걷기':'둘러봄','숙임':'줍기','쪼그림':'줍기','한무릎':'만지기'}.get(po,'둘러봄'))
    if job=='망치':
        up,dn=((-8,74) if po=='내리치기' else (-66,10)); a='aR'
        for q in range(3): f(9,aR=(up,0,-3),몸=torso(-4,3),머리=(3,0,0)); f(3,aR=(dn,0,2),몸=torso(9,-4),머리=(6,0,0),aL=(6,0,0)); f(4,aR=(dn-10,0,2),몸=torso(6,-3),머리=(5,0,0))
        f(16,aR=(dn-6,0,0),몸=torso(2),머리=(-6,18*g,4)); f(12,aR=(dn-20,0,0),머리=(2,-8*g,0))
    elif job=='쓸기':
        for q in range(3): f(11,몸=(3,17*s,0),머리=(3,-8,0)); f(9,몸=(6,-15*s,0),머리=(4,7,0))
        f(18,몸=(-4,0,0),머리=(-10,16*g,0)); f(14,몸=(-3,4,0),머리=(-6,-18*g,3))
    elif job=='삽':
        for q in range(2): f(10,몸=(12*s,6,0),머리=(-2,0,0),aR=(8,0,0)); f(5,몸=(16*s,2,0),aR=(14,0,0)); f(9,몸=(-3,-26*s,0),머리=(0,10,0),aR=(-18,0,0)); f(10,몸=(0,0,0))
        f(22,몸=(-5,0,0),머리=(-8,20*g,0)); f(10,머리=(2,-6*g,0))
    elif job=='젓기':
        for q in range(3): f(7,aR=(6,0,10),머리=(5,-8,0),몸=torso(2)); f(7,aR=(-7,0,2)); f(7,aR=(-5,0,-9),머리=(6,-4,0),몸=torso(3)); f(7,aR=(8,0,0))
        f(12,aR=(-34,0,-8),머리=(-2,-10,4)); f(14,aR=(-38,0,-10),머리=(6,-10,-3)); f(10,머리=(0,0,0))
    elif job=='솔':
        for q in range(5): f(5,aR=(15,0,4),몸=torso(3)); f(5,aR=(-12,0,-3),머리=(4,-6,0))
        f(16,aR=(0,0,8),머리=(-4,-10,8),몸=torso(-3)); f(12,머리=(3,8,-5))
    elif job=='낚시':
        f(40,몸=torso(1)); f(36,머리=(4,0,3),몸=torso(3)); f(4,aR=(-22,0,0),몸=torso(-7),머리=(-4,0,0)); f(8,aR=(-12,0,0),몸=torso(-3)); f(20,aR=(4,0,0),머리=(9,0,0)); f(30,머리=(-6,22*g,4))
    elif job=='읽기':
        A=arms(0) if two else {}
        f(26,머리=(4,-7,0)); f(26,머리=(5,7,0)); f(22,머리=(8,-6,0),**(arms(-4) if two else dict(aR=(-4,0,0)))); f(24,머리=(3,6,3)); f(16,머리=(-9,20*g,0),몸=torso(-2)); f(18,머리=(-5,-14*g,5))
    elif job=='먹기':
        for q in range(2): f(12,aR=(-26,-14,0),머리=(6,-4,0)); f(5,aR=(-30,-16,0),머리=(9,-4,0)); f(5,aR=(-27,-14,0),머리=(3,-4,0)); f(12,aR=(0,0,0),머리=(0,0,0)); f(14,머리=(3,10*g,3))
        f(24,몸=torso(-5),머리=(-8,-14*g,0))
    elif job=='종':
        for q in range(4): f(5,aR=(-10,0,14)); f(5,aR=(-6,0,-14),머리=(2,0,4*(-1)**q))
        f(34,머리=(-4,18*g,6)); f(16)
    elif job=='깃발':
        for q in range(4): f(6,aR=(-6,0,22),aL=(-4,0,14),몸=torso(0,6)); f(6,aR=(4,0,-20),aL=(4,0,-16),몸=torso(0,-6),머리=(0,8*g,0))
        f(26,머리=(-6,-24*g,0)); f(14)
    elif job=='공중': f(30,몸=torso(4,0,2),aR=(-6,0,6),aL=(-6,0,6),머리=(4,6*g,0)); f(30,몸=torso(-3,5,-2),aR=(5,0,-3),aL=(5,0,-3)); f(30,몸=torso(2,-5,0),머리=(-5,-12*g,3),aR=(-3,0,8),aL=(-3,0,8)); f(26,몸=torso(-2))
    elif job=='손짓':
        for q in range(3): f(5,aL=(0,0,20),머리=(-2,0,4)); f(5,aL=(0,0,-16),머리=(-2,0,-2))
        f(24,머리=(2,-14*g,0),aL=(0,0,-6)); f(18,몸=torso(0,8)); 
    elif job=='긁기':
        for q in range(4): f(3,aL=(5,0,4)); f(3,aL=(-5,0,-4),머리=(1,0,2))
        f(30,머리=(6,-16*g,-4)); f(24,머리=(-6,12*g,5),몸=torso(2))
    elif job=='가리킴': f(16,aL=(-7,6,0),머리=(-3,14,0),몸=torso(0)); f(8,aL=(4,0,0)); f(8,aL=(-6,4,0),머리=(-2,14,0)); f(30,aL=(30,-10,0),머리=(2,-12,3)); f(26,aL=(34,-12,0),머리=(-2,-20,0)); f(14,aL=(8,0,0))
    elif job=='들어보임': f(14,aR=(-6,0,12),머리=(-5,-8,3)); f(12,aR=(5,0,-10),몸=torso(0,5)); f(14,aR=(-6,0,10),머리=(-3,0,-3)); f(26,aR=(30,0,0),머리=(3,16*g,0)); f(22,aR=(26,0,4),머리=(2,-16*g,4)); f(12)
    elif job=='버둥': f(9,온몸=(0,0,3),머리=(0,8,0)); f(9,온몸=(1,0,-3)); f(9,온몸=(0,0,2)); f(20,온몸=(0,0,-2),머리=(0,-10,0)); f(20,온몸=(0,0,1))
    elif job=='절': f(30,몸=(0,0,0)); f(18,몸=(-12,0,0) if po=='절' else (20,0,0),머리=(-4,0,0) if po=='절' else (12,0,0)); f(26,몸=(-14,0,0) if po=='절' else (22,0,0),머리=(-6,0,0) if po=='절' else (14,0,0)); f(20)
    elif job=='균형': f(14,온몸=(0,0,3*s),몸=torso(0,0,-3),머리=(0,0,-2),**({} if m.get('머리위') else dict(aR=(0,0,8),aL=(0,0,-6)))); f(12,온몸=(1,0,-3*s),몸=torso(0,0,3),머리=(0,0,2),**({} if m.get('머리위') else dict(aR=(0,0,-6),aL=(0,0,8)))); f(16,온몸=(0,0,2)); f(24,온몸=(0,0,-1),몸=torso(0,6)); f(22,몸=torso(0,-6))
    elif job=='끄덕': f(24,머리=(3,-12*g,0)); f(7,머리=(10,0,0)); f(7,머리=(1,0,0)); f(7,머리=(9,0,0)); f(26,머리=(-3,16*g,4),몸=torso(-3)); f(24,몸=torso(1,0,3))
    elif job=='짐': f(14,몸=torso(4,0,3),머리=(-2,0,-3)); f(14,몸=torso(1,0,-3),머리=(0,0,3)); f(8,몸=torso(-4),머리=(3,0,0)); f(24,머리=(-2,20*g,0)); f(24,머리=(0,-22*g,0),몸=torso(2))
    elif job=='하늘': f(30,몸=torso(-2,8)); f(34,몸=torso(1,-8)); f(26,몸=torso(-3,0,3)); 
    elif job=='폴짝':
        for q in range(2): f(4,온몸=(0,0,0,4.5),aR=(-30,0,0),aL=(30,0,0)); f(4,aR=(24,0,0),aL=(-24,0,0)); f(4,온몸=(0,0,0,4.5),aR=(20,0,0),aL=(-20,0,0)); f(4)
        f(20,몸=torso(4),머리=(-6,20*g,0)); f(18,머리=(-4,-22*g,0))
    elif job=='줍기': f(14,몸=torso(13),머리=(6,0,0),aL=(-22,0,0)); f(8,몸=torso(15),aL=(-30,0,-8),머리=(8,-6,0)); f(8,몸=torso(13),aL=(-22,0,8)); f(16,몸=torso(0),aL=(-34,-10,0),머리=(4,6,0)); f(26,몸=torso(-3),머리=(-6,18*g,4)); f(14)
    elif job=='만지기': f(10,aL=(-14,-8,0),몸=torso(6),머리=(6,0,0)); f(8,aL=(-6,4,0),aR=(-6,0,4)); f(8,aL=(-16,-6,4),aR=(4,0,-3),머리=(8,0,5)); f(24,몸=torso(1),머리=(2,0,-6)); f(22,머리=(-8,-20*g,0),몸=torso(-3))
    if job=='둘러봄' and R and not hold2: job=['살핌','내밂','흔들'][int(r.integers(3))]
    elif job=='둘러봄': job=['둘러봄','갸웃'][int(r.integers(2))] if hold2 or two or po in('안기','기댐','합장','짐지기') else ['둘러봄','기지개','발끝','으쓱','갸웃'][int(r.integers(5))]
    if job=='살핌': f(16,aR=(-24,-10,0),머리=(8,-12,0)); f(20,aR=(-26,-10,8),머리=(9,-12,5)); f(18,aR=(-24,-10,-8),머리=(8,-12,-5)); f(14,aR=(0,0,0),머리=(-3,0,0)); f(30,머리=(-2,20*g,2),몸=torso(0,6)); f(26,머리=(2,-10*g,0))
    if job=='내밂': f(12,aR=(-20,8,0),몸=torso(5,6),머리=(-3,10,0)); f(22,aR=(-22,12,0),몸=torso(6,8),머리=(-2,14,5)); f(14,aR=(0,0,0)); f(24,머리=(0,-20*g,0)); f(12,aR=(-16,-10,0),몸=torso(4,-6),머리=(-3,-10,0)); f(20,aR=(-18,-12,0),머리=(-2,-14,-5)); f(18)
    if job=='흔들': f(10,몸=torso(0,0,4),aR=(-8,0,6),머리=(0,0,-6)); f(10,몸=torso(0,0,-4),aR=(4,0,-4),머리=(0,0,6)); f(10,몸=torso(0,0,4),aR=(-8,0,6),머리=(-2,0,-6)); f(10,몸=torso(0,0,-3),머리=(0,0,5)); f(28,머리=(-3,18*g,0)); f(22,머리=(4,-8*g,3),aR=(-10,0,0))
    if job=='기지개': f(16,aL=(-120,0,20),aR=(-120,0,20),몸=torso(-7),머리=(-12,0,0)); f(12,aL=(-134,0,26),aR=(-134,0,26),몸=torso(-9,0,3),머리=(-14,0,4),온몸=(0,0,0,.6)); f(12,머리=(3,0,0)); f(30,머리=(0,-20*g,0)); f(28,머리=(2,16*g,0),몸=torso(0,5)); f(26)
    if job=='발끝': f(8,온몸=(0,0,0,1.3),머리=(-8,-10*g,0)); f(16,온몸=(0,0,0,1.4),머리=(-8,16*g,0)); f(6); f(24,머리=(4,6*g,4)); f(8,온몸=(0,0,0,1.2),머리=(-6,20*g,0)); f(8); f(26,몸=torso(1,-6),머리=(0,-14*g,0))
    if job=='으쓱': f(8,aL=(-10,0,14),aR=(-10,0,14),몸=torso(-2),머리=(0,0,8)); f(10,aL=(-12,0,16),aR=(-12,0,16),머리=(3,0,9)); f(10,머리=(5,0,0)); f(28,머리=(0,20*g,0)); f(24,몸=torso(2,-6,0),머리=(3,-10*g,-3)); f(20)
    if job=='갸웃': f(18,머리=(3,-6*g,10)); f(20,머리=(2,8*g,-9),몸=torso(0,4)); f(7,머리=(9,0,0)); f(7,머리=(0,0,0)); f(26,몸=torso(0,-8,2),머리=(-4,-16*g,0)); f(22)
    if job=='둘러봄' or not W: f(30,머리=(0,-20*g,0),몸=torso(0,-4)); f(26,머리=(3,-14*g,3)); f(28,머리=(-3,18*g,0),몸=torso(1,5,2)); f(20,머리=(5,6*g,-4),aL=(-6,0,3) if not hold2 else (0,0,0)); f(26,몸=torso(-2,0,-2))
    if '코' in J: W[:]=[]; f(26,코=(-8,0,9),머리=(2,8,0)); f(24,코=(6,0,-10),머리=(0,-3,2)); f(20,코=(-34,0,4),머리=(-6,-8,0)); f(18,코=(-40,0,-4)); f(26,코=(8,0,6),머리=(4,4,-2)); f(24,코=(0,0,-8))
    if job=='탈것':   # 37-13 말·엘크: 풀 뜯기, 귀 기울여 둘러보기, 고개 털기, 꼬리 치기
        W[:]=[]; q=lambda i:(0,0,(16,-14,8,-18,4)[i%5]); f(18,머리=(40,0,0),꼬리=q(0)); f(8,머리=(47,4*g,0),꼬리=q(1)); f(8,머리=(42,-3*g,0),꼬리=q(2)); f(8,머리=(47,-6*g,0),꼬리=q(3)); f(9,머리=(42,0,0),꼬리=q(4)); f(18,머리=(-3,0,0),꼬리=q(0)); f(26,머리=(-2,22*g,0),꼬리=q(1)); f(24,머리=(2,-18*g,3),꼬리=q(2)); f(4,머리=(6,0,9),꼬리=q(3)); f(4,머리=(6,0,-9),꼬리=q(4)); f(5,머리=(4,0,6),꼬리=q(1)); f(30,머리=(0,0,0),꼬리=q(2))
    elif '꼬리' in J: W=[(t,{**k,'꼬리':(0,[-14,10,-4,16][i%4],0)}) for i,(t,k) in enumerate(W)]
    if 'aL' in J and '머리' not in J: W[:]=[]; [ (f(8,aL=(-16,0,10),aR=(0,14,0)),f(8,aL=(4,0,-6),aR=(0,-12,0))) for _ in range(2)]; f(26,aL=(-24,10,0),온몸=(0,8,0)); f(24,온몸=(0,-8,0),aR=(-10,0,0)); f(16)
    one=not hold2 and po not in('팔짱',); fl=1.4 if m.get('뜸') else 0; nk='온몸' if '몸' not in J else '몸'
    def dress(L,br=.3):   # 숨쉬기와 떠 있는 흔들림을 더함, 없는 부품은 뺌
        O=[]
        for i,(t,k) in enumerate(L):
            k={a:tuple(v)+(0,)*(4-len(v)) for a,v in k.items() if a in J or a=='온몸'}; v=k.get('몸',(0,0,0,0)); k['몸']=(*v[:3],v[3]+br*(i%2)); 
            if fl: v=k.get('온몸',(0,0,0,0)); k['온몸']=(*v[:3],v[3]+fl*(1 if i%2 else -1))
            if '몸' not in J: k.pop('몸')
            O.append((t,k))
        return O
    x=6 if one else 0; Q=[(26,dict(머리=(1,0,2*g),aL=(-x/2,0,2) if one else (0,0,0))),(26,dict(몸=torso(1.5),머리=(-1,0,-2*g)))]
    if '코' in J: Q=[(24,dict(코=(-10,0,6))),(24,dict(코=(6,0,-6)))]
    free='aL' if one and not L and po not in('긁적','높이들기','학') else None; K=[]
    for i,(h,a) in enumerate((((-7,0,4*g),(-36,-10,6)),((7,0,0),(-20,0,14)),((-4,8*g,-3),(-44,6,0)),((8,-4*g,0),(-14,0,4)))): K.append((8,dict(머리=h,몸=torso(2-i,2*(-1)**i),**({free:a} if free and free in J else dict(aR=(0,0,0))),**({'코':(-30+12*i,0,6*(-1)**i)} if '코' in J else {}),**({'온몸':(0,0,0,1.2*(i%2)),'aR':(-12*(i%2),0,0)} if '머리' not in J else {}))))
    def low(fr): S=solve(b,fr); return min((S[q['p']][0]+S[q['p']][1]@(q['t']-b.J[q['p']]['p']))[1]-abs(S[q['p']][1]@q['R'])[1]@q['h'] for q in b.L)
    def tame(L):   # 땅 밑으로 꺼지는 동작은 줄임
        O=[]
        for t,k in L:
            for _ in range(7):
                if low(k)>-1.2: break
                k={a:tuple(x*.72 if i<3 else x for i,x in enumerate(v)) for a,v in k.items()}
            O.append((t,k))
        return O
    return dict(일=tame(dress(W)),쉼=tame(dress(Q)),말=tame(dress(K,.2)),무엇=job)
if __name__=='__main__':   # 검사: 부품으로 나눠 다시 맞춘 것이 원래 몸과 같은지, 움직일 때 땅 밑으로 꺼지거나 크게 벌어지는지
    from 전원 import E; import collections,sys; n=collections.Counter(); np_=0; worst=0; low=[]
    for k,(u,nm,f,kw,sc) in E.items():
        b=merge(f(**kw),0); O,A=models(b,k); C=clips(b,len(k)*31); n[C['무엇']]+=1; np_+=len(O); S=solve(b,{})
        for p,(M,sz,J) in O.items(): worst=max(worst,abs(S[p][0]-b.J[p]['p']).max() if p in S and p not in('밑','돌') else 0)
        assert set(O)<=set(b.J)|{'밑','돌'},(k,set(O)-set(b.J))
        for c in '일쉼말':
            for t,fr in C[c]:
                S=solve(b,fr); y=min((S[q['p']][0]+S[q['p']][1]@(q['t']-b.J[q['p']]['p']))[1]-abs(S[q['p']][1]@q['R'])[1]@q['h'] for q in b.L)
                if y<-1.6: low.append((k,nm,c,C['무엇'],round(float(y),1)))
    print('사람',len(E),'부품',np_,'동작 갈래',dict(n)); print('땅 밑으로 꺼짐',len(set(q[0] for q in low)),sorted({q[0]:q for q in sorted(low,key=lambda q:-q[-1])}.values(),key=lambda q:q[-1])[:40])
