# ───── 5. 개울 다리, 나무집 사이 밧줄 다리
nb=0; done=[]
for c in ROADS+[None]:
    pts=c if c is not None else []
    for k,q in enumerate(pts):
        if dB[int(round(q[1]))-Z0,int(round(q[0]))-X0]<.8 and not any(np.hypot(q[0]-a,q[1]-b)<9 for a,b in done):
            t=pts[min(k+3,len(pts)-1)]-pts[max(k-3,0)]; t/=np.linalg.norm(t); e0,e1=q-t*4.6,q+t*4.6; y0=max(gi(*e0),gi(*e1)); nn=np.array([-t[1],t[0]]); done.append(tuple(q)); nb+=1
            for u in np.arange(-4.6,4.7,.4):
                h=y0+(1 if abs(u)<2.7 else .5 if abs(u)<3.8 else 0)
                for w in np.arange(-2.2,2.3,.4):
                    x,z=q+t*u+nn*w; x,z=int(round(x)),int(round(z)); i,j=z-Z0,x-X0
                    if OCC[i,j] or TR[i,j]: continue
                    if abs(w)<1.9:
                        if h==y0: G[i,j]<y0 and not CH[i,j] and terr(i,j,y0); LN[i,j]=1; continue
                        B.s(x,y0+1,z,'spruce_slab' if h%1 else 'spruce_planks'); [B.s(x,y0+a,z,'air') for a in(2,3,4)]; G[i,j]=y0+1; LN[i,j]=1
                        if h%1 and NM[V[y0-Y0,i,j]] in('air','water') and not CH[i,j]: B.s(x,y0,z,'dirt')
            for s_ in(-1,1):
                for u in(-3.4,-1.2,1.2,3.4): x,z=q+t*u+nn*s_*2.2; x,z=int(round(x)),int(round(z)); LN[z-Z0,x-X0]=0; B.s(x,y0+1,z,'dark_oak_log'); B.s(x,y0+2,z,'spruce_fence'); abs(u)>3 and u*s_>0 and B.s(x,y0+3,z,'lantern',hanging='false'); [B.s(x,yy,z,'dark_oak_log') for yy in range(int(G0[z-Z0,x-X0])-1,y0+1) if NM[V[yy-Y0,z-Z0,x-X0]] in('air','water')]
if len(GRV)>1:
    (xa,za,Ra,ya,fa),(xb,zb,Rb,yb_,fb)=GRV[:2]; p,q=np.array([xa,za],float),np.array([xb,zb],float); t=(q-p)/np.linalg.norm(q-p); nn=np.array([-t[1],t[0]]); L_=np.linalg.norm(q-p); s0,s1=Ra+2.2,L_-Rb-2.2; print('밧줄 다리',round(s1-s0))
    for u in np.arange(s0-.8,s1+.9,.35):
        a=np.clip((u-s0)/(s1-s0),0,1); h=ya+8+(yb_-ya)*a-2.2*np.sin(np.pi*a); h2=int(round(h*2))
        for w in np.arange(-1.8,1.9,.35):
            x,z=p+t*u+nn*w; x,z=int(round(x)),int(round(z)); e=min(np.hypot(x-xa,z-za)-Ra,np.hypot(x-xb,z-zb)-Rb); y=h2//2
            if abs(w)<1.3:
                if e>3.0:
                    if h2%2: B.s(x,y+1,z,'spruce_slab'); B.s(x,y,z,'air') if B.g(x,y,z)=='oak_leaves' else 0; tp=y+1
                    else: B.s(x,y,z,'spruce_slab',type='top'); tp=y
                else: tp=ya+8 if a<.5 else yb_+8
                [B.s(x,tp+k,z,'air') for k in(1,2,3)]
            elif e>3.0 and abs(w)>1.55 and B.g(x,y+1,z) in('air','oak_leaves'): B.s(x,y+1,z,'spruce_fence'); B.g(x,y,z) in('air','oak_leaves') and B.s(x,y,z,'spruce_fence')
for x,z,R,y,f in GRV:                           # 발코니로 나가는 문
    for q in ('south','north','east','west'):
        F_=Fr(B,x,y+8,z,q); v=-int(round(R)); 
        if q==Fr(B,x,y,z,f).F('left'): continue
        for h in(1,2): F_.p(0,v,h,'air'); F_.p(0,v+1,h,'air'); [F_.p(u,v,h,'stripped_dark_oak_wood',axis='y') for u in(-1,1)]
        F_.p(0,v,3,'stripped_dark_oak_wood',axis='y'); F_.p(0,v,0,'spruce_planks'); F_.p(0,v-1,1,'air'); F_.p(0,v,1,'spruce_door',facing='back',half='lower'); F_.p(0,v,2,'spruce_door',facing='back',half='upper'); break
    for k in range(4): a=k*np.pi/2+.8; X,Z=int(round(x+np.cos(a)*(R+2.3))),int(round(z+np.sin(a)*(R+2.3))); B.g(X,y+9,Z)=='spruce_fence' and (B.s(X,y+10,Z,'lantern',hanging='false'))
# ───── 6. 고목으로 가는 문(뿌리 아치 둘)과 폭포 굴 바위 턱 길
def arch2(p,q,H,w):
    p,q=np.array(p,float),np.array(q,float); ya,yb=gi(*p),gi(*q); L_=np.linalg.norm(q-p); pr=None
    for t in np.linspace(0,1,int((L_+H*2)*2)):
        c=p+(q-p)*t; h=ya+(yb-ya)*t-1+H*max(0.,np.sin(np.pi*t))**.62; k=w*(1.25-.55*np.sin(np.pi*t))
        for a in np.arange(-2,2.1,1):
            for b in np.arange(-2,2.1,1):
                for e in np.arange(-2,2.1,1):
                    if a*a+b*b+e*e<=k*k+.3:
                        x,y,z=round(c[0]+a),round(h+e),round(c[1]+b); B.s(x,y,z,'dark_oak_wood' if nz(x,y,z)<1.1 else 'moss_block',**(dict(axis='y') if nz(x,y,z)<1.1 else {})); y<=gi(c[0],c[1])+3 and OCC.__setitem__((int(z)-Z0,int(x)-X0),1)
    c=(p+q)/2; return c,(ya+yb)/2-1+H
LN2=LN.copy(); GATE=[]
for p,q,H,w in(((1346,2781),(1352,2790),9,1.5),((1338,2787),(1345,2796),10,1.7)):
    c,h=arch2(p,q,H,w); GATE.append((int(c[0]),int(c[1]))); x,z=int(round(c[0])),int(round(c[1])); y=int(h)+3
    while B.g(x,y,z)!='air' or B.g(x,y+1,z)=='air' and y>h-4: 
        y-=1
        if y<h-6: break
    B.s(x,y,z,'iron_chain',axis='y',waterlogged='false'); B.s(x,y-1,z,'lantern',hanging='true')
LED=curve([(1346,2789,-10),(1341,2794,-10),(1336,2796,-8.5),(1330,2797,-5.5),(1325,2797.5,-2.5),(1320,2796.5,0),(1315,2793,1),(1309,2789.5,0),(1303,2789,-2),(1298,2791.5,-4),(1295.5,2796,-5),(1292,2800,-5),(1287,2801.5,-5),(1281,2801.5,-2.8),(1275,2802.5,-.3),(1268,2803.2,-1),(1262,2803.2,-3),(1256,2803,-5),(1249,2803,-5),(1240,2803.5,-5),(1234,2801.5,-5.5),(1230.5,2799.5,-6),(1229,2796,-6),(1227.6,2792.5,-6.4),(1227,2791,-7),(1225,2788.5,-7),(1220,2786,-7.5)],.3)
ix=np.full((Zn,Xn),-1); LV2={}; DLe=np.full((Zn,Xn),99.); FALLW=[]
for q in LED:
    for a in range(-3,4):
        for b in range(-3,4):
            x,z=int(round(q[0]))+a,int(round(q[1]))+b; e=np.hypot(x-q[0],z-q[1]); i,j=z-Z0,x-X0
            if e<DLe[i,j]: DLe[i,j]=e; LV2[(i,j)]=q[2]
KEEPW=0; LEDC=[]
for (i,j),y_ in LV2.items():
    e=DLe[i,j]; x,z=j+X0,i+Z0
    if e<=1.75:
        h2=int(round(y_*2)); y=h2//2; t=y+(h2%2)
        if wat[max(0,y-Y0-1):t+4-Y0,i,j].any(): KEEPW+=1; FALLW.append((x,z))
        below=[yy for yy in range(y,y-4,-1) if yy>=-39 and NM[V[yy-Y0,i,j]] not in('air','water') and not LV[yy-Y0,i,j]]; stone=bool(below)
        for yy in range(t+1,t+5): B.s(x,yy,z,'air')
        if stone:
            for yy in range(below[0]+1,y+1): B.s(x,yy,z,pick(['stone','andesite','mossy_cobblestone']))
            if h2%2: B.s(x,t,z,pick(['mossy_cobblestone_slab','cobblestone_slab','stone_slab'])); B.s(x,y,z,'stone')
            else: B.s(x,y,z,pick(['mossy_cobblestone','andesite','moss_block','stone','mossy_cobblestone']))
        else:
            B.s(x,t,z,'spruce_slab') if h2%2 else B.s(x,y,z,'spruce_slab',type='top'); 
            if (x%5==0) and e>1.1:
                for yy in range(y-(0 if h2%2 else 1),-20,-1):
                    if NM[V[yy-Y0,i,j]] not in('air','water') : break
                    B.force=True; B.s(x,yy,z,'dark_oak_log'); B.force=False
        LEDC.append((i,j,t))
LS={(i,j) for i,j,_ in LEDC}; led=np.zeros((Zn,Xn),bool); LT=np.full((Zn,Xn),-99); 
for i,j,t in LEDC: led[i,j]=1; LT[i,j]=t
nf=0
for i,j in np.argwhere(led):                    # 물 쪽 난간
    for a,b in((1,0),(-1,0)):
        u,w=i+a,j+b
        if led[u,w]: continue
        t=int(LT[i,j]); x,z=w+X0,u+Z0; col=[NM[V[yy-Y0,u,w]] for yy in range(t+1,t-4,-1)]
        if all(c in('air','water') for c in col[:4]) and 1244<x<1340: B.s(x,t,z,'spruce_slab',type='top'); B.s(x,t+1,z,'spruce_fence'); nf+=1; (x%9==0 and a==1) and (B.s(x,t+2,z,'lantern',hanging='false'))
for k in range(0,len(LED)):                     # 바위 속 좁은 굴: 뿌리 갈비와 이끼, 빛나는 열매
    q=LED[k]
    if not 1298<=q[0]<=1316 or k%16: continue
    t=LED[min(k+3,len(LED)-1)]-LED[max(k-3,0)]; t=t[:2]/np.linalg.norm(t[:2]); nn=np.array([-t[1],t[0]]); y=int(round(q[2]))
    for w,h in((-2.2,1),(-2.3,2),(-2.2,3),(-1.7,4),(-.9,5),(0,5),(.9,5),(1.7,4),(2.2,3),(2.3,2),(2.2,1),(-2.2,0),(2.2,0)):
        x,z=int(round(q[0]+nn[0]*w)),int(round(q[1]+nn[1]*w))
        if h>=4 or not led[z-Z0,x-X0]: B.s(x,y+h,z,'dark_oak_wood',axis='y')
    x,z=int(round(q[0])),int(round(q[1])); B.g(x,y+4,z)=='air' and (B.s(x,y+4,z,'lantern',hanging='true') if k%32==0 else B.s(x,y+4,z,'hanging_roots',waterlogged='false'))
for i,j in np.argwhere(ND.binary_dilation(led,iterations=2)):
    x,z=j+X0,i+Z0
    if not 1296<=x<=1318: continue
    for y in range(-7,8):
        if NM[V[y-Y0,i,j]] in('stone','andesite') and nz(x,y,z)>.75 and any(NM[V[y-Y0,i+a,j+b]]=='air' for a,b in((0,1),(0,-1),(1,0),(-1,0))): B.s(x,y,z,'moss_block' if r.random()<.5 else 'mossy_cobblestone')
print('개울 다리',nb,'바위 턱 길 칸',len(LEDC),'폭포 물에 걸린 칸',KEEPW,FALLW[:6],'난간',nf)
# ───── 7. 텃밭·울타리·마당 물건
free=lambda: ~(OCC|LN|TR|CH|LAKE)&(xx>1342)&(G<2)
def plot(cx,cz,w,l):
    a=np.s_[cz-l//2-Z0:cz+l//2+1-Z0,cx-w//2-X0:cx+w//2+1-X0]
    if a[0].start<0 or a[1].start<0 or a[0].stop>Zn or a[1].stop>Xn or not free()[a].all() or np.ptp(G[a])>1: return False
    y=int(np.median(G[a])); cr=pick(['wheat','carrots','potatoes','beetroots'])
    for z in range(cz-l//2,cz+l//2+1):
        for x in range(cx-w//2,cx+w//2+1):
            i,j=z-Z0,x-X0; terr(i,j,y); ed=x in(cx-w//2,cx+w//2) or z in(cz-l//2,cz+l//2); OCC[i,j]=1
            for h in range(1,4): (NM[V[y+h-Y0,i,j]] in PLANTS or LV[y+h-Y0,i,j]) and B.s(x,y+h,z,'air')
            if ed: B.s(x,y+1,z,'spruce_fence') if not(z==cz+l//2 and x==cx) else B.s(x,y+1,z,'spruce_fence_gate',facing='south',open='false',powered='false',in_wall='false')
            elif x==cx: B.s(x,y,z,'water')
            else: B.s(x,y,z,'farmland',moisture=7); B.s(x,y+1,z,cr,age=3 if cr=='beetroots' else 7)
    return True
np_=0; c=np.argwhere(free()&(dR<16)&(dP>14)&(xx>1350)&(dT>3)); r.shuffle(c)
for i,j in c:
    if np_>=4: break
    if plot(int(j)+X0,int(i)+Z0,7,[5,7][np_%2]): np_+=1
def put1(cond,n,gap,fn):
    c=np.argwhere(cond&free()); r.shuffle(c); u=[]
    for i,j in c:
        if len(u)>=n: break
        if any(abs(i-a)+abs(j-b)<gap for a,b in u): continue
        x,z,y=int(j)+X0,int(i)+Z0,int(G[i,j])
        if NM[V[y+2-Y0,i,j]]!='air' or np.ptp(G[max(0,i-1):i+2,max(0,j-1):j+2])>1: continue
        if fn(x,y,z) is not False: u.append((i,j)); OCC[i,j]=1
    return len(u)
def post(x,y,z):
    a,b=[(1,0),(-1,0),(0,1),(0,-1)][int(np.argmin([dR[z+b-Z0,x+a-X0] for a,b in((1,0),(-1,0),(0,1),(0,-1))]))]
    if any(NM[V[y+h-Y0,z+b*k-Z0,x+a*k-X0]] not in PLANTS+['air','oak_leaves','pink_petals'] for h in(1,2,3,4) for k in(0,1)): return False
    B.s(x,y+1,z,'stripped_oak_log',axis='y'); [B.s(x,y+h,z,'spruce_fence') for h in(2,3,4)]; B.s(x+a,y+4,z+b,'spruce_fence'); B.s(x+a,y+3,z+b,'lantern',hanging='true')
def glow(x,y,z): B.s(x,y,z,'shroomlight'); B.s(x,y+1,z,'moss_carpet')
def seat(x,y,z): B.s(x,y+1,z,'stripped_oak_log',axis='y')
def rock(x,y,z):
    for a in range(-1,2):
        for b in range(-1,2):
            if a*a+b*b<2+r.random() and free()[z+b-Z0,x+a-X0]: B.s(x+a,int(G[z+b-Z0,x+a-X0])+1,z+b,pick(['mossy_cobblestone','andesite','stone','moss_block']))
    B.s(x,y+2,z,pick(['mossy_cobblestone','andesite','moss_carpet']))
def log_(x,y,z):
    a=[(1,0),(0,1)][int(r.integers(2))]
    if not all(free()[z+a[1]*k-Z0,x+a[0]*k-X0] and G[z+a[1]*k-Z0,x+a[0]*k-X0]==y for k in(-1,0,1)): return False
    for k in(-1,0,1): B.s(x+a[0]*k,y+1,z+a[1]*k,'oak_log',axis='x' if a[0] else 'z'); r.random()<.4 and B.s(x+a[0]*k,y+2,z+a[1]*k,'moss_carpet'); OCC[z+a[1]*k-Z0,x+a[0]*k-X0]=1
ring_=(dR>2.2)&(dR<3.6); a1=put1(ring_&(dP>7),13,14,post); a2=put1((dP>3.2)&(dP<4.6)|(dP>7)&(dP<8),0,5,seat); a3=put1((dR<14)&(dR>4),9,12,rock); a4=put1((dR<16)&(dR>4),6,14,log_)
# 빈터 한가운데 모닥불 자리
x,z=PZ; y=gi(x,z); B.s(x,y,z,'cobblestone'); B.s(x,y+1,z,'campfire'); BE.append((x,z,y+1,'campfire')); LN[z-Z0,x-X0]=0; OCC[z-Z0,x-X0]=1
for a in range(-1,2):
    for b in range(-1,2):
        if (a,b)!=(0,0) and abs(a)+abs(b)==1: B.s(x+a,gi(x+a,z+b),z+b,'mossy_cobblestone')
for a,b in((3,0),(-3,1),(1,3),(-1,-3),(2,-3)):
    i,j=z+b-Z0,x+a-X0; B.s(x+a,int(G[i,j])+1,z+b,'stripped_oak_log',axis='x' if a in(1,-1,2) else 'z'); LN[i,j]=0; OCC[i,j]=1
# 놀이터: 과녁과 통나무 넘기
for k,(x,z) in enumerate(((1433,2806),(1437,2803),(1441,2799))):
    i,j=z-Z0,x-X0
    if free()[i,j] and G[i,j]>-14: y=int(G[i,j]); B.s(x,y+1,z,'spruce_fence'); B.s(x,y+2,z,'hay_block' if k%2 else 'target',**(dict(axis='x') if k%2 else {}))
# 꽃과 풀, 개울가
gr=free()&(dR<22)&np.isin(NM[np.take_along_axis(V,(G-Y0)[None],0)[0]],['grass_block','moss_block']); up=np.take_along_axis(V,np.clip(G+1-Y0,0,V.shape[0]-1)[None],0)[0]
for i,j in np.argwhere(gr&(NM[up]=='air')):
    p=.34+.18*n2[i,j]+(.25 if dBr[i,j]<5 else 0)
    if r.random()<p: B.s(j+X0,int(G[i,j])+1,i+Z0,pick(['short_grass','short_grass','fern','short_grass','azure_bluet','dandelion','oxeye_daisy','pink_petals','cornflower','lily_of_the_valley'] if n2[i,j]<.9 else ['pink_petals','allium','poppy','flowering_azalea','firefly_bush','bush']))
for i,j in np.argwhere(CH&(dBr>.8)):
    if r.random()<.12 and NM[V[int(SF[i,j])+1-Y0,i,j]]=='air' and all(NM[V[int(SF[i,j])-Y0,i+a,j+b]]!='air' for a,b in((0,1),(0,-1),(1,0),(-1,0))): B.s(j+X0,int(SF[i,j])+1,i+Z0,'lily_pad')
print('텃밭',np_,'등',a1,'걸상',a2,'바위',a3,'통나무',a4)
# ───── 8. 마무리
ch=V!=ORG; print('이음',connect(V,ch)); print('뜬 조각',loose(V,ch))
for _ in range(3):
    N=Nm(V); so=solidmask(V)&~N.isin(STAND+['vine','pink_petals','lily_pad']); l,n=ND.label(so,np.ones((3,3,3))); an=np.zeros(n+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    f=~an[l]; print('뜬 것 걷음',int(f.sum())); V[f]=AIR
    if not f.any(): break
LGT['cave_vines']=14; LNA=LN|led; GA=np.where(led,LT,G)
nl=0; lz,lx=np.nonzero(LNA)
for _ in range(4):
    L=light(V); dark=[(i,j) for i,j in zip(lz,lx) if L[min(GA[i,j]+1-Y0,V.shape[0]-1),i,j]<=3]; dn=[]
    for i,j in dark:
        if any(abs(i-a)+abs(j-b)<8 for a,b in dn): continue
        fr=free()|(ND.binary_dilation(led,iterations=2)&~led&(G0>-90)); q=[(abs(i-a)+abs(j-b),a,b) for a in range(max(i-4,0),min(i+5,Zn)) for b in range(max(j-4,0),min(j+5,Xn)) if fr[a,b] and not LNA[a,b]]
        if led[i,j]:                            # 굴 안: 벽 선반 등
            t=int(LT[i,j]); q=[(abs(i-a)+abs(j-b),a,b) for a in range(i-4,i+5) for b in range(j-3,j+4) if not led[a,b] and NM[V[t+1-Y0,a,b]]=='air' and NM[V[t-Y0,a,b]] not in PLANTS+['air','water','vine'] and NM[V[t+2-Y0,a,b]]=='air']
            if not q: continue
            _d,a,b=min(q); B.s(b+X0,t+1,a+Z0,'mossy_cobblestone_wall'); B.s(b+X0,t+2,a+Z0,'lantern',hanging='false')
        else:
            q=[e for e in q if min(G[e[1]-1,e[2]],G[e[1]+1,e[2]],G[e[1],e[2]-1],G[e[1],e[2]+1])>=G[e[1],e[2]] and NM[V[G[e[1],e[2]]+1-Y0,e[1],e[2]]] in PLANTS+['air','pink_petals'] and NM[V[G[e[1],e[2]]+2-Y0,e[1],e[2]]]=='air' and NM[V[G[e[1],e[2]]+3-Y0,e[1],e[2]]]=='air']
            if not q: continue
            _d,a,b=min(q); glow(b+X0,int(G[a,b]),a+Z0); OCC[a,b]=1
        dn.append((i,j)); nl+=1
    if not dn: break
print('더 놓은 등',nl,'어두운 칸',len(dark)); print('받침 없는 것 걷음',support(V,V!=ORG)); print('이음',connect(V,V!=ORG))
N=Nm(V); so=solidmask(V)&~N.isin(STAND+['vine','pink_petals','lily_pad']); l,n=ND.label(so); an=np.zeros(n+1,bool); an[0]=1
for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
f=~an[l]&(V!=ORG); V[f]=AIR; print('면으로 안 닿은 새 칸 걷음',int(f.sum())); support(V,V!=ORG); connect(V,V!=ORG)
save('안_숲마을.npz',B); json.dump(BE,open('_안_엔티티.json','w'),default=int); json.dump([list(q) for q in DOORS],open('_집.json','w'),default=float); np.savez_compressed('_길.npz',LN=LN,led=led,G=G,LT=LT,CH=CH); print('바뀐 칸',int((V!=ORG).sum()),round(time.time()-t0),'초')
