"""화산 둘레 세 곳 시안(정본 읽기만): 불탄숲(새싹 돋는 자리)·묻힌집(굳은 용암에 반쯤 묻힌 농가)·돌기둥(육각 돌기둥 벼랑과 못). python 화산셋.py <이름…>"""
import 들도구 as D; from 들도구 import *
def 잡(r,L): return L[int(r.integers(len(L)))]
a1,a2,a3=결(301,2.2),결(302,5),결(303,9)
def 화재질(x,y,z,땅):
    a,b=a1[(z+y*3)%300,(x+y)%300],a2[z%300,x%300]
    return 'blackstone' if a>.34 else 'tuff' if a<-.42 else 'basalt' if b>.1 else 'smooth_basalt'
D.재질=화재질
def 재(x,z,도=1.):
    """재 덮인 땅: 응회암·자갈·거친 흙"""
    if P.g(x,h(x,z),z)!='grass_block' or D.LOCK[z-P.O[2],x-P.O[0]]: return
    u=a1[z%300,x%300]; P.put(x,h(x,z),z,'tuff' if u>.05 else 'gravel' if u<-.3 else 'coarse_dirt'); q=P.ix(x,h(x,z)+1,z)
    if P.soft[q] and P.g(x,h(x,z)+1,z)!='air': P.put(x,h(x,z)+1,z,'air'); P.g(x,h(x,z)+2,z) in('tall_grass','large_fern','tall_dry_grass') and P.put(x,h(x,z)+2,z,'air')
def 이끼(x,z,n=None):
    if P.g(x,h(x,z),z) not in('grass_block','tuff','gravel','coarse_dirt','dirt') or D.LOCK[z-P.O[2],x-P.O[0]]: return
    y=h(x,z); P.put(x,y,z,'moss_block'); P.soft[P.ix(x,y+2,z)] and P.g(x,y+2,z)!='air' and P.put(x,y+2,z,'air'); P.put(x,y+1,z,n or 'air'); lock(x,z)
def 누운(x,z,도,L,목='dark_oak'):
    t=math.radians(도); dx,dz=math.cos(t),math.sin(t); ax='x' if abs(dx)>abs(dz) else 'z'; C=list(dict.fromkeys((round(x+dx*i),round(z+dz*i)) for i in range(L))); y0=max(int(np.median([h(*c) for c in C]))+1,-60)
    for i,(a,b) in enumerate(C):
        y=max(y0,h(a,b)+1) if h(a,b)+1>=y0-1 else y0; [P.put(a,e,b,'dirt') for e in range(h(a,b)+1,y)] if y-h(a,b)<=2 else None; P.put(a,y,b,목+'_log',axis=ax); R.random()<.3 and P.put(a,y+1,b,'moss_carpet'); lock(a,b)
def 불탄숲():
    global P,R
    P=D.P=열기(1552,1420,5410,-45,60); R=D.R; print('비탈',비탈()); cx,cz=1556,1424; 못=(1559,1428)
    DT=dict(큰=['t014','t017','t049'],중=['t013','t015','t050','t051','t052','t045','t240'],작=['t046','t047','t058','t048','t060']); 놓=[]
    길=lambda x,z: abs((x-1560)*.67-(z-1424)*.74)<7 and x<1556   # 북서쪽 산을 보는 틈
    for t,수,틈,lo in(('큰',5,17,13),('중',13,9,10),('작',16,6,9)):
        c=tr=0
        while c<수 and tr<6000:
            tr+=1; x,z=int(R.integers(1492,1616)),int(R.integers(1364,1482)); r=math.hypot((x-cx)/1.15,z-cz)
            if r<lo or r>54 or 길(x,z) or any(math.hypot(x-a,z-b)<max(틈,s) for a,b,s in 놓) or P.art[z-P.O[2]-3:z-P.O[2]+4,x-P.O[0]-3:x-P.O[0]+4].any() or R.random()<(r-25)/45: continue
            나무(잡(R,DT[t]),x,z,int(R.integers(4)),목='dark_oak'); 놓.append((x,z,틈)); c+=1
        print(t,c)
    D.잎.clear()
    for x,z,d,L in((1541,1432,200,9),(1569,1409,60,11),(1577,1436,150,8),(1548,1447,15,10),(1532,1408,110,7),(1590,1420,95,9)): 누운(x,z,d,L)
    for a in((1538,1419,4.5,3.4,3,60,15,.4,61),(1543,1414,2.4,2,1.9,20,12,.35,62),(1574,1445,3.6,2.8,2.6,130,13,.4,63),(1583,1405,2.8,2.4,2.1,80,12,.35,64),(1521,1438,2.2,1.8,1.7,40,12,.35,65)): 바위(*a[:8],seed=a[8],이끼=.15)
    # 재 덮인 바닥(나무 둘레가 짙고 가장자리는 흩어짐)
    for z in range(1355,1490):
        for x in range(1484,1624):
            r=math.hypot((x-cx)/1.15,z-cz); s=min(math.hypot(x-a,z-b)-g*.35 for a,b,g in 놓); v=a2[z%300,x%300]+.5*a1[z%300,x%300]
            if r<62 and v>-.16+max(0,r-26)/42+(s>4)*.14-(s<2.5)*.4: 재(x,z)
    # 가운데 빗물 웅덩이와 새싹
    lv=min(h(못[0]+a,못[1]+b) for a in range(-5,6) for b in range(-5,6)); W=set()
    for a in range(-5,6):
        for b in range(-4,5):
            if math.hypot(a/1.35,b)<2.9+a1[b%300,a%300]*1.3: W.add((못[0]+a,못[1]+b))
    for x,z in W:
        g=h(x,z); [P.put(x,y,z,'air') for y in range(lv+1,g+3)]; P.put(x,lv,z,'water'); [P.put(x,y,z,'mud' if (x+z)%3 else 'gravel') for y in(lv-1,)]; seth(x,z,lv-1); lock(x,z); P.wet[z-P.O[2],x-P.O[0]]=1
    나무('t071',1552,1431,1,꽃=.001); 나무('t078',1567,1421,2,꽃=.001)
    for y,z,x in np.argwhere((P.V!=P.A)&np.isin(P.V,[bid('oak_leaves')]+[i for i,n in enumerate(io.REG.names) if n=='oak_leaves'])): P.V[y,z,x]=bid('flowering_azalea_leaves' if R.random()<.28 else 'azalea_leaves',dict(persistent='true',distance='7'))
    풀=['fern','short_grass','azalea','flowering_azalea','allium','poppy','oxeye_daisy','moss_carpet']; G=결(311,3)
    for z in range(cz-24,cz+25):
        for x in range(cx-26,cx+27):
            s=min(math.hypot(x-a,z-b) for a,b in W); v=G[z%300,x%300]
            if s<1.5 or s<11 and v>.02+s*.045: u=R.random(); 이끼(x,z,'fern' if u<.1 else 'azalea' if u<.15 else 'flowering_azalea' if u<.19 else 'moss_carpet' if u<.3 else 'allium' if u<.3+.12*(v>.35) else 'poppy' if u>.94 else None)
    for x,z,g in 놓:   # 검은 밑동마다 조금씩 돋은 풀
        if R.random()<.45:
            for _ in range(int(R.integers(2,6))): a,b=x+int(R.integers(-3,4)),z+int(R.integers(-3,4)); 이끼(a,b,'fern' if R.random()<.5 else 'moss_carpet' if R.random()<.4 else None)
    검=[i for i,n in enumerate(io.REG.names) if n in('dark_oak_log','dark_oak_wood')]
    for y,z,x in np.argwhere((P.V!=P.A)&np.isin(P.V,검)):
        up=y+P.O[1]-h(x+P.O[0],z+P.O[2]); v=a1[(z+y)%300,(x+y*2)%300]
        if v>-.45+max(0,up-2)*.13 and (up<=1 or not TT['air'][P.V[y-1,z,x]] and not TT['plant'][P.V[y-1,z,x]]): P.V[y,z,x]=bid('black_terracotta' if v>-.05 else 'gray_terracotta')
    D.발치.clear(); 풀밭([('allium',1.9,.16,(-20,9))],풀=('short_grass','large_fern'),빽=.35,반=75); 끝('불탄숲','새싹 돋는 불탄 숲')
def 묻힌집():
    global P,R
    P=D.P=열기(696,1602,5420,-45,60); R=D.R; print('비탈',비탈())
    N=[(622,1586,5,1.2),(636,1589,7,2.),(652,1590,9,2.5),(670,1586,10,3.),(688,1590,13,3.6),(701,1597,14,4.3),(706,1601,14,4.6),(690,1610,9,3.2),(684,1618,7,2.5),(698,1580,9,3.),(707,1573,6,2.2)]; 길=[N[:7],[N[5],N[7],N[8]],[N[4],N[9],N[10]]]; S=[]
    for q in 길:
        for a,b in zip(q,q[1:]): m=int(math.hypot(a[0]-b[0],a[1]-b[1])); S+=[tuple(a[k]+(b[k]-a[k])*t/m for k in range(4)) for t in range(m+1)]
    S=np.array(S); pts=np.array([(i*5.2+R.uniform(-1.9,1.9),k*5.2+R.uniform(-1.9,1.9)) for i in range(115,145) for k in range(298,316)]); T={}; e1=결(321,5)
    for z in range(1560,1632):
        for x in range(612,726):
            if P.wet[z-P.O[2],x-P.O[0]] or any(P.wet[z+b-P.O[2],x+a-P.O[0]] for a,b in((1,0),(-1,0),(0,1),(0,-1))): continue
            d=np.hypot(S[:,0]-x,S[:,1]-z)/(S[:,2]*(1+.35*e1[z%300,x%300])); k=d.argmin(); 
            if d[k]>=1: continue
            hh=S[k,3]*math.sqrt(1-d[k]**2)+.45*math.sin(math.hypot(x-S[k,0]+9,z-S[k,1])*1.5)*(1-d[k]); dd=np.sort(np.hypot(pts[:,0]-x,pts[:,1]-z)); 틈=dd[1]-dd[0]<.75 and hh>1.6
            T[x,z]=(max(1,int(round(hh)))-틈,틈)
    g0={k:h(*k) for k in T}; gm=ND.gaussian_filter(P.h.astype(float),4)
    for (x,z),(t,틈) in T.items():
        g=g0[x,z]; top=int(round(gm[z-P.O[2],x-P.O[0]]))+P.O[1]+t; top=max(top,g)
        for y in range(g,top+1): u=화재질(x,y,z,g); P.put(x,y,z,'blackstone' if 틈 else u,**(dict(axis=잡(R,'xz')) if u=='basalt' and not 틈 else {}))
        [P.put(x,y,z,'air') for y in range(top+1,top+3) if P.g(x,y,z)!='air' and P.soft[P.ix(x,y,z)]]; seth(x,z,top)
        if 틈 and a2[z%300,x%300]>.02 and R.random()<.55: P.put(x,top,z,'moss_block'); R.random()<.5 and P.put(x,top+1,z,'fern' if R.random()<.7 else 'azalea')
        lock(x,z)
    # 농가: 동쪽은 서 있고 서쪽은 용암에 묻힘
    x0,x1,z0,z1=714,725,1597,1605; Y=int(np.median([g0.get((x,z),h(x,z)) for x in range(719,x1+1) for z in range(z0,z1+1)])); zm=(z0+z1)//2
    벽=lambda x=0,y=0,z=0:(lambda v:'tuff_bricks' if v>.38 else 'deepslate_bricks' if v<-.5 else 'cobbled_deepslate')(a1[(z+y*2)%300,(x+y)%300]); 용=lambda x,z:T.get((x,z),(0,0))[0]>0
    for x in range(x0-1,x1+2):
        for z in range(z0-1,z1+2):
            안=x0<=x<=x1 and z0<=z<=z1; 
            if not 용(x,z):
                if h(x,z)!=Y: 땅바꿈(x,z,Y)
                [P.put(x,y,z,'air') for y in range(Y+1,Y+11) if P.g(x,y,z)!='air']
                if 안: P.put(x,Y,z,잡(R,['spruce_planks','spruce_planks','dark_oak_planks','coarse_dirt']))
            안 and lock(x,z)
    허=lambda x:max(0,720-x)   # 서쪽으로 갈수록 무너짐
    for x in range(x0,x1+1):
        for z in range(z0,z1+1):
            if not(x in(x0,x1) or z in(z0,z1)): continue
            박=x==x1 or x==x0; H=Y+4+(4-abs(z-zm) if 박 else 0)-(허(x) if 허(x)<3 else 2+int(R.integers(1,3)))
            for y in range(Y+1,H+1):
                if y<=h(x,z) and 용(x,z): continue
                if x==x1 and z in(zm,) and y<=Y+2 or z==z1 and x==722 and y==Y+2 or z==z0 and x in(719,722) and y==Y+2 or x==x1 and z==zm and y==Y+5: continue
                P.put(x,y,z,'dark_oak_log' if x==x1 and z in(z0,z1) else 벽(x,y,z),**({'axis':'y'} if x==x1 and z in(z0,z1) else {}))
    for x in range(717,x1+2):
        for k in range(0,6):
            y=Y+4+k-0; 
            for z,f in((z0-1+k,'south'),(z1+1-k,'north')):
                if k==5: continue
                if x<721 and (R.random()<(721-x)*.27 or k>=4): continue
                P.g(x,y,z) in('air',) and P.put(x,y,z,'dark_oak_stairs',facing=f,half='bottom',shape='straight')
        x>=720 and P.put(x,Y+9,zm,'dark_oak_slab',type='bottom')
    for x in range(718,x1): P.g(x,Y+4,zm)=='air' and x>=719 and P.put(x,Y+4,zm,'dark_oak_log',axis='x')
    P.put(x1,Y+4,zm,'dark_oak_log',axis='x')
    for y in range(Y+1,Y+12): [P.put(723+a,y,z0,벽(723,y,z0)) for a in(0,)]; y>Y+5 and P.put(723,y,z0-1,'air')
    P.put(723,Y+1,z0+1,'cauldron'); P.put(721,Y+1,z0+1,'dark_oak_fence'); P.put(721,Y+2,z0+1,'dark_oak_pressure_plate'); P.put(724,Y+1,z1-1,'barrel',facing='up'); P.put(722,Y+3,zm,'lantern',hanging='true'); P.put(723,Y+1,z1-1,'decorated_pot',facing='south')
    for x,z in((728,1600),(729,1603),(727,1608),(719,1609),(731,1597)): P.put(x,h(x,z)+1,z,잡(R,['cobbled_deepslate','cobblestone','cobbled_deepslate_slab'])); lock(x,z)
    # 재 덮인 밭과 쓰러진 울타리
    for x in range(731,750):
        for z in range(1596,1613):
            가=x in(731,749) or z in(1596,1612)
            if 가: a2[z%300,x%300]>-.12 and not(z in(1603,1604)) and (P.put(x,h(x,z)+1,z,'dark_oak_fence'),lock(x,z))
            elif z%3: a1[z%300,x%300]>-.55 and (재(x,z),P.put(x,h(x,z),z,'coarse_dirt' if z%3==1 else 'tuff'),z%3==1 and R.random()<.28 and P.put(x,h(x,z)+1,z,'dead_bush'),lock(x,z))
    나무('t047',738,1589,1,목='dark_oak'); 나무('t015',742,1620,2,목='dark_oak'); 나무('t058',705,1628,3,목='dark_oak'); D.잎.clear(); 누운(722,1612,20,8); print(나무('t078',735,1616,1,꽃=.001))
    for y,z,x in np.argwhere((P.V!=P.A)&np.isin(P.V,[i for i,n in enumerate(io.REG.names) if n=='oak_leaves'])): P.V[y,z,x]=bid('flowering_azalea_leaves' if R.random()<.28 else 'azalea_leaves',dict(persistent='true',distance='7'))
    for a in((748,1589,3.2,2.6,2.4,60,14,.4,71),(741,1584,1.8,1.6,1.5,20,12,.35,72),(722,1624,2.6,2.1,2,120,12,.35,73)): 바위(*a[:8],seed=a[8],이끼=.15)
    near=np.array(list(T)); 
    for z in range(1548,1650):
        for x in range(606,765):
            s=np.hypot(near[:,0]-x,near[:,1]-z).min()
            if s<7 and a1[z%300,x%300]+a2[z%300,x%300]*.7>s*.13-.25: 재(x,z)
    풀밭([('poppy',1.6,.25,(-20,9)),('oxeye_daisy',1.8,.22,(-20,9))],풀=('short_grass','tall_grass'),빽=.8,반=90); 끝('묻힌집','굳은 용암에 반쯤 묻힌 농가')
def 돌기둥():
    global P,R
    P=D.P=열기(604,975,5430,-45,60); R=D.R; print('비탈',비탈()); cx,cz=596,986; th0=math.radians(-35); Wl=-16
    hx=[]; p=3.3
    for i in range(-24,28):
        for k in range(-24,24): hx.append((cx+(i+(k%2)*.5)*p+R.uniform(-.3,.3),cz+k*p*.866+R.uniform(-.3,.3)))
    hx=np.array(hx); hr=R.random(len(hx)); ew=결(331,6); Rn=lambda a:12.8+2.6*math.sin(2*a+1.9)+1.9*math.sin(3*a+.4)+1.3*math.sin(5*a+2.2)+2*ew[int(a*22)%300,11]; 물칸=set(); 기둥={}; 등={}
    def 벼랑(a): d=abs((a-th0+math.pi)%(2*math.pi)-math.pi); return max(0,1-(d/math.radians(82))**3)
    for z in range(cz-62,cz+63):
        for x in range(cx-62,cx+63):
            i=int(np.hypot(hx[:,0]-x,hx[:,1]-z).argmin()); X,Z=hx[i]; a=math.atan2(Z-cz,X-cx); r=math.hypot(X-cx,Z-cz); w=벼랑(a); e=r-Rn(a); r1=math.hypot(x-cx,z-cz); a1_=math.atan2(z-cz,x-cx); w1=벼랑(a1_); e1_=r1-Rn(a1_); t=0
            if w>0:
                H=14.5*w**.8
                if -5<e<=4.5: t=(1 if hr[i]>.45 else 2 if hr[i]<.16 and e>1 else 0) if e<1 else 1+int(hr[i]*2.6*w)
                elif 4.5<e<=15: t=int(round(H*(.52+.48*min(1,(e-4.5)/7))+(hr[i]-.5)*3.2))
                if t>0 and e<=15: 기둥[x,z]=(t,i)
                elif -5<e<=4.5: 물칸.add((x,z)); continue
                elif e1_>11:
                    b=H*(1-(e1_-13)/(30*max(w1,.4))); b>=.6 and 등.__setitem__((x,z),int(round(b+a2[z%300,x%300])))
            if (x,z) not in 기둥 and (x,z) not in 등 and e1_<0: 물칸.add((x,z))
    for x,z in 물칸:
        g=h(x,z); d=min(4,1+int((Rn(math.atan2(z-cz,x-cx))-math.hypot(x-cx,z-cz))*.4)); [P.put(x,y,z,'air') for y in range(Wl+1,g+3) if P.g(x,y,z)!='air']; [P.put(x,y,z,'water') for y in range(Wl-d+1,Wl+1)]; P.put(x,Wl-d,z,'smooth_basalt' if a1[z%300,x%300]>.1 else 'gravel' if a1[z%300,x%300]>-.3 else 'clay'); [P.put(x,Wl-d-1,z,'stone')]; seth(x,z,Wl-d); lock(x,z); P.wet[z-P.O[2],x-P.O[0]]=1; d>1 and R.random()<.22 and P.put(x,Wl-d+1,z,'seagrass')
    for (x,z),(t,i) in 기둥.items():
        g=h(x,z); top=Wl+t; lo=Wl-5 if t<=2 else Wl-2; m='polished_basalt' if hr[i]>.9 else 'basalt'
        for y in range(min(lo,g),max(top,lo)+1): P.put(x,y,z,m,axis='y')
        for y in range(top+1,g+3): P.g(x,y,z)!='air' and P.put(x,y,z,'air')
        P.put(x,top,z,'smooth_basalt' if hr[i]>.55 else 'basalt',**({} if hr[i]>.55 else {'axis':'y'})); seth(x,z,top); lock(x,z)
        if hr[i]<.3 and t>4 or hr[i]<.12: P.put(x,top,z,'moss_block'); R.random()<.35 and P.put(x,top+1,z,'fern' if R.random()<.6 else 'moss_carpet')
        else: P.soft[P.ix(x,top+1,z)] and P.g(x,top+1,z)!='air' and P.put(x,top+1,z,'air')
    for (x,z),b in 등.items():   # 벼랑 뒤는 흙으로 덮인 비탈
        g=h(x,z); top=max(g,-15+b)
        if top>g: 땅바꿈(x,z,top,'grass_block')
    for _ in range(3):
        for (x,z) in 등:
            q=max(h(x+a,z+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if (x+a,z+b) not in 기둥) if any((x+a,z+b) not in 기둥 for a,b in((1,0),(-1,0),(0,1),(0,-1))) else h(x,z)
            q-h(x,z)>=2 and 땅바꿈(x,z,h(x,z)+1,'grass_block')
    # 벼랑 틈에서 떨어지는 물줄기(두 칸)
    a=th0-.12; 면=None
    for r in np.arange(8,40,.5):
        x,z=int(round(cx+r*math.cos(a))),int(round(cz+r*math.sin(a)))
        if 기둥.get((x,z),(0,0))[0]>=9: 면=(x,z); break
    fx,fz=면; top=min(h(fx,fz),h(fx,fz+1)) ; top=max(top,Wl+10); print('물줄기',면,'위',top)
    for s in(0,1):
        for b in(0,1,2): [P.put(fx+b,y,fz+s,'basalt',axis='y') for y in range(Wl-3,top+1)]; seth(fx+b,fz+s,top)
    for b in range(-1,3): [[P.put(fx+b,y,fz+s,'basalt',axis='y') for y in range(h(fx+b,fz+s)+1,top+1)] for s in(-1,2) if b>=0]
    [[P.put(fx+3,y,fz+s,'basalt',axis='y') for y in range(h(fx+3,fz+s)+1,top+1)] for s in(0,1)]
    for s in(0,1):
        P.put(fx+1,top,fz+s,'water'); P.put(fx,top,fz+s,'water',level=1); [P.put(fx,y,fz+s,'water',level=8) for y in range(Wl+1,top)]; P.put(fx,Wl,fz+s,'water'); P.put(fx,Wl-1,fz+s,'water'); P.put(fx+2,top,fz+s,'moss_block')
    for x in range(fx-16,fx):   # 물줄기 밑을 못과 잇기
        for z in range(fz-2,fz+4):
            if (x,z) in 기둥 and 기둥[x,z][0]<9 and abs(z-fz-.5)<1.7+.09*(fx-x): [P.put(x,y,z,'air') for y in range(Wl+1,Wl+13) if P.g(x,y,z)!='air']; P.put(x,Wl,z,'water'); P.put(x,Wl-1,z,'water'); P.put(x,Wl-2,z,'gravel'); P.wet[z-P.O[2],x-P.O[0]]=1
    # 살아 있는 나무는 벼랑 위와 물가에만
    for t,x,z,k in(('t002',634,968,0),('t209',640,974,1),('t113',629,955,2),('t115',646,966,3),('t148',622,950,1),('t288',638,958,0)): print(나무(t,x,z,k,목='spruce')) if (x,z) not in 기둥 else print('기둥 위라 뺌',t)
    나무('t015',566,1004,1,목='dark_oak'); 나무('t046',573,962,2,목='dark_oak'); 누운(570,980,60,8)
    for a in((575,1000,4,3,2.8,50,14,.4,81),(606,1008,3.4,2.6,2.6,140,13,.4,82),(580,966,2.4,2,2,80,12,.35,83),(616,1012,2,1.7,1.6,30,12,.35,84)): 바위(*a[:8],seed=a[8],이끼=.2)
    G=결(341,3); W=np.array(list(물칸))
    for z in range(cz-28,cz+29):
        for x in range(cx-28,cx+29):
            s=np.hypot(W[:,0]-x,W[:,1]-z).min(); v=G[z%300,x%300]
            if 0<s<7 and v>s*.075-.12: u=R.random(); 이끼(x,z,'fern' if u<.16 else 'azalea' if u<.2 else 'flowering_azalea' if u<.23 else 'moss_carpet' if u<.33 else None)
    for d_ in(1,2,3):   # 물가는 낮게 깔리게
        for z in range(cz-30,cz+31):
            for x in range(cx-30,cx+31):
                if (x,z) in 기둥 or (x,z) in 물칸 or (x,z) in 등: continue
                s=np.hypot(W[:,0]-x,W[:,1]-z).min()
                if s<3.4+1.3*a2[z%300,x%300] and h(x,z)>Wl and not P.trunk[z-P.O[2],x-P.O[0]]: t=P.g(x,h(x,z),z); t in('grass_block','moss_block','dirt','coarse_dirt') and (땅바꿈(x,z,h(x,z)-1,t))
    for x,z in((638,992),(638,993),(639,993),(639,994)):   # 비탈 흙에 묻히는 원래 덤불은 새 땅 위로
        for e in(1,2): P.put(x,h(x,z)+e,z,'oak_leaves',distance='7',persistent='true',waterlogged='false')
        lock(x,z)
    벽수=0
    for z in range(cz-60,cz+61):   # 세 칸 넘게 드러난 흙벽은 돌로
        for x in range(cx-60,cx+61):
            if (x,z) in 기둥: continue
            g=h(x,z); q=min(h(x+a,z+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)))
            if g-q>=3: [P.put(x,y,z,'basalt',axis='y') for y in range(q+1,g) if P.g(x,y,z)=='dirt']; P.g(x,g,z)=='grass_block' and P.put(x,g,z,'moss_block'); 벽수+=1
    print('돌로 바꾼 흙벽',벽수)
    풀밭([('blue_orchid',1.9,.2,(-20,-14)),('azure_bluet',1.7,.25,(-20,9))],풀=('short_grass','large_fern'),빽=.7,반=80); 끝('돌기둥','육각 돌기둥 벼랑과 못')
if __name__=='__main__':
    import subprocess; ks=sys.argv[1:] or ['불탄숲','묻힌집','돌기둥']
    if len(ks)==1: print('==',ks[0]); globals()[ks[0]]()
    else: [print(p.communicate()[0][-1100:]) for p in [subprocess.Popen([sys.executable,'-W','ignore','-X','utf8',H44+'/화산셋.py',k],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8') for k in ks]]
