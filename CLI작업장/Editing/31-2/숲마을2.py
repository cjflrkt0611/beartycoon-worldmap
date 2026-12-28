# ───── 3. 집 부품
SK=['oak_wood','dark_oak_wood','stripped_spruce_wood']; SKS=(['dark_oak_wood','spruce_wood','oak_wood'],['oak_wood','spruce_wood','dark_oak_wood'],['spruce_wood','oak_wood','dark_oak_wood'])
def bark(x,y,z,yb,mo=.1):
    g=nz(x,y,z); h=y-yb
    if h<=1 and g>.9 or h<=4 and g>1.75: return 'moss_block',{}
    a=nz(x,yb+3+(y-yb)//5,z)
    return (SK[1] if a>.95 else SK[2] if a<-1.3 else SK[0]),dict(axis='y')
def rnd(x,z,R,seed):
    rr=np.random.default_rng(seed); am=rr.uniform(.1,.95,4); ph=rr.uniform(0,6.28); nr=int(rr.integers(5,8))
    def rho(a,h):
        q=R+am[int(((a+np.pi)//(np.pi/2))%4)]*max(0,-np.cos(4*a)); fl=[2.0,1.15,.55,.2][int(h)] if 0<=h<4 else 2.2 if h<0 else 0
        return q+fl*max(0.,float(np.cos(nr*a+ph)))**2
    return rho,nr,ph
def facing_ok(a,f,w=.42): b=np.arctan2(DI[f][1],DI[f][0]); return abs((a-b+np.pi)%(2*np.pi)-np.pi)<w
OCC=np.zeros((Zn,Xn),bool)
def shell(x,z,R,y,H,f,seed,rag=0,doorh=True):
    """속 빈 줄기 벽. H=벽 높이. rag=위쪽 들쭉날쭉"""
    rho,nr,ph=rnd(x,z,R,seed); q=int(R+4); hz=[]
    for ix in range(x-q,x+q+1):
        for iz in range(z-q,z+q+1):
            e=np.hypot(ix-x,iz-z); a=np.arctan2(iz-z,ix-x) if e else 0; i,j=iz-Z0,ix-X0
            if e<=R+2.6: OCC[i,j]|=e<=R+1.2
            top=H+(int(round(rag*max(0,.5+.8*np.cos(a-ph)+.35*nz(ix,y+H,iz)))) if rag else 0)
            for h in range(-4,top+1):
                rr=rho(a,h) if not(h<3 and facing_ok(a,f,.5)) else R
                if e>rr+.35: continue
                Y=y+h
                if e>R-1.05 or h<0 and Y<=G[i,j]+0:
                    if h<0 and Y<=G0[i,j]-2: continue
                    n,p=bark(ix,Y,iz,y); B.s(ix,Y,iz,n,**p)
                elif h==0: B.s(ix,Y,iz,'dark_oak_planks' if (ix+iz)%5 else 'spruce_planks')
                elif 0<h<=H: B.s(ix,Y,iz,'air')
    for k in range(nr):                          # 바닥을 기는 뿌리
        a=(2*np.pi*k-ph)/nr
        if facing_ok(a,f,.62): continue
        px,pz=x+np.cos(a)*(R+1),z+np.sin(a)*(R+1); L_=r.uniform(2.5,5.5); tw=r.uniform(-.5,.5)
        for t in np.arange(0,L_,.5):
            cx,cz=int(round(px+np.cos(a+tw*t/L_*1.6)*t)),int(round(pz+np.sin(a+tw*t/L_*1.6)*t))
            if not(0<=cz-Z0<Zn and 0<=cx-X0<Xn) or LN[cz-Z0,cx-X0] or CH[cz-Z0,cx-X0] or LAKE[cz-Z0,cx-X0]: break
            g=int(G[cz-Z0,cx-X0]); ax='x' if abs(np.cos(a))>.7 else 'z'; B.s(cx,g+(1 if t<L_*.55 else 0),cz,'dark_oak_wood',axis=ax); t<1.2 and B.s(cx,g+2,cz,'dark_oak_wood',axis='y'); OCC[cz-Z0,cx-X0]=1
def door(x,z,R,y,f,kind='spruce_door',awn=True,lampn=True):
    F_=Fr(B,x,y,z,f); v=-int(round(R)); 
    for u in(-1,0,1):
        for h in(1,2): F_.p(u,v,h,'air'); F_.p(u,v+1,h,'air' if u==0 else 'stripped_oak_wood',**({} if u==0 else dict(axis='y'))); 
    for u in(-1,1):
        for h in(1,2): F_.p(u,v,h,'stripped_oak_wood',axis='y')
    F_.p(0,v,0,'spruce_planks'); F_.p(0,v+1,0,'spruce_planks'); F_.p(0,v,1,kind,facing='back',half='lower'); F_.p(0,v,2,kind,facing='back',half='upper')
    F_.p(-1,v,3,'oak_stairs',facing='right',half='top'); F_.p(1,v,3,'oak_stairs',facing='left',half='top'); F_.p(0,v,3,'stripped_oak_wood',axis='y'); F_.p(0,v+1,3,'air')
    if awn:
        for u in(-2,-1,0,1,2): F_.p(u,v-1,4,'oak_leaves' if abs(u)==2 or (u+x)%3==0 else 'moss_block'); abs(u)<2 and F_.p(u,v-2,3,'oak_leaves')
        F_.p(0,v,4,'dark_oak_wood',axis='y')
    if lampn: F_.p(-2 if awn else 2,v-1,3,'lantern',hanging='true') if awn else 0
    F_.p(0,v-1,0,'mossy_cobblestone'); 
    for u in(-1,0,1):
        for h in(1,2): F_.p(u,v-1,h,'air')
    for u in(-2,2):
        X,Z=F_.w(u,v-1); 
        if u==2: F_.p(u,v-1,1,pick(['potted_poppy','potted_fern','potted_azure_bluet','potted_cornflower']))
    return F_.w(0,v-3)
def window(x,z,R,y,f,h=2,box=True):
    F_=Fr(B,x,y,z,f); v=-int(round(R))
    for u in(-1,0,1):
        for k in(0,1):
            F_.p(u,v,h+k,'glass' if u==0 or R>5 else 'stripped_oak_wood',**({} if u==0 or R>5 else dict(axis='y'))); F_.p(u,v+1,h+k,'air'); 
    F_.p(-1,v,h+2,'oak_stairs',facing='right',half='top') if R>5 else 0; F_.p(1,v,h+2,'oak_stairs',facing='left',half='top') if R>5 else 0; R>5 and F_.p(0,v,h+2,'glass')
    if box:
        for u in(-1,0,1):
            X,Z=F_.w(u,v-1)
            if NM[V[y+h-1-Y0,Z-Z0,X-X0]] in PLANTS+['air']: F_.p(u,v-1,h-1,'spruce_trapdoor',facing='front',half='top',open='false'); NM[V[y+h-Y0,Z-Z0,X-X0]] in PLANTS+['air'] and F_.p(u,v-1,h,pick(['moss_carpet','potted_poppy','potted_dandelion','moss_carpet','potted_oxeye_daisy']))
def inside(x,z,R,y,f,fl,seed):
    F_=Fr(B,x,y,z,f); Ri=int(R-1.2); rr=np.random.default_rng(seed)
    if fl>1:                                      # 사다리: 문에서 볼 때 왼쪽 안벽
        u=-int(round(R-1.05)); u=-(int(R-1.05+.35))
        while F_.B.g(F_.w(u,0)[0],y+1,F_.w(u,0)[1])!='air': u+=1
        for h in range(1,4*(fl-1)+1): F_.p(u,0,h,'ladder',facing='right'); F_.p(u-1,0,h,'dark_oak_wood',axis='y')
        LD=u
    for k in range(1,fl):
        for a in range(-Ri-2,Ri+3):
            for b in range(-Ri-2,Ri+3):
                X,Z=F_.w(a,b)
                if np.hypot(a,b)<=R-1.0 and (a,b)!=(LD,0): F_.p(a,b,4*k,'spruce_planks' if (a+b)%4 else 'dark_oak_planks')
        F_.p(LD,0,4*k,'ladder',facing='right'); F_.p(LD,0,4*k+1,'air')
    for k in range(fl):
        h=4*k; F_.p(0,0,h+3,'lantern',hanging='true') if k<fl-1 or True else 0
        c=pick(['green_carpet','lime_carpet','brown_carpet','yellow_carpet','cyan_carpet'])
        for a in(-1,0,1):
            for b in(-1,0,1): abs(a)+abs(b)<2 and F_.p(a,b,h+1,c)
    def put(a,b,h,n,**p):
        X,Z=F_.w(a,b)
        if B.g(X,y+h,Z)=='air' and np.hypot(a,b)<R-1.1 and B.g(X,y+h-1,Z)!='air': F_.p(a,b,h,n,**p); return True
    e=int(R-1.6); t=4*(fl-1); 
    if put(e,1,t+1,'air') is not None and B.g(*[(q[0],y+t+1,q[1]) for q in(F_.w(e,2),)][0])=='air' and np.hypot(e,2)<R-1.1: F_.p(e,1,t+1,'green_bed',facing='back',part='foot',occupied='false'); F_.p(e,2,t+1,'green_bed',facing='back',part='head',occupied='false'); [BE.append((*F_.w(e,q),y+t+1,'green_bed')) for q in(1,2)]
    for a,b,n in((1,e,'barrel'),(2,e,'crafting_table'),(-1,e,'bookshelf'),(-2,e,'barrel'),(e,-1,'bookshelf')):
        if put(a,b,1,n,**(dict(facing='up',open='false') if n=='barrel' else {})) and n=='barrel': BE.append((*F_.w(a,b),y+1,'barrel'))
def roof(x,z,R,y,kind,seed):
    """y=천장 높이(집 벽 위)"""
    rr=np.random.default_rng(seed); q=int(R+3)
    for ix in range(x-q,x+q+1):
        for iz in range(z-q,z+q+1):
            e=np.hypot(ix-x,iz-z)+.28*nz(ix,y,iz); 
            if np.hypot(ix-x,iz-z)<=R-.9: B.s(ix,y,iz,'dark_oak_planks')
            if kind=='잎':
                if R-1.2<e<=R+1.7: B.s(ix,y,iz,LF)
                if e<=R+.9: B.s(ix,y+1,iz,LF if e>R-1 or nz(ix,y+1,iz)>.9 else 'moss_block')
                if e<=R-1.4: B.s(ix,y+2,iz,'moss_block' if nz(ix,y+2,iz)<.6 else 'oak_leaves')
                if e<=R-3: B.s(ix,y+3,iz,'moss_block')
                t=y+(4 if e<=R-3 else 3 if e<=R-1.4 else 2); 
                if e<=R-1.2 and r.random()<.24: B.s(ix,t,iz,pick(['pink_petals','moss_carpet','short_grass','dandelion','pink_petals','fern']),**({}))
                if R+.7<e<=R+1.7 and r.random()<.26: B.s(ix,y-1,iz,LF)
            else:                                # 잘린 테: 나이테 윗면
                if np.hypot(ix-x,iz-z)<=R-.9:
                    g=nz(ix,y,iz); ring=int(round(np.hypot(ix-x,iz-z)))%2
                    B.s(ix,y,iz,'moss_block' if g>.35 else 'stripped_dark_oak_log' if ring else 'stripped_oak_log',**({} if g>.35 else dict(axis='y'))); g>.35 and r.random()<.5 and B.s(ix,y+1,iz,pick(['fern','short_grass','moss_carpet','pink_petals','dandelion','bush']))
def blob(x,y,z,a,h,dens=.0):
    for ix in range(int(x-a-1),int(x+a+2)):
        for iz in range(int(z-a-1),int(z+a+2)):
            for iy in range(int(y-h-1),int(y+h+2)):
                q=((ix-x)/a)**2+((iz-z)/a)**2+((iy-y)/h)**2
                if q+.16*nz(ix,iy,iz)<=1 and 0<=iy-Y0<V.shape[0] and 0<=iz-Z0<Zn and 0<=ix-X0<Xn and NM[V[iy-Y0,iz-Z0,ix-X0]]=='air': B.s(ix,iy,iz,'oak_leaves')
def limb(p,q,w0,w1,n='dark_oak_wood'):
    p,q=np.array(p,float),np.array(q,float); L_=np.linalg.norm(q-p); ax='xyz'[int(np.abs(q-p).argmax())]
    for t in np.linspace(0,1,int(L_*2)+2):
        c=p+(q-p)*t; w=w0+(w1-w0)*t; k=int(np.ceil(w))
        for a in range(-k,k+1):
            for b in range(-k,k+1):
                for e in range(-k,k+1):
                    if a*a+b*b+e*e<=w*w+.2: B.s(round(c[0]+a),round(c[1]+b),round(c[2]+e),n,axis=ax)
def branch(x,y,z,R,a,L_=4,leaf=2.6):
    c,s=np.cos(a),np.sin(a); limb((x+c*(R-.5),y,z+s*(R-.5)),(x+c*(R+L_*.6),y+1.4,z+s*(R+L_*.6)),.9,.6); limb((x+c*(R+L_*.6),y+1.4,z+s*(R+L_*.6)),(x+c*(R+L_),y+3,z+s*(R+L_)),.6,.3); blob(x+c*(R+L_),y+3.6,z+s*(R+L_),leaf,leaf*.7)
def balcony(x,z,R,y,f,W=2.8):
    """줄기 둘레 발코니. y=바닥"""
    q=int(R+W+2)
    for ix in range(x-q,x+q+1):
        for iz in range(z-q,z+q+1):
            e=np.hypot(ix-x,iz-z)
            if R+.2<e<=R+W+.3:
                B.s(ix,y,iz,'spruce_planks' if (ix*3+iz)%5 else 'oak_planks'); [B.s(ix,y+h,iz,'air') for h in(1,2,3)]
                if e>R+W-.62: B.s(ix,y+1,iz,'spruce_fence')
                if e<R+1.6: B.s(ix,y-1,iz,'dark_oak_wood',axis='y')
    for k in range(6): a=k*np.pi/3+.4; limb((x+np.cos(a)*R,y-4,z+np.sin(a)*R),(x+np.cos(a)*(R+W-.4),y-1,z+np.sin(a)*(R+W-.4)),.3,.3)
DOORS=[]
def spur(p):
    """문 앞에서 큰길까지"""
    bl=OCC|TR|LAKE|CH|(dT<1.2); a,b=int(p[0]),int(p[1]); bl[b-Z0-1:b-Z0+2,a-X0-1:a-X0+2]&=TR[b-Z0-1:b-Z0+2,a-X0-1:a-X0+2]; c=route(B,G,(a,b),LN,bl)
    if not c: print('길 못 이음',p); return
    m=np.zeros((Zn,Xn),bool)
    for u,v in wide(c,1): 0<=v-Z0<Zn and 0<=u-X0<Xn and not OCC[v-Z0,u-X0] and m.__setitem__((v-Z0,u-X0),1)
    dd=ND.distance_transform_edt(~m); pave(m,np.where(m,.6,9),1)
# ───── 4. 집 짓기
GRV=[]
for k,x,z,R,fl,y,f,sd in PL:
    seed=900+sd; SK[:]=SKS[[1,2,1,2,0,1,2,1,0,1,2,1,0,2,1,1,2,1,2,1][sd]]; LF=['oak_leaves','oak_leaves','azalea_leaves','oak_leaves','flowering_azalea_leaves'][sd%5]; op={'north':'south','south':'north','east':'west','west':'east'}[f]; sides=[q for q in DI if q!=f]
    if k in('그루','촌장','가게','꺾인','두그루'):
        H=4*fl; rag={'꺾인':4}.get(k,0) or (2 if sd%3==0 and k=='그루' else 0); shell(x,z,R,y,H,f,seed,rag); inside(x,z,R,y,f,fl,seed); roof(x,z,R,y+H,'테' if rag else '잎',seed)
        DOORS.append((k,x,z,y,f,fl,R)); p=door(x,z,R,y,f)
        for s_ in sides:
            if not(fl>1 and s_==Fr(B,x,y,z,f).F('left')): window(x,z,R,y,s_)
            for q in range(1,fl): s_!=Fr(B,x,y,z,f).F('left') and window(x,z,R,y+4*q,s_)
        for q in range(1,fl): window(x,z,R,y+4*q,f,box=q>1)
        branch(x,y+H-2,z,R,r.uniform(0,6.28),r.uniform(3.5,5)); k=='꺾인' and [blob(x+np.cos(a)*(R-.5),y+H+2,z+np.sin(a)*(R-.5),2.6,1.7) for a in(seed%6,seed%6+2.1)]; k=='촌장' and [branch(x,y+H-3,z,R,a,5,3) for a in(1.1,3.7)]
        if k=='두그루':                          # 옆에 붙은 작은 그루터기(곳간)
            a=max([np.arctan2(DI[s_][1],DI[s_][0]) for s_ in sides if s_!=Fr(B,x,y,z,f).F('left')],key=lambda a:min([np.hypot(x+np.cos(a)*(R+3)-q[1],z+np.sin(a)*(R+3)-q[2])-q[3] for q in PL if q[1:3]!=(x,z)]+[dT[int(z+np.sin(a)*(R+3))-Z0,int(x+np.cos(a)*(R+3))-X0],dR[int(z+np.sin(a)*(R+3))-Z0,int(x+np.cos(a)*(R+3))-X0]])); x2,z2=int(round(x+np.cos(a)*(R+3.2))),int(round(z+np.sin(a)*(R+3.2))); shell(x2,z2,3.4,y,3,f,seed+50); roof(x2,z2,3.4,y+4,'잎',seed+50); F2=Fr(B,x2,y,z2,f)
            for q in range(0,9): X,Z=int(round(x+np.cos(a)*(R-1+q*.5))),int(round(z+np.sin(a)*(R-1+q*.5))); [B.s(X,y+h,Z,'air') for h in(1,2)]; B.s(X,y,Z,'spruce_planks')
            B.s(x2,y+3,z2,'lantern',hanging='true'); window(x2,z2,3.4,y,f)
        if k=='가게':                            # 줄무늬 천막 가게 앞
            F_=Fr(B,x,y,z,f); v=-int(round(R))
            for u in list(range(-5,-1))+list(range(2,6)):
                for w in(1,2,3): F_.p(u,v-w,4 if w<3 else 3,'lime_wool' if u%2 else 'white_wool'); [B.g(*[F_.w(u,v-w)[0],y+h,F_.w(u,v-w)[1]]) in PLANTS+['oak_leaves'] and F_.p(u,v-w,h,'air') for h in(1,2)]
                F_.p(u,v-2,1,['barrel','spruce_planks','composter','spruce_planks'][u%4],**(dict(facing='up',open='false') if u%4==0 else dict(level=0) if u%4==2 else {})); u%4==0 and BE.append((*F_.w(u,v-2),y+1,'barrel')); u%2 and F_.p(u,v-2,2,pick(['pumpkin','melon','potted_red_mushroom','potted_brown_mushroom'])); OCC[F_.w(u,v-2)[1]-Z0,F_.w(u,v-2)[0]-X0]=1
            for u in(-5,5,-2,2): [F_.p(u,v-3,h,'spruce_fence') for h in(1,2)]
    elif k=='나무집':
        H=22; shell(x,z,R,y,12,f,seed); inside(x,z,R,y,f,3,seed); GRV.append((x,z,R,y,f)); DOORS.append((k,x,z,y,f,3,R)); p=door(x,z,R,y,f)
        for h in range(12,H):
            w=R-(h-12)*.17
            for ix in range(x-6,x+7):
                for iz in range(z-6,z+7): np.hypot(ix-x,iz-z)<=w+.2 and B.s(ix,y+h,iz,*bark(ix,y+h,iz,y)[:1],axis='y')
        balcony(x,z,R,y+8,f); 
        for s_ in sides: s_!=Fr(B,x,y,z,f).F('left') and (window(x,z,R,y,s_),window(x,z,R,y+4,s_,box=False))
        for n in range(8):
            a=n*2*np.pi/8+r.uniform(-.25,.25); L_=r.uniform(4.5,7.5); h0=y+15+(n%3)*2.2; e=(x+np.cos(a)*L_,h0+r.uniform(2.5,5),z+np.sin(a)*L_); limb((x+np.cos(a)*2,h0,z+np.sin(a)*2),e,1.25,.6); blob(*e,r.uniform(3.4,4.5),r.uniform(2.2,2.9))
        blob(x,y+H+2,z,5.2,3.4)
    elif k=='언덕':                              # 흙 둔덕 집
        Rm=R+2.5
        for ix in range(x-10,x+11):
            for iz in range(z-10,z+11):
                e=np.hypot(ix-x,iz-z)+.35*nz(ix,y,iz); i,j=iz-Z0,ix-X0
                if e>Rm or TR[i,j]: continue
                h=int(round(6.4*np.sqrt(max(0,1-(e/Rm)**2.4)))); OCC[i,j]=1
                for q in range(int(G[i,j])+1,y+h+1): B.s(ix,q,iz,'dirt' if q<y+h else 'grass_block' if nz(ix,q,iz)<.2 else 'moss_block')
                if r.random()<.3: B.s(ix,y+h+1,iz,pick(['short_grass','fern','pink_petals','dandelion','azure_bluet','poppy','bush']))
        Ri=R-1.2
        for ix in range(x-7,x+8):
            for iz in range(z-7,z+8):
                e=np.hypot(ix-x,iz-z)
                if e<=Ri+1:
                    for h in range(0,5): B.s(ix,y+h,iz,'dark_oak_planks' if h in(0,4) else 'air' if e<=Ri else ('dark_oak_wood' if (ix+iz)%3 else 'stripped_spruce_wood'),**(dict(axis='y') if e>Ri and 0<h<4 else {}))
        F_=Fr(B,x,y,z,f); v=-int(round(Ri))
        for w in range(0,5):                      # 앞을 트고 나무 앞벽
            for u in range(-3,4):
                for h in range(1,7): F_.p(u,v-1-w,h,'air')
                X,Z=F_.w(u,v-1-w); G[Z-Z0,X-X0]=min(G[Z-Z0,X-X0],y); F_.p(u,v-1-w,0,'grass_block') if B.g(X,y,Z)=='air' or w>0 else 0; OCC[Z-Z0,X-X0]=w<1
        for u in range(-3,4):
            for h in range(1,6): (abs(u)+max(0,h-3)*1.2<=3.6) and F_.p(u,v-1,h,'stripped_dark_oak_wood' if abs(u)==3 or h>=4 else 'spruce_planks',**(dict(axis='y') if abs(u)==3 or h>=4 else {}))
        for h in(1,2): F_.p(0,v-1,h,'air'); F_.p(0,v,h,'air')
        F_.p(0,v-1,1,'spruce_door',facing='back',half='lower'); F_.p(0,v-1,2,'spruce_door',facing='back',half='upper'); F_.p(0,v,0,'spruce_planks'); F_.p(0,v-1,0,'spruce_planks'); 
        for u in(-2,2): F_.p(u,v-1,2,'glass'); F_.p(u,v,2,'air'); F_.p(u,v-2,1,pick(['potted_poppy','potted_fern','potted_cornflower']))
        for u in range(-3,4): F_.p(u,v-2,4,'moss_block' if abs(u)<3 else 'oak_leaves'); abs(u)==3 and F_.p(u,v-2,3,'oak_leaves')
        F_.p(-3,v-2,2,'lantern',hanging='true'); inside(x,z,R-.6,y,f,1,seed); DOORS.append((k,x,z,y,f,1,Ri)); p=F_.w(0,v-4); F_.p(0,v-2,0,'mossy_cobblestone')
    elif k=='버섯':
        shell(x,z,R,y,6,f,seed); q=int(R+2)
        for ix in range(x-q,x+q+1):
            for iz in range(z-q,z+q+1):
                for h in range(1,8): NM[V[y+h-Y0,iz-Z0,ix-X0]].endswith('_wood') and np.hypot(ix-x,iz-z)<=R+.6 and B.s(ix,y+h,iz,'mushroom_stem')
        inside(x,z,R,y,f,2,seed); C_=R+3.6
        for ix in range(x-9,x+10):
            for iz in range(z-9,z+10):
                e=np.hypot(ix-x,iz-z)
                if e<=C_:
                    h=int(round(5.2*np.sqrt(max(0,1-(e/C_)**2)))); lo=8 if e<=R-.6 else 6 if e>C_-1.3 else 7
                    for q in range(lo,8+h+1): B.s(ix,y+q,iz,'brown_mushroom_block' if nz(ix//2*2,y,iz//2*2)<1.2 else 'mushroom_stem')
                    if e<=R-.9:
                        for q in(6,7): B.s(ix,y+q,iz,'air')
                        B.s(ix,y+8,iz,'mushroom_stem')
        DOORS.append((k,x,z,y,f,2,R)); p=door(x,z,R,y,f,awn=False); F_=Fr(B,x,y,z,f); F_.p(0,0,7,'lantern',hanging='true')
        for s_ in sides: s_!=F_.F('left') and (window(x,z,R,y,s_),window(x,z,R,y+4,s_,h=1,box=False))
        for s_ in(-1,1): F_.p(3*s_,-int(R)-2,6,'lantern',hanging='true') if B.g(F_.w(3*s_,-int(R)-2)[0],y+7,F_.w(3*s_,-int(R)-2)[1])!='air' else 0
    elif k=='통나무':                            # 누운 통나무 집: 앞이 잘린 면
        F_=Fr(B,x,y,z,f); L_=7
        for v in range(-L_,L_+1):
            for u in range(-6,7):
                X,Z=F_.w(u,v); 
                for h in range(-2,10):
                    e=np.hypot(u,h-3.2); w=R+.25*np.sin(v*.8+u)
                    if e>w+.3: continue
                    if h>=1: OCC[Z-Z0,X-X0]=1
                    if e>w-1 or abs(v)==L_ and e>-1: n='stripped_dark_oak_log' if abs(v)==L_ and int(round(e))%2 else 'stripped_oak_log' if abs(v)==L_ and e<=w-1 else 'moss_block' if h>6 and nz(X,y+h,Z)>-.4 else 'dark_oak_wood'; B.s(X,y+h,Z,n,**({} if n=='moss_block' else dict(axis='z' if f in('north','south') else 'x')))
                    elif h<=0: B.s(X,y+h,Z,'spruce_planks')
                    else: B.s(X,y+h,Z,'air')
        for h in(1,2): F_.p(0,-L_,h,'air')
        F_.p(0,-L_,0,'spruce_planks'); F_.p(0,-L_,1,'spruce_door',facing='back',half='lower'); F_.p(0,-L_,2,'spruce_door',facing='back',half='upper')
        for u in(-2,2): F_.p(u,-L_,3,'glass'); F_.p(u,-L_,2,'glass')
        F_.p(0,-L_,5,'glass'); F_.p(0,L_,4,'glass'); F_.p(0,L_,3,'glass')
        for v in(-3,1,5):
            for s_ in(-1,1): [F_.p(int(round(R))*s_,v,h,'glass') for h in(3,4)]
        for v in(-4,0,4): F_.p(0,v,6,'lantern',hanging='true')
        for u in range(-3,4): F_.p(u,-L_-1,5 if abs(u)<3 else 4,'moss_block' if abs(u)<2 else 'oak_leaves')
        F_.p(-3,-L_-1,3,'lantern',hanging='true'); F_.p(2,3,1,'green_bed',facing='back',part='foot',occupied='false'); F_.p(2,4,1,'green_bed',facing='back',part='head',occupied='false'); [BE.append((*F_.w(2,q),y+1,'green_bed')) for q in(3,4)]; F_.p(-2,5,1,'barrel',facing='up',open='false'); BE.append((*F_.w(-2,5),y+1,'barrel')); F_.p(-2,3,1,'crafting_table'); F_.p(-2,0,1,'bookshelf'); limb((F_.w(2,2)[0],y+7,F_.w(2,2)[1]),(F_.w(5,3)[0],y+10,F_.w(5,3)[1]),.8,.4); blob(F_.w(5,3)[0],y+11,F_.w(5,3)[1],2.5,1.8)
        F_.p(0,-L_-1,0,'mossy_cobblestone'); DOORS.append((k,x,z,y,f,1,L_)); p=F_.w(0,-L_-2)
    spur(p)
