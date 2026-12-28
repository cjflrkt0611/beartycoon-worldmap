"""굴입구.py <①입|①출|②입|②출> : 폭포 동굴 입구·절벽 출구를 자연 굴 입처럼 새로 깎고 꾸밈. 벽 손질 얹은 배열 위에서. → _굴입구_<이름>.npz(칸 목록, 바탕=벽 손질 뒤)"""
from 도구 import *; from 굴앞 import load
Q=sys.argv[1]; r=np.random.default_rng({'①입':1,'①출':2,'②입':3,'②출':4}[Q])
# 안쪽 점(굴 바닥 가운데), 바깥 방향, 안 반폭·높이, 바깥 반폭·높이, 안쪽/바깥 길이, 바닥 y
P={'①입':dict(n='바람서',b=(4268,4350,1936,2016,-20,45),p=(4316,1974),d=(-1,.12),w=(6,13),h=(9,19),l=(9,28),y=-7,kind='입'),
   '①출':dict(n='바람서',b=(4276,4360,1925,1992,-20,125),p=(4336,1958),d=(-1,0),w=(4.6,9.5),h=(8,16),l=(6,18),y=74,kind='폭포'),
   '②입':dict(n='바람남동',b=(5300,5390,2220,2310,-20,45),p=(5346,2252),d=(-.42,.91),w=(6,12),h=(10,19),l=(9,26),y=-1,kind='입'),
   '②출':dict(n='바람남동',b=(5395,5480,2230,2300,-15,80),p=(5438,2260),d=(0,1),w=(5,11),h=(8,15),l=(6,20),y=34,kind='턱')}[Q]
x0,x1,z0,z1,y0,y1=P['b']; A,V=load(P['n'],*P['b']); W=V.copy(); O=(x0,y0,z0); B=Bd(V,O); V=B.V; b=B.id; H=V.shape
yy,zz,xx=np.mgrid[y0:y1,z0:z1,x0:x1].astype(np.float32); d=np.array(P['d'],float); d/=np.hypot(*d); s=(xx-P['p'][0])*d[0]+(zz-P['p'][1])*d[1]; t=-(xx-P['p'][0])*d[1]+(zz-P['p'][1])*d[0]
def ns(k,sh): n=ND.gaussian_filter(r.standard_normal(sh).astype(np.float32),k); return n/n.std()
n4,n2=ns(3.2,H),ns(1.6,H); a,c=P['l']; q=np.clip((s+a)/(a+7),0,1); q=q*q*(3-2*q); hw=P['w'][0]+(P['w'][1]-P['w'][0])*q; hh=P['h'][0]+(P['h'][1]-P['h'][0])*q; Y=P['y']
nat=np.array([k in('stone','andesite','diorite','granite','tuff','dirt','coarse_dirt','grass_block','cobblestone','mossy_cobblestone','calcite','deepslate','moss_block','podzol','rooted_dirt','cobbled_deepslate','smooth_basalt','dripstone_block','gravel','amethyst_block','clay','basalt','packed_mud','mud','blackstone','budding_amethyst','magenta_stained_glass','purple_stained_glass') or k.endswith('_ore') for k in io.REG.names]+[False])
so0=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
e=(np.abs(t+n4*.6)/hw)**2.2+(np.maximum(yy-Y,0)/hh)**1.9+n4*.11+n2*.05
lit=np.isin(names(V),['shroomlight','ochre_froglight','lantern','glowstone','sea_lantern'])
m=(s>-a)&(s<c)&(e<1)&(yy>Y)&(nat[V]|TT['plant'][V]); V[m]=AIR
S=lambda: ~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]
def top2(z,x):
    c_=S()[:,z,x]; return y0+len(c_)-1-int(np.argmax(c_[::-1])) if c_.any() else y0
mat=lambda k: b(['stone','andesite','mossy_cobblestone','cobblestone','tuff','stone','moss_block'][k])
def boulder(x,z,R_,sq=.8,sink=.35):
    i,j=int(z)-z0,int(x)-x0
    if not(3<=i<H[1]-3 and 3<=j<H[2]-3): return
    c_=S()[:,i,j]; lim=min(int(Y+7-y0),H[0]-2); k=lim
    while k>0 and not c_[k]: k-=1
    cy=y0+k+1+R_*(sq-sink)-.5; g=np.sqrt((xx-x)**2+((yy-cy)/sq)**2+(zz-z)**2)+n2*.45; u=(g<R_)&(TT['air']|TT['plant'])[V]; pal=np.where(n4>.7,b('mossy_cobblestone'),np.where(n4<-.8,b('andesite'),b('stone'))); V[u]=pal[u]
if P['kind']=='입':
    # 굴 앞 바닥: 굴 바닥에서 바깥 땅까지 완만하게(12칸에 걸쳐), 잔돌·풀
    s2,t2=s[0],t[0]; g=np.zeros(H[1:]); 
    out=(s2>-1)&(s2<c+8)&(np.abs(t2)<11+n4[0]*1.5); SS=S(); lim=int(Y+4-y0); col=SS[:lim+1][::-1]; tp=np.where(col.any(0),lim-np.argmax(col,0),0)+y0
    want=Y+n4[5]*.4; f=np.clip((s2+1)/14,0,1); edge=np.clip((np.abs(t2)-6)/5,0,1); tgt=np.where(tp>Y,np.maximum(Y,tp-0*f),Y); 
    # 바깥이 낮으면 비탈로 채움(1칸 내려갈 때 2.2칸 나감), 높으면 그 높이까지 비탈로 깎음(가운데 길만)
    dn=np.floor(Y-np.clip(s2-2,0,99)/2.2-edge*2.2+n4[9]*.35); up=np.floor(Y+np.clip(s2-2,0,99)/2.0+edge*6)
    for i,j in np.argwhere(out):
        T=int(tp[i,j]); lo,hi=int(dn[i,j]),int(up[i,j])
        if T<lo: 
            for y in range(T+1,lo+1):
                if (TT['air']|TT['plant'])[V[y-y0,i,j]]: V[y-y0,i,j]=b('stone') if y<lo else b(['grass_block','coarse_dirt','gravel','mossy_cobblestone','stone','andesite'][int(np.clip(n4[12,i,j]*1.3+2.5,0,5))])
        elif T>hi and s2[i,j]>0:
            k=slice(hi+1-y0,T+1-y0); 
            if nat[V[k,i,j]].all() and not TT['fluid'][V[k,i,j]].any(): V[k,i,j]=AIR; V[hi-y0,i,j]=b(['grass_block','coarse_dirt','gravel','mossy_cobblestone','stone','andesite'][int(np.clip(n4[12,i,j]*1.3+2.5,0,5))])
    for sg,off,R_ in((-1,8.5,3.6),(1,9.5,4.4),(-1,11.5,2.4),(1,7,2),(-1,7.5,1.7),(1,12,2.8),(-1,14,3)):
        u=r.uniform(0,13); X=P['p'][0]+d[0]*u-d[1]*off*sg; Z=P['p'][1]+d[1]*u+d[0]*off*sg; boulder(X,Z,R_)
else:
    # 네모난 턱 모서리를 비스듬히 깎음(아래로 갈수록 넓은 바위 코)
    cut=(s>1.5)&(s<c)&(yy<=Y)&(yy>Y-22)&(np.abs(t+n4*.9)>4.6+(Y-yy)*.42+n2*.4-np.clip(s-3,0,9)*.22)&(np.abs(t)<17)&nat[V]&(np.abs(t+n4*.9)<15.5-(Y-yy)*.1); V[cut]=AIR
    # 턱: 굴 바닥이 벽 밖으로 조금 나온 바위 턱(아래로 갈수록 벽에 붙음), 가장자리는 들쭉날쭉
    SS=S(); s2,t2=s[0],t[0]
    lip=np.zeros(H[1:]); face=np.full(H[1:],99.)
    row=SS[Y-3-y0]; dist=ND.distance_transform_edt(~ND.binary_opening(row,iterations=1))
    ext=np.clip(4.2-np.abs(t2)*.28+n4[7]*1.1,0,6)*(np.abs(t2)<12)
    for y in range(Y,Y-17,-1):
        k=y-y0; dd=ND.distance_transform_edt(~SS[k]); e_=ext*(1-(Y-y)/17)**.8+n4[k]*.4-(.6 if y==Y else 0); u=(dd<=e_)&(s2>-2)&(s2<c)&(np.abs(t2)<13)&(TT['air']|TT['plant'])[V[k]]; V[k][u]=np.where(n4[k]>.8,b('andesite'),np.where(n4[k]<-1,b('tuff'),b('stone')))[u]
    for sg,off,R_ in((-1,6.5,2.2),(1,7.2,2.8),(1,4.9,1.4)): X=P['p'][0]+d[0]*r.uniform(4,8)-d[1]*off*sg; Z=P['p'][1]+d[1]*r.uniform(4,8)+d[0]*off*sg; boulder(X,Z,R_)
if P['kind']=='폭포':
    # 굴 안 샘 → 턱 → 절벽 폭포 → 발치 바위 웅덩이
    zc=int(P['p'][1])+2; wt=b('water'); f8=b('water',level='8'); f1=b('water',level='1'); SS=S(); lipx={}
    for z in range(zc-1,zc+2):
        xs=[x for x in range(x0,x1) if SS[Y-y0,z-z0,x-x0]]; lipx[z]=min(xs)
    xl=max(lipx.values()); fx=xl-1; print('턱 끝',lipx,'떨어지는 x',fx)
    for z in range(zc-1,zc+2):
        for x in range(fx,xl): 
            if x>=lipx[z]: V[Y-y0,z-z0,x-x0]=AIR; 
        for x in range(xl,xl+9): V[Y-y0,z-z0,x-x0]=wt; V[Y-1-y0,z-z0,x-x0]=b('tuff') if SS[Y-1-y0,z-z0,x-x0]==0 else V[Y-1-y0,z-z0,x-x0]; V[Y+1-y0,z-z0,x-x0]=AIR
    for x in range(xl,xl+10):
        for z in(zc-2,zc+2): 
            if (TT['air']|TT['plant'])[V[Y-y0,z-z0,x-x0]]: V[Y-y0,z-z0,x-x0]=b('mossy_cobblestone')
    for z in range(zc-2,zc+3):
        if (TT['air']|TT['plant'])[V[Y-y0,z-z0,xl+9-x0]]: V[Y-y0,z-z0,xl+9-x0]=b('stone')
    # 폭포 기둥이 닿는 곳: 비탈을 파서 웅덩이
    SS=S(); hit=[]
    for z in range(zc-1,zc+2):
        k=Y-1
        while k>y0 and not SS[k-y0,z-z0,fx-x0]: k-=1
        hit.append(k)
    print('비탈에 닿는 높이',hit); 
    # 땅 가까이까지 비탈에 홈을 냄
    gx=np.hypot(xx-fx,zz-zc); SSg=S(); gy=None
    for x in range(fx,x0+4,-1):
        pass
    base=min(hit); yp=base if base<8 else max(4,base-10); 
    chute=(gx<3.4+n2*.5+np.clip((yy-yp)/60,0,1)*1.0)&(yy>yp)&(yy<Y-2)&nat[V]; V[chute]=AIR
    pool=(np.hypot((xx-fx+1.5)/1.25,zz-zc)<4.6+n4*.5)&(yy<=yp)&(yy>yp-3); ring=(np.hypot((xx-fx+1.5)/1.25,zz-zc)<7.2+n4*.5)&(yy<=yp)&(yy>yp-6)&~pool; ab=(np.hypot((xx-fx+1.5)/1.25,zz-zc)<5.6)&(yy>yp)&(yy<yp+9)&nat[V]; V[ab]=AIR
    u=ring&(TT['air']|TT['plant'])[V]; V[u]=np.where(n4>.4,b('mossy_cobblestone'),b('stone'))[u]; 
    # 웅덩이 턱 아래 받침
    foot=(np.hypot((xx-fx+1.5)/1.25,zz-zc)<7.2+(yp-yy)*.35)&(yy<yp-4)&(TT['air']|TT['plant'])[V]&(yy>yp-26); V[foot]=np.where(n4>.6,b('andesite'),b('stone'))[foot]; V[pool]=wt
    for z in range(zc-1,zc+2):
        V[Y-y0,z-z0,fx-x0]=f1
        for y in range(yp+1,Y): V[y-y0,z-z0,fx-x0]=f8
    print('웅덩이 y',yp)
# 이맛돌: 늘어진 돌니·고드름돌, 이끼, 덩굴
SS=S(); ch=(V!=W)|m; near=ND.binary_dilation(ch,iterations=3); op=(TT['air']|TT['plant'])[V]
wallc=ND.binary_dilation(op,iterations=1)&SS&near&nat[V]&(s>-a+1); wet=n4+np.clip(1.2-(yy-Y)/9,-1,1)*.6
V[wallc&(wet>2.0)]=b('moss_block'); V[wallc&(wet>1.05)&(wet<=2.0)]=b('mossy_cobblestone'); V[wallc&(wet<-1.0)]=b('tuff'); V[wallc&(n2>1.5)]=b('andesite')
SS=S(); U1=np.roll(SS,-1,0); dface=SS&(np.isin(names(V),['dirt','coarse_dirt','rooted_dirt']))&U1&np.roll(SS,-2,0)&ND.binary_dilation((TT['air']|TT['plant'])[V],iterations=1)&(np.hypot(np.hypot(s,t),yy-Y)<34); V[dface]=np.where(n4>.6,b('andesite'),b('stone'))[dface]
V[(V==b('grass_block',snowy='false'))&np.roll(S(),-1,0)]=b('dirt') if True else 0
SS=S(); ceil=np.zeros_like(SS); ceil[:-1]=SS[1:]&(V[:-1]==AIR); ce=ceil&(s>-a+2)&(yy>Y+5)&ND.binary_dilation(m,iterations=2)
for y,i,j in np.argwhere(ce):
    v=r.random(); room=0
    while y-room>0 and V[y-room,i,j]==AIR: room+=1
    if room<6: continue
    if v<.10 and s[y,i,j]>-1:
        L=int(r.integers(1,min(6,room-4)+1)) if room>5 else 1
        for k in range(L): V[y-k,i,j]=b('stone' if n4[y,i,j]>-.3 else 'tuff')
        if V[y-L,i,j]==AIR: V[y-L,i,j]=b('pointed_dripstone',thickness='tip',vertical_direction='down',waterlogged='false')
    elif v<.24: V[y,i,j]=b('hanging_roots',waterlogged='false')
    elif v<.40:
        L=int(r.integers(2,max(3,min(8,room-3)))); 
        for k in range(L): V[y-k,i,j]=b('cave_vines_plant',berries=str(bool(r.random()<.12)).lower()) if k<L-1 else b('cave_vines',age='25',berries=str(bool(r.random()<.3)).lower())
# 바닥 풀·이끼
SS=S(); fl=np.zeros_like(SS); fl[1:]=SS[:-1]&(V[1:]==AIR); fl&=near&(yy<Y+12)&(s>-3)
for y,i,j in np.argwhere(fl):
    g=nx(V[y-1,i,j]); v=r.random()
    if abs(t[y,i,j])<2.4 and P['kind']=='입': continue
    if g=='grass_block' and v<.5: V[y,i,j]=b('short_grass' if v<.3 else 'fern' if v<.42 else 'bush')
    elif g in('moss_block','mossy_cobblestone') and v<.45: V[y,i,j]=b('moss_carpet') if v<.25 or g!='moss_block' else b('azalea' if v>.42 else 'fern')
N=V; ch=N!=W; n_=connect(N,ch.copy()); 
N=treefix(N,W,(N!=W).any(0),O); N=orphan(N,W); l=loose(N,N!=W); print(Q,'바뀐 칸',int((N!=W).sum()),'뜬 것 걷음',l)
lst(f'_굴입구_{Q}',W,N,O); np.savez_compressed(f'_굴판_{Q}.npz',v=N,o=np.array(O),keys=np.array(io.REG.keys))
E={'①입':[((4276,4,1986),(4314,3,1974),75),((4296,2,1978),(4316,4,1973),80)],'①출':[((4282,84,1990) if 0 else (4279,86,1978),(4334,72,1956),75),((4278,14,1986),(4325,40,1957),88)],'②입':[((5326,10,2304),(5346,4,2255),75),((5334,5,2276),(5347,6,2250),80)],'②출':[((5452,40,2297),(5438,38,2262),75),((5426,38,2292),(5438,37,2262),75)]}[Q]
eyes(N,O,[(f'{Q} {k}',e_,l_,f_) for k,(e_,l_,f_) in zip(('멀리','가까이'),E)],f'_굴입구_{Q}.png')
# 걷기: 바깥 땅 → 굴 안
_,st=walk(N,(Y+1-y0,int(P['p'][1])-z0,int(P['p'][0])-x0)); w_=np.argwhere(st); w_=w_[np.argmin(np.abs(w_-[Y+1-y0,P['p'][1]-z0,P['p'][0]-x0]).sum(1))]; D,st=walk(N,tuple(int(q) for q in w_)); print('굴 안에서 걸어 닿는 칸',int((D>=0).sum()),'바깥 끝 최대 s',float(s[D>=0].max()) if (D>=0).any() else None)
