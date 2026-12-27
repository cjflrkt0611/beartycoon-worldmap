"""화산 속 마을 2차 시안(자연 동굴): 지금 동굴을 살리고 곁굴 여덟을 파서 굴집·바위집을 끼워 넣음. 정본 쓰기 0"""
from 짓기 import *; import time; t0=time.time(); d=np.load('지금_동굴.npz'); A=ids(d['keys'])[d['v']]; bx=(950,1195,995,1210,36,155); cut=np.s_[bx[4]+64:bx[5]+65,bx[2]-780:bx[3]+1-780,bx[0]-820:bx[1]+1-820]
RM=np.unpackbits(d['room'])[:A.size].reshape(A.shape).astype(bool)[cut]; A=A[cut]; O=(bx[0],bx[4],bx[2]); B=Bd(A,O); V=B.V; r=np.random.default_rng(21); b=B.id; HH,ZZ,XX=V.shape
y3,z3,x3=np.ogrid[0:HH,0:ZZ,0:XX]; y3=y3+O[1]; z3=z3+O[2]; x3=x3+O[0]; zg,xg=np.mgrid[0:ZZ,0:XX]; zg=zg+O[2]; xg=xg+O[0]
def ns(s,sh=V.shape,k=1): n=ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),s,mode='wrap'); return n/n.std()
n9,n4,m5=ns(8),ns(3.2),ns((2.5,6,6)); p12,p5,p3=ns(11,(ZZ,XX)),ns(5,(ZZ,XX)),ns(2.4,(ZZ,XX))
MAN=[i for i in np.unique(A) if NM[i] in('polished_basalt','iron_bars','polished_blackstone_bricks','cracked_polished_blackstone_bricks','polished_blackstone_brick_wall','amethyst_block','amethyst_cluster','calcite','obsidian','gold_ore')]; man=np.isin(A,MAN); lava0=NM[A]=='lava'
# 1) 바닥 높이
LB=[('장터굴',1124,1093,70,29,23,21),('남동 살림굴',1106,1141,66,26,20,18),('남쪽 어귀',1062,1147,58,19,19,14),('대장간굴',1000,1097,64,33,29,36),('온천굴',1024,1047,74,21,16,15),('북쪽 어귀',1080,1036,71,21,16,17),('남서 살림굴',1016,1144,71,23,18,16),('윗굴',1122,1050,81,19,15,14)]
ex=RM.any(0)|(lava0&(y3<60)).any(0); F0=np.where(RM.any(0),np.argmax(RM,0)+O[1]-1,50).astype(float)
w=0; f=0; D3=None
for n,cx,cz,fl,rx,rz,h in LB:
    q=((xg-cx)/rx)**2+((zg-cz)/rz)**2; k=np.exp(-2.2*q)+1e-9; w=w+k; f=f+k*fl; dd=np.sqrt(((x3-cx)/rx)**2+((z3-cz)/rz)**2+((y3-fl-2)/np.where(y3>fl,h,9))**2); D3=dd if D3 is None else np.minimum(D3,dd)
F1=f/w+np.round(p12*1.3)*1.0+p5*.35; dist,ix=ND.distance_transform_edt(~ex,return_indices=True); t=np.clip(dist/9,0,1); t=t*t*(3-2*t); F=np.where(ex,F0,F0[ix[0],ix[1]]*(1-t)+F1*t); 
main=np.sqrt(((x3-1068)/60)**2+((z3-1095)/49)**2+((y3-72)/np.where(y3>72,58,20))**2); ED_=np.minimum(np.minimum(x3-O[0],O[0]+XX-1-x3),np.minimum(z3-O[2],O[2]+ZZ-1-z3)).astype(np.float32); D3=np.minimum(D3,main)+.14*n9+.06*n4+np.clip((13-ED_)/11,0,1)*.9   # 상자 끝에서 막힘
CAVE=(D3<1)&(y3>F[None])&(y3<137); V[CAVE&~man&~lava0]=AIR
# 용암 주머니 터짐 막기: 새로 드러난 용암(못·줄기 말고)
fall=lava0&(np.hypot(x3-1070,z3-1102)<8)&(y3>49); V[fall]=A[fall]
leak=lava0&(y3>53)&~fall&ND.binary_dilation(CAVE,iterations=2); V[leak]=b('magma_block'); print('막은 용암',int(leak.sum()),'새 빈칸',int((CAVE&(A!=AIR)).sum()),round(time.time()-t0,1))
air=V==AIR
def floor():
    a=(V==AIR)|(NM[V]=='lava')&False; a=a&(y3<100); s=a.copy(); c=np.where(a.any(0),0,0); 
    # 못 위쪽부터: 아래에서 처음 6칸 이상 빈 칸이 시작되는 곳
    run=a.copy(); 
    for k in range(1,5): run[:-k]&=a[k:]
    run[-5:]=0; g=np.where(run.any(0),np.argmax(run,0)+O[1]-1,0); return g
G=floor(); 
# 2) 돌기둥(위아래로 이어진 것)·종유석·석순·주상절리
def blob(x,y0,y1,z,R,ty,wv=1.):
    for y in range(int(y0),int(y1)+1):
        s=(y-y0)/max(1,y1-y0); q=R(s); cx=x+wv*np.sin(y*.21+x),; cz=z+wv*np.cos(y*.17+z); i0,j0=int(cz-O[2]),int(cx[0]-O[0]); m=int(q)+2
        sl=np.s_[max(0,i0-m):i0+m+1,max(0,j0-m):j0+m+1]; h=np.hypot(xg[sl]-cx[0],zg[sl]-cz)+n4[y-O[1]][sl]*.45; k=(h<q)&(V[y-O[1]][sl]==AIR); V[y-O[1]][sl][k]=b(ty)
def top(x,z,y): 
    c=V[int(y)-O[1]+1:,z-O[2],x-O[0]]!=AIR; return int(y)+1+int(np.argmax(c)) if c.any() else 137
for x,z,q in((1097,1118,2.6),(1033,1122,3.1),(1034,1072,2.8),(1103,1071,2.2),(1112,1119,1.9),(1020,1128,2.),(1052,1056,2.1)):
    y=G[z-O[2],x-O[0]]; 
    if y>0: h=top(x,z,y); blob(x,y-1,h+1,z,lambda s:q*(.75+2.3*abs(s-.45)**1.7*2),'smooth_basalt',1.3)
P_=np.argwhere(G>0); c=0
for i,j in P_[r.permutation(len(P_))[:900]]:
    x,z=j+O[0],i+O[2]; y=G[i,j]; h=top(x,z,y); gap=h-y
    if gap<12 or np.hypot(x-1070,z-1102)<11: continue
    if c<230: L=r.integers(3,max(4,min(18,int(gap*.42)))); q=.5+L*.13; blob(x,h-L,h+2,z,lambda s:q*s**.8+.25,['basalt','smooth_basalt','dripstone_block'][r.integers(3)],.3); c+=1
    if r.random()<.05 and G[i,j]>55 : L=int(r.integers(2,6)); q=.6+L*.22; blob(x,y,y+L,z,lambda s:q*(1-s)+.3,'dripstone_block',.2)
sd=r.random((900,2))*[ZZ,XX]; from scipy.spatial import cKDTree; _,cel=cKDTree(sd).query(np.stack([zg-O[2],xg-O[0]],-1).reshape(-1,2)); cel=cel.reshape(ZZ,XX); ch=r.random(900)
for x,z,R,h in((1088,1066,10,9),(1046,1116,9,7),(1142,1108,11,10),(985,1118,12,12),(1092,1128,8,6),(1010,1040,9,8),(1068,1128,8,5),(1130,1062,9,8)):   # 주상절리: 여섯모 기둥 무더기
    dd=np.hypot(sd[cel][...,1]+O[0]-x,sd[cel][...,0]+O[2]-z); H=np.rint(np.clip(1-dd/R,0,1)**.8*h*(.45+.75*ch[cel])).astype(int); 
    for i,j in np.argwhere((H>0)&(G>0)): 
        g=G[i,j]-O[1]; s=V[g:g+H[i,j]+1,i,j]; s[(s==AIR)]=b('basalt')
G=floor(); print('바위 모양',round(time.time()-t0,1))
# 3) 길: 곁굴 잇기. 비탈을 부드럽게, 울퉁불퉁한 가장자리
HUB={n:(cx,cz) for n,cx,cz,*_ in LB}; HUB['남문']=(1064,1158); HUB['북문']=(1075,1040)
LK=[('남문','남쪽 어귀'),('남쪽 어귀','남동 살림굴'),('남동 살림굴','장터굴'),('장터굴','윗굴'),('장터굴','북쪽 어귀'),('북쪽 어귀','북문'),('북쪽 어귀','온천굴'),('온천굴','대장간굴'),('대장간굴','남서 살림굴'),('남서 살림굴','남쪽 어귀')]
hot=ND.binary_dilation((lava0&(y3<53)).any(0),iterations=2)&(G<55)
def way(a,c_):
    s=(a[1]-O[2],a[0]-O[0]); e=(c_[1]-O[2],c_[0]-O[0]); D={s:0}; pr={}; q=[(0,s)]
    while q:
        d_,c=heapq.heappop(q)
        if c==e: break
        if d_>D[c]: continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                n=(c[0]+di,c[1]+dj)
                if (di or dj) and 0<=n[0]<ZZ and 0<=n[1]<XX and G[n]>0 and not hot[n]:
                    dh=abs(int(G[n])-int(G[c])); v=d_+np.hypot(di,dj)*(1+.35*(p3[n]>.8))+dh*1.6+(dh>3)*6
                    if v<D.get(n,1e9): D[n]=v; pr[n]=c; heapq.heappush(q,(v,n))
    if e not in pr: return []
    o=[e]
    while o[-1] in pr: o.append(pr[o[-1]])
    return o[::-1]
RD=np.zeros((ZZ,XX),bool); PTH=[]; YR=np.zeros((ZZ,XX)); 
for a,c_ in LK:
    p=way(HUB[a],HUB[c_])
    if not p: print('길 없음',a,c_); continue
    h=np.array([YR[q] if RD[q] else G[q] for q in p],float); h0=h.copy(); h=ND.gaussian_filter1d(h,5,mode='nearest'); h[0]=h0[0]; h[-1]=h0[-1]
    for _ in range(400):
        dh=np.diff(h); o=np.clip(dh,-.5,.5); e=(dh-o)/2; h[:-1]+=e; h[1:]-=e
    PTH.append((a,c_,p,h)); pi=np.array(p); m=np.zeros((ZZ,XX),bool); m[pi[:,0],pi[:,1]]=1; dd,ix=ND.distance_transform_edt(~m,return_indices=True); idx=np.zeros((ZZ,XX),int); idx[pi[:,0],pi[:,1]]=np.arange(len(p)); near=idx[ix[0],ix[1]]; hs=ND.gaussian_filter(h[near],1.2)
    for i,j in np.argwhere(dd<2.5+.55*p5):
        y=np.floor(hs[i,j]*2+.5)/2; yb=int(np.floor(y)); half_=y>yb
        for k in range(yb-3,yb+1): 
            if B.V[k-O[1],i,j]==AIR: B.V[k-O[1],i,j]=b('tuff')
        for k in range(yb+1,yb+6): B.V[k-O[1],i,j]=AIR
        V[yb-O[1],i,j]=b('gravel' if p5[i,j]>.9 else 'tuff' if p3[i,j]<1.1 else 'cobbled_deepslate'); 
        if half_: V[yb+1-O[1],i,j]=b('tuff_slab')
        RD[i,j]=1; YR[i,j]=y
    j_=np.abs(np.diff(h)); print(a,'→',c_,'길이',len(p),'높이',round(h[0]),round(h[-1]),'가장 가파름',round(float(j_.max()),2))
# 4) 돌다리: 못 위로 휘어 걸린 바위 아치
bz=[]
for s in np.linspace(0,1,140):
    x=1024+88*s; z=1093-13*np.sin(np.pi*s)+2*np.sin(s*9); ya,yb_=66,71; y=ya+(yb_-ya)*s+5*np.sin(np.pi*s); R=1.7+2.4*(2*s-1)**2; th=2+9*(2*s-1)**4; bz.append((x,y,z))
    for i in range(int(z-R-2),int(z+R+3)):
        for j in range(int(x-1),int(x+2)):
            o=abs(i-z); 
            if o<=R+.35*p3[i-O[2],j-O[0]]:
                yt=int(round(y)); 
                for k in range(int(y-th*(1-(o/(R+1))**2)),yt+1): 
                    if V[k-O[1],i-O[2],j-O[0]]==AIR: V[k-O[1],i-O[2],j-O[0]]=b('smooth_basalt' if k<yt else 'tuff')
                for k in range(yt+1,yt+5): V[k-O[1],i-O[2],j-O[0]]=AIR if not lava0[k-O[1],i-O[2],j-O[0]] else V[k-O[1],i-O[2],j-O[0]]
                RD[i-O[2],j-O[0]]=1; YR[i-O[2],j-O[0]]=yt
G=np.where(RD,YR.astype(int),floor()); print('길·다리',round(time.time()-t0,1))
# 5) 바위 겉: 무늬를 층과 덩어리로
lb_,_n=ND.label(V==AIR); air=lb_==lb_[G[1100-O[2],1040-O[0]]+3-O[1],1100-O[2],1040-O[0]]; skin=ND.binary_dilation(air,iterations=2)&~air; nat=np.isin(V,ids(['minecraft:stone','minecraft:smooth_basalt','minecraft:blackstone','minecraft:tuff']+['minecraft:basalt[axis=y]'])); shell=np.isin(V,[q for q in MAN if NM[q] in('calcite','obsidian')])&~ND.binary_dilation(np.isin(V,[q for q in MAN if NM[q]=='amethyst_block']),iterations=2)&~(ND.binary_dilation(RM,iterations=2)&(NM[V]=='obsidian')); V[shell&CAVE]=AIR; air=air|(shell&CAVE); sk=skin&(nat|shell)&~RD[None]&(V!=AIR); lay_=(np.broadcast_to(y3,V.shape)+2.5*n9+1.2*m5)
mt=np.select([(lay_%23)<5,(lay_%23)<9,(lay_%23)<16],[b('dripstone_block'),b('smooth_basalt'),b('tuff')],b('basalt')); V[sk]=mt[sk]
hotd=ND.distance_transform_edt(~(NM[V]=='lava')); cr=skin&(hotd<6)&(np.abs(n4)<.16)&nat; V[cr]=b('magma_block')
fl_=np.zeros(V.shape,bool); 
for i,j in np.argwhere((G>52)&~RD): 
    k=G[i,j]-O[1]
    if V[k,i,j]!=AIR and nat[k,i,j]: V[k,i,j]=b('coarse_dirt' if p5[i,j]>1.1 else 'dripstone_block' if p5[i,j]<-1.2 else 'tuff' if p12[i,j]>-.3 else 'smooth_basalt')
print('바위 겉',round(time.time()-t0,1))
occ=RD.copy(); occ=ND.binary_dilation(occ); DN=[]
# 벽을 타고 내리는 가는 용암 줄기와 웅덩이, 빛버섯 무더기
for cx,cz,ax,az in((974,1080,-1,-.3),(1144,1072,1,-.4),(1000,1156,-.6,1),(1098,1026,.6,-1),(1132,1150,1,.6)):
    n_=np.hypot(ax,az); q=0
    while q<30:
        i,j=int(cz+az/n_*q)-O[2],int(cx+ax/n_*q)-O[0]; q+=.5
        if i<3 or j<3 or i>ZZ-4 or j>XX-4 or G[i,j]<54: break
        if top(j+O[0],i+O[2],G[i,j]+1)-G[i,j]<9: break
    g=G[i,j]
    if g<54 or RD[i-2:i+3,j-2:j+3].any(): print('줄기 자리 없음',cx,cz); continue
    x,z=j+O[0],i+O[2]; tp=top(x,z,g+1)
    for a in range(-4,5):
        for c in range(-4,5):
            e=np.hypot(a,c)+.4*p3[i+a,j+c]
            if e<3.6 and not RD[i+a,j+c]: 
                for k in range(g-4,g+1): B.s(x+c,k,z+a,'lava' if e<2.2 and k==g else 'magma_block' if e<2.9 and k==g else 'smooth_basalt')
                for k in range(g+1,g+4): B.s(x+c,k,z+a,'air')
    for k in range(g,tp+2): B.s(x,k,z,'lava',level='0' if k in(g,tp+1) else '8')   # 위 샘 하나에서 흘러내림
    for a_,c_ in((1,0),(-1,0),(0,1),(0,-1)): B.s(x+a_,tp+1,z+c_,'magma_block') if B.g(x+a_,tp+1,z+c_)=='air' else None
    
    occ[i-4:i+5,j-4:j+5]=1
# 6) 굴집: 바위벽에 난 문과 창
LOG,PL='stripped_dark_oak_log','spruce_planks'; AW=['brown','orange','red','terracotta','brown']
def cavehome(x,y,z,f,k,ledge):
    q=Fr(B,x,y,z,f); s=1 if r.random()<.5 else -1; R=int(r.integers(3,5)); inn=lambda n:n
    for u in range(-R,R+1):
        for v in range(1,2*R+1):
            for h in range(1,5):
                e=(u/(R+.3))**2+((v-R-.5)/(R+.2))**2+(max(0,h-2)/3.1)**2
                if e<1: q.p(u,v,h,'air')
            if (u/(R+.3))**2+((v-R-.5)/(R+.2))**2<1: q.p(u,v,0,PL)
    for u in(-1,0,1):
        for h in(1,2,3): q.p(u,0,h,LOG if abs(u)==1 or h==3 else 'air',**({'axis':'y'} if abs(u)==1 else {'axis':'x' if f in('north','south') else 'z'} if h==3 else {}))
        for h in(1,2,3): 
            for v in(-1,-2): q.p(u,v,h,'air')
    q.p(0,1,1,'air'); q.p(0,1,2,'air')
    q.p(0,0,1,'spruce_door',facing='back',half='lower'); q.p(0,0,2,'spruce_door',facing='back',half='upper')
    for u,h in([(3*s,2),(3*s,3)]+([(4*s,2)] if r.random()<.5 else [])+([(-3*s,4)] if r.random()<.6 else [])): 
        q.p(u,0,h,'orange_stained_glass'); q.p(u,1,h,'shroomlight')
        for v in(-1,-2): q.p(u,v,h,'air')
    q.p(0,R,4,'lantern',hanging='true'); q.p(-R+1,R,1,'barrel',facing='up',open='false'); q.p(R-1,R,1,'red_wool'); q.p(R-1,R+1,1,'white_wool')
    q.p(2*s,-1,3,'lantern',hanging='true'); q.p(2*s,-1,4,'dark_oak_fence')
    if r.random()<.65:
        c=AW[k%5]; m=lambda u:('orange_terracotta' if c=='terracotta' else c+'_wool') if u%2==0 else 'white_wool' if k%3==0 else 'brown_wool'
        for u in range(-2,3): q.p(u,-1,4,m(u)); q.p(u,-2,3+0,m(u)) if abs(u)<=2 else None
        for u in(-2,2): q.p(u,-2,1,'spruce_fence'); q.p(u,-2,2,'spruce_fence')
    else: q.p(2*s,-1,1,['barrel','decorated_pot','hay_block'][k%3] if k%3!=1 else 'barrel')
    if ledge:
        for u in range(-3,4):
            for v in(-1,-2,-3):
                if v>-3 or abs(u)<3: q.p(u,v,0,PL if (u+v)%4 else 'dark_oak_planks'); q.p(u,v,1,'spruce_fence') if (v==-3 or abs(u)==3) and not(u==-3*s and v==-1) else None
        for v in(-1,): 
            for u in(-2,2): q.p(u,v,-1,LOG); q.p(u,v,-2,LOG) 
        h=0
        while h>-16:                                       # 사다리: 땅에 닿을 때까지
            w=q.w(-3*s,-1); w2=q.w(-3*s,0)
            if h<0 and B.g(w[0],y+h,w[1]) not in('air','spruce_planks','dark_oak_planks','spruce_fence'): break
            q.p(-3*s,-1,h,'ladder',facing='front')
            if B.g(w2[0],y+h,w2[1])=='air': q.p(-3*s,0,h,'tuff')
            h-=1
        q.p(-3*s,-1,1,'air')
sol=~(V==AIR); IN=np.pad(sol,0); cs=[]
for i in range(10,ZZ-10):
    for j in range(10,XX-10):
        g=G[i,j]
        if g<54 or g>96: continue
        for fi,(dx,dz) in DI.items():                      # 문이 보는 쪽 f, 벽은 반대쪽
            for lv in((0,) if (i+j)%3 else (0,7,8)):
                k=g-O[1]+lv; bi,bj=i-dz*2,j-dx*2
                if sol[k+1:k+4,i,j].any() or sol[k+1:k+3,i-dz,j-dx].any(): continue
                if not sol[k+1:k+3,bi,bj].all(): continue
                cs.append((i,j,k,fi,lv))
HC=np.array([(cz-O[2],cx-O[0]) for _,cx,cz,*_z in LB]); cs=sorted(cs,key=lambda c:np.hypot(HC[:,0]-c[0],HC[:,1]-c[1]).min()*.5+r.random()*12+(6 if c[4]==0 else 0)); hs_=[]; 
def ok_home(i,j,k,fi):
    dx,dz=DI[fi]; a=(-dz,dx); us=np.arange(-4,5); vs=np.arange(2,10)
    I=i-dz*vs[:,None]+a[1]*us[None]; J=j-dx*vs[:,None]+a[0]*us[None]
    if I.min()<1 or J.min()<1 or I.max()>=ZZ-1 or J.max()>=XX-1: return False
    return sol[k:k+6][:,I,J].mean()>.8 and not RD[I,J].any()
nn_=0; up_=0; PIC=[]; import os,json as js_; BAN=[tuple(q) for q in js_.load(open('_굴집뺄것.json'))] if os.path.exists('_굴집뺄것.json') else []; r0_=r
for i,j,k,fi,lv in cs:
    if nn_>=62: break
    if any((i-a)**2+(j-c)**2+((k-e)*1.2)**2<58 for a,c,e in hs_): continue
    if lv and (up_>=26): continue
    if np.hypot(j+O[0]-1070,i+O[2]-1102)<20 or not ok_home(i,j,k,fi): continue
    if (j+O[0],k+O[1],i+O[2]) in BAN: continue
    r=np.random.default_rng(abs(hash((int(i),int(j),int(k))))%2**32); dx,dz=DI[fi]; cavehome(j-dx*2+O[0],k+O[1],i-dz*2+O[2],fi,nn_,lv); hs_.append((i,j,k)); nn_+=1; up_+=lv>0; PIC.append((j+O[0],k+O[1],i+O[2],fi,lv)); occ[i-3:i+4,j-3:j+4]=1
r=np.random.default_rng(77); print('굴집',nn_,'그중 위층',up_,round(time.time()-t0,1))
# 7) 바위집·노점·모닥불
def rockhut(x,y,z,R,f,k):
    n=ns(2,(R*2+6,2*R+5,2*R+5)); q0=['tuff','cobbled_deepslate','dripstone_block','andesite','tuff']; H=R*1.25
    for h in range(-3,int(H)+2):
        for a in range(-R-1,R+2):
            for c in range(-R-1,R+2):
                e=np.sqrt((a/R)**2+(c/R)**2+(max(h,0)/H)**2)+.07*n[h+3,a+R+2,c+R+2]
                if h<=0: 
                    if np.hypot(a,c)<=R: B.s(x+a,y+h,z+c,'tuff' if h<0 else PL)
                elif e<1: B.s(x+a,y+h,z+c,q0[int(np.clip(n[h+3,a+R+2,c+R+2]*1.1+2.3,0,4))] if e>1-1.25/R else 'air')
    q=Fr(B,x+DI[f][0]*(R-1),y,z+DI[f][1]*(R-1),f)
    for u in(-1,0,1):
        for h in(1,2,3): 
            for v in(-2,-1,1): q.p(u,v,h,'air') if u==0 and h<3 or v<0 and h<3 else None
            q.p(u,0,h,LOG) if abs(u)==1 or h==3 else None
    q.p(0,0,1,'spruce_door',facing='back',half='lower'); q.p(0,0,2,'spruce_door',facing='back',half='upper'); q.p(0,-1,3,'lantern') ; q.p(0,-1,3,'spruce_slab')
    s=(-DI[f][1],DI[f][0])
    for g_ in(-1,1): B.s(x+s[0]*g_*(R-1),y+2,z+s[1]*g_*(R-1),'shroomlight'); B.s(x+s[0]*g_*R,y+2,z+s[1]*g_*R,'orange_stained_glass')
    B.s(x,y+int(H),z,'cobbled_deepslate'); B.s(x,y+int(H)+1,z,'campfire'); B.s(x,y+3,z,'lantern',hanging='true'); B.s(x,y+4,z,'dark_oak_fence')
def shop(x,y,z,f,k):
    q=Fr(B,x,y,z,f); c=[('brown','orange'),('red','brown'),('orange','white'),('brown','white')][k%4]
    for u in(-2,2):
        for v in(0,3): [q.p(u,v,h,'dark_oak_fence') for h in range(1,4+(v==3))]
    for u in range(-3,4):
        for v,h in((-1,3),(0,4),(1,4),(2,5),(3,5)): q.p(u,v,h,c[(u//2)%2]+'_wool') if not(v==-1 and u%3==0) else None
        if abs(u)<2: q.p(u,0,1,['barrel','spruce_planks'][u%2]); q.p(u,0,2,['raw_copper_block','decorated_pot','pumpkin','lantern','gold_block','bread'][int(r.integers(5))] if r.random()<.6 else 'air')
    q.p(-1,2,1,'barrel'); q.p(1,2,1,'coal_block'); q.p(0,1,3,'lantern',hanging='true')
def spots(cx,cz,R,rad,flat=2.2,n=99,gap=2):
    o=[]; 
    for _ in range(1500):
        if len(o)>=n: break
        a=r.random()*6.283; q=R*np.sqrt(r.random()); i,j=int(cz+q*np.sin(a))-O[2],int(cx+q*np.cos(a))-O[0]; s=np.s_[i-rad:i+rad+1,j-rad:j+rad+1]
        if i<8 or j<8 or i>ZZ-9 or j>XX-9 or occ[s].any() or G[s].min()<54 or np.ptp(G[s])>flat*2 or (V[int(np.median(G[s]))-O[1]+2:int(np.median(G[s]))-O[1]+8,i-rad+1:i+rad,j-rad+1:j+rad]!=AIR).mean()>.3: continue
        o.append((j+O[0],int(np.median(G[s])),i+O[2])); occ[i-rad-gap:i+rad+gap+1,j-rad-gap:j+rad+gap+1]=1
    return o
def to_road(x,z): p=np.argwhere(RD); e=p[np.hypot(p[:,0]+O[2]-z,p[:,1]+O[0]-x).argmin()]; dx,dz=e[1]+O[0]-x,e[0]+O[2]-z; return ('east' if dx>0 else 'west') if abs(dx)>abs(dz) else ('south' if dz>0 else 'north')
cn=0
# 큰 화덕: 흰개미집처럼 솟은 바위 화덕
fx,fz=994,1096; i,j=fz-O[2],fx-O[0]; occ_=occ[i-9:i+10,j-9:j+10]; fy=int(np.median(G[i-7:i+8,j-7:j+8])); hn=ns((2.5,2.5,2.5),(30,25,25))
for h in range(-3,25):
    for a in range(-11,12):
        for c in range(-11,12):
            R=9.2*(1-max(h,0)/27)**1.25+1.2+.8*hn[h+3,a+12,c+12]; e=np.hypot(a,c*1.05); 
            if e<R: 
                t=abs(hn[h+3,a+12,c+12]); B.s(fx+a,fy+h,fz+c,'air' if h>0 and e<R-2.6 and h<17 else 'magma_block' if t<.11 and h>1 else ['tuff','smooth_basalt','dripstone_block','cobbled_deepslate'][int(np.clip(hn[h+3,a+12,c+12]+2,0,3))])
for a in range(-5,6):
    for c in range(-5,6):
        if np.hypot(a,c)<5: B.s(fx+a,fy+1,fz+c,'lava')
for h in range(1,9):                                       # 아가리(동쪽)
    for c in range(-4,5):
        if (c/4.2)**2+(max(0,h-3)/5.2)**2<1:
            for a in range(4,14): B.s(fx+a,fy+h,fz+c,'air' if not(h==1 and a<6) else 'polished_blackstone')
B.s(fx,fy+24,fz,'campfire')
for a,c,n in((14,-7,'anvil'),(16,5,'anvil'),(12,8,'blast_furnace'),(13,8,'blast_furnace'),(15,-10,'cauldron'),(18,9,'smithing_table'),(11,-9,'coal_block'),(11,-10,'coal_block'),(12,-10,'coal_block'),(11,-9,'coal_block'),(20,-6,'anvil'),(19,6,'grindstone'),(13,9,'raw_iron_block')):
    y=G[fz+c-O[2],fx+a-O[0]]; B.s(fx+a,y+1,fz+c,n) if y>50 else None
occ[i-12:i+13,j-12:j+22]=1
# 온천: 울퉁불퉁한 웅덩이
hx,hz=1020,1045; e=np.hypot((xg-hx)/8.5,(zg-hz)/6.)+.16*p3; m=(e<1)&~RD&(G>54); yh=int(np.median(G[m]))
for i,j in np.argwhere(ND.binary_dilation(m,iterations=2)&~RD&(G>54)): 
    for k in range(yh-4,yh+1): B.s(j+O[0],k,i+O[2],'water' if m[i,j] and k>yh-2 and k<=yh-0-0 and k<yh+0 else ('calcite' if k==yh and not m[i,j] else 'tuff') if not(m[i,j] and k==yh) else 'air')
    for k in range(yh+1,yh+6): B.s(j+O[0],k,i+O[2],'air')
occ|=ND.binary_dilation(m,iterations=3)
for n,(x,y,z) in enumerate(spots(1106,1141,27,4,n=5,flat=3.2,gap=1)+spots(1018,1143,24,4,n=5,flat=3.2,gap=1)+spots(1078,1040,20,4,n=2,flat=3)+spots(1122,1050,17,4,n=2,flat=3)+spots(1124,1106,18,4,n=2,flat=3)+spots(1012,1118,18,4,n=2,flat=3)): R=int(r.integers(4,6)); [B.s(x+a,k,z+c,'tuff') for a in range(-R,R+1) for c in range(-R,R+1) if np.hypot(a,c)<=R+.4 for k in range(y-5,y+1) if B.g(x+a,k,z+c)=='air']; rockhut(x,y,z,R,to_road(x,z),n); cn+=1
sh=spots(1124,1092,24,3,n=8,gap=1)+spots(1064,1145,14,3,n=2,gap=1)+spots(1080,1042,14,3,n=2,gap=1)
for n,(x,y,z) in enumerate(sh): shop(x,y,z,to_road(x,z),n)
print('바위집',cn,'노점',len(sh))
air=lb_==lb_[G[1100-O[2],1040-O[0]]+3-O[1],1100-O[2],1040-O[0]]; ed=np.argwhere(ND.binary_dilation(air)&np.isin(V,ids(['minecraft:tuff','minecraft:smooth_basalt','minecraft:dripstone_block','minecraft:basalt[axis=y]']))&(y3>62)&(y3<112)&~RD[None]); k_=0
for t_ in r.permutation(len(ed)):
    if k_>=95: break
    y,i,j=ed[t_]
    if np.hypot(j+O[0]-1070,i+O[2]-1102)<26 or V[y+1,i,j]==AIR if y<HH-1 else True: continue
    n_=int(r.integers(2,7)); c=np.array([y,i,j]); k_+=1
    for _ in range(n_):
        if V[tuple(c)]!=AIR and nat[tuple(c)]: V[tuple(c)]=b('shroomlight')
        c=np.clip(c+r.integers(-1,2,3),1,[HH-2,ZZ-2,XX-2])
# 8) 불빛: 길가 돌무더기 등, 천장에서 늘어진 등
L=[]
for a,c_,p,h in PTH:
    t=4
    while t<len(p): i,j=p[t]; di,dj=[(3,1),(-3,1),(1,3),(1,-3)][r.integers(4)]; I,J=i+di,j+dj; t+=int(r.integers(7,13)); 
    # 등은 아래에서 한꺼번에
    for (i,j) in p[4::9]:
        for di,dj in((3,0),(-3,0),(0,3),(0,-3)):
            I,J=i+di,j+dj; y=G[I,J]
            if y>54 and not RD[I,J] and V[y-O[1]+1:y-O[1]+4,I,J].tolist()==[AIR]*3 and all((I-a_)**2+(J-b_)**2>30 for a_,b_ in L): 
                k=int(r.integers(1,3)); [B.s(J+O[0],y+u,I+O[2],'cobbled_deepslate_wall') for u in range(1,k+1)]; B.s(J+O[0],y+k+1,I+O[2],'lantern'); L.append((I,J)); break
hl=0
for n,cx,cz,fl,rx,rz,h in LB:
    for _ in range(7):
        a=r.random()*6.283; q=.6*r.random()**.5; i,j=int(cz+rz*q*np.sin(a))-O[2],int(cx+rx*q*np.cos(a))-O[0]; y=G[i,j]
        if y<54: continue
        c=top(j+O[0],i+O[2],y+1); 
        if c-y<9: continue
        l=int(r.integers(2,max(3,min(9,c-y-6)))); [B.s(j+O[0],c-1-u,i+O[2],'iron_chain',axis='y') for u in range(l)]; B.s(j+O[0],c-1-l,i+O[2],'lantern',hanging='true'); hl+=1
print('돌등',len(L),'매단 등',hl)
l_,_n=ND.label((V!=AIR)&~(NM[V]=='lava')); z_=np.bincount(l_.ravel()); z_[0]=0; nt=np.isin(NM[V],['tuff','smooth_basalt','dripstone_block','basalt','stone','blackstone','magma_block','shroomlight','cobbled_deepslate','andesite','tuff_slab','calcite','coarse_dirt']); f_=np.bincount(l_.ravel(),weights=nt.ravel())/np.maximum(z_,1); bad=(z_>0)&(z_<200)&(f_>.8)&(np.arange(len(z_))!=z_.argmax()); V[bad[l_]]=AIR; print('지운 뜬 돌',int(bad.sum()))
save('동굴안.npz',B); np.savez_compressed('_동굴안_길.npz',G=G,RD=RD); ch=V!=A; print('바뀐 칸',int(ch.sum()),'상자 끝 닿음',int(ch[-1].sum()+ch[0].sum()+ch[:,0].sum()+ch[:,-1].sum()+ch[:,:,0].sum()+ch[:,:,-1].sum()),round(time.time()-t0,1)); 
import json; json.dump([[int(a),int(b_),int(c),f_,int(l)] for a,b_,c,f_,l in PIC],open('_굴집.json','w')); json.dump([[int(q) for q in t] for t in sh],open('_노점.json','w'))
