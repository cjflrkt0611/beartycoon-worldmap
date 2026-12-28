"""33-0 크고 네모난 폐허 여섯 곳: 걷고 땅을 되살린 뒤 저마다 다른 작은 폐허로. 인자 가|나|다|라|마|바 → 합_폐허_<이름>.npz"""
from 도구 import *; import random
K=sys.argv[1]
SITE=dict(가=(2262,2298,2155,2205,2280,2180,12),나=(3678,3722,1535,1565,3700,1549,-32),다=(1225,1255,4268,4292,1240,4280,20),라=(2198,2222,2589,2611,2210,2600,32),마=(3219,3245,3720,3740,3232,3730,22),바=(4162,4198,2721,2747,4180,2733,-18))
x0,x1,z0,z1,CX,CZ,ROT=SITE[K]; pad=dict(나=8).get(K,4); mg=26; b_=(x0-mg,x1+mg,z0-mg,z1+mg,-40,70); A=rdw(*b_); O=(b_[0],b_[4],b_[2]); B=Bd(A,O); V=B.V; X0,Y0,Z0=O; H,Z,X=V.shape
sd=ord(K); R=random.Random(sd); rg=np.random.default_rng(sd); zz,xx=np.mgrid[b_[2]:b_[3],b_[0]:b_[1]].astype(np.float32); n0=names(A); g0=hmap(A,O)
def nz(s,seed): a=ND.gaussian_filter(np.random.default_rng(seed).normal(0,1,(Z,X)),s); return a/a.std()
# ── 1) 걷고 땅 되살리기
ruin=np.isin(n0,['mossy_stone_bricks','stone_bricks','cracked_stone_bricks','chiseled_stone_bricks','mossy_cobblestone','cobblestone']); near=(xx>=x0-3)&(xx<x1+3)&(zz>=z0-3)&(zz<z1+3)
box=(xx>=x0-pad)&(xx<x1+pad)&(zz>=z0-pad)&(zz<z1+pad); d_=np.maximum(np.maximum(x0-pad-xx,xx-(x1+pad-1)),np.maximum(z0-pad-zz,zz-(z1+pad-1))); M=box|((d_>0)&(d_<nz(3,1)*1.6+1.5))
wt=np.char.startswith(n0,'water'); wl=np.where(wt.any(0),H-1-np.argmax(wt[::-1],0)+Y0,-999); sea=int(np.median(wl[wl>-999])) if (wl>-999).any() else None
if K=='나': M&=~(wl>-999); 
h=g0.astype(np.float64); idx=ND.distance_transform_edt(M,return_indices=True)[1]; h[M]=g0[idx[0],idx[1]][M]; ker=np.array([[0,1,0],[1,0,1],[0,1,0]])/4
for _ in range(900): q=ND.convolve(h,ker,mode='nearest'); h[M]=q[M]
dm=ND.distance_transform_edt(M); lift=dict(나=4.2,가=.8,라=1.6).get(K,.6); h=h+np.where(M,lift*(1-np.exp(-dm/9)),0)+np.where(M,nz(5,2)*np.minimum(dm/6,1)*.55,0); G=np.where(M,np.round(h),g0).astype(int)
jx=(nz(2,3)*2.2).round().astype(int); jz=(nz(2,4)*2.2).round().astype(int); T=TT
src=[(idx[0]+jz).clip(0,Z-1),(idx[1]+jx).clip(0,X-1)]
for i,j in np.argwhere(M):
    si,sj=int(src[0][i,j]),int(src[1][i,j])
    if M[si,sj] or wl[si,sj]>g0[si,sj]: si,sj=int(idx[0][i,j]),int(idx[1][i,j])
    gs,gn=g0[si,sj],G[i,j]; c=V[:,i,j]; sc=A[:,si,sj]
    for y in range(gn+1-Y0,H):
        if not T['tree'][c[y]] and not T['fluid'][c[y]]: c[y]=AIR
    for k in range(0,16):
        y=gn-k-Y0
        if y<0: break
        s=sc[gs-k-Y0] if gs-k-Y0>=0 else AIR; nm=nx(s)
        if nm in('sand','gravel') and K=='나': nm='dirt'; s=B.id('dirt')
        if k==0 and nm=='sand' or T['fluid'][s] or T['air'][s] or T['art'][s] and nm not in('terracotta','red_sand','orange_terracotta'): s=B.id('grass_block' if k==0 and K!='바' else 'dirt' if k<4 and K!='바' else 'stone')
        if k==0 and K=='나': s=B.id('grass_block')
        if k<4 or T['air'][c[y]] or T['art'][c[y]] or nx(c[y]) in('dirt','grass_block'): c[y]=s if k<4 else (B.id('stone') if K!='바' else s)
    up=sc[gs+1-Y0]
    if T['plant'][up] and R.random()<.8 and 'half=upper' not in io.REG.keys[int(up)] and 'half=lower' not in io.REG.keys[int(up)]: c[gn+1-Y0]=up
if sea is not None and K=='나':
    lowc=M&(G<sea)
    for i,j in np.argwhere(lowc): V[G[i,j]+1-Y0:sea+1-Y0,i,j]=B.id('water')
base=V.copy(); print(K,'되살린 땅',int(M.sum()),'높이',int(G[M].min()),int(G[M].max()))
# ── 2) 짓기 도구 (u,v)=돌린 좌표
c_,s_=np.cos(np.radians(ROT)),np.sin(np.radians(ROT)); W=lambda u,v:(CX+u*c_-v*s_,CZ+u*s_+v*c_); Uu=(xx-CX)*c_+(zz-CZ)*s_; Vv=-(xx-CX)*s_+(zz-CZ)*c_
PAL={'돌':(['mossy_stone_bricks']*4+['mossy_cobblestone']*3+['cobblestone'],['stone_bricks']*5+['cracked_stone_bricks']*3+['mossy_stone_bricks','andesite'],'stone_brick'),'숲':(['mossy_cobblestone']*4+['mossy_stone_bricks']*3,['mossy_stone_bricks']*3+['tuff_bricks']*2+['stone_bricks']*2+['cracked_stone_bricks'],'mossy_stone_brick'),'흙':(['cobblestone']*4+['mossy_cobblestone']*3+['andesite'],['cobblestone']*4+['stone']*2+['andesite']*2+['mossy_cobblestone'],'cobblestone'),'사막':(['cut_sandstone']*3+['smooth_sandstone']*3+['mud_bricks'],['mud_bricks']*4+['smooth_sandstone']*2+['cut_sandstone']*2+['packed_mud'],'mud_brick')}
LO,HI,SL=PAL[dict(가='돌',나='돌',다='숲',라='돌',마='흙',바='사막')[K]]; F0=int(np.median(G[(np.hypot(xx-CX,zz-CZ)<8)])); nA,nB=nz(1.3,11),nz(2.6,12)
def st(x,y,z,n,**p):
    x,y,z=int(round(x)),int(round(y)),int(round(z))
    if n.endswith('_stairs') and 'facing' not in p: p['facing']=R.choice(['north','south','east','west'])
    if X0<=x<X0+X and Z0<=z<Z0+Z: B.s(x,y,z,n,**p)
def mat(y,x,z):
    if SL=='mud_brick':
        q=nA[int(z)-Z0,int(x)-X0]*.5+nB[int(z)-Z0,int(x)-X0]*.5+(y-F0-2.4)*.55
        return ('cut_sandstone' if (y-F0)%3 else 'smooth_sandstone') if q<-.1 else 'packed_mud' if q>1.9 and R.random()<.3 else 'mud_bricks'
    f=(y-F0)/5+nA[int(z)-Z0,int(x)-X0]*.45; return R.choice(LO if f<.45 else HI)
TOPS={}
def wall(pts,Hh,th=1.7,prof=None,win=None,door=None,but=0,seed=0,step=.0):
    """pts=(u,v) 꺾은선. prof(s 0..1)->0..1 남은 높이, win=(간격,너비,밑,위), door=[(s 칸,너비,높이)]"""
    P=np.array([W(*p) for p in pts]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; tot=L[-1]; r=np.random.default_rng(sd*7+seed); jag=ND.gaussian_filter1d(r.normal(0,1,int(tot)+4),1.1); jag/=jag.std(); S=np.full((Z,X),-1.); D=np.full((Z,X),9.)
    for k in range(len(P)-1):
        a,b=P[k],P[k+1]; e=b-a; ln=np.hypot(*e); t=(((xx-a[0])*e[0]+(zz-a[1])*e[1])/ln**2).clip(0,1); dd=np.hypot(xx-a[0]-t*e[0],zz-a[1]-t*e[1]); m=dd<D; D[m]=dd[m]; S[m]=(L[k]+t*ln)[m]
    for i,j in np.argwhere(D<=th/2+(.9 if but else .05)):
        s=S[i,j]; f=(prof(s/tot) if prof else 1.); top=Hh*f+jag[int(s)]*(.9 if f<1 else .5); x,z=j+X0,i+Z0
        if D[i,j]>th/2+.05:
            if abs((s%but)-but/2)>.75: continue
            top=min(top*.72,Hh*.62)
        if top<.6: continue
        for y in range(G[i,j]-2,int(F0+top)+1):
            hh=y-F0; op=False
            if win and D[i,j]<=th/2+.05:
                sp,ww,lo,hi=win; q=abs((s%sp)-sp/2); op=lo<=hh<=hi and q<ww/2-max(0,hh-(hi-ww*.9))*.55
            if door:
                for ds,dw,dh in door: op|=hh<=dh and hh>0 and abs(s-ds)<dw/2-max(0,hh-(dh-dw*.8))*.6
            if op: 
                if y>G[i,j]: st(x,y,z,'air')
                continue
            if y>G[i,j]-3: st(x,y,z,mat(y,x,z))
        TOPS[(x,z)]=int(F0+top)
def column(u,v,h,broken=True,w=1):
    x,z=np.round(W(u,v)).astype(int); g=G[z-Z0,x-X0]; bs='chiseled_stone_bricks' if SL!='mud_brick' else 'chiseled_sandstone'; sh='polished_andesite' if SL!='mud_brick' else 'cut_sandstone'
    for a in range(-1,2):
        for c in range(-1,2):
            if abs(a)+abs(c)==1: q=G[z+c-Z0,x+a-X0]; st(x+a,q+1,z+c,SL+'_slab') if R.random()<.8 else None
    st(x,g,z,bs); [st(x,y,z,sh if (y-g)%5 else bs) for y in range(g+1,g+h+1)]
    if not broken: [st(x+a,g+h+1,z+c,SL+'_slab',type='bottom') if a or c else st(x,g+h+1,z,bs) for a in(-1,0,1) for c in(-1,0,1) if abs(a)+abs(c)<2]
    elif R.random()<.6: st(x,g+h+1,z,SL+'_slab')
def fallen(u,v,ang,ln):
    for k in range(ln):
        if R.random()<.14: continue
        x,z=np.round(np.array(W(u,v))+np.array([np.cos(ang),np.sin(ang)])*k).astype(int); 
        if 0<=z-Z0<Z and 0<=x-X0<X: g=G[z-Z0,x-X0]; st(x,g+1,z,'polished_andesite' if SL!='mud_brick' else 'cut_sandstone')
def arch(p,q,h,rise,keep=1.,th=1.4,pier=True):
    p,q=np.array(W(*p)),np.array(W(*q)); L=np.hypot(*(q-p)); e=(q-p)/L; r_=L/2
    for i,j in np.argwhere(np.hypot(xx-(p+q)[0]/2,zz-(p+q)[1]/2)<L/2+3):
        c=np.array([j+X0,i+Z0])-(p+q)/2; s,w=c@e,c@np.array([-e[1],e[0]])
        if abs(w)>th/2: continue
        for y in range(G[i,j]-1,F0+h+rise+3):
            hh=y-F0
            if abs(s)<=r_+.8 and abs(s)>=r_-.7 and hh<=h: 
                if pier: st(j+X0,y,i+Z0,mat(y,j+X0,i+Z0))
            elif hh>h-1:
                a=1-(abs(s)/r_)**1.7 if abs(s)<r_ else 0; yc=h+rise*a**.75 if a>0 else h
                if abs(hh-yc-.4)<=1.05+.5*(abs(s)/r_>.6) and abs(s)<=r_+.6 and (s/r_+1)/2<=keep: st(j+X0,y,i+Z0,mat(y,j+X0,i+Z0))
def floor(m,thr,tiles):
    for i,j in np.argwhere(m):
        f=nB[i,j]+nA[i,j]*.4
        if f>thr and nx(V[G[i,j]-Y0,i,j]) not in('water',): st(j+X0,G[i,j],i+Z0,R.choice(tiles))
        if f>thr and T['plant'][V[G[i,j]+1-Y0,i,j]]: V[G[i,j]+1-Y0,i,j]=AIR
def rubble(u,v,rad,hh,n):
    for _ in range(n):
        a,d=rg.uniform(0,6.28),rad*np.sqrt(rg.random()); x,z=np.round(np.array(W(u,v))+[d*np.cos(a),d*np.sin(a)]).astype(int); i,j=z-Z0,x-X0
        if not(0<=i<Z and 0<=j<X): continue
        top=G[i,j]
        while V[top+1-Y0,i,j]!=AIR and not T['plant'][V[top+1-Y0,i,j]] and top<G[i,j]+6: top+=1
        k=int(hh*(1-d/rad)+rg.random()); 
        for y in range(top+1,min(top+1+k,G[i,j]+hh+1)): st(x,y,z,R.choice(LO))
        t2=min(top+k,G[i,j]+hh)
        if R.random()<.5 and V[t2+1-Y0,i,j]==AIR and nx(V[t2-Y0,i,j]) not in('grass_block',) or R.random()<.2 and V[t2+1-Y0,i,j]==AIR: st(x,t2+1,z,R.choice([SL+'_slab','cobblestone_slab' if SL!='mud_brick' else 'smooth_sandstone_slab',SL+'_stairs']),**({} ))
def tree(u,v,h,sp='oak',lean=(0,0),rad=3.4):
    x,z=W(u,v); g=G[int(round(z))-Z0,int(round(x))-X0]; pts=[]
    for k in range(h): px,pz=x+lean[0]*(k/h)**1.5*h*.4,z+lean[1]*(k/h)**1.5*h*.4; st(px,g+1+k,pz,sp+'_log',axis='y'); pts.append((px,g+1+k,pz))
    for a,c in((1,0),(-1,0),(0,1),(0,-1)):
        if R.random()<.7: q=G[int(round(z))+c-Z0,int(round(x))+a-X0]; st(x+a,q+1,z+c,sp+'_wood',axis='y')
    tips=[pts[-1]]
    for b in range(4):
        a=b*1.57+R.uniform(-.5,.5); k=int(h*R.uniform(.55,.85)); s=pts[k]; ln=R.randint(2,4); 
        for t in range(1,ln+1): q=(s[0]+np.cos(a)*t,s[1]+t*.6,s[2]+np.sin(a)*t); st(*q,sp+'_wood',axis='y')
        tips.append(q)
    for ti,(a,y,c) in enumerate(tips):
        rr=rad*(1 if ti==0 else .72)
        for i in range(-5,6):
            for j in range(-4,5):
                for k in range(-5,6):
                    if (i*i+k*k)/rr**2+(j/(rr*.68))**2<1+rg.normal(0,.13):
                        q=(int(round(a+i)),int(round(y+j)),int(round(c+k)))
                        if V[q[1]-Y0,q[2]-Z0,q[0]-X0]==AIR: st(*q,sp+'_leaves')
bump=lambda s,c,w: np.exp(-((s-c)/w)**2)
circ=lambda r,a0,a1,n=28,cu=0,cv=0: [(cu+r*np.cos(t),cv+r*np.sin(t)) for t in np.linspace(np.radians(a0),np.radians(a1),n)]
TILE=['stone_bricks','cracked_stone_bricks','mossy_stone_bricks','andesite','gravel','mossy_cobblestone']; rin=np.hypot(Uu,Vv)
if K=='가':      # 옛 수도원: 북쪽 벽만 높게 남은 예배당과 둥근 제단 끝
    floor((np.abs(Uu)<13)&(np.abs(Vv)<5.5)|(np.hypot(Uu-13,Vv)<5.5),-.15,TILE)
    wall([(-13,-6),(13,-6)],10,1.8,lambda s:.18+.85*bump(s,.62,.27)+.25*bump(s,.1,.08),(5.2,2.6,3,8),None,5.2,1); wall([(-13,6),(12,6)],8,1.8,lambda s:.08+.55*bump(s,.93,.12)+.34*bump(s,.35,.10),(5.2,2.6,3,7),None,5.2,2)
    wall(circ(6,-88,88,30,13,0),9,1.8,lambda s:.2+.8*bump(s,.24,.28),(6.2,2,3,7),None,0,3); wall([(-13,-7),(-13.4,7)],13,2.0,lambda s:.15+.9*bump(s,.36,.27),None,[(7,3.6,5)],0,4)
    for k,u in enumerate((-8,-3,2,7)): column(u,-2.8,[2,5,6,3][k],k!=2); column(u,2.8,[1,2,1,4][k])
    fallen(-3,3.6,np.radians(ROT+35),6); fallen(5,-.5,np.radians(ROT+100),5); [rubble(*q) for q in((-6,7.5,4,2,40),(4,7.6,4.5,3,60),(-13,5,3,2,26),(17,4,3.5,2,30),(9,-8,3,1,14))]; tree(-7.5,9.8,7,'oak',(.4,.8)); 
    st(*np.array([W(13.5,0)[0],G[int(W(13.5,0)[1])-Z0,int(W(13.5,0)[0])-X0]+1,W(13.5,0)[1]]),'chiseled_stone_bricks')
elif K=='나':    # 물가 망루: 비스듬히 무너진 둥근 탑과 낮은 방파담
    floor(rin<4.6,-.4,TILE); wall(circ(5.4,0,360,48),14,2.0,lambda s:.22+.8*bump((s+.12)%1,.42,.24),(8.5,1.6,5,8),[(4.2,3,4)],0,1)
    for k in range(22):           # 안쪽 돌아 오르는 계단 자취
        a=np.radians(100+k*13); hh=1+k*.5
        if hh<=5.5:
            for r_ in(3.3,4.1): x,z=W(r_*np.cos(a),r_*np.sin(a)); st(x,F0+hh,z,SL+'_slab',type='top' if hh%1>.4 else 'bottom')
    wall([(4,6),(9,9),(15,9.5),(20,6.5)],3,1.6,lambda s:.35+.65*bump(s,.3,.2)+.5*bump(s,.8,.1),None,None,0,2); wall([(-5,-4),(-10,-7),(-15,-7)],3,1.6,lambda s:.9-.8*s,None,None,0,3)
    [rubble(*q) for q in((5,4,4.5,3,60),(8,2,3,1,16),(-4,6.5,2.5,1,12))]; tree(-9,5,6,'spruce' if False else 'oak',(-.5,.2),2.9)
elif K=='다':    # 나무가 삼킨 둥근 사당
    floor(rin<7.5,.05,TILE); wall(circ(8.6,20,140,24),3,1.5,lambda s:.3+.8*bump(s,.35,.25),None,None,0,1); wall(circ(8.6,200,318,24),4,1.5,lambda s:.25+.8*bump(s,.7,.2),None,None,0,2)
    for k in range(8):
        a=np.radians(k*45+8); h=[6,1,6,6,2,0,5,3][k]
        if h: column(6.2*np.cos(a),6.2*np.sin(a),h,h<6)
    arch((6.2*np.cos(np.radians(98)),6.2*np.sin(np.radians(98))),(6.2*np.cos(np.radians(143)),6.2*np.sin(np.radians(143))),5,2,1,1.2,False); fallen(-4.5,-5.2,np.radians(ROT+20),6); fallen(5.5,2.5,np.radians(ROT+70),4)
    wall(circ(1.9,0,360,16),1,1.3,None,None,None,0,3); tree(.2,.3,10,'oak',(.5,-.3),4.6); [rubble(*q) for q in((-7,-4.5,3,2,22),(7,6,3,1,14))]
elif K=='라':    # 홀로 남은 성문: 높이가 다른 두 탑과 굽어 사라지는 담
    floor((np.abs(Uu)<3)&(np.abs(Vv)<8),-.1,TILE); wall(circ(3.6,0,360,36,-6.4,0),15,1.8,lambda s:.52+.5*bump(s,.55,.24),(7.6,1.3,6,9),[(1.2,2.2,3)],0,1); wall(circ(3.6,0,360,36,6.4,0),8,1.8,lambda s:.2+.75*bump(s,.45,.2),(7.6,1.3,4,6),None,0,2)
    arch((-3.6,0),(3.6,0),5,4,.70,3.2,False); wall([(-9.8,0),(-14,1.5),(-18,5),(-20,9)],7,1.8,lambda s:.95*(1-s)**1.1+.12,None,None,5,3); wall([(9.8,0),(13,-1),(17,-4)],4,1.8,lambda s:.8*(1-s)+.1,None,None,0,4)
    [rubble(*q) for q in((2.5,2.5,4,3,55),(6,5,4,2,34),(-15,4.5,3,2,22),(12,1.5,3,1,14))]; tree(8.5,7.5,7,'oak',(.6,.4),3.2)
elif K=='마':    # 농가 터: 어긋난 두 방, 굴뚝만 남음
    floor((np.abs(Uu+3)<5)&(np.abs(Vv)<3.5)|(np.abs(Uu-6)<3)&(np.abs(Vv-3)<3),.0,['cobblestone','andesite','gravel','coarse_dirt','mossy_cobblestone'])
    wall([(-8.5,-4),(2.5,-4)],5,1.4,lambda s:.3+.7*bump(s,.2,.25),(4.4,1.8,2,4),None,0,1); wall([(-8.5,-4),(-8.5,4.2)],7,1.4,lambda s:.35+.65*bump(s,.35,.28),None,None,0,2); wall([(-8.5,4.2),(2.8,4)],4,1.4,lambda s:.55-.35*s,None,[(6,2.4,4)],0,3); wall([(2.5,-4),(2.5,4)],3,1.4,lambda s:.6-.3*s,None,[(4,2.2,3)],0,4)
    wall([(2.8,.4),(9.5,.8),(9.2,6.8),(3,6.4)],3,1.4,lambda s:.25+.7*bump(s,.55,.2),None,None,0,5)
    for a in range(-1,2):         # 굴뚝
        for c in range(-1,2):
            x,z=W(-8.6+a*.95,-.4+c*.95); [st(x,y,z,R.choice(['cobblestone','mossy_cobblestone','bricks','cobblestone'])) for y in range(F0-2,F0+(9 if abs(a)+abs(c)<2 else 4+a+c)) if not(a==1 and c==0 and F0<y<F0+3)]
    for k,(u,v,ang) in enumerate(((-6,-2,20),(-2,1,-35),(0,-2.5,80))):
        for t in range(6): x,z=np.array(W(u,v))+np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))])*t; i,j=int(round(z))-Z0,int(round(x))-X0; st(x,G[i,j]+1+(t//3 if k==1 else 0),z,'stripped_dark_oak_log' if k%2 else 'dark_oak_log',axis='x' if abs(np.cos(np.radians(ang)))>.7 else 'z')
    wall([(9.5,9),(4,12),(-3,12.5),(-9,10.5),(-13,6)],1,1.2,lambda s:1. if (s*9)%1>.18 else 0.,None,None,0,6); [rubble(*q) for q in((-3,-5.6,3,1,16),(4,-3,3,2,24),(9.5,3.5,2.6,1,14))]; tree(-14,-2,6,'oak',(-.4,.5),3.)
else:            # 대상 쉼터: 휘어 늘어선 아치와 반쯤 남은 둥근 감실
    floor((rin<10)&(Vv>-4),.25,['smooth_sandstone','mud_bricks','cut_sandstone','packed_mud','sand']); ar=[(-13,1.5),(-7.6,-1.6),(-1.8,-2.8),(4.2,-1.8),(9.6,1.2)]
    for k in range(4): arch(ar[k],ar[k+1],[4,5,5,4][k],2,[1,1,.55,1][k],1.7)
    wall(circ(4.6,150,392,26,13.5,5.5),7,1.7,lambda s:.25+.8*bump(s,.45,.26),(6.5,1.5,3,5),None,0,1); wall([(-13,1.5),(-15.5,6),(-15,10)],4,1.6,lambda s:.9-.75*s,None,None,0,2)
    column(-6,5,3); column(0,4.2,1); column(5.6,6,4); fallen(-3,6.5,np.radians(ROT-20),5); [rubble(*q) for q in((1.5,-1,3.2,2,34),(10,9,3,2,22),(-14,8,3,1,12))]
    for i,j in np.argwhere((np.hypot(Uu+8,Vv+4.4)<4.4)|(np.hypot(Uu-6,Vv+5)<3.6)):         # 바람에 쌓인 모래
        e=min(np.hypot(Uu[i,j]+8,Vv[i,j]+4.4)/4.4,np.hypot(Uu[i,j]-6,Vv[i,j]+5)/3.6); k=int(2.6*(1-e)+.4)
        for y in range(G[i,j]+1,G[i,j]+1+k): 
            if V[y-Y0,i,j]==AIR or T['plant'][V[y-Y0,i,j]]: st(j+X0,y,i+Z0,'red_sand' if nA[i,j]>.6 else 'sand')
# ── 3) 끝손질: 벽 위 들쭉날쭉, 덩굴·이끼·풀
new=(V!=base)&~T['air'][V]; so=lambda y,i,j: not(T['air'][V[y,i,j]] or T['plant'][V[y,i,j]])
for (x,z),y in list(TOPS.items()):
    i,j=z-Z0,x-X0
    if 0<=i<Z and 0<=j<X and y+1-Y0<H and so(y-Y0,i,j) and V[y+1-Y0,i,j]==AIR:
        r=R.random()
        if r<.22: st(x,y+1,z,SL+'_slab')
        elif r<.30 and SL!='mud_brick': st(x,y+1,z,'moss_carpet')
        elif r<.36: st(x,y+1,z,SL+'_wall')
wl_=np.argwhere(new&np.isin(names(V),LO+HI))
if SL!='mud_brick':
    for y,i,j in wl_[rg.random(len(wl_))<.05]:
        for (a,c,f) in((0,1,'west'),(0,-1,'east'),(1,0,'north'),(-1,0,'south')):
            if 0<=i+a<Z and 0<=j+c<X and V[y,i+a,j+c]==AIR and R.random()<.5:
                for k in range(R.randint(1,4)):
                    if y-k>0 and V[y-k,i+a,j+c]==AIR and so(y-k,i,j): V[y-k,i+a,j+c]=B.id('vine',east=str(f=='east').lower(),west=str(f=='west').lower(),north=str(f=='north').lower(),south=str(f=='south').lower(),up='false')
                break
nw=ND.binary_dilation(new.any(0),iterations=3)
for i,j in np.argwhere(nw):
    c=V[:,i,j]; y=G[i,j]-Y0
    if nx(c[y])=='grass_block' and c[y+1]==AIR and R.random()<.2: c[y+1]=B.id(R.choice(['short_grass','fern','short_grass','moss_carpet','azalea' if R.random()<.15 else 'fern']))
V[:]=orphan(V,A); ch=V!=A; print('이음',connect(V,ch),'받침',support(V,ch)); s26=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,k=ND.label(s26,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); mb=sz[1:].argmax()+1; fl=s26&(lb!=mb)&ND.binary_dilation(ch); print('뜬 칸',int(fl.sum())); V[fl&ch]=AIR
print('물 바뀜',int((T['fluid'][A]&ch).sum()),'나무 바뀜',int((T['tree'][A]&ch).sum())); lst(f'합_폐허_{K}',A,V,O)
d=30 if K in '가라바' else 24; f=lambda a,r,h_:(CX+r*np.cos(np.radians(a)),max(F0+h_,G[int(np.clip(CZ+r*np.sin(np.radians(a))-Z0,0,Z-1)),int(np.clip(CX+r*np.cos(np.radians(a))-X0,0,X-1))]+2.7),CZ+r*np.sin(np.radians(a)))
t=(CX,F0+4,CZ); eyes(V,O,[(f'{K} · 눈높이',f(ROT+60,d,2.7),t,75),(f'{K} · 반대쪽',f(ROT+235,d,2.7),t,75),(f'{K} · 위에서',f(ROT+100,d+4,24),(CX,F0+1,CZ),70),(f'{K} · 안에서',f(ROT+10,6,2.7),(CX-9*c_,F0+4,CZ-9*s_),85)],f'_폐허새_{K}.png')
