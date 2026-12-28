"""29-7 가운데 고원 남서 들 큰 볼거리 시안(정본 쓰기 0). 볼거리.py <바람배|어워|바위> → 안_<이름>.npz (상자 BB, 전/후)"""
import sys; sys.path.insert(0,'../29-6'); import os; H7=os.path.dirname(os.path.abspath(__file__))
from 공용 import *; os.chdir(H7)
BB=(4860,5085,1845,2065,100,250); PLT=['air','short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','cornflower','dandelion','allium','poppy','bush']
def noise(shape,sg,seed): r=np.random.default_rng(seed); a=ND.gaussian_filter(r.normal(size=shape).astype(np.float32),sg,mode='wrap'); return a/a.std()
def start():
    A=C.load_box(AR,*BB); B=Bd(A,(BB[0],BB[4],BB[2])); N=np.array(io.REG.names+['?']).astype(str)
    so=~(np.isin(N,PLT)|np.char.endswith(N,'_leaves')|np.char.endswith(N,'_log')|np.char.endswith(N,'_wood'))[A]; G=np.where(so.any(0),A.shape[0]-1-np.argmax(so[::-1],0),0)+BB[4]
    return A,B,G
def gy(G,x,z): return int(G[int(z)-BB[2],int(x)-BB[0]])
def clear(B,G,x,z,up=8):
    for y in range(gy(G,x,z)+1,gy(G,x,z)+up):
        if B.g(x,y,z) in PLT: B.s(x,y,z,'air')
def line(p,q):
    n=int(max(abs(np.array(q)-np.array(p)))*2)+1; o=[]
    for i in range(n+1):
        c=tuple(int(round(a+(b-a)*i/n)) for a,b in zip(p,q))
        if o and o[-1]==c: continue
        if o:
            l=list(o[-1])
            for k in(1,0,2):
                if l[k]!=c[k] and sum(a!=b for a,b in zip(l,c))>1: l[k]=c[k]; o.append(tuple(l))
        o.append(c)
    return o
def ax(p,q): d=[abs(a-b) for a,b in zip(p,q)]; return 'xyz'[int(np.argmax(d))]
def log(B,p,q,n='stripped_spruce_log',r=0):
    a=ax(p,q)
    for x,y,z in line(p,q):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if r and abs(i)+abs(j)>r+(r>1): continue
                B.s(x+i,y,z+j,n,axis=a)
WS_=['light_blue','white','red','lime','yellow']
def flags(B,p,q,sag,seed=0,step=3,cols=WS_):
    n=int(np.hypot(q[0]-p[0],q[2]-p[2])*2)+2; pts=[]; prev=None; o=[]
    for i in range(n+1):
        t=i/n; c=(int(round(p[0]+(q[0]-p[0])*t)),int(round(p[1]+(q[1]-p[1])*t-sag*4*t*(1-t))),int(round(p[2]+(q[2]-p[2])*t)))
        if prev is None: o.append(c)
        elif c!=prev: o+=line(prev,c)[1:]
        prev=c
    for i,(x,y,z) in enumerate(o):
        k=cols[(i//step)%len(cols)]
        if B.g(x,y,z) in PLT: B.s(x,y,z,k+'_wool')
        if i%step==1 and B.g(x,y-1,z)=='air': B.s(x,y-1,z,k+'_wool')
def ship(A,B,G):
    xc,z0,ky=4946,1922,163; L=74; H=60; U=16; T_=L+8
    hd=lambda t:11+((t-34)/34)**2*3; wt=lambda t: (.74+.26*min(1,t/20)) if t<42 else max(0,1-((t-42)/(L-42))**2.1)
    kb=lambda t:0 if t<48 else ((t-48)/(L-48))**2*10; top=lambda t: hd(t)+(5.5 if t<=15 else 0)
    I=np.zeros((L+2,26,2*U+1),bool)
    for t in range(L+1):
        for h in range(26):
            if h<kb(t)-.5 or h>top(t): continue
            f=(h-kb(t)+.8)/(hd(t)-kb(t)+.8); w=9.6*wt(t)*min(1.06,max(0,f))**.42
            for u in range(-U,U+1):
                if abs(u)<=w: I[t,h,u+U]=1
    er=ND.binary_erosion(np.pad(I,1),np.ones((3,3,3)))[1:-1,1:-1,1:-1]|False; sh=I&~ND.binary_erosion(np.pad(I,1),ND.generate_binary_structure(3,1))[1:-1,1:-1,1:-1]
    P=lambda t,u,h:(xc+u,ky+h,z0+t)
    def s(t,u,h,n,**p): B.s(*P(int(t),int(u),int(h)),n,**p)
    dk=lambda t:int(round(hd(t)))-2
    for t,h,u in np.argwhere(I): 
        x,y,z=P(t,u-U,h); s(t,u-U,h,'air')
    for t,h,u in np.argwhere(sh):
        u=u-U; e=h-int(round(hd(t))); 
        if e>=-1 and t>15 and I[t,h,max(0,u+U-1):u+U+2].all() and I[t-1:t+2,h,u+U].all(): continue   # 갑판 위는 비움
        n='dark_oak_planks' if e in(-4,0) else 'light_blue_concrete' if e in(-2,-3) and t>15 else 'light_blue_concrete' if e in(2,3) and t<=15 else 'spruce_planks' if h>2 else 'dark_oak_planks'
        if n=='spruce_planks' and noise_u[(t*7+h*13+u)%997]>1.1: n='stripped_spruce_wood'
        s(t,u,h,n,**({'axis':'z'} if n.endswith('wood') else {}))
    for t in range(1,L):
        for u in range(-U,U+1):
            d=dk(t)
            if I[t,d,u+U]: s(t,u,d,'spruce_planks' if (u+40)%3 else 'oak_planks')
            if I[t,4,u+U] and I[t,5,u+U] and not sh[t,4,u+U]: s(t,u,4,'oak_planks')
            if t<=15 and I[t,int(top(t)),u+U]: s(t,u,int(round(hd(0)))+4,'spruce_planks' if u%3 else 'oak_planks')
    # 난간
    for t in range(L-1):
        e=[u for u in range(-U,U+1) if I[t,int(top(t)),u+U]]
        if not e: continue
        for u in (min(e),max(e)):
            h=int(top(t)); s(t,u,h+1,'stripped_spruce_log' if t%6==0 else 'spruce_fence',**({'axis':'y'} if t%6==0 else {}))
            if t%12==6: s(t,u,h+2,'lantern')
    for u in range(-U,U+1):
        if I[0,int(top(0)),u+U]: s(0,u,int(top(0))+1,'spruce_fence' if u%4 else 'stripped_spruce_log',**({} if u%4 else {'axis':'y'}))
        if I[15,int(top(15)),u+U] and abs(u)>2: s(15,u,int(top(15))+1,'spruce_fence')
    # 선실 앞벽·문·창
    d=dk(15)
    for u in range(-U,U+1):
        for h in range(d+1,int(round(hd(0)))+4):
            if I[15,h,u+U] : s(15,u,h,'spruce_planks' if abs(u)%4 else 'stripped_dark_oak_log',**({} if abs(u)%4 else {'axis':'y'}))
    for h in(1,2,3): [s(15,u,d+h,'air') for u in(-1,0,1)]
    s(15,-2,d+4,'dark_oak_planks'); 
    for u in(-6,-5,5,6): [s(15,u,d+h,'light_blue_stained_glass') for h in(2,3)]
    for u in(-5,-4,-1,0,1,4,5): [s(0,u,h,'light_blue_stained_glass') for h in(d+2,d+3)]
    for u in(-4,0,4): s(7,u,int(round(hd(0)))+3,'lantern',hanging='true')
    # 뒷갑판 오르는 계단(양쪽)
    for k in range(0,int(round(hd(0)))+4-d):
        for u in(-7,-6,6,7):
            s(15+int(round(hd(0)))+4-d-k,u,d+1+k,'spruce_stairs',facing='north'); [s(15+int(round(hd(0)))+4-d-k,u,d+1+j,'spruce_planks') for j in range(k)]
            if k>=0: [s(15,u,int(round(hd(0)))+5+j,'air') for j in(0,1)]
    # 짐칸 구멍과 사다리
    for t in range(30,36):
        for u in range(-2,3): s(t,u,dk(t),'air')
    for h in range(5,dk(30)+1): s(30,0,h,'ladder',facing='south',waterlogged='false'); s(29,0,h,'spruce_planks')
    for t,u in((24,5),(24,4),(25,5),(40,-5),(41,-5),(40,-4),(50,4),(28,-6)): s(t,u,5,'barrel',facing='up',open='false'); s(t,u,dk(t)+1,'barrel',facing='up',open='false') if t in(24,50,41) else None
    # 돛대·돛
    M=[(19,34,(14,28),9,0),(38,45,(13,30),13,1),(57,30,(12,25),8,0)]
    for tm,top_,(a,b),W,em in M:
        d=dk(tm); r=1
        for h in range(d if tm!=38 else 4,d+top_):
            for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1)) if h<d+top_*.6 else ((0,0),): s(tm+i,j,h,'stripped_dark_oak_log' ,axis='y')
        tiers=[(d+5,d+5+int((top_-8)*.55),W),(d+7+int((top_-8)*.55),d+top_-3,W*.68)]
        for h1,h2,w in tiers:
            for q,ww in((h1-1,w),(h2+1,w*.86)):
                for u in range(-int(ww)-1,int(ww)+2): s(tm+1 if abs(u)>1 else tm+2,u,q,'stripped_spruce_log',axis='x')
            for h in range(h1,h2+1):
                v=(h-h1)/(h2-h1); wv=w*(1-.14*v)
                for u in range(-int(wv),int(wv)+1):
                    dd=2+4.6*np.sin(np.pi*min(1,v*.9+.08))*(1-.62*(u/wv)**2); vv=(h-1-h1)/(h2-h1); dp=2+4.6*np.sin(np.pi*min(1,max(0,vv)*.9+.08))*(1-.62*(u/wv)**2)
                    lo,hi=sorted((int(round(dd)),int(round(dp)))); 
                    cc='white'
                    if em and w==W:
                        cy=(h1+h2)/2
                        for a_ in range(3):
                            for q_ in np.linspace(0,1,40):
                                ang=a_*2*np.pi/3+.5+q_*3.6; rr_=1.6+7.2*(1-abs(1-1.25*q_))if q_<.8 else 1.6+7.2-(q_-.8)*13; X_=rr_*np.cos(ang); Y_=rr_*np.sin(ang)
                                if (u-X_)**2+(h-cy-Y_)**2<1.35: cc='light_blue'
                        if abs(u)+abs(h-cy)<2: cc='light_blue'
                    elif h in(h2,h2-1,h1+1): cc='light_blue'
                    for q in range(lo,max(lo+1,hi)): s(tm+q,u,h,cc+'_wool')
        tp=d+top_
        for k in range(9):
            for j in range(3 if k<4 else 2 if k<7 else 1): s(tm+1+k,int(round(np.sin(k*.9)*1.1)),tp-1-j-(k//4),'orange_wool')
        if em:
            for t in(tm-1,tm,tm+1):
                for u in(-2,-1,0,1,2):
                    s(t,u,tp-7,'spruce_planks')
                    if abs(u)==2 or t!=tm: s(t,u,tp-6,'spruce_fence') if (abs(u)==2 or abs(t-tm)==1) else None
    # 뱃머리 활대와 곰 머리
    hb=int(round(hd(L)))
    for k in range(0,15): s(L-5+k,0,hb-1+int(k*.42),'stripped_dark_oak_log',axis='z')
    bx=L; by=hb-6
    for t in range(-2,4):
        for u in range(-3,4):
            for h in range(-3,4):
                if (t-.3)**2/8+u*u/10+h*h/10<=1: s(bx+t,u,by+h,'brown_terracotta' if h<3 else 'brown_wool')
    for u in(-1,0,1): [s(bx+4,u,by+h,'spruce_planks') for h in(-1,-2)]; s(bx+3,u,by-1,'spruce_planks')
    s(bx+5,0,by-1,'black_wool')
    for u in(-2,2): s(bx+3,u,by+1,'black_wool'); [s(bx,u+(1 if u>0 else -1),by+h,'brown_wool') for h in(3,4)]; s(bx,u,by+3,'brown_wool'); s(bx,u,by+4,'brown_wool')
    # 옆 날개 돛
    for sd in(-1,1):
        root=9; S=21
        for q in range(0,S+1):
            le=48-(q/S)**1.5*8; te=24+q*.62; hh=dk(36)+1+q*.95-(q/S)**2*4.
            hp=dk(36)+1+max(0,q-1)*.95-(max(0,q-1)/S)**2*4.
            for t in range(int(te-4),int(le)+1):
                fr=(t-te)/(le-te+1e-6); sc=3.2*abs(np.sin((fr*0+q*.0+t*.0)))
                if t<te+2.6*np.sin(q*np.pi/5.)**2: continue
                rib=(t>=int(le)-1) or any(abs((t-28)-(a*q))<.8 for a in(.95,.6,.25)) or q==S
                lo,hi=sorted((int(round(hh)),int(round(hp))))
                for h in range(lo,max(lo+1,hi)): s(t,sd*(root+q),h,'stripped_spruce_wood' if rib else 'white_wool' if (q<S-5) else 'light_blue_wool',**({'axis':'x'} if rib else {}))
    # 받침: 돌 더미와 버팀 나무
    for t in(8,24,40,54):
        for u in range(-9,10):
            x,_,z=P(t,u,0)
            for zz in range(z-1,z+2):
                g=gy(G,x,zz); hh=[h for h in range(14) if I[t,h,u+U]]
                if not hh or g<150: continue
                if abs(u)<=5:
                    for y in range(g+1,ky+min(hh)): B.s(x,y,zz,['cobblestone','stone_bricks','andesite','mossy_cobblestone'][(x*3+y*5+zz)%4])
        for sd in(-1,1):
            x,_,z=P(t,sd*13,0); g=gy(G,x,z)
            if g>150: log(B,(x,g+1,z),(xc+sd*9,ky+7,z),'stripped_dark_oak_log')
    # 뱃전 다리(서쪽 판자길)
    t=28; h=dk(t)+1; x=xc-10; z=z0+t
    for k in range(h+4):
        xx=x-k; yy=ky+h-1-k; 
        for zz in range(z-1,z+2):
            g=gy(G,xx,zz)
            if yy<=g: break
            B.s(xx,yy,zz,'spruce_stairs',facing='east'); [B.s(xx,yy+j,zz,'air') for j in(1,2,3) if B.g(xx,yy+j,zz)!='air' and k<4]
            if k%5==4 and zz!=z: [B.s(xx,y,zz,'stripped_spruce_log',axis='y') for y in range(g+1,yy)]
            elif True: B.s(xx,yy-1,zz,'spruce_planks')
    for u in(-9,-8,-10): [B.s(xc+u,ky+h+j,zz,'air') for j in(0,1,2) for zz in(z-1,z,z+1)]
    for zz in(z-1,z,z+1): B.s(xc-9,ky+h-1,zz,'spruce_planks'); B.s(xc-10,ky+h-1,zz,'spruce_planks')
    # 닻줄 매는 돌
    for x,z in((4918,1934),(4974,1936),(4919,1966),(4973,1962)):
        g=gy(G,x,z)
        if g<150: continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                for k in range(1,4 if not(i or j) else 3 if not i*j else 2): B.s(x+i,g+k,z+j,['cobblestone','mossy_cobblestone','andesite'][(x+i+k+j)%3])
        sd=-1 if x<xc else 1; flags(B,(x,g+4,z),(xc+sd*10,ky+dk(z-z0 if z-z0>0 else 1)+3,z),1,cols=['light_blue','white','orange','white'])
noise_u=np.random.default_rng(5).normal(size=997)
def ovoo(A,B,G):
    cx,cz=4938,1938; gz,gx=np.mgrid[BB[2]:BB[3],BB[0]:BB[1]]; n1=noise(G.shape,9,1); n2=noise(G.shape,2.2,2); n3=noise(G.shape,1,3); R=np.hypot((gx-cx)*1.0,(gz-cz)*1.18)*(1+.17*n1+.05*n2); base=161
    hill=6.5*np.clip(1-(R/46)**1.3,0,1)**1.1; tt=np.clip(hill/2.2,0,1); HG=np.maximum(G,np.round(G*(1-tt)+tt*(base+hill+1.5*n1+.45*n2))).astype(int); HG[G<150]=G[G<150]
    for j,i in np.argwhere(HG>G):
        x,z=i+BB[0],j+BB[2]
        for y in range(G[j,i]+1,G[j,i]+14):
            if B.g(x,y,z) in PLT or B.g(x,y,z).endswith(('leaves','log','wood')): B.s(x,y,z,'air')
        for y in range(G[j,i],HG[j,i]): B.s(x,y,z,'dirt')
        B.s(x,HG[j,i],z,'grass_block')
    top=base+6
    rp=np.random.default_rng(8)
    for j,i in np.argwhere((HG>G)&(rp.random(G.shape)<.42+.2*n1)): B.s(i+BB[0],HG[j,i]+1,j+BB[2],'short_grass' if rp.random()<.8 else 'azure_bluet')
    # 돌무지: 층마다 들쭉날쭉, 살짝 기운 돌 더미
    RK=['cobblestone','andesite','stone','mossy_cobblestone','tuff','cobblestone','stone_bricks']; r=np.random.default_rng(7); n4=noise((40,)+G.shape,(1.0,1.3,1.3),9)
    th=np.arctan2(gz-cz,gx-cx); lob=1+.09*np.sin(3*th+1)+.05*np.sin(7*th)
    for h in range(0,20):
        rad=15.5*(1-(h/20.5))**.82+1.0
        m=np.hypot(gx-cx,gz-cz)/lob<rad+n4[h]*.75
        for j,i in np.argwhere(m):
            if top-2+h>HG[j,i]: B.s(i+BB[0],top-2+h,j+BB[2],RK[int((n4[h,j,i]*2.1+n1[j,i]+9)%7)])
    HT=np.where(True,0,0)
    # 돌아 오르는 턱길(3칸 폭, 한 바퀴 반): 돌 반블록 대신 자갈 디딤
    ph=np.linspace(0,3.3*np.pi,900); last=None
    for p in ph:
        h=17*(p/ph[-1]); rr=15.5*(1-(h/20.5))**.82+1.0-.2; y=top-2+int(h)
        for w in np.arange(-1.6,1.7,.5):
            x,z=int(round(cx+(rr+w)*np.cos(p+2.4))),int(round(cz+(rr+w)*np.sin(p+2.4)))
            j,i=z-BB[2],x-BB[0]
            if y<=HG[j,i]: continue
            for yy in range(HG[j,i]+1,y+1): 
                if B.g(x,yy,z) in PLT: B.s(x,yy,z,RK[(x+yy*3+z)%4])
            B.s(x,y,z,'gravel' if (x*3+z)%4 else 'cobblestone'); [B.s(x,y+k,z,'air') for k in(1,2,3)]
    pt=top+15
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j<=11: [B.s(cx+i,pt+k,cz+j,'air') for k in(1,2,3,4,5)]; B.s(cx+i,pt,cz+j,RK[(i*3+j)%4])
    # 큰 깃대와 기댄 장대 묶음
    PT=pt+36
    for y in range(pt-6,PT):
        for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1)) if y<pt+20 else ((0,0),): B.s(cx+i,y,cz+j,'stripped_dark_oak_log',axis='y')
    for k in range(7):
        a=k*.9+.35; d=5; log(B,(cx+d*np.cos(a),pt-1,cz+d*np.sin(a)),(cx+1.2*np.cos(a)-2.6*np.cos(a+.5),pt+12+k%3*3,cz+1.2*np.sin(a)-2.6*np.sin(a+.5)),'stripped_spruce_log')
    for y in(pt+6,pt+12): [B.s(cx+i,y,cz+j,['light_blue_wool','white_wool'][(y//6)%2]) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if 1<abs(i)+abs(j)<3]
    # 바람에 길게 날리는 천(동남동으로)
    def banner(x,y,z,ln,w,cols,ph,dy=0):
        prev=None
        for k in range(1,ln+1):
            off=2.4*np.sin(k*.42+ph)*(k/ln)**.6; yy=y-int(k*dy)-int(round(1.3*np.sin(k*.33+ph)*(k/ln))); xx=x+k; zz=int(round(z+k*.32+off)); pz=zz if prev is None else prev
            for zq in range(min(zz,pz),max(zz,pz)+1):
                ww=w if k<ln*.72 else max(1,int(round(w*(1-(k-ln*.72)/(ln*.32)))))
                for j in range(ww):
                    if B.g(xx,yy-j,zq)=='air': B.s(xx,yy-j,zq,cols[min(len(cols)-1,j*len(cols)//w)]+'_wool')
            prev=zz
    banner(cx,PT-1,cz,40,9,['light_blue','light_blue','white','light_blue'],.3)
    banner(cx,PT-13,cz,28,5,['white','yellow'],1.4)
    B.s(cx,PT,cz,'gold_block'); B.s(cx,PT+1,cz,'lightning_rod',facing='up',powered='false',waterlogged='false')
    # 사방으로 내려오는 깃발줄
    for k,(a,d) in enumerate(((.35,47),(1.15,34),(1.95,38),(2.7,46),(3.45,50),(4.15,44),(4.85,46),(5.6,43))):
        x,z=int(round(cx+d*np.cos(a))),int(round(cz+d*np.sin(a))); j,i=z-BB[2],x-BB[0]
        while HG[j,i]<150: d-=3; x,z=int(round(cx+d*np.cos(a))),int(round(cz+d*np.sin(a))); j,i=z-BB[2],x-BB[0]
        g=HG[j,i]; [B.s(x,y,z,'stripped_spruce_log',axis='y') for y in range(g+1,g+6)]
        for i_,j_ in((1,0),(-1,0),(0,1),(0,-1)): B.s(x+i_,gy(HG,x+i_,z+j_)+1,z+j_,'cobblestone' if (i_+k)%2 else 'mossy_cobblestone')
        flags(B,(x,g+5,z),(cx,pt+20+(k%3)*4,cz),4+k%3,k)
    # 작은 돌탑 여럿
    for k,(a,d) in enumerate(((.8,30),(1.6,26),(2.3,31),(3.1,28),(3.8,33),(4.5,29),(5.2,31),(6.0,27),(.1,37),(2.9,39))):
        x,z=int(cx+d*np.cos(a)),int(cz+d*np.sin(a)); g=gy(HG,x,z); hh=3+k%4
        if g<150: continue
        for h in range(hh):
            w=1.9*(1-h/hh)+.3
            for i in(-2,-1,0,1,2):
                for j in(-2,-1,0,1,2):
                    if i*i+j*j<=w*w: [B.s(x+i,y,z+j,RK[(i+j*2+h+k)%4]) for y in range(min(g+1+h,gy(HG,x+i,z+j)+1),g+2+h)]
        if k%2: B.s(x,g+1+hh,z,'lantern')
    # 제물 자리: 북쪽 앞 돌상
    for i in range(-4,5):
        x,z=cx+i,cz-20; g=gy(HG,x,z); B.s(x,g+1,z,'stone_bricks' if abs(i)>3 else 'smooth_stone_slab',**({} if abs(i)>3 else {'type':'top'}))
        if abs(i)==4: B.s(x,g+2,z,'lantern')
        if i in(-2,2): B.s(x,g+2,z,'campfire')
        if i==0: B.s(x,g+2,z,'hay_block',axis='y')
def rock(A,B,G):
    """바람이 뚫은 바위: 굽은 등줄기 하나에 크고 작은 구멍. 구멍은 북서→남동 바람길"""
    cx,cz=4940,1940; y0=150; Hh=72; X0,X1,Z0,Z1=4876,5010,1895,1985; zz,xx=np.mgrid[Z0:Z1,X0:X1].astype(np.float32); yy=np.arange(y0,y0+Hh,dtype=np.float32)[:,None,None]; sh=(Hh,Z1-Z0,X1-X0)
    na,nb,nc=noise(sh,(5,7,7),11),noise(sh,(1.4,2.6,2.6),12),noise(sh,(12,14,14),13); g=float(np.median(G[cz-10-BB[2]:cz+10-BB[2],cx-20-BB[0]:cx+20-BB[0]])); h=yy-g
    # 등줄기: x를 따라 굽고, 높이가 다른 두 봉우리
    u=xx-cx; ridge=7*np.sin(u*.045+.6)+ .10*h*3.0; v=zz-cz-ridge; crest=48*np.exp(-((u+17)/16)**2)+29*np.exp(-((u-24)/13)**2)+25*np.exp(-((u-3)/24)**2)-3+4*nc[0][None]*1.2
    thick=(10.5-h*.10)*np.clip(1-((np.abs(u-1)-24)/20).clip(0)**1.4,0.05,1); body=thick-np.abs(v)+1.9*na+.9*nb; f=np.minimum(body,(crest-h)*.8+1.2*nb)
    lay=((yy+u*.10+v*.05)%7); f=f-np.where(lay<1.4,1.3,0)-np.where((lay>3.4)&(lay<4.2),.6,0)
    def hole(a,b,ra,rb,tl=0.): uu=(u-a)*np.cos(tl)+(h-b)*np.sin(tl); hh=-(u-a)*np.sin(tl)+(h-b)*np.cos(tl); return (1-np.sqrt((uu/ra)**2+(hh/rb)**2))*min(ra,rb)
    for q in(hole(4+v*.12,12,14,18.5,-.22),hole(-19+v*.1,29,4.6,7.2,.3),hole(27+v*.15,20,3.6,5.2,-.4),hole(-33,9,3.4,5,.2)): f=np.minimum(f,-(q+.8*na*.8))
    sol=(f>0)&(h>-6); lb,k=ND.label(sol); sz=np.bincount(lb.ravel()); sz[0]=0; sol=lb==sz.argmax(); sol=ND.binary_opening(sol,ND.generate_binary_structure(3,1))|(sol&(h<3)); lb,k=ND.label(sol); sz=np.bincount(lb.ravel()); sz[0]=0; sol=lb==sz.argmax()
    MT=['stone','andesite','stone','tuff','andesite','cobblestone','stone']; O=sol[1:]; upA=~np.concatenate([sol[1:],np.zeros((1,)+sol.shape[1:],bool)])
    dist=ND.distance_transform_cdt(sol,'chessboard')
    for y,j,i in np.argwhere(sol):
        x,z,Y=i+X0,j+Z0,y+y0
        if Y<=gy(G,x,z): continue
        k=int((Y+(x-cx)*.10+nb[y,j,i]*.9)//3.5)%7; n=MT[k]
        if upA[y,j,i] and nb[y,j,i]+na[y,j,i]*.4>-.75 and ND_room(sol,y,j,i): n='grass_block'
        elif na[y,j,i]<-1.5 and Y-g<14: n='mossy_cobblestone'
        B.s(x,Y,z,n)
        if Y<g+9 and B.g(x,Y,z)!=n: pass
    for j,i in np.argwhere(sol[:16].any(0)):
        x,z=i+X0,j+Z0; lo=int(np.argmax(sol[:,j,i]))+y0; q=gy(G,x,z)
        if q>=150 and q<lo<=g+3: [B.s(x,y,z,MT[int((y+(x-cx)*.10)//3.5)%7]) for y in range(q+1,lo)]
    # 발치 흙 메움과 낙석
    r=np.random.default_rng(4)
    for t in range(34):
        a=r.uniform(-46,46); x=int(cx+a); z=int(cz+7*np.sin(a*.045+.6)+r.choice([-1,1])*r.uniform(13,24)); g_=gy(G,x,z); R=r.uniform(1.1,3.2)
        if g_<150: continue
        for i in range(-4,5):
            for j in range(-4,5):
                for k in range(-3,4):
                    if (i/1.15)**2+j*j+(k*1.25)**2<R*R+r.uniform(-.6,.6) and g_+k>gy(G,x+i,z+j)-1: B.s(x+i,g_+k,z+j,['stone','andesite','cobblestone','mossy_cobblestone'][int(abs(i+j*2+k+t))%4])
    # 바람종: 큰 구멍 천장에서 길이 다른 구리 대롱
    V=B.V; na_=np.array(io.REG.names).astype(str)
    for q,(du,dz,ln) in enumerate(((-5,-2,6),(-2,1,11),(1,-1,8),(4,2,12),(7,-1,7),(-1,4,5),(5,5,5),(10,2,8),(-7,2,8),(2,-5,5))):
        x=cx+4+du-2; z=int(cz+7*np.sin((x-cx)*.045+.6)+3+dz); y=int(g+12)
        while y<g+60 and B.g(x,y,z)=='air': y+=1
        if y>=g+42: continue
        c=3+q%4
        for k in range(1,c+1): B.s(x,y-k,z,'iron_chain',axis='y',waterlogged='false')
        for k in range(c+1,c+1+ln): B.s(x,y-k,z,['waxed_copper_block','waxed_exposed_copper','waxed_oxidized_copper','waxed_weathered_copper'][q%4])
    # 천 띠: 두 봉우리 사이
    def peak(u0):
        x=int(cx+u0); best=None
        for z in range(Z0,Z1):
            c=np.nonzero(sol[:,z-Z0,x-X0])[0]
            if len(c) and (best is None or c.max()>best[1]-y0): best=(x,int(c.max())+y0,z)
        return best
    p,q=peak(-14),peak(22); [B.s(a[0],a[1]+k,a[2],'stripped_spruce_log',axis='y') for a in(p,q) for k in range(1,6)]; flags(B,(p[0],p[1]+5,p[2]),(q[0],q[1]+5,q[2]),6)
    return sol
def ND_room(sol,y,j,i): return sol[y,max(0,j-2):j+3,max(0,i-2):i+3].sum()>=13 and not sol[y+1:y+4,max(0,j-1):j+2,max(0,i-1):i+2].any()
if __name__=='__main__':
    n=sys.argv[1]; t=time.time(); A,B,G=start(); dict(바람배=ship,어워=ovoo,바위=rock)[n](A,B,G); V=B.V; c,b,a=diff(A,V,B.O); wrl(f'안_{n}.npz',c,b,a); hy=c[:,1][np.array(io.REG.names).astype(str)[a]!='air']; print(n,len(c),'높이',hy.min(),hy.max(),'가로',c[:,0].min(),c[:,0].max(),c[:,2].min(),c[:,2].max(),f'{time.time()-t:.0f}s')
