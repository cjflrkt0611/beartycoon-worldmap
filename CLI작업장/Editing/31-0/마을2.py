# ───── 3. 뿌리 마루 오름길 + 줄기 감는 층층집
CX,CZ=1028.,2864.
def Rr(y,t):
    c,s=np.cos(t),np.sin(t)
    for q in np.arange(25,9,-.5):
        if KP[int(y)-Y0,int(round(CZ+q*s))-Z0,int(round(CX+q*c))-X0]: return q
    return 14.
Tg=np.linspace(0,2*np.pi,181)[:-1]; RR={y:ND.gaussian_filter1d(ND.median_filter(np.array([np.median([Rr(yy,t) for yy in range(y,y+7,2)]) for t in Tg]),9,mode='wrap'),4,mode='wrap') for y in range(8,64,2)}
def Rs(y,t): y=int(np.clip(y,8,62))//2*2; return float(np.interp(t%(2*np.pi),np.r_[Tg,2*np.pi],np.r_[RR[y],RR[y][0]]))
SEC=[]; t=np.radians(50); y=11.; k=0
while y<40:
    R_=Rs(y+2,t); wa=[9,11,8,10,9,12][k%6]; a=wa/(R_+7); SEC.append(('집',t,t+a,y,y)); t+=a; b=8.6/(R_+8); up=4
    if y==39: SEC.append(('전망',t,t+.5,y,y)); y+=up; k+=1; break
    SEC.append(('단',t,t+b,y,y+up)); t+=b; y+=up; k+=1
print('줄기 층층집',k,'끝 높이',y,'돈 각',round(np.degrees(t)-50))
def lvl(t):
    for s in SEC:
        if s[1]<=t<=s[2]: return s,s[3]+(s[4]-s[3])*(t-s[1])/(s[2]-s[1])
    return None,None
GLS=Nm(V).end('stained_glass')
def deck(x,z,h2,rail=False,clear=4):
    """반 칸 높이 h2(윗면)"""
    y=h2//2; 
    if h2%2==0: B.s(x,y,z,'spruce_planks' if (x*3+z*5)%7 else 'oak_planks'); top=y
    else: B.s(x,y+1,z,'spruce_slab'); B.s(x,y,z,'dark_oak_slab',type='top'); top=y+1
    for q in range(top+1,top+clear):
        if not B.P[q-Y0,z-Z0,x-X0]: V[q-Y0,z-Z0,x-X0]=AIR
    return top
DECK=np.zeros((Zn,Xn),np.int32)-99; ring=[]
B.force=False
for iz in range(int(CZ)-40,int(CZ)+41):
    for ix in range(int(CX)-40,int(CX)+41):
        a,b=ix-CX,iz-CZ; q=np.hypot(a,b); t0_=np.arctan2(b,a)%(2*np.pi)
        if q<10 or q>38: continue
        for tt in(t0_,t0_+2*np.pi):
            s,yl=lvl(tt)
            if s is None: continue
            R_=Rs(yl+2,tt); e=q-R_
            if e<-3 or e>10.6: continue
            ring.append((ix,iz,tt,s,yl,R_,e))
P0=KP.copy()
def bare(x,y,z): return not P0[y-Y0,z-Z0,x-X0]
for ix,iz,tt,s,yl,R_,e in ring:           # 집 밑 받침(버섯처럼 좁아짐)과 길
    yb=int(s[3]); 
    if s[0]=='집':
        m=(tt-s[1])*(R_+7); m2=(s[2]-tt)*(R_+7); sd=min(m,m2)
        if e<=6.8:
            for h in range(1,7):
                if e<=6.8-h*1.15 and sd>h*.5-.4 and bare(ix,yb-h,iz): B.s(ix,yb-h,iz,'dark_oak_wood')
for ix,iz,tt,s,yl,R_,e in ring:           # 걷는 길
    lo=6.8 if s[0]=='집' else 5.6 if s[0]=='단' else .5
    if lo<e<=10.3:
        h2=int(round(yl*2)); top=deck(ix,iz,h2); DECK[iz-Z0,ix-X0]=max(DECK[iz-Z0,ix-X0],top)
        if e>9.4: B.s(ix,top+1,iz,'dark_oak_fence')
        elif s[0]=='단' and e<6.4: B.s(ix,top+1,iz,'dark_oak_fence')
        if e>9.2: B.s(ix,(h2//2)-1,iz,'stripped_dark_oak_log',axis='x' if abs(np.sin(tt))>.7 else 'z')
TH=[]; n_=0
for si,s in enumerate(SEC):                # 층층집
    if s[0]!='집': continue
    yb=int(s[3]); fl=[2,3,2,1,3,2,2,3][n_%8]; pa=PAL[(n_*3+1)%4]; hh=4*fl; cel=[c for c in ring if c[3] is s and c[6]<=6.9]; mid=(s[1]+s[2])/2; cc=CL[n_%5]; n_+=1; door=None
    for ix,iz,tt,_,yl,R_,e in cel:
        m=(tt-s[1])*(R_+6); m2=(s[2]-tt)*(R_+6); sd=min(m,m2); rq=R_+e
        for h in range(0,hh+1):
            y=yb+h; 
            if not bare(ix,y,iz): continue
            j=.9 if h>4 else 0; fr=e>5.6+j*0; ed=fr or sd<1.0
            lv=h%4==0
            if h==0: n='spruce_planks'; p={}
            elif lv: n,p=(pa['t'],dict(axis='x' if abs(np.sin(mid))>.7 else 'z')) if ed else (pa['p'],{})
            elif ed:
                am=(tt-mid)*rq; post=(fr and sd<1.0)
                if fr and h<=2 and abs(am)<.95: n,p='air',{}
                elif post: n,p=pa['t'],dict(axis='y')
                elif fr and h%4 in(2,3) and 2.0<abs(am)<3.6: n,p='glass',{}
                elif not fr and h%4==2 and 2.5<e<4.2: n,p='glass',{}
                else: g_=nz(ix,y,iz); n,p=(pa['w'][0 if g_<.5 else 1 if g_<1.4 else 2]),{}
            else: n,p='air',{}
            B.s(ix,y,iz,n,**p)
        # 지붕: 줄기 쪽으로 높아지는 이끼·널 지붕
        ov=e<=6.9
        t_=hh+1+int(max(0,(6.4-e))*.75)
        for h in range(hh+1,t_+1):
            if bare(ix,yb+h,iz): B.s(ix,yb+h,iz,'moss_block' if nz(ix,yb+3,iz)>.1 else 'dark_oak_planks' if n_%2 else 'spruce_planks')
    for ix,iz,tt,s2,yl,R_,e in ring:       # 처마
        if s2 is s and 6.9<e<8.0 and bare(ix,yb+hh+1,iz): B.s(ix,yb+hh+1,iz,'dark_oak_slab' if n_%2 else 'spruce_slab')
    P=lambda e,a,h: (int(round(CX+(Rs(yb+2,mid)+e)*np.cos(mid+a/(Rs(yb+2,mid)+e)))),yb+h,int(round(CZ+(Rs(yb+2,mid)+e)*np.sin(mid+a/(Rs(yb+2,mid)+e)))))
    for k_ in range(fl): x,y,z=P(3.2,0,4*k_+3); B.s(x,y,z,'lantern',hanging='true')
    x,y,z=P(4.3,2.6,1); B.s(x,y,z,'barrel',facing='up',open='false'); BE.append((x,z,y,'barrel')); x,y,z=P(4.3,-2.6,1); B.s(x,y,z,'crafting_table')
    TH.append((yb,fl,round(np.degrees(mid)%360),P(8,0,1)))
    # 문 앞 천과 등
    for a in np.arange(-1.6,1.7,.5): x,y,z=P(7.4,a,3); B.s(x,y,z,cc if int(a*2)%2 else 'white_wool')
    for a in(-3.6,3.6): x,y,z=P(9.9,a,1); B.s(x,y,z,'dark_oak_log'); B.s(x,y+1,z,'dark_oak_fence'); B.s(x,y+2,z,'lantern',hanging='false')
    # 버팀목
    for a in(-3.4,0,3.4):
        for q in np.arange(0,1.01,.06):
            x,_,z=P(9.6-9.4*q,a,0); y=yb-1-int(round(9*q)); 
            if bare(x,y,z) and NM[V[y-Y0,z-Z0,x-X0]] in('air','vine','oak_leaves','dark_oak_leaves'): B.s(x,y,z,'dark_oak_wood'); bare(x,y+1,z) and NM[V[y+1-Y0,z-Z0,x-X0]]=='air' and B.s(x,y+1,z,'dark_oak_wood')
print('층층집',[(q[0],q[1],q[2]) for q in TH])
# 뿌리 마루 오름길: 골목 끝 → 동쪽 뿌리 마루 → 층층길 처음
s0=SEC[0]; R_=Rs(13,s0[1]); e0=(CX+(R_+8.2)*np.cos(s0[1]+.05),CZ+(R_+8.2)*np.sin(s0[1]+.05)); PT=[(1082,2909),(1097,2902),(1099,2891),(1088,2890),(1074,2891),(1060,2890),e0]
pl=[]; 
for (a,b),(c,e_) in zip(PT[:-1],PT[1:]):
    L_=np.hypot(c-a,e_-b); pl+=[(a+(c-a)*t,b+(e_-b)*t) for t in np.arange(0,1,.5/L_)]
pl=np.array(pl+[e0]); pl=ND.gaussian_filter1d(pl,6,axis=0,mode='nearest'); sL=np.r_[0,np.cumsum(np.hypot(*np.diff(pl,axis=0).T))]; need=np.array([max(RT_[int(round(b))-1-Z0:int(round(b))+2-Z0,int(round(a))-1-X0:int(round(a))+2-X0].max(),gi(a,b)) for a,b in pl],float)
hs=np.linspace(gi(*pl[0]),s0[3],len(pl)); hs=np.maximum(hs,ND.gaussian_filter1d(need,5)+.5); hs[0:4]=gi(*pl[0]); 
for _ in range(400):                      # 기울기 1:2 안으로
    f=hs.copy(); dl=np.diff(sL); hs[1:]=np.minimum(hs[1:],hs[:-1]+dl*.55); hs[:-1]=np.maximum(hs[:-1],hs[1:]-dl*.55); hs[-1]=s0[3]
    if np.allclose(f,hs): break
hs=np.maximum.accumulate(hs); print('오름길',round(sL[-1]),'칸',hs[0].round(1),'→',hs[-1],'마루보다 낮은 곳',int((hs<need-.5).sum()))
RP={}
for iz in range(2880,2916):
    for ix in range(1036,1106):
        D_=np.hypot(pl[:,0]-ix,pl[:,1]-iz); k_=int(D_.argmin()); 
        if D_[k_]<=2.3: RP[(ix,iz)]=(int(round(hs[k_]*2)),D_[k_],k_)
B.force=True
for (ix,iz),(h2,q,k_) in RP.items():
    if DECK[iz-Z0,ix-X0]>-99 and k_>len(pl)-14: 
        t_=DECK[iz-Z0,ix-X0]; V[t_+1-Y0,iz-Z0,ix-X0]=AIR; continue
    y=h2//2
    for yy in range(y+(1 if h2%2 else 0)+1,y+5): V[yy-Y0,iz-Z0,ix-X0]=AIR; B.P[yy-Y0,iz-Z0,ix-X0]=0
    top=deck(ix,iz,h2); g=max(gi(ix,iz),RT_[iz-Z0,ix-X0]); 
    if y-g<=3:
        for yy in range(int(g)+1,y): B.s(ix,yy,iz,pick(['mossy_cobblestone','cobblestone','mossy_cobblestone']))
    if q>1.7 and h2/2-gi(ix,iz)>1.5 and k_>8: B.s(ix,top+1,iz,'dark_oak_fence')
B.force=False
for k_ in range(6,len(pl),13):
    a,b=pl[k_]; t_=pl[min(k_+3,len(pl)-1)]-pl[max(k_-3,0)]; t_/=np.linalg.norm(t_); x,z=int(round(a-t_[1]*2.6)),int(round(b+t_[0]*2.6)); y=int(hs[k_]); g=max(gi(x,z),int(RT_[z-Z0,x-X0]))
    for yy in range(g+1,y+3): B.s(x,yy,z,'dark_oak_log')
    B.s(x,y+3,z,'lantern',hanging='false')
for (ix,iz) in RP: occ[iz-Z0,ix-X0]=1
occ|=DECK>-99
for s in(1,-1):
    for k_ in range(6,len(pl),13):
        a,b=pl[k_]; t_=pl[min(k_+3,len(pl)-1)]-pl[max(k_-3,0)]; t_/=np.linalg.norm(t_); occ[int(round(b+t_[0]*2.6))-Z0,int(round(a-t_[1]*2.6))-X0]=1
# 뿌리 비탈에 걸친 집: 오름길에서 바로 문으로
nh=0; kk=list(range(10,len(pl)-10)); r.shuffle(kk)
for k_ in kk:
    a,b=pl[k_]; y=int(np.floor(hs[k_])); 
    if abs(hs[k_]-y)>.3: continue
    for f in r.permutation(['north','south','east','west']):
        dx,dz=DI[f]; x=z=None
        for q in range(1,6):              # 길 바로 바깥 첫 칸
            X,Z=int(round(a))-dx*q,int(round(b))-dz*q
            if (X,Z) not in RP: x,z=X,Z; break
        if x is None: continue
        w,l=[(7,8),(7,7),(6,7),(5,6)][int(r.integers(4))]; hw=w//2; F_=Fr(B,x,y,z,f); c=[F_.w(u,v) for u in(-hw,w-hw-1) for v in(0,l-1)]; x0,x1=min(p[0] for p in c),max(p[0] for p in c); z0,z1=min(p[1] for p in c),max(p[1] for p in c); s=np.s_[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]
        if occ[s].any() or (x,z,str(f)) in SKIP or KP[y+1-Y0:y+5-Y0][(slice(None),)+s].mean()>.35: continue
        base=np.maximum(G[s],RT_[s]); 
        if (y-base).max()>9 or any(KP[y+1-Y0:y+4-Y0,F_.w(u,v)[1]-Z0,F_.w(u,v)[0]-X0].any() for u in(-1,0,1) for v in(0,1)): continue
        nest(x,z,f,w,l,int(2+(r.random()<.4)),int(r.integers(1<<20)),y,pick(['박공','이끼','마당'])); occ[s]=1; nh+=1
        for u in(-1,0,1):                 # 문 앞 난간 트기
            for v in(-1,-2):
                X,Z=F_.w(u,v); 
                if (X,Z) in RP:
                    for h in(1,2,3): 
                        if NM[V[y+h-Y0,Z-Z0,X-X0]].endswith('fence'): V[y+h-Y0,Z-Z0,X-X0]=AIR
        break
print('뿌리 비탈 집',nh)
# ───── 4. 그늘천, 노점, 뿌리 덩굴
W_=np.zeros((Zn,Xn),np.int32)-99
for x,z,f,w,l,fl,y,roof,hh,jut in HUT:
    F_=Fr(B,x,y,z,f); 
    for u in range(-(w//2),w-w//2):
        for v in range(-jut,l): X,Z=F_.w(u,v); W_[Z-Z0,X-X0]=y+hh
nc=0; used=[]
for x,z,f,w,l,fl,y,roof,hh,jut in HUT:
    if fl<2 or nc>=16: continue
    dx,dz=DI[f]; F_=Fr(B,x,y,z,f)
    for g_ in range(3,9):
        X,Z=x+dx*(g_+jut),z+dz*(g_+jut)
        if W_[Z-Z0,X-X0]>-99: break
    else: continue
    h=5; 
    if W_[Z-Z0,X-X0]<y+h or any(abs(a-x)+abs(b-z)<7 for a,b in used): continue
    c1=CL[nc%5]; used.append((x,z)); nc+=1
    for u in range(-1,3):
        for g2 in range(1+jut,g_+jut): 
            a,b=x+dx*g2+(dz!=0)*u,z+dz*g2+(dx!=0)*u; sag=1 if abs(g2-jut-g_/2)<g_/4 else 0
            if NM[V[y+h+2-sag-Y0,b-Z0,a-X0]]=='air' or LV[y+h+2-sag-Y0,b-Z0,a-X0]: B.s(a,y+h+2-sag,b,c1 if u%2 else 'white_wool')
print('그늘천',nc)
ns=0; sp=np.argwhere(ND.binary_dilation(LN,iterations=1)&~LN); r.shuffle(sp)
for i,j in sp:
    if ns>=9: break
    x,z=int(j+X0),int(i+Z0)
    for f,(dx,dz) in DI.items():
        if not LN[i+dz*2,j+dx*2]: continue
        F_=Fr(B,x,0,z,f); c=[F_.w(u,v) for u in range(-3,4) for v in range(0,4)]; q=np.array([(b-Z0,a-X0) for a,b in c]); y=gi(x+dx*2,z+dz*2)
        if occ[q[:,0],q[:,1]].any() or np.ptp(G[q[:,0],q[:,1]])>1 or any(B.P[y+1-Y0:y+5-Y0,a,b].any() for a,b in q) or any(abs(x-u)+abs(z-v)<14 for u,v in used[-ns:] if ns): continue
        stall(B,x,y,z,f,CL[ns%5].replace('_wool','')); occ[q[:,0],q[:,1]]=1; used.append((x,z)); ns+=1; break
print('노점',ns)
# 뿌리가 지붕을 타고 내려옴
nr_=0; order=sorted(range(len(HUT)),key=lambda i:np.hypot(HUT[i][0]-1028,HUT[i][1]-2864))
for i in order:
    x,z,f,w,l,fl,y,roof,hh,jut=HUT[i]; F_=Fr(B,x,y,z,f); cu,cv=F_.w(0,l//2); q=np.argwhere(RT_[cv-18-Z0:cv+19-Z0,cu-18-X0:cu+19-X0]>=y+hh-2)
    if not len(q) or nr_>=26: continue
    e=np.hypot(q[:,0]-18,q[:,1]-18); q=q[e.argsort()[:12]][r.integers(min(12,len(q)))]; sz,sx=cv-18+q[0],cu-18+q[1]; sy=int(min(RT_[sz-Z0,sx-X0],y+hh+4)); a,b=F_.w(pick([-(w//2),w-w//2-1]),-jut-1); n=int(np.hypot(a-sx,b-sz)*2)+2; nr_+=1; wob=r.uniform(-2.5,2.5); lt=None
    for t_ in np.linspace(0,1,n):
        X=int(round(sx+(a-sx)*t_+np.sin(t_*np.pi)*wob)); Z=int(round(sz+(b-sz)*t_+np.sin(t_*np.pi*1.6)*wob)); c=V[:,Z-Z0,X-X0]; k_=int(min(sy+3,y+hh+9)-Y0)
        so=[NM[c[k_-m]] not in('air','vine') and not NM[c[k_-m]].endswith(('_fence','lantern')) for m in range(40)]; top=k_-(so.index(True) if True in so else 0)
        if LN[Z-Z0,X-X0] and top+Y0-G[Z-Z0,X-X0]<5: lt=None; continue
        if lt is not None and X!=Xp and Z!=Zp: NM[V[top+1,Z-Z0,Xp-X0]] in('air','oak_leaves','vine') and B.s(Xp,top+1+Y0,Z,'dark_oak_wood')
        Xp,Zp=X,Z
        for dx_ in((0,0),(1,0),(0,1)) if t_<.75 else((0,0),): B.s(X+dx_[0],top+1+Y0,Z+dx_[1],'dark_oak_wood')
        if lt is not None:
            for yy in range(min(lt,top+1+Y0),max(lt,top+1+Y0)+1): NM[V[yy-Y0,Z-Z0,X-X0]] in('air','oak_leaves','vine') and B.s(X,yy,Z,'dark_oak_wood')
        lt=top+1+Y0
    for yy in range(gi(a,b)+1,y+hh+1): NM[V[yy-Y0,b-Z0,a-X0]] in('air','oak_leaves') and not LN[b-Z0,a-X0] and B.s(a,yy,b,'dark_oak_wood')
print('지붕을 탄 뿌리',nr_)
exec(open('마을3.py',encoding='utf8').read())
