"""던2 은빛 고목의 사냥터: 꾸벅할배나무 남쪽, 속으로 들어가는 큰 틈을 그대로 입구로. 껍질이 잿빛으로 바래고 썩은 줄이 번진 병든 고목, 입구를 조이는 마른 뿌리, 거미줄과 고치"""
from 틀 import *
O=(985,-14,2846); A=rdw(985,1065,2846,2926,-14,34); V=A.copy(); l=L_(V,O,1022,-6,2887,'south'); r=np.random.default_rng(22)
S1,S2='stripped_pale_oak_wood','pale_oak_wood'; so0=(TT['air']|TT['plant'])[A]; n0=names(A)
yy,zz,xx=np.indices(V.shape); U=xx+O[0]-1022; Hh=yy+O[1]+6; Vv=2887-(zz+O[2])
# 지나는 자리(비워 둘 곳): 틈 가운데 폭 8, 높이 10
길=lambda u,h,v: h>=0 and ((abs(u-.3)<=4.1 and h<=6) or np.hypot((u-.3)/4.3,(h-5.4)/4.8)<1)
# 1. 껍질: 입구 둘레부터 잿빛으로 바래고 멀어질수록 본래 껍질로 돌아감
face=np.zeros(V.shape,bool)
for ax in(0,1,2):
    for s in(1,-1): face|=np.roll(so0,s,ax)
wd=np.isin(n0,['dark_oak_wood','oak_wood','dark_oak_log','oak_log'])&face; wd[[0,-1]]=False; wd[:,[0,-1]]=False; wd[:,:,[0,-1]]=False
rn=lambda sg,seed:(lambda a:(a-a.mean())/a.std())(ND.gaussian_filter(np.random.default_rng(seed).standard_normal(V.shape),sg))
큰=rn((6,3.4,3.4),1); 결=rn((6,1.0,1.0),2); 줄=rn((5.5,1.5,1.5),3); 점=rn((2.5,.8,.8),4)
D=np.sqrt((U/1.15)**2+((Hh-6)*.95)**2+np.where(Vv>0,Vv*.9,Vv*.7)**2); 병=1.55-D/9.5+.62*큰+.15*점          # 1 이상=가장 심함
m=wd&(병>.05); V[m]=io.REG.get(S2,axis='y'); m1=wd&(병>.5)&(결>1.75); V[m1]=io.REG.get(S1,axis='y')
썩=wd&(병>.45)&(abs(줄)<.07); V[썩]=io.REG.get('black_terracotta')
for y,z,x in np.argwhere(np.isin(n0,['cyan_stained_glass','sea_lantern'])&(D<17)):   # 빛줄기가 꺼져 감: 위쪽 몇 칸만 남음
    if not(Hh[y,z,x]>=8 and r.random()<.75): V[y,z,x]=io.REG.get('cyan_terracotta' if r.random()<.35 else 'gray_terracotta')
# 2. 입구를 조이는 마른 뿌리
def 뿌리(P,a,b,seed,m1=S2,m2=S1,over=False):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); T=np.linspace(0,len(P)-1,len(P)*26); C_=CubicSpline(range(len(P)),P)(T); w=noise((len(T),3),(8,0),seed); q0=np.random.default_rng(seed)
    for i,c in enumerate(C_):
        R=a+(b-a)*i/len(T); c=c+w[i]*.28; k=int(np.ceil(R)); d=C_[min(i+1,len(C_)-1)]-C_[max(i-1,0)]; ax='uhv'[int(np.argmax(abs(d)))]
        for e in np.ndindex(2*k+1,2*k+1,2*k+1):
            q=np.round(c+np.array(e)-k).astype(int); e=np.array(e)
            if (np.linalg.norm(q-c)<=R+.1 or (e==np.array([k,k,k])).all()) and not 길(*q) and q[1]>=-1 and l.soft(*q):
                g=(q-c)@np.array([-.25*np.sign(c[0]),.75,-.6])+.3*np.sin(i/9+seed); (l.s_(*q,m2,axis=ax) if g>.95*R else l.s_(*q,m1,axis=ax) if g<-.55*R else l.s_(*q,'dead_horn_coral_block' if g>.25*R else 'dead_tube_coral_block'))
뿌리([(-9.5,13,1),(-7.6,10.2,-1.6),(-6.2,6.2,-2.2),(-5.9,2.8,-2.4),(-7.2,.6,-4.6),(-9.6,-.6,-8)],1.35,.55,11)
뿌리([(-5.5,15.5,1),(-5.8,11.5,-.6),(-5.4,7.6,-.4),(-5.3,3.8,-.6),(-5.6,.6,-1.2)],1.0,.8,12)
뿌리([(-11.5,8.5,-.5),(-10,5.4,-3.2),(-9.6,2.6,-5),(-11.2,.2,-8.2),(-14.2,-.8,-10.6)],1.1,.45,13)
뿌리([(13.5,13.5,1),(10.6,11.2,-2),(8,7.6,-3.2),(7,3.8,-3.2),(7.6,1,-5),(6.8,-1,-9.5)],1.45,.5,14)
뿌리([(8,14.5,1),(7,11.2,-1),(6,7.8,-1),(5.7,4,-1.1),(5.8,.5,-1.6)],1.05,.8,15)
뿌리([(15.5,8,-1),(13,5.6,-4),(11.8,2.8,-5.8),(13,.2,-9),(16.2,-.9,-11.8)],1.15,.45,16)
뿌리([(-8.5,11.4,-1),(-4.2,13.2,-2),(0,12.2,-2.2),(4.6,13.4,-1.8),(9.8,12,-1.4)],1.05,.95,17)                         # 위를 가로지르는 뿌리
뿌리([(-6.2,9.8,-1.6),(-2.6,11.6,-1),(1.6,11.0,-.8),(6.2,10.2,-1.8)],.7,.65,18)
뿌리([(-6,13.2,0),(-6.6,13.8,-3),(-6.2,13.2,-6),(-7.4,13.9,-9)],1.0,.7,21)                                      # 앞으로 뻗은 죽은 가지(고치가 매달림)
뿌리([(-6.4,13.6,-4),(-9,14.4,-5.6),(-11.4,13.8,-7.4)],.9,.7,23)
뿌리([(7.5,13.4,0),(8.2,14.4,-3),(7.6,14.0,-6.4),(9.4,14.8,-9.6)],1.05,.7,22)
뿌리([(8,14.3,-4),(10.8,15.2,-5.4),(13,14.6,-7.6)],.9,.7,24)
# 3. 거미줄: 뿌리 사이 방사 거미줄, 구석, 늘어진 실
웹=io.REG.get('cobweb')
def 실(a,b,sag=0.):
    a,b=np.array(a,float),np.array(b,float); n_=int(np.linalg.norm(b-a)*2)+1
    for t in np.linspace(0,1,n_):
        q=np.round(a+(b-a)*t-[0,sag*4*t*(1-t),0]).astype(int)
        if l.soft(*q) and not 길(*q): V[l.idx(*q)]=웹
def 거미줄(c,ex,ey,R,rings,ns=8,seed=0):
    """가운데 c, 펼친 두 방향 ex·ey. 살은 벽에 닿을 때까지"""
    c,ex,ey=(np.array(q,float) for q in(c,ex,ey)); L_e=[]
    for k in range(ns):
        a=2*np.pi*k/ns+.2; d=ex*np.cos(a)+ey*np.sin(a); t=0; 
        while t<R and (l.soft(*np.round(c+d*t).astype(int))): t+=.5
        L_e.append((d,t)); 실(c,c+d*t)
    for f in rings:
        for k in range(ns):
            (d0,t0),(d1,t1)=L_e[k],L_e[(k+1)%ns]; 실(c+d0*min(t0,f),c+d1*min(t1,f),.0)
거미줄((9.4,10.6,-4.6),(.6,0,-.8),(0,1,0),4.6,(2.6,),6)
거미줄((-8.2,9.8,-4.4),(.6,0,.8),(0,1,0),4.2,(2.4,),6)
for u in range(-12,16):                                      # 구석마다 뭉친 거미줄: 벽 두 면 넘게 닿는 빈칸
    for h in range(0,16):
        for v in range(-9,9):
            if not l.soft(u,h,v) or 길(u,h,v): continue
            t=sum(not l.soft(u+a,h+b,v+c) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,0,1),(0,0,-1)))
            if t>=2 and l.g(u,h,v)!='cobweb' and r.random()<(.30 if h>=6 else .10)*(1 if v>-7 else .4): V[l.idx(u,h,v)]=웹
for a,b,s in(((-4.5,11,-2),(5.2,9.8,-2),1.0),((-5,9.6,-1.4),(0,11.4,-1.4),.3),((5.5,8.8,-2.4),(1.0,11.4,-2),.4),((-5,8.6,2),(5,9.6,2),-.6),((-5,9.8,5),(5,9.0,5),.0)): 실(a,b,s)
def 고치(u,v,top,ln,rad,mat=('white_wool','bone_block')):
    """실에 매달린 고치"""
    h=top
    while h>0 and l.soft(u,h+1,v) and h<20: h+=1
    if l.soft(u,h+1,v): return print('매달 곳 없음',u,v)
    lo=top-ln; mid=(top+lo)/2
    for y in range(h,top,-1): V[l.idx(u,y,v)]=io.REG.get('white_wool') if y>top+0 and 0 else io.REG.get('iron_chain',axis='y',waterlogged='false')
    for du in range(-2,3):
        for dv in range(-2,3):
            for y in range(lo,top+1):
                e=np.hypot(du,dv)/rad; f=abs(y-mid)/(ln/2+.4)
                if e*e+f*f<=1 and l.soft(u+du,y,v+dv) and not 길(u+du,y,v+dv): l.s_(u+du,y,v+dv,'white_wool' if r.random()<.3 else 'light_gray_wool')
                elif e*e+f*f<=1.7 and l.soft(u+du,y,v+dv) and not 길(u+du,y,v+dv) and r.random()<.16: V[l.idx(u+du,y,v+dv)]=웹
고치(-6,-6,9,6,1.3); 고치(-11,-7,11,4,1.05); 고치(8,-6,9,6,1.3); 고치(12,-7,12,4,1.05); 고치(-1,-3,11,1,1.1) if 0 else None
# 4. 선반 버섯과 굳은 진물
for u0,h0,v0 in((-8,3,-4),(-12,6,-1),(14,7,-3)):
    P=[(u0+a,h0+b,v0+c) for a in range(-3,4) for b in range(-2,3) for c in range(-3,4)]; P=[p for p in P if l.soft(*p) and not 길(*p) and not l.soft(p[0],p[1],p[2]+1) and l.soft(p[0],p[1]+1,p[2])]
    if not P: continue
    p=min(P,key=lambda q:sum((np.array(q)-(u0,h0,v0))**2)); 
    for a in range(-2,3):
        for c in range(0,2):
            q=(p[0]+a,p[1],p[2]-c)
            if a*a+c*c*3<=4 and l.soft(*q) and not 길(*q): l.s_(*q,'brown_mushroom_block',**{k:'true' for k in('up','north','south','east','west')},down='false')
진=[(u,h,v) for u in range(-14,18) for h in range(5,15) for v in range(-6,1) if (g:=l.g(u,h,v)) in(S1,S2) and l.soft(u,h,v-1) and not l.soft(u,h-1,v)]
for i in r.permutation(len(진))[:7]:
    u,h,v=진[i]
    for k in range(int(r.integers(2,5))):
        if l.g(u,h-k,v) in(S1,S2,'black_terracotta') and l.soft(u,h-k,v-1): l.s_(u,h-k,v,'brown_terracotta')
        else: break
# 5. 늘어진 마른 이끼
for u in range(-13,17):
    for v in range(-8,8):
        for h in range(16,5,-1):
            if l.soft(u,h,v) and l.g(u,h+1,v) in(S1,S2,'dark_oak_wood','dead_tube_coral_block','dead_horn_coral_block') and l.g(u,h,v) in('air','cave_air') and r.random()<.2:
                n_=int(r.integers(1,4)); k=0
                while k<n_ and l.g(u,h-k,v) in('air','cave_air') and h-k>=3 and not 길(u,h-k,v): k+=1
                for j in range(k): l.s_(u,h-j,v,'pale_hanging_moss',tip=str(j==k-1).lower())
# 6. 앞마당: 풀이 죽고 옅은 이끼가 번짐
nz=noise((70,90),2.6,7); nt=noise((70,90),.9,8)
for u in range(-24,30):
    for v in range(-30,8):
        h=ground(l,u,v,5,-6); 
        if h<=-6: continue
        n=l.g(u,h,v); d=np.hypot(u*.9,(v+3)); q=1.25-d/15+.45*nz[v+35,u+40]
        if q<.15: continue
        if n in('grass_block','podzol','dirt','coarse_dirt','moss_block'): 
            l.s_(u,h,v,*(('pale_moss_block',) if nt[v+35,u+40]>.35 else ('coarse_dirt',) if nt[v+35,u+40]>-.5 else ('rooted_dirt',))) if q>.45 or nt[v+35,u+40]>0 else l.s_(u,h,v,'podzol',snowy='false')
        elif n in('stone_bricks','mossy_cobblestone','dark_oak_planks','mossy_stone_bricks') and q>.35 and nt[v+35,u+40]>.75: l.s_(u,h,v,'pale_moss_block')
        elif n in('stone_bricks',) and q>.3 and nt[v+35,u+40]<-.9: l.s_(u,h,v,'cracked_stone_bricks')
        g=l.g(u,h+1,v)
        if TT['plant'][int(V[l.idx(u,h+1,v)])] and g!='cobweb': 
            if l.g(u,h+2,v)==g and l.soft(u,h+2,v): l.s_(u,h+2,v,'air')
            l.s_(u,h+1,v,'air'); g='air'
        if g in('air','cave_air') and l.g(u,h,v) in('pale_moss_block','coarse_dirt','podzol') and not(abs(u)<=4):
            p=r.random()
            if p<.10 and l.g(u,h,v)=='pale_moss_block': l.s_(u,h+1,v,'pale_moss_carpet',bottom='true',north='none',south='none',east='none',west='none')
            elif p<.14 and l.g(u,h,v)!='coarse_dirt': l.s_(u,h+1,v,'closed_eyeblossom')
            elif p<.17 and l.g(u,h,v)=='podzol': l.s_(u,h+1,v,'brown_mushroom')
            elif p<.20 and q>.4: l.s_(u,h+1,v,'cobweb')
# 뼈: 거미가 먹고 남긴 것
for u,v,a in((-8,-9,'u'),(-7,-9,'u'),(-9,-10,'v'),(11,-10,'u'),(12,-11,'v'),(12,-9,'h')):
    h=ground(l,u,v,5,-6)
    if h>-6 and l.soft(u,h+1,v): l.s_(u,h+1,v,'bone_block',axis=a)
# 7. 등: 푸른 불 둘만 희미하게
for u in(-5,6):
    for v in(3,):
        h=next((h for h in range(5,12) if l.soft(u-int(np.sign(u)),h,v) and not l.soft(u-int(np.sign(u)),h+1,v)),None)
        if h: l.lamp(u-int(np.sign(u)),h,v,True,'soul_lantern')
L_s=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,_=ND.label(L_s); c_=np.bincount(lb.ravel()); c_[0]=0; big=c_.argmax()
for q in np.argwhere(L_s&(lb!=big)&(V!=A)): V[tuple(q)]=A[tuple(q)]            # 이어지지 않은 가지 조각
PO=None; POT=l.w(0,0,3)
if __name__=='__main__': 던마무리(l,V,A,O,'던2','병든고목입구',[('시안 · 멀리서',눈(l,1,2.6,-27),눈(l,0,5.5,0),76),('시안 · 정면',눈(l,0,2,-15),눈(l,0,6,0),88),('시안 · 비스듬히',눈(l,-13,2.2,-14),눈(l,1,5.5,0),84),('시안 · 오른쪽 가까이',눈(l,1,1.8,-14),눈(l,9,8.5,-3),80),('시안 · 안에서 밖으로',눈(l,-1,1.7,11),눈(l,0,5.5,-3),88)],False,PO)
