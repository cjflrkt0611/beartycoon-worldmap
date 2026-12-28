"""29-7 나. 깃대 돌무지(고른 시안) 마무리판. → 합_돌무지.npz (정본에 쓸 목록)"""
from 볼거리 import *
A,B,G=start(); cx,cz=4938,1938; gz,gx=np.mgrid[BB[2]:BB[3],BB[0]:BB[1]]; n1=noise(G.shape,9,1); n2=noise(G.shape,2.2,2); base=161; r=np.random.default_rng(8)
isg=lambda k:k in PLT; tree=lambda k:k.endswith(('_leaves','_log','_wood')) and not k.startswith('stripped')
R=np.hypot(gx-cx,(gz-cz)*1.18)*(1+.17*n1+.05*n2); hill=6.5*np.clip(1-(R/46)**1.3,0,1)**1.1; tt=np.clip(hill/2.2,0,1)
HG=np.maximum(G,np.round(G*(1-tt)+tt*(base+hill+1.5*n1+.45*n2))).astype(int); HG[G<150]=G[G<150]
# 돌무지 자리에 뿌리 둔 나무는 통째로 뺌, 나머지 나무는 둠
N=np.array(io.REG.names+['?']).astype(str); tm=np.array([tree(k) for k in N])[B.V]; l,k=ND.label(tm,np.ones((3,3,3))); D0=np.hypot(gx-cx,gz-cz); cut=[]
for t,o in enumerate(ND.find_objects(l),1):
    m=l[o]==t; q=np.argwhere(m); lo=q[q[:,0]==q[:,0].min()]; j,i=lo[:,1]+o[1].start,lo[:,2]+o[2].start
    if D0[j,i].min()<23: B.V[o][m]=AIR if 'AIR' in globals() else B.id('air'); cut.append((int(i[0])+BB[0],int(j[0])+BB[2],int(m.sum())))
print('뺀 나무',cut)
# 남는 나무 밑동 둘레는 원래 땅을 두고 서서히 이음(밑동이 묻히지 않게)
TM=np.array([tree(k) for k in N])[B.V]; lg=np.array([k.endswith(('_log','_wood')) and not k.startswith('stripped') for k in N])[B.V]; foot=np.zeros(G.shape,bool)
for q in(1,2): foot|=np.take_along_axis(lg,np.clip(G+q-BB[4],0,lg.shape[0]-1)[None],0)[0]
dt=ND.distance_transform_edt(~foot); HG=G+np.round((HG-G)*np.clip((dt-3)/4.5,0,1)).astype(int); TC=TM.any(0); TD=ND.distance_transform_edt(~TC); TX=ND.binary_dilation(TM,np.ones((3,3,3)),iterations=2)
for j,i in np.argwhere(HG>G):
    x,z=i+BB[0],j+BB[2]
    for y in range(G[j,i],HG[j,i]+3):
        k_=B.g(x,y,z)
        if y==G[j,i]: B.s(x,y,z,'dirt') if k_=='grass_block' else None
        elif isg(k_): B.s(x,y,z,'dirt' if y<HG[j,i] else 'grass_block' if y==HG[j,i] else 'air')
    if B.g(x,HG[j,i]+1,z)=='air' and r.random()<.40+.2*n1[j,i]: B.s(x,HG[j,i]+1,z,r.choice(['short_grass','short_grass','short_grass','short_grass','azure_bluet','cornflower','oxeye_daisy']))
top=base+6; y0=top-2; T=17; RK=['cobblestone','andesite','stone','mossy_cobblestone','tuff','cobblestone','andesite']; n4=noise((40,)+G.shape,(1.0,1.3,1.3),9); th=np.arctan2(gz-cz,gx-cx); LF=lambda t,h=0:1+(1-.55*h/17)*(.20*np.sin(2*t+.5)+.12*np.sin(3*t+2.2)+.05*np.sin(5*t+1)); rad=lambda h:18.8*(1-h/24)**.87+.7
def rk(x,y,z): j,i=z-BB[2],x-BB[0]; return RK[int((n4[(y-150)%40,j,i]*2.1+n1[j,i]+9)%7)]
def fill(x,z,y1):
    for y in range(HG[z-BB[2],x-BB[0]]+1,y1+1): B.s(x,y,z,rk(x,y,z)) if isg(B.g(x,y,z)) or B.g(x,y,z)=='air' else None
for h in range(T+1):
    for j,i in np.argwhere(D0<rad(h)*LF(th,h)+n4[h]*(1.15 if h<T else .3)):
        if y0+h>HG[j,i]: B.s(i+BB[0],y0+h,j+BB[2],rk(i+BB[0],y0+h,j+BB[2]))
# 돌아 오르는 길: 반 칸씩 올라 뛰지 않아도 됨. 북서에서 들어와 한 바퀴 반
A0=np.pi+.55; ph=np.linspace(0,1.92*np.pi,2600); W={}
for p in ph:
    h=T*p/ph[-1]; rr=rad(h)*LF(p+A0,h)-.1
    for w in np.arange(-1.5,1.6,.25):
        c=(int(round(cx+(rr+w)*np.cos(p+A0))),int(round(cz+(rr+w)*np.sin(p+A0)))); d=np.hypot(c[0]-cx-rr*np.cos(p+A0),c[1]-cz-rr*np.sin(p+A0))
        if c not in W or d<W[c][0]: W[c]=(d,h,w)
# 길 바깥은 옹벽이 아니라 돌비탈로: 길에서 멀어질수록 낮아지는 돌더미
SL={}; pt_=y0+T
for p in ph[::3]:
    h=T*p/ph[-1]; rr=rad(h)*LF(p+A0,h)-.1
    for w in np.arange(1.6,6.2,.4):
        c=(int(round(cx+(rr+w)*np.cos(p+A0))),int(round(cz+(rr+w)*np.sin(p+A0)))); j,i=c[1]-BB[2],c[0]-BB[0]; v=h-1.75*(w-1.3)+.9*n2[j,i]
        if c not in W and v>SL.get(c,-9): SL[c]=v
for (x,z),v in SL.items():
    y=y0+int(round(v))
    if y>HG[z-BB[2],x-BB[0]]: fill(x,z,y)
for (x,z),(d,h,w) in W.items():
    y=y0+int(h); g=HG[z-BB[2],x-BB[0]]; [B.s(x,q,z,'air') for q in range(max(y,g)+1,pt_+3)]
    if y<g: continue
    if y==g:
        if h%1>=.5: [B.s(x,y+k,z,'air') for k in(1,2,3)]; B.s(x,y+1,z,'cobblestone_slab')
        B.s(x,y,z,'gravel' if r.random()<.6 else 'coarse_dirt'); B.s(x,y+1,z,'air') if h%1<.5 and isg(B.g(x,y+1,z)) else None; continue
    fill(x,z,y-1); B.s(x,y,z,'gravel' if r.random()<.75 else 'cobblestone' if r.random()<.6 else 'andesite'); [B.s(x,y+k,z,'air') for k in(1,2,3)]
    if h%1>=.5: B.s(x,y,z,'cobblestone'); B.s(x,y+1,z,['cobblestone_slab','andesite_slab','cobblestone_slab','mossy_cobblestone_slab'][int(r.integers(4))])
for t in range(75):
    a=r.uniform(0,6.28); d=r.uniform(9,22); bx,bz=int(cx+d*np.cos(a)),int(cz+d*np.sin(a)); q=r.uniform(.9,1.9); k_=RK[int(r.integers(5))]
    if any((bx+i,bz+j) in W for i in(-3,-2,-1,0,1,2,3) for j in(-3,-2,-1,0,1,2,3)): continue
    y=y0+T
    while y>150 and (B.g(bx,y,bz)=='air' or isg(B.g(bx,y,bz))): y-=1
    for i in(-2,-1,0,1,2):
        for j in(-2,-1,0,1,2):
            for u in(-1,0,1,2):
                if i*i+j*j*1.3+(u-.3)**2*1.4<q*q and (B.g(bx+i,y+u,bz+j)=='air' or isg(B.g(bx+i,y+u,bz+j))) and (u<1 or B.g(bx+i,y+u-1,bz+j)!='air'): B.s(bx+i,y+u,bz+j,k_)
for t in range(1,15):
    for w in(-2,-1,0,1,2):
        rr=rad(0)*LF(A0)-.1+w*.9; a=A0-t*1.0/rr; x,z=int(round(cx+(rr+t*.45)*np.cos(a))),int(round(cz+(rr+t*.45)*np.sin(a))); g=HG[z-BB[2],x-BB[0]]
        if (x,z) not in W and B.g(x,g,z)=='grass_block' and r.random()<.85-.055*t: B.s(x,g,z,'gravel' if r.random()<.7 else 'coarse_dirt'); B.s(x,g+1,z,'air') if isg(B.g(x,g+1,z)) else None
pt=y0+T
for i in range(-6,7):
    for j in range(-6,7):
        if i*i+j*j<=30: [B.s(cx+i,pt+k,cz+j,'air') for k in range(1,6)]; B.s(cx+i,pt,cz+j,rk(cx+i,pt,cz+j)) if (cx+i,cz+j) not in W or W[(cx+i,cz+j)][1]>16.9 else None
# 큰 깃대와 기댄 장대
PT=pt+38
for y in range(pt-6,PT):
    for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1)) if y<pt+21 else ((0,0),): B.s(cx+i,y,cz+j,'stripped_dark_oak_log',axis='y')
for k in range(6):
    a=k*2*np.pi/6+.35+.12*(k%3); log(B,(cx+3.3*np.cos(a),pt+1,cz+3.3*np.sin(a)),(cx+1.2*np.cos(a)-2.4*np.cos(a+.5),pt+12+k%3*3,cz+1.2*np.sin(a)-2.4*np.sin(a+.5)),'stripped_spruce_log')
for y in(pt+7,pt+8,pt+13): [B.s(cx+i,y,cz+j,['light_blue_wool','white_wool'][(y-pt)%2]) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if 1<abs(i)+abs(j)<3]
B.s(cx,PT,cz,'waxed_cut_copper'); B.s(cx,PT+1,cz,'lantern')
def banner(x,y,z,ln,w,cols,ph):
    prev=z
    for k in range(1,ln+1):
        off=2.4*np.sin(k*.42+ph)*(k/ln)**.6; yy=y-int(round(1.3*np.sin(k*.33+ph)*(k/ln))); xx=x+k; zz=int(round(z+k*.32+off)); ww=w if k<ln*.72 else max(1,int(round(w*(1-(k-ln*.72)/(ln*.32)))))
        for zq in range(min(zz,prev),max(zz,prev)+1):
            for j in range(ww):
                if B.g(xx,yy-j,zq)=='air': B.s(xx,yy-j,zq,cols[min(len(cols)-1,j*len(cols)//w)]+'_wool')
        prev=zz
banner(cx,PT-1,cz,40,9,['light_blue','light_blue','white','light_blue'],.3); banner(cx,PT-14,cz,28,5,['white','yellow'],1.4)
# 일곱 갈래 깃발줄: 벌어진 각·길이·색 차례가 저마다 다름. 나무·돌담을 비켜 기둥 자리를 고름
def okp(a,d,tp):
    x,z=int(round(cx+d*np.cos(a))),int(round(cz+d*np.sin(a))); j,i=z-BB[2],x-BB[0]
    if not(6<j<G.shape[0]-6 and 6<i<G.shape[1]-6): return
    w=G[j-4:j+5,i-4:i+5]
    if w.min()<150 or np.ptp(w)>2 or TD[j,i]<6 or np.hypot(x-fx,z-fz)<8 or (hx-4<x<hx+11 and abs(z-hz)<5): return
    g=int(HG[j,i]); 
    for t in np.linspace(0,1,90):
        X_,Y_,Z_=x+(cx-x)*t,g+6+(tp-g-6)*t-5*4*t*(1-t),z+(cz-z)*t
        for dy in(-1,0): 
            if TX[int(Y_)+dy-BB[4],int(round(Z_))-BB[2],int(round(X_))-BB[0]]: return
    return x,z,g
fx,fz,hx,hz=4911,1941,4903,1922; PO=[]
for k,(a,d,st) in enumerate(((.12,48,3),(.72,34,4),(1.85,40,3),(2.62,47,4),(3.28,52,3),(4.55,41,3),(5.5,50,4))):
    tp=pt+20+(k*2%3)*4; o=None
    for q in sorted(((abs(da)*30+abs(dd),da,dd) for da in np.arange(-.3,.31,.05) for dd in range(-12,9,2))):
        o=okp(a+q[1],d+q[2],tp)
        if o: break
    if not o: print('기둥 자리 없음',k); continue
    x,z,g=o; hp=6+k%2; PO.append((x,g,z,round(float(np.degrees(np.arctan2(z-cz,x-cx)))),round(float(np.hypot(x-cx,z-cz)))))
    for y in range(g+1,g+hp+1): B.s(x,y,z,'stripped_spruce_log',axis='y')
    B.s(x,g+hp+1,z,'lantern') if k%2 else None
    for q,(i,j) in enumerate(((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1))):
        gg=gy(HG,x+i,z+j); [B.s(x+i,y,z+j,RK[(q+k)%4]) for y in range(gg+1,g+2+(q+k)%2)] if (q+k)%5 else None
    flags(B,(x,g+hp-(1 if k%2 else 0),z),(cx,tp,cz),3+k*2%4,k,step=st,cols=WS_[k*2%5:]+WS_[:k*2%5])
print('깃발 기둥',PO)
# 작은 돌탑: 나무·길·깃발 기둥을 비켜 놓음. 마지막은 들머리 등
a_=A0+.03; TW=[(.8,30,3,1.9),(1.5,29,5,2.3),(2.3,32,4,1.5),(4.6,30,2,1.5),(5.2,33,6,2.4),(6.0,28,3,1.2),(.1,38,4,2.1),(2.95,40,3,1.6),(3.25,27,5,1.5),(4.05,27,5,1.5),(a_,rad(0)*LF(a_)+4.2,3,1.3)]; tw=[]
for k,(a,d,hh,w0) in enumerate(TW):
    for q in range(60):
        aa,dd=(a,d) if q==0 else (a+r.uniform(-.25,.25)*(q/30+.3),d+r.uniform(-3,5)); x,z=int(round(cx+dd*np.cos(aa))),int(round(cz+dd*np.sin(aa))); j,i=z-BB[2],x-BB[0]
        nb=[(x+u,z+v) for u in range(-3,4) for v in range(-3,4)]
        if HG[j-3:j+4,i-3:i+4].min()>=150 and (TD[j,i]>=5) and not any(c in W for c in nb) and all(np.hypot(x-u[0],z-u[2])>6 for u in PO) and np.hypot(x-fx,z-fz)>9 and not(hx-4<x<hx+11 and abs(z-hz)<5) and all(np.hypot(x-u,z-v)>6 for u,v in tw): break
    else: print('돌탑 자리 없음',k); continue
    tw.append((x,z)); g=gy(HG,x,z)
    for h in range(hh):
        w=w0*(1-h/hh)+.3
        for i in(-2,-1,0,1,2):
            for j in(-2,-1,0,1,2):
                if i*i+j*j<=w*w: [B.s(x+i,y,z+j,RK[(i+j*2+h+k)%4]) for y in range(min(g+1+h,gy(HG,x+i,z+j)+1),g+2+h)]
    if k in(1,4,8,9,10): B.s(x,g+1+hh,z,'lantern')
print('돌탑',tw)
def onpath(x,z): return (x,z) in W
def put(x,z,n,up=0,**p):
    y=gy(HG,x,z)+1+up; B.s(x,y,z,n,**p); return y
# 불가: 서쪽, 모닥불 둘레에 통나무 자리와 깔개
fx,fz=4911,1941; f0=gy(HG,fx,fz)
for i in range(-5,6):
    for j in range(-5,6):
        x,z=fx+i,fz+j; q=i*i+j*j
        if q<=26+3*r.random() and (q<=17 or abs(gy(HG,x,z)-f0)<=1 and gy(HG,x,z)<=f0):
            for y in range(gy(HG,x,z)+1,f0+6): B.s(x,y,z,'air') if isg(B.g(x,y,z)) or y>gy(HG,x,z) and not B.g(x,y,z).endswith(('wool','log')) else None
            for y in range(f0+1,gy(HG,x,z)+1): B.s(x,y,z,'air')
            for y in range(gy(HG,x,z)+1,f0): B.s(x,y,z,'dirt')
            B.s(x,f0,z,'coarse_dirt' if q<=6 or q<=14 and r.random()<.3 else 'grass_block'); HG[z-BB[2],x-BB[0]]=f0
B.s(fx,f0+1,fz,'campfire',facing='north'); [B.s(fx+i,f0+1,fz+j,'cobblestone_slab') for i,j in((1,1),(-1,1),(1,-1),(-1,-1))]
for (x,z,ln,a) in((fx-1,fz-4,3,'x'),(fx-4,fz-1,3,'z'),(fx-1,fz+4,3,'x')):
    for q in range(ln): B.s(x+(q if a=='x' else 0),f0+1,z+(q if a=='z' else 0),'stripped_spruce_log',axis=a)
for x,z,c in((fx+3,fz-2,'orange'),(fx+3,fz-1,'orange'),(fx+3,fz+1,'light_blue'),(fx+3,fz+2,'light_blue')): B.s(x,f0+1,z,c+'_carpet')
B.s(fx-3,f0+1,fz-3,'barrel',facing='up',open='false'); B.s(fx-3,f0+2,fz-3,'lantern'); B.s(fx-3,f0+1,fz+3,'hay_block',axis='x')
# 말 매는 자리: 북서쪽
hx,hz=4903,1922
for q in range(7):
    x=hx+q; g=gy(HG,x,hz); B.s(x,g+1,hz,'stripped_spruce_log' if q in(0,6) else 'spruce_fence',**({'axis':'y'} if q in(0,6) else {})); B.s(x,g+2,hz,'spruce_fence' if q not in(0,6) else 'stripped_spruce_log',**({} if q not in(0,6) else {'axis':'y'}))
for x,z in((hx+1,hz+2),(hx+2,hz+2),(hx+5,hz+2)): put(x,z,'hay_block',axis='x')
# 제물 돌상: 북쪽 신전을 바라봄
az=cz-22; ag=max(gy(HG,cx+i,az) for i in range(-4,5))
for i in range(-4,5):
    for j in(0,1):
        x,z=cx+i,az+j; [B.s(x,y,z,'cobblestone') for y in range(gy(HG,x,z)+1,ag+1)]
        [B.s(x,y,z,'air') for y in range(ag+1,ag+5) if not B.g(x,y,z).endswith('wool')]
        B.s(x,ag+1,z,'mossy_cobblestone' if abs(i)==4 else 'smooth_stone_slab',**({} if abs(i)==4 else {'type':'top'}))
for i,j,n,p in((-4,0,'lantern',{}),(4,0,'lantern',{}),(-2,0,'campfire',{'facing':'north'}),(2,0,'campfire',{'facing':'north'}),(0,1,'decorated_pot',dict(facing='north',cracked='false',waterlogged='false')),(-1,1,'light_blue_carpet',{}),(1,1,'white_carpet',{}),(0,0,'candle',dict(candles='4',lit='true',waterlogged='false')),(3,1,'candle',dict(candles='3',lit='true',waterlogged='false')),(-3,1,'candle',dict(candles='2',lit='true',waterlogged='false'))): B.s(cx+i,ag+2,az+j,n,**p)
# 꼭대기 제물과 등, 길가 등
for a,n,p in((2.0,'decorated_pot',dict(facing='north',cracked='false',waterlogged='false')),(4.1,'candle',dict(candles='4',lit='true',waterlogged='false')),(5.3,'lantern',{}),(.9,'lantern',{})):
    x,z=int(round(cx+3.6*np.cos(a))),int(round(cz+3.6*np.sin(a))); 
    if B.g(x,pt+1,z)=='air': B.s(x,pt+1,z,n,**p)
for q in np.r_[0.,.045,np.linspace(.12,.93,8)]:
    p=q*ph[-1]; h=T*q; rr=rad(h)*LF(p+A0,h)+1.4; x,z=int(round(cx+rr*np.cos(p+A0))),int(round(cz+rr*np.sin(p+A0))); y=pt+3
    while B.g(x,y,z) in('air',)or isg(B.g(x,y,z)) or B.g(x,y,z).endswith('_wool'): y-=1
    y+=0 if not B.g(x,y,z).endswith('_slab') else -1
    B.s(x,y+1,z,'mossy_cobblestone'); B.s(x,y+2,z,'lantern')
V=B.V; V[TM]=A[TM]   # 남긴 나무는 한 칸도 안 바꿈
# 돌 사이 못 나오는 홈 메우기
from scipy.sparse.csgraph import connected_components as CC
for t in range(12):
    U=V[30:120]; G_,idx,st,h_=K.graph(U); q=CC(G_,directed=True,connection='strong')[1]; F,Bk=K.reach(G_,idx,int(np.nonzero(q==np.bincount(q).argmax())[0][0])); m=F&~Bk&(D0<28)[None]; print('갇힘',int(m.sum()),end=' ')
    if not m.any(): break
    for y,j,i in np.argwhere(m):
        x,z=i+BB[0],j+BB[2]
        if (x,z) in W: continue
        yy=y+30+BB[4]; B.s(x,yy,z,rk(x,yy,z) if t%2 else 'cobblestone_slab')
        if t%2==0 and B.g(x,yy-1,z).endswith('_slab'): B.s(x,yy-1,z,'cobblestone'); B.s(x,yy,z,'air')
print(); ch=V!=A; connect(V,ch)
# 새 블록 때문에 받침 잃은 풀 걷기
N=np.array(io.REG.names+['?']).astype(str); nm=N[V]; pl=np.isin(nm,PLT[1:]); bad=pl.copy(); bad[1:]&=~(np.isin(nm[:-1],['grass_block','dirt','coarse_dirt','podzol'])|(nm[1:]==nm[:-1])&np.isin(nm[1:],['tall_grass','large_fern'])); bad&=ND.binary_dilation(ch,iterations=1); V[bad]=B.id('air'); print('걷은 풀',int(bad.sum()))
c,b,a=diff(A,V,B.O); wrl('합_돌무지.npz',c,b,a); # 고리 재기(기준 .15)
for y in range(165,182,2):
    R_=[]
    q=~np.isin(N[V[y-BB[4]]],PLT+['lantern'])&~np.char.endswith(N[V[y-BB[4]]],'_wool')&~np.char.endswith(N[V[y-BB[4]]],'_leaves')&(D0<34)&~np.char.endswith(N[V[y-BB[4]]],'_log')
    l_,_=ND.label(q); q=l_==l_[cz-BB[2],cx-BB[0]+3]; e=q&~ND.binary_erosion(q); v=D0[e]; R_.append(v.std()/v.mean()); print(y,round(float(R_[0]),3),end=' ')
print(); print('칸',len(c),'높이',c[:,1].min(),c[:,1].max(),'가로',c[:,0].min(),c[:,0].max(),c[:,2].min(),c[:,2].max(),'꼭대기 바닥',pt)
if '--갇힘' in sys.argv:
    for y,j,i in np.argwhere(m): print((i+BB[0],y+30+BB[4],j+BB[2]),'길' if (i+BB[0],j+BB[2]) in W else '', [B.g(i+BB[0],y+30+BB[4]+q,j+BB[2]) for q in(-1,0,1,2)])
    x0,x1,z0,z1=4936,4954,1942,1956; hh=lambda x,z:next((y for y in range(190,150,-1) if B.g(x,y,z)!='air' and not B.g(x,y,z).endswith('wool') and not isg(B.g(x,y,z))),0)
    for z in range(z0,z1): print(z,' '.join(f"{hh(x,z)}{'s' if B.g(x,hh(x,z),z).endswith('slab') else ' '}{'*' if (x,z) in W else ' '}" for x in range(x0,x1)))
