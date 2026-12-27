"""29-3 매마린마을: 흙벽 골목·시장·절벽 층층집·물가 계단·대상 쉼터·물길 텃밭 + 고원 계단길(시안, 정본 쓰기 0) → 안_마을.npz"""
import sys,time; sys.path[:0]=['../29-0','../28-0','../26-0','../29-1']
from 짓기 import *; from 마무리도구 import Nm,full,support,loose,connect,walk; t0=time.time()
d=np.load('지금_마을.npz'); A=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); B=Bd(A,O); V=B.V; H,Z,X=V.shape; r=np.random.default_rng(293)
# 고원 계단길을 얹음
a_=np.load('../29-1/지금_골목.npz'); b_=np.load('../29-1/길_골목.npz'); a_,b_,ro=ids(a_['keys'])[a_['v']],ids(b_['keys'])[b_['v']],a_['o']; dy=int(ro[1])-O[1]; s=np.s_[max(dy,0):dy+a_.shape[0],int(ro[2])-O[2]:int(ro[2])-O[2]+a_.shape[1],int(ro[0])-O[0]:int(ro[0])-O[0]+a_.shape[2]]; k=max(-dy,0); w=V[s]; a_,b_=a_[k:k+w.shape[0]],b_[k:k+w.shape[0]]; m=a_!=b_; w[m]=b_[m]; L=np.load('../29-1/_줄_골목.npz'); PTH=np.zeros((Z,X),bool); PTH[s[1:]]|=L['path']
M=np.load('../29-0/지도_사막.npz'); mo=M['o']; sl=np.s_[O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]; art=M['art'][sl]>0; hg=M['hg'][sl].astype(int)-64; tn=M['names'][M['top'][sl]].astype(str)
road=np.isin(tn,['end_stone_bricks'])&(hg<-6); N=Nm(A); solid0=~N.isin(['air','water']); G=lambda x,z:int(hg[z-O[2],x-O[0]])
blk=(art&~road)|N.end(('_log','_wood'))[:H].any(0); busy=ND.binary_dilation(blk,iterations=2)|ND.binary_dilation(PTH,iterations=1); wat=N.isin(['water']).any(0); BE=[]; HUT=[]; ROOF_=np.full((Z,X),-99)
WALL=['mud_bricks','packed_mud','mud_bricks','packed_mud','smooth_sandstone']; CL=['orange_wool','white_wool','yellow_wool','cyan_wool','red_wool','terracotta']
n2=ND.gaussian_filter(r.standard_normal((Z,X)),1.6); n2/=n2.std()
def hut(x0,x1,z0,z1,f,fl,sd,back=0,base=None,stair=True):
    """흙벽 집: 납작 지붕, 난간, 튀어나온 들보. f=문이 보는 쪽"""
    q=np.random.default_rng(sd); w=(x1-x0+1) if f in('north','south') else (z1-z0+1); l=(z1-z0+1) if f in('north','south') else (x1-x0+1)
    cx={'south':((x0+x1)//2,z1),'north':((x0+x1)//2,z0),'east':(x1,(z0+z1)//2),'west':(x0,(z0+z1)//2)}[f]; gs=[G(x,z) for x in range(x0,x1+1) for z in range(z0,z1+1)]; y=base if base is not None else int(np.median(gs)); c1,c2=[('packed_mud','mud_bricks'),('mud_bricks','packed_mud'),('smooth_sandstone','packed_mud'),('terracotta','mud_bricks')][int(q.integers(4))]; hh=4*fl+1; inside=lambda x,z:x0<x<x1 and z0<z<z1
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            i,j=z-O[2],x-O[0]; g=min(G(x,z),y); ed=not inside(x,z); co=(x in(x0,x1)) and (z in(z0,z1))
            for yy in range(g,y+1): B.s(x,yy,z,'smooth_sandstone' if ed else 'packed_mud')
            B.s(x,y,z,'cut_sandstone' if ed else ('smooth_sandstone' if (x+z)%2 else 'packed_mud'))
            for h in range(1,hh+2):
                if ed:
                    if h<hh: B.s(x,y+h,z,'sandstone' if h==1 and n2[i,j]>.2 else c2 if (n2[i,j]*1.0+.5*np.sin(h*1.7+x))>.75 else c1)
                    elif h==hh: B.s(x,y+h,z,c1)
                    else: B.s(x,y+h,z,'mud_brick_slab') if (x+z)%2 or co else B.s(x,y+h,z,'air')
                else: B.s(x,y+h,z,'air')
            if co: B.s(x,y+hh+1,z,c2)
            if not ed:
                for f_ in range(1,fl+1): B.s(x,y+4*f_,z,'acacia_planks' if f_<fl else 'smooth_sandstone')
            ROOF_[i,j]=y+hh
    qf=Fr(B,cx[0],y,cx[1],f); U0=-((w-1)//2) if True else 0; us=[u for u in range(-w,w+1) if x0<=qf.w(u,0)[0]<=x1 and z0<=qf.w(u,0)[1]<=z1]; u0,u1=min(us),max(us)
    # 문: 트인 문간 + 문틀 + 차양
    qf.p(0,0,1,'air'); qf.p(0,0,2,'air'); qf.p(0,0,3,'stripped_acacia_log',axis='x' if f in('north','south') else 'z'); 
    for u in(-1,1): 
        if u0<u<u1: qf.p(u,0,3,'stripped_acacia_log',axis='x' if f in('north','south') else 'z')
    cc=CL[int(q.integers(len(CL)))]
    if q.random()<.7: [qf.p(u,-1,3,'acacia_slab',type='top') for u in(-1,0,1)]
    for fz in range(fl):          # 창과 들보
        for u in range(u0+1,u1):
            if fz>0 and u%3==0 or fz==0 and abs(u)>=2 and (u-u0)%3==2 and u<u1: qf.p(u,0,4*fz+2,'acacia_fence')
        for u in range(u0+1,u1,2): qf.p(u,-1,4*(fz+1),'stripped_acacia_log',axis='z' if f in('north','south') else 'x')
    for u in range(u0+1,u1,3): qf.p(u,l-1,2,'acacia_fence')
    # 안: 자리, 살림, 사다리로 옥상
    for v in range(2,min(l-1,5)):
        for u in(0,1):
            if u0<u<u1: qf.p(u,v,1,cc.replace('terracotta','orange_wool').replace('_wool','_carpet'))
    A_=[(u0+1,l-2,'barrel',dict(facing='up',open='false')),(u1-1,1,'decorated_pot',dict(facing='north',cracked='false',waterlogged='false')),(u1-1,l-2,'crafting_table',{}) ,(u0+1,1,'lantern',{})]
    for u,v,n,p in A_:
        qf.p(u,v,1,n,**p); 
        if n in('barrel','decorated_pot'): BE.append((*qf.w(u,v),y+1,n))
    qf.p(0,l//2,4*fl-1,'lantern',hanging='true')
    lu,lv=u1-1,l//2
    if stair:
        for h in range(1,hh): qf.p(lu,lv,h,'ladder',facing='left',waterlogged='false')
        qf.p(lu,lv,4*fl,'ladder',facing='left',waterlogged='false'); qf.p(lu,lv,hh,'air'); 
        if q.random()<.5: qf.p(u0+1,l-2,4*fl+1,'hay_block') 
        elif q.random()<.6: 
            for v in range(1,l-1): qf.p(u0+1,v,4*fl+3,cc if v%2 else 'white_wool')
            for v in(1,l-2): [qf.p(u0+1,v,4*fl+h,'acacia_fence') for h in(1,2)]
    HUT.append((x0,x1,z0,z1,f,y,hh)); busy[z0-O[2]:z1-O[2]+1,x0-O[0]:x1-O[0]+1]=1; return y
# ① 골목: 있는 길 양옆에 다닥다닥
RG=np.zeros((Z,X),bool); RG[3127-O[2]:3174-O[2],5134-O[0]:5205-O[0]]=1; rd=ND.binary_dilation(road,iterations=1); cand=[]
for f,(dx,dz) in dict(south=(0,1),north=(0,-1),east=(1,0),west=(-1,0)).items():
    for w in range(6,11):
        for l in(7,8,9):
            for i,j in np.argwhere(ND.binary_dilation(rd,iterations=5)&~rd&RG):
                x,z=j+O[0],i+O[2]; b=(x-w//2,x-w//2+w-1,*((z-l+1,z) if f=='south' else (z,z+l-1))) if dz else (*((x-l+1,x) if f=='east' else (x,x+l-1)),z-w//2,z-w//2+w-1)
                cand.append((f,b,w*l))
r.shuffle(cand); cand.sort(key=lambda c:-c[2]+r.integers(0,34)); num=0; import json,os; SK=[tuple(q) for q in json.load(open('_뺄집.json'))] if os.path.exists('_뺄집.json') else []
for f,b,_ in cand:
    x0,x1,z0,z1=map(int,b)
    if (x0,x1,z0,z1) in SK: continue
    s=np.s_[z0-O[2]:z1-O[2]+1,x0-O[0]:x1-O[0]+1]
    if z0<3126 or z1>3175 or x0<5132 or x1>5206 or busy[s].any() or rd[s].any() or np.ptp(hg[s])>2: continue
    dx,dz=DI[f]; mx,mz=((x0+x1)//2,z1 if f=='south' else z0) if dz else (x1 if f=='east' else x0,(z0+z1)//2); fr=[(mx+dx*k,mz+dz*k) for k in range(1,7)]
    if any(busy[c-O[2],a-O[0]] for a,c in fr[:2]) or not any(road[c-O[2],a-O[0]] for a,c in fr): continue
    hut(x0,x1,z0,z1,f,2 if r.random()<.35 else 1,1000+num); num+=1
# 골목 뒤 둘째 줄: 있는 집 벽에 붙임(살짝 어긋남), 문은 빈 쪽
print('골목 앞줄',num)
for x0,x1,z0,z1,f,y,hh in list(HUT):
    dx,dz=DI[f]; w,l=int(r.integers(6,9)),int(r.integers(6,8)); sh=int(r.integers(-2,3))
    b=(x0+sh,x0+sh+w-1,*((z0-l,z0-1) if f=='south' else (z1+1,z1+l))) if dz else (*((x0-l,x0-1) if f=='east' else (x1+1,x1+l)),z0+sh,z0+sh+w-1)
    s=np.s_[b[2]-O[2]:b[3]-O[2]+1,b[0]-O[0]:b[1]-O[0]+1]; g={'south':'north','north':'south','east':'west','west':'east'}[f]
    if b[2]<3126 or b[3]>3178 or b[0]<5130 or busy[s].any() or rd[s].any() or np.ptp(hg[s])>2 or r.random()<.12: continue
    hut(*b,g,1,2000+num); num+=1
print('골목 집',num)
# 골목 바닥: 밟힌 흙과 사암, 그늘천
al=RG&~busy&ND.binary_dilation(road,iterations=2)
for i,j in np.argwhere(al):
    g=hg[i,j]-O[1]
    if NM[V[g,i,j]]=='sand' and NM[V[g+1,i,j]]=='air' and n2[i,j]>-.5: V[g,i,j]=B.id('packed_mud' if n2[i,j]>.7 else 'smooth_sandstone' if n2[i,j]>.1 else 'sandstone')
hid=np.zeros((Z,X),int)
for k,(x0,x1,z0,z1,*_) in enumerate(HUT,1): hid[z0-O[2]:z1-O[2]+1,x0-O[0]:x1-O[0]+1]=k
sh=0; used=np.zeros((Z,X),bool); cells=np.argwhere(RG&(hid==0)&~blk); r.shuffle(cells)
for i,j in cells:
    if used[max(0,i-5):i+6,max(0,j-5):j+6].any(): continue
    for a,b in((0,1),(1,0)):
        e=[]
        for sg in(1,-1):
            k=1
            while k<8 and 0<=i+a*k*sg<Z and 0<=j+b*k*sg<X and hid[i+a*k*sg,j+b*k*sg]==0 and not blk[i+a*k*sg,j+b*k*sg]: k+=1
            e.append((k,hid[i+a*k*sg,j+b*k*sg] if 0<=i+a*k*sg<Z and 0<=j+b*k*sg<X else 0))
        if e[0][1] and e[1][1] and e[0][1]!=e[1][1] and 3<=e[0][0]+e[1][0]-1<=8:
            y=hg[i,j]-O[1]+5; c=CL[int(r.integers(5))]; ok=1; C_=[]
            for t in range(-e[1][0],e[0][0]+1):
                for w in(-1,0,1):
                    ii,jj=i+a*t+b*w,j+b*t+a*w
                    if hid[ii,jj]==0 and V[y,ii,jj]==AIR: C_.append((ii,jj,t+w))
            if len(C_)<9: continue
            for ii,jj,t in C_: V[y,ii,jj]=B.id(c if t%3 else 'white_wool'); used[ii,jj]=1
            sh+=1; break
print('그늘천',sh)
# ② 빈터 시장: 우물과 노점
def well(x,z):
    y=G(x,z)
    for a in range(-3,4):
        for b in range(-3,4):
            e=np.hypot(a,b); yy=G(x+a,z+b)
            if e<3.4: B.s(x+a,y,z+b,'cut_sandstone'); [B.s(x+a,k,z+b,'air') for k in range(y+1,y+4)]
            if 1.2<e<2.4: B.s(x+a,y+1,z+b,'smooth_sandstone' if (a+b)%2 else 'mud_bricks')
            if e<=1.2: B.s(x+a,y-1,z+b,'smooth_sandstone'); B.s(x+a,y,z+b,'water'); 
    for a,b in((-2,0),(2,0)): [B.s(x+a,y+h,z+b,'acacia_fence') for h in(2,3)]
    for a in range(-2,3): B.s(x+a,y+4,z,'stripped_acacia_log',axis='x')
    B.s(x,y+3,z,'iron_chain',axis='y',waterlogged='false'); B.s(x,y+2,z,'lantern',hanging='true')
def stall2(x,z,f,c,g_):
    y=G(x,z); q=Fr(B,x,y,z,f)
    for u in range(-2,3):
        for v in range(0,4):
            a,b=q.w(u,v); [B.s(a,k,b,'air') for k in range(y+1,y+5)]; gg=G(a,b); [B.s(a,k,b,'sand' if k<y else 'packed_mud') for k in range(min(gg,y),y+1)]; q.p(u,v,4 if v<3 else 4,c if u%2 else 'white_wool')
    for u in(-2,2):
        for v in(0,3): [q.p(u,v,h,'acacia_fence') for h in(1,2,3)]
    for u in(-1,0,1): q.p(u,0,1,'acacia_slab',type='top')
    for u,n in zip((-1,1),g_): q.p(u,2,1,n)
    q.p(0,3,1,'barrel',facing='up',open='false'); BE.append((*q.w(0,3),y+1,'barrel')); q.p(0,1,3,'lantern',hanging='true')
well(5211,3113); GD=['hay_block','melon','pumpkin','white_wool','orange_wool','cyan_terracotta','decorated_pot','honeycomb_block','bookshelf','composter']; st_=[(5203,3103,'south'),(5212,3101,'south'),(5220,3105,'west'),(5221,3114,'west'),(5203,3119,'east'),(5214,3123,'north')]
for k,(x,z,f) in enumerate(st_):
    q=Fr(None,x,0,z,f); c=[q.w(u,v) for u in range(-2,3) for v in range(4)]
    if any(blk[b-O[2],a-O[0]] for a,b in c): print('노점 겹침',x,z); continue
    stall2(x,z,f,CL[k%5],(GD[k%10 if k%10!=6 else 0],GD[(k*3+1)%6]))
for i,j in np.argwhere(np.hypot(np.arange(Z)[:,None]+O[2]-3112,(np.arange(X)[None]+O[0]-5211)*.9)<13+1.5*n2):
    g=hg[i,j]-O[1]
    if NM[V[g,i,j]]=='sand' and n2[i,j]>-.7 and not blk[i,j]: V[g,i,j]=B.id('smooth_sandstone' if n2[i,j]>.4 else 'packed_mud' if n2[i,j]>0 else 'cut_sandstone')
# ③ 절벽 발치 층층집: 계단길 아래쪽에 붙은 두 단
cs,yy=L['cs'],L['y']; T=0; low=len(cs)*46//100
for i in range(30,low,19):
    x,z=cs[i]; yp=int(round(yy[i])); dv=cs[min(i+4,len(cs)-1)]-cs[i-4]; dv/=np.linalg.norm(dv); 
    for t in range(6,12):
        w=int(r.integers(8,11)); l=int(r.integers(7,9)); cx_,cz_=int(x),int(z)+t-2; b=(cx_-w//2,cx_-w//2+w-1,cz_,cz_+l-1); s=np.s_[b[2]-O[2]:b[3]-O[2]+1,b[0]-O[0]:b[1]-O[0]+1]
        if busy[s].any() or PTH[s].any(): continue
        g=int(np.median(hg[s][-2:])); fl=int(np.clip(round((yp-g)/4),1,3)); 
        if np.ptp(hg[s])>12: continue
        # 절벽 쪽 바위를 파고 들어감
        for x_ in range(b[0],b[1]+1):
            for z_ in range(b[2],b[3]+1): V[g-O[1]+1:g-O[1]+4*fl+4,z_-O[2],x_-O[0]]=AIR
        hut(*b,'south',fl,3000+T,base=g); T+=1; break
print('층층집',T,[h[6]//4 for h in HUT[-T:]] if T else '')
# ④ 물가 계단: 부두 양옆, 물 쪽으로 두 단 낮아짐
wd=ND.distance_transform_edt(~wat); pz=np.zeros((Z,X),bool); pz[3084-O[2]:3102-O[2],5141-O[0]:5181-O[0]]=1
tr=ND.binary_dilation(N.end(('_log','_wood')).any(0),iterations=1); q=pz&(wd>0)&(wd<6+.8*n2)&~tr&~blk
for i,j in np.argwhere(q):
    g=hg[i,j]-O[1]
    if g+O[1]>-9 or not np.isin(NM[V[g,i,j]],['sand','grass_block','sandstone','coarse_dirt','dirt','clay','moss_block']): continue
    V[g+1:g+3,i,j]=AIR; e=wd[i,j]; V[g,i,j]=B.id('smooth_sandstone' if e<2.2 else 'cut_sandstone' if e<4 else 'sandstone'); 
    if 2.2<=e<4: V[g+1,i,j]=B.id('smooth_sandstone_slab')
    elif e>=4: V[g+1,i,j]=B.id('cut_sandstone' if (i+j)%7 else 'mud_bricks')
    if e>=5 and r.random()<.03: V[g+2,i,j]=B.id('decorated_pot',facing='north',cracked='false',waterlogged='false'); BE.append((j+O[0],i+O[2],g+2+O[1],'decorated_pot'))
# ⑤ 대상 쉼터
def tentw(x,z,f,c1,c2,l=8,k=4):
    y=int(np.median([G(x+a,z+b) for a in range(-3,4) for b in range(-3,4)])); q=Fr(B,x,y,z,f)
    for v in range(l):
        for u in range(-k,k+1): a,b=q.w(u,v); g=G(a,b); [B.s(a,yy_,b,'sandstone') for yy_ in range(min(g,y),y)]; B.s(a,y,b,'packed_mud'); [B.s(a,yy_,b,'air') for yy_ in range(y+1,y+7)]
        for u in range(-k,k+1): [q.p(u,v,h,c1 if u%2 else c2) for h in(5-abs(u),6-abs(u)) if 0<h<6]; 
    for v in(0,l-1): 
        for s in(-1,1): [q.p(s*k,v,h,'acacia_fence') for h in(1,)]
        [q.p(0,v,h,'acacia_fence') for h in(1,2,3,4)]
    for v in range(2,l-2): [q.p(u,v,1,('red_carpet','orange_carpet')[(u+v)%2]) for u in(-2,-1,1,2)]
    q.p(0,l//2,4,'lantern',hanging='true'); q.p(k-1,l-1,1,'barrel',facing='up',open='false'); BE.append((*q.w(k-1,l-1),y+1,'barrel')); q.p(-k+1,l-1,1,'hay_block')
tentw(5077,3040,'south','orange_wool','white_wool'); tentw(5068,3056,'east','cyan_wool','white_wool',7); tentw(5087,3064,'north','yellow_wool','brown_wool',7,3)
y=G(5080,3051); B.s(5080,y,3051,'cobblestone'); B.s(5080,y+1,3051,'campfire')
for a,b,ax in((-3,0,'z'),(-3,1,'z'),(1,-3,'x'),(3,1,'z')): B.s(5080+a,G(5080+a,3051+b)+1,3051+b,'stripped_acacia_log',axis=ax)
for k in range(9): x,z=5062+k,3047; B.s(x,G(x,z)+1,z,'acacia_fence')
for x,z in((5063,3045),(5066,3045)): B.s(x,G(x,z)+1,z,'hay_block'); 
B.s(5069,G(5069,3045)+1,3045,'water_cauldron',level='3')
# ⑥ 물길 텃밭: 호수 물을 끌어온 좁은 물길(높이 -11 물, 사암 테)
pt=[(5221,3066),(5232,3067),(5243,3070),(5252,3074),(5257,3082),(5258,3092),(5262,3101)]; cz=[]
for (x0,z0),(x1,z1) in zip(pt,pt[1:]):
    n=max(abs(x1-x0),abs(z1-z0))*2
    for t in range(n+1): cz.append((round(x0+(x1-x0)*t/n),round(z0+(z1-z0)*t/n)))
cz=[c for c in dict.fromkeys(cz)]; ch_=np.zeros((Z,X),bool)
for x,z in cz: ch_[z-O[2],x-O[0]]=1
ch_=ND.binary_dilation(ch_,np.ones((2,2)))&~wat; rim=ND.binary_dilation(ch_)&~ch_&~wat; bad=blk&(ch_|rim); print('물길 겹침',int(bad.sum())); Wt=B.id('water')
for i,j in np.argwhere(rim&~blk): g=hg[i,j]-O[1]; V[-12-O[1]:g+1,i,j]=np.where(V[-12-O[1]:g+1,i,j]==AIR,B.id('sandstone'),V[-12-O[1]:g+1,i,j]); V[g,i,j]=B.id('smooth_sandstone' if (i+j)%3 else 'cut_sandstone'); V[-11-O[1],i,j]=B.id('sandstone'); V[g+1,i,j]=AIR
for i,j in np.argwhere(ch_&~blk): g=hg[i,j]-O[1]; V[-12-O[1],i,j]=B.id('smooth_sandstone'); V[-11-O[1],i,j]=Wt; V[-10-O[1]:max(g,-10-O[1])+3,i,j]=AIR
for i,j in np.argwhere(ch_&ND.binary_dilation(road,iterations=1)): V[-10-O[1],i,j]=B.id('cut_sandstone_slab')
crop=[('wheat','7'),('carrots','7'),('potatoes','7'),('beetroots','3')]; pl=0
for k,(x0,x1,z0,z1) in enumerate(((5261,5269,3079,3084),(5261,5268,3087,3092),(5250,5255,3080,3086),(5250,5255,3089,3096),(5264,5270,3095,3100))):
    s=np.s_[z0-O[2]-1:z1-O[2]+2,x0-O[0]-1:x1-O[0]+2]
    if blk[s].any() or ch_[s].any(): print('밭 겹침',k); continue
    pl+=1
    for z in range(z0-1,z1+2):
        for x in range(x0-1,x1+2):
            g=G(x,z); ed=x in(x0-1,x1+1) or z in(z0-1,z1+1); mid=(z==(z0+z1)//2) and x0<=x<=x1
            for yy_ in range(min(g,-11),-10): B.s(x,yy_,z,'dirt')
            if ed: B.s(x,-10,z,'mud_bricks'); B.s(x,-9,z,'mud_brick_slab') if (x+z)%4 else B.s(x,-9,z,'air')
            elif mid: B.s(x,-11,z,'mud_bricks'); B.s(x,-10,z,'water')
            else: B.s(x,-10,z,'farmland',moisture='7'); n,a=crop[(k+(z>(z0+z1)//2))%4]; B.s(x,-9,z,n,age=a)
print('텃밭',pl)
# 마무리: 빛(집 밖 어두운 골목 벽등), 이음, 뜬 것
V[:,art&~road]=A[:,art&~road]; ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch),'조각',loose(V,V!=A,most=40)); D=V!=A; print('건드린 자리',[(int(b)+O[0],int(a)+O[2]) for a,b in np.argwhere(D.any(0)&art&~road)],'바뀐 칸',int(D.sum()),'있던 건물 건드림',int((D.any(0)&art&~road).sum()),'물 줄어듦',int((N.isin(['water'])&~Nm(V).isin(['water'])).sum()),'새 물',int((~N.isin(['water'])&Nm(V).isin(['water'])).sum()))
W_,_=walk(V,(G(5150,3140)+1-O[1],3140-O[2],5150-O[0])); bad=[]
for k,(x0,x1,z0,z1,f,y,hh) in enumerate(HUT):
    c=W_[y+1-O[1],z0-O[2]+1:z1-O[2],x0-O[0]+1:x1-O[0]]
    if not (c>=0).any(): bad.append((x0,x1,z0,z1,f,y))
q=W_[:,int(cs[-1,1])-O[2]-2:int(cs[-1,1])-O[2]+3,int(cs[-1,0])-O[0]-2:int(cs[-1,0])-O[0]+3]; print('집',len(HUT),'안 닿는 집',bad,'고원 위까지',int(q.max())); 
a=np.zeros((Z,X),bool); a[3126-O[2]:3176-O[2],5134-O[0]:5204-O[0]]=1; print('골목 구역 덮는 땅 전',f'{(blk&a).sum()/a.sum():.0%}','후',f'{((blk|(hid>0))&a).sum()/a.sum():.0%}')
json.dump(SK+[b[:4] for b in bad if b[3]<3180 and b[2]>3100],open('_뺄집.json','w')); save('안_마을.npz',B); json.dump(dict(be=[[int(q) if not isinstance(q,str) else q for q in b] for b in BE],hut=[[int(q) if not isinstance(q,str) else q for q in h] for h in HUT]),open('_마을.json','w')); print(round(time.time()-t0,1),'초')
