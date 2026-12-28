st=N0.isin(['stone','andesite','tuff','cobblestone','dirt','grass_block','podzol','moss_block','coarse_dirt','deepslate','gravel','cobbled_deepslate','mossy_cobblestone','calcite']); ZA,ZB=2998,2877
def front(z,y): c=st[int(y)-Y0,int(z)-Z0,1330-X0:1412-X0]; return 1330+int(np.nonzero(c)[0].max()) if c.any() else 1355
DECK=np.zeros((Zn,Xn),np.int32)-99; TH=[]; n_=0; ENDS=[]
def deck(x,z,h2,clear=4):
    y=h2//2
    if h2%2==0: B.s(x,y,z,'spruce_planks' if (x*3+z*5)%7 else 'oak_planks'); top=y
    else: B.s(x,y+1,z,'spruce_slab'); B.s(x,y,z,'dark_oak_slab',type='top'); top=y+1
    for h in range(top+1,top+clear): B.s(x,h,z,'air')
    return top
def climb(Ya,Yb,Ys,Sa):
    global SEC,ring,cv,sL,tg,nm_,Lm,n_,k,y,s,occ
    zs=np.arange(ZA,ZB-1,-1) if Ya<0 else np.arange(ZB,ZA-14,1); yy_=np.linspace(Ya,Yb,len(zs)); xf=np.array([np.median([front(z,y+k) for k in(1,3,5)]) for z,y in zip(zs,yy_)]); xf=ND.gaussian_filter1d(ND.median_filter(xf,7,mode='nearest'),5,mode='nearest'); cv=np.c_[xf,zs]; sL=np.r_[0,np.cumsum(np.hypot(*np.diff(cv,axis=0).T))]; tg=np.gradient(cv,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; nm_=np.c_[-tg[:,1],tg[:,0]]*(1 if Ya<0 else -1)   # 북으로 갈 때 바깥(동)
    SEC=[('단',0,Sa,Ys,Ys)]; s=Sa; y=float(Ys); k=0; Lm=sL[-1]
    while True:
        wa=[9,8,10,9,11,8][k%6]
        if s+wa+9>Lm: break
        SEC.append(('집',s,s+wa,y,y)); s+=wa; SEC.append(('단',s,s+8.6,y,y+4)); s+=8.6; y+=4; k+=1
    SEC.append(('전망',s,Lm,y,y)); print('절벽 집',k,'길이',round(Lm),'끝 높이',y)
    lvl=lambda t: next(((q,q[3]+(q[4]-q[3])*(t-q[1])/max(.1,q[2]-q[1])) for q in SEC if q[1]<=t<=q[2]),(None,None))
    ring=[]
    for iz in range(ZB-4,ZA+8):
        for ix in range(1340,1416):
            D_=np.hypot(cv[:,0]-ix,cv[:,1]-iz); i=int(D_.argmin())
            if D_[i]>13: continue
            v_=np.array([ix-cv[i,0],iz-cv[i,1]]); e=float(v_@nm_[i]); al=float(v_@tg[i])
            if abs(al)>1.2: continue
            q,yl=lvl(sL[i]+np.clip(al,-.5,.5))
            if q is not None and -3<e<10.6 and not FALL[iz-Z0,ix-X0]: ring.append((ix,iz,float(sL[i]+al),q,yl,e))
    for ix,iz,t,q,yl,e in ring:
        lo=6.8 if q[0]=='집' else 5.6 if q[0]=='단' else .5
        if lo<e<=10.3:
            if LN[iz-Z0,ix-X0] and yl<=DY+1: continue
            h2=int(round(yl*2)); top=deck(ix,iz,h2); DECK[iz-Z0,ix-X0]=max(DECK[iz-Z0,ix-X0],top); near=ND.binary_dilation(LN[max(0,iz-Z0-2):iz-Z0+3,ix-X0-2:ix-X0+3]).any()
            if (e>9.4 or (q[0]=='단' and e<6.4) or (q[0]=='전망' and t>Lm-1.2)) and not(near and yl<=DY+2): B.s(ix,top+1,iz,'dark_oak_fence')
            if e>9.2: B.s(ix,(h2//2)-1,iz,'stripped_dark_oak_log',axis='z')
    occ|=(DECK>-99)&(DECK<12); 
    PT=lambda e,s: (lambda i:(int(round(cv[i,0]+nm_[i,0]*e)),int(round(cv[i,1]+nm_[i,1]*e))))(int(np.abs(sL-s).argmin()))
    for q in SEC:
        if q[0]!='집': continue
        yb=int(q[3]); fl=[2,3,2,3,3,2,3,2][n_%8]; pa=PAL[(n_*3+1)%4]; hh=4*fl; cel=[c for c in ring if c[3] is q and c[5]<=6.9]; mid=(q[1]+q[2])/2; cc=CL[n_%5]; n_+=1
        for ix,iz,t,_,yl,e in cel:
            sd=min(t-q[1],q[2]-t); occ[iz-Z0,ix-X0]=1
            for h in range(1,7):
                if e<=6.8-h*1.1 and sd>h*.4-.4: B.s(ix,yb-h,iz,'dark_oak_wood')
            for h in range(0,hh+1):
                y=yb+h; fr=e>5.6; ed=fr or sd<1.0 or e<-1.6; lv=h%4==0
                if h==0: n,p='spruce_planks',{}
                elif lv: n,p=(pa['t'],dict(axis='z')) if ed else (pa['p'],{})
                elif ed:
                    am=t-mid
                    if fr and h<=2 and abs(am)<.95: n,p='air',{}
                    elif fr and sd<1.0: n,p=pa['t'],dict(axis='y')
                    elif fr and h%4 in(2,3) and 2.0<abs(am)<3.6: n,p='glass',{}
                    elif not fr and e>-1 and h%4==2 and 2.5<e<4.2: n,p='glass',{}
                    else: g_=nz(ix,y,iz); n,p=pa['w'][0 if g_<.5 else 1 if g_<1.4 else 2],{}
                else: n,p='air',{}
                B.s(ix,y,iz,n,**p)
            for h in range(hh+1,hh+2+int(max(0,(6.4-e))*.75)): B.s(ix,yb+h,iz,'moss_block' if nz(ix,yb+3,iz)>.1 else 'dark_oak_planks' if n_%2 else 'spruce_planks')
        for ix,iz,t,q2,yl,e in ring:
            if q2 is q and 6.9<e<8.0: B.s(ix,yb+hh+1,iz,'dark_oak_slab' if n_%2 else 'spruce_slab')
        for k_ in range(fl): x,z=PT(3.2,mid); B.s(x,yb+4*k_+3,z,'lantern',hanging='true')
        x,z=PT(3.6,mid-2.6); [B.s(x,yb+h,z,'air') for h in(1,2)]; B.s(x,yb+1,z,'barrel',facing='up',open='false'); BE.append((x,z,yb+1,'barrel')); x,z=PT(3.6,mid+2.6); B.s(x,yb+1,z,'crafting_table')
        TH.append((yb,fl,0,(PT(8,mid)[0],yb+1,PT(8,mid)[1])))
        for a in np.arange(-1.6,1.7,.5): x,z=PT(7.4,mid+a); B.s(x,yb+3,z,cc if int(a*2)%2 else 'white_wool')
        for a in(-3.8,3.8): x,z=PT(9.9,mid+a); B.s(x,yb+1,z,'dark_oak_log'); B.s(x,yb+2,z,'dark_oak_fence'); B.s(x,yb+3,z,'lantern',hanging='false')
        for a in(-3.4,0,3.4):
            for u in np.arange(0,1.01,.05):
                x,z=PT(9.6-9.4*u,mid+a); y=yb-1-int(round(9*u))
                for y in(y,y+1):
                    if y<yb and NM[V[y-Y0,z-Z0,x-X0]] in('air','vine','water') or LV[y-Y0,z-Z0,x-X0]: B.s(x,y,z,'dark_oak_wood')
    ENDS.append((PT(8,2),PT(8,Lm-3),SEC[0][3],SEC[-1][3]))
climb(-10,16,-12,3.); climb(30,50,30,7.)
# 전망 끝: 천막과 걸상, 폭포 쪽
# 두 길을 잇는 사다리 탑(전망 끝)
(lx,lz),y0,y1=ENDS[0][1],int(ENDS[0][3]),30; tx,tz=ENDS[1][0]
for yy in range(y0-1,y1+2):
    for a in(-1,0,1):
        for b in(-1,0,1):
            X,Z=tx+a,tz+b; c=abs(a)+abs(b)==2
            if yy==y0-1: B.s(X,yy,Z,'spruce_planks')
            elif c: B.s(X,yy,Z,'dark_oak_log')
            elif (a,b)==(-1,0): B.s(X,yy,Z,'dark_oak_planks' if yy<=y1 else 'air')
            elif (a,b)==(0,0): B.s(X,yy,Z,'ladder',facing='east') if yy<=y1 else B.s(X,yy,Z,'air')
            elif yy in(y0,y0+1,y0+2) or yy>=y1: B.s(X,yy,Z,'air')
            else: B.s(X,yy,Z,'dark_oak_trapdoor',facing='east' if a==1 else 'south' if b==1 else 'north',open='true') if yy%4==1 else B.s(X,yy,Z,'air')
print('층층집',[(q[0],q[1]) for q in TH])
