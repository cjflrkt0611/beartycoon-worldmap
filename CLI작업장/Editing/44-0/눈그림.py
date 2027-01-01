"""눈높이 그림: 풀·꽃은 엇갈린 판으로, 잔디 옆면은 게임처럼(28-0 그림도구 위에). 그림(V,O,눈,볼곳,화각,바이옴)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../28-0',H+'/../39-0',H+'/../37-1']; sys.argv=sys.argv[:1]+sys.argv[1:]
import numpy as np; import 그림도구 as GD; from 그림도구 import io,Image,ND; import zipfile,glob
J=next(p for p in sorted(glob.glob(os.path.expanduser('~/AppData/Roaming/.minecraft/versions/26.2*/*.jar')))+sorted(glob.glob(os.path.expanduser('~/AppData/Roaming/.minecraft/versions/1.21*/*.jar')))[::-1]); ZF=zipfile.ZipFile(J); _c={}
def rgba(n):
    if n not in _c:
        try: _c[n]=np.array(Image.open(ZF.open(f'assets/minecraft/textures/block/{n}.png')).convert('RGBA'))[:16,:16].astype(np.float32)
        except KeyError: _c[n]=None
    return _c[n]
색=dict(desert=('bfb755', 'aea42a'),savanna=('bfb755', 'aea42a'),badlands=('90814d', '9e814d'),wooded_badlands=('90814d', '9e814d'),swamp=('6a7039', '6a7039'),snowy_plains=('80b497', '60a17b'),snowy_taiga=('80b497', '60a17b'),snowy_slopes=('80b497', '60a17b'),frozen_peaks=('80b497', '60a17b'),taiga=('86b783', '68a464'),dark_forest=('507a32', '59ae30'),flower_forest=('79c05a', '59ae30'),stony_peaks=('9abe4b', '82ac1e'),sparse_jungle=('64c73f', '3eb80f'),cherry_grove=('b6db61', 'b6db61'),beach=('91bd59', '77ab2f'),amber=('ac9957','e8ae43'),copper=('a48a4c','c15d32'),maple=('a68d54','de792c'),old_lakebed=('bc9c55','ce9148'),olive=('95975a','9b993d'),russet=('8d844d','a54836'),pale_garden=('778272','878d76'),windswept_hills=('8ab689','6da36b'),plains=('91bd59','77ab2f'),forest=('79c05a','59ae30'),sunflower_plains=('91bd59','77ab2f'),meadow=('83bb6d','63a948')); hx=lambda c:np.array([int(c[k:k+2],16) for k in(0,2,4)],np.float32)/255
바=['plains']; 옛=GD.alb; 물든=('oak_leaves','jungle_leaves','acacia_leaves','dark_oak_leaves','mangrove_leaves','vine'); 풀=('short_grass','tall_grass','fern','large_fern','bush')
def 바이옴판(O,n):
    """칸마다 바이옴 이름 [z,x] (35-0 판독). O=(x0,y0,z0), n=(높이,z,x)"""
    f=H+'/본/_바이옴칸.npy'
    if not os.path.exists(f): d=np.load(H+'/../35-0/판독_전체_20261229.npz',allow_pickle=True); np.save(f,d['biome'].astype(np.uint8)); np.save(H+'/본/_바이옴이름.npy',np.array([str(q) for q in d['biomes']]))
    return np.load(H+'/본/_바이옴이름.npy')[np.load(f,mmap_mode='r')[O[2]:O[2]+n[1],O[0]:O[0]+n[2]]]
def alb(nm,top):
    if '@' in nm: nm,바[0]=nm.split('@')
    g,l=map(hx,색.get(바[0],색['plains']))
    if nm.endswith('|'): return np.rot90(옛(nm[:-1],False)).copy()
    if nm=='grass_block':
        if top: return rgba('grass_block_top')[...,:3]*g
        b=rgba('grass_block_side')[...,:3]; o=rgba('grass_block_side_overlay'); a=o[...,3:]/255; return b*(1-a)+o[...,:3]*g*a
    if nm.endswith('_leaves') and rgba(nm) is not None:
        t=rgba(nm); c=t[...,:3]*(l if nm in 물든 else hx('619961') if nm=='spruce_leaves' else hx('80a755') if nm=='birch_leaves' else 1); a=t[...,3:]/255; return c*a+c[t[...,3]>0].mean(0)*.42*(1-a)
    if nm in('snow','snow_block','powder_snow'): return 옛(nm,top)*np.array([.80,.84,.90],np.float32)   # 하얗게 날아가지 않게
    return 옛(nm,top)
GD.alb=alb
def 잎판(nm,key):
    """풀·꽃 질감 이름과 물들임"""
    up='half=upper' in key; g=hx(색.get(바[0],색['plains'])[0])
    if nm in('tall_grass','large_fern','rose_bush','peony','lilac'): t=rgba(nm+('_top' if up else '_bottom'))
    elif nm=='sunflower': t=rgba('sunflower_top' if up else 'sunflower_bottom')
    elif nm=='wheat': t=rgba('wheat_stage7')
    elif nm=='firefly_bush': t=rgba('firefly_bush')
    elif nm=='sweet_berry_bush': t=rgba('sweet_berry_bush_stage3')
    else: t=rgba(nm)
    if t is None: return None
    t=t.copy(); 
    if nm in 풀: t[...,:3]*=g
    return t
def 가는것(V,얇,e,f,r,u,t,R,Z,im,s,S,WW,HH,far):
    """울타리·돌난간·사슬을 가는 기둥과 가로대로(깊이 견줌)"""
    C=np.argwhere(얇[V])
    if not len(C): return
    d=C[:,[2,0,1]]+.5-e; D=np.linalg.norm(d,axis=1); C=C[(D<far)&(d@f>.2)]
    if not len(C): return
    sh=np.isfinite(s.march(C[:,[2,0,1]]+np.array([.5,.9,.5]),np.repeat(S[None],len(C),0),120.)[0])
    for (y,zz,x),sd in zip(C,sh):
        n=io.REG.names[V[y,zz,x]]; k=io.REG.keys[V[y,zz,x]]; F=n.endswith('_fence'); W=n.endswith('_wall'); w=.125 if F else .25 if W else .06; B=[(.5-w,0,.5-w,.5+w,1,.5+w)]; 팔=dict(east=(.5,1,.5,.5),west=(0,.5,.5,.5),south=(.5,.5,.5,1),north=(.5,.5,0,.5))
        if W and 'up=false' in k: B=[]
        if n=='snow': B=[(0,0,0,1,int(k.split('layers=')[1][0])/8 if 'layers=' in k else .125,1)]
        for q,(a0,a1,c0,c1) in 팔.items():
            if f'{q}=true' in k or f'{q}=low' in k or f'{q}=tall' in k:
                v=.0625 if F else .1875
                for lo,hi in (((.375,.5625),(.75,.9375)) if F else ((0,.875),)): B.append((a0-(v if a0==a1 else 0),lo,c0-(v if c0==c1 else 0),a1+(v if a0==a1 else 0),hi,c1+(v if c0==c1 else 0)))
        tx=옛(n.replace('_fence','_planks').replace('_wall','s') if F or W else 'stone',False); tx=옛(n.replace('_brick_wall','_bricks').replace('cobblestone_wall','cobblestone'),False) if W else tx; tx=tx[...,:3]/255
        if n=='snow': tx=alb('snow',True)[...,:3]/255
        for b in B:
            lo=np.array([x+b[0],y+b[1],zz+b[2]])-e; hi=np.array([x+b[3],y+b[4],zz+b[5]])-e; cs=np.array([[(lo,hi)[i][0],(lo,hi)[j][1],(lo,hi)[m][2]] for i in(0,1) for j in(0,1) for m in(0,1)]); q=cs@f
            if q.min()<.1: continue
            sx=(cs@r/q/t+1)/2*WW; sy=(1-cs@u/q/t*WW/HH)/2*HH; x0,x1=max(int(sx.min())-1,0),min(int(sx.max())+2,WW); y0,y1=max(int(sy.min())-1,0),min(int(sy.max())+2,HH)
            if x0>=x1 or y0>=y1: continue
            rr=R[y0:y1,x0:x1]; iv=1/np.where(abs(rr)<1e-7,1e-7,rr); A=lo*iv; G=hi*iv; mn=np.minimum(A,G); T=mn.max(-1); T2=np.maximum(A,G).min(-1); ax=mn.argmax(-1); ok=(T<T2)&(T>.1)&(T<Z[y0:y1,x0:x1])
            if not ok.any(): continue
            P=rr[ok]*T[ok][:,None]+e; a=ax[ok]; pf=P-np.floor(P); uu=np.where(a==0,pf[:,2],pf[:,0]); vv=np.where(a==1,pf[:,2],1-pf[:,1]); N=-np.sign(rr[ok][np.arange(len(a)),a])*S[a]; li=.5+(0 if sd else .75*np.clip(N,0,1))+.1*(a==1); c=(tx[(vv*16).astype(int).clip(0,15),(uu*16).astype(int).clip(0,15)]**2*li[:,None]*1.15).clip(0,1)**.5*255
            Z[y0:y1,x0:x1][ok]=T[ok]; im[y0:y1,x0:x1][ok]=c
def 몸그림(Bs,O,e,R,Z,im,sun):
    """돌려 놓은 상자(곰·소품)를 깊이 견줘 그림. 상자 자리는 세계 좌표"""
    H_,W_=Z.shape; d=R.reshape(-1,3); z=Z.reshape(-1); I=im.reshape(-1,3); S=np.array(sun,float); S/=np.linalg.norm(S); FA=(('front',2,1),('back',2,-1),('right',0,1),('left',0,-1),('top',1,1),('bot',1,-1))
    import 사람그림 as SG; FA=SG.FA
    for b in Bs:
        T_=b['t']-np.array(O,float); c=T_+b['R']@((b['lo']+b['hi'])/2)-e; rad=np.linalg.norm(b['hi']-b['lo'])/2; L=np.linalg.norm(c); q=np.nonzero(d@(c/L)>np.cos(np.arcsin(min(1,rad/L))+.002))[0] if L>rad else np.arange(len(d))
        if not len(q): continue
        o=b['R'].T@(e-T_); dl=d[q]@b['R']; dl=np.where(abs(dl)<1e-9,1e-9,dl); t0=(b['lo']-o)/dl; t1=(b['hi']-o)/dl; n_=np.minimum(t0,t1); x_=np.maximum(t0,t1); a0=n_.max(1); a1=x_.min(1); ok=a1>np.maximum(a0,0)
        for tt,ax,ent in ((a1,x_.argmin(1),0),(a0,n_.argmax(1),1)):
            uu=(o+dl*tt[:,None]-b['lo'])/(b['hi']-b['lo'])
            for nm,axn,sg in FA:
                if nm not in b['F']: continue
                k=ok&(ax==axn)&(((dl[:,axn]<0)==(sg>0))==bool(ent))&(tt>0)&(tt<z[q]+1e-4)
                if not k.any(): continue
                T=b['F'][nm]; a,c2,g=uu[k,0],uu[k,1],uu[k,2]; U,Vv={'front':(a,1-c2),'back':(1-a,1-c2),'right':(g,1-c2),'left':(1-g,1-c2),'top':(a,g),'bot':(a,g)}[nm]
                tx=T[np.clip((Vv*T.shape[0]).astype(int),0,T.shape[0]-1),np.clip((U*T.shape[1]).astype(int),0,T.shape[1]-1)]; al=tx[:,3]>25; N=b['R'][:,axn]*sg; sh=.66+.12*N[1]+.40*max(0,N@S); i=q[k][al]; I[i]=np.clip(tx[al,:3]*sh,0,255); z[i]=tt[k][al]
def 그림(V,O,eye,look,fov=70,size=(960,600),ss=2,bio='plains',far=72,sun=(.5,.62,.6),sc=None,몸=()):
    GD.io=type('q',(),{'REG':type('r',(),{'names':[(n+'|') if n.endswith(('_log','_wood')) and ('axis=x' in q or 'axis=z' in q) else n for n,q in zip(io.REG.names,io.REG.keys)],'keys':io.REG.keys,'get':io.REG.get})}); 판=None if isinstance(bio,str) else bio; 바[0]=bio if 판 is None else 'plains'; 얇=np.array([n.endswith(('_fence','_wall')) or n in('iron_chain','snow') for n in io.REG.names]); V0=V; 밀=np.array([n=='wheat' for n in io.REG.names]); V1=V; V=np.where(얇[V]|밀[V],GD.AIR,V); s=sc or GD.Sc(V,tuple(O)); 
    if 판 is not None:
        nm0=list(GD.io.REG.names)+['?']*3; UB=sorted(set(판.ravel())); 지=np.isin(np.array([q.split('|')[0] for q in nm0]),('grass_block',)+물든); bi=np.searchsorted(UB,판)[None]; GD.io.REG.names=nm0+[q+'@'+b for b in UB for q in nm0]; s.V=np.where(지[V],(bi+1)*len(nm0)+V,V)
    im=np.asarray(GD.pic(s,eye,look,fov,size=(size[0]*ss,size[1]*ss),ss=1,sun=sun)).astype(np.float32); WW,HH=size[0]*ss,size[1]*ss
    V=np.where(밀[V1],V1,V)
    o0=-np.array(O,float)+[.5,0,.5]; e=np.array(eye,float)+o0; f=np.array(look,float)+o0-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov/2)); S=np.array(sun,float); S/=np.linalg.norm(S)
    names=np.array(io.REG.names).astype(str); ui=np.unique(V); P={i:잎판(names[i],io.REG.keys[i]) for i in ui if (GD.TT['plant'][i] if hasattr(GD,'TT') else True) and names[i] not in('vine','moss_carpet','pale_moss_carpet','leaf_litter','wildflowers','pink_petals') and not names[i].endswith(('_leaves','_log','_planks'))} if 1 else {}
    from 공용 import TT
    P={i:잎판(names[i],io.REG.keys[i]) for i in ui if (TT['plant'][i] or 밀[i]) and names[i] not in('vine','moss_carpet','pale_moss_carpet','leaf_litter','wildflowers','pink_petals','glow_lichen','lily_pad','seagrass','tall_seagrass')}; P={i:v for i,v in P.items() if v is not None}
    Flat={i:hx({'lily_pad':'3f8a2c','leaf_litter':'8a5a30','wildflowers':'f0dc6a','pink_petals':'f2b6d6'}[names[i]]) for i in ui if names[i] in('leaf_litter','wildflowers','pink_petals','lily_pad')}
    C=np.argwhere(np.isin(V,list(P)+list(Flat))); c=C[:,[2,0,1]]+.5; d=c-e; D=np.linalg.norm(d,axis=1); z=d@f; k=(D<far)&(z>.3); k&=(abs(d@r)<z*t+1.5)&(abs(d@u)<z*t*HH/WW+1.5); C=C[k]; D=D[k]; o=D.argsort()[::-1]; C=C[o]; D=D[o]
    # 단단한 것 깊이
    px=(np.arange(WW)+.5)/WW*2-1; py=1-(np.arange(HH)+.5)/HH*2; R=f+px[None,:,None]*t*r+py[:,None,None]*t*HH/WW*u; Rn=np.linalg.norm(R,axis=2); R=(R/Rn[...,None]).reshape(-1,3); Z=np.empty(len(R),np.float32)
    for q in range(0,len(R),400000): Z[q:q+400000]=s.march(np.repeat(e[None],len(R[q:q+400000]),0),R[q:q+400000],far+2.)[0]
    Z=Z.reshape(HH,WW); R=R.reshape(HH,WW,3); 가는것(V0,얇,e,f,r,u,t,R,Z,im,s,S,WW,HH,far)
    if 몸: 몸그림(몸,O,e,R,Z,im,sun)
    PB={}
    def 칸판(i,zz,x):
        b=str(판[zz,x])
        if (i,b) not in PB: 바[0]=b; PB[i,b]=잎판(names[i],io.REG.keys[i])
        return PB[i,b]
    rng=np.random.default_rng(5); sh=np.isfinite(s.march(C[:,[2,0,1]]+np.array([.5,.9,.5]),np.repeat(S[None],len(C),0),120.)[0]) if len(C) else []
    for (y,zz,x),dd,sd in zip(C,D,sh):
        i=V[y,zz,x]; li=.62 if sd else 1.12; fl=i in Flat; n=names[i]; off=(np.array([((x*73856093)^(zz*19349663))%97/97-.5,((x*83492791)^(zz*29986577))%89/89-.5])*.5 if n in('short_grass','tall_grass','fern','large_fern') else (0,0)) if not fl else (0,0)
        cs=np.array([[x+a,y+b,zz+g] for a in(0,1) for b in(0,1) for g in(0,1)],float)-e; q=cs@f
        if q.min()<.15: continue
        sx=(cs@r/q/t+1)/2*WW; sy=(1-cs@u/q/t*WW/HH)/2*HH; x0,x1=max(int(sx.min())-4,0),min(int(sx.max())+5,WW); y0,y1=max(int(sy.min())-4,0),min(int(sy.max())+5,HH)
        if x0>=x1 or y0>=y1: continue
        rr=R[y0:y1,x0:x1]; zb=Z[y0:y1,x0:x1]; cx,cz=x+.5+off[0]-e[0],zz+.5+off[1]-e[2]
        if fl:
            T=(y+.03-e[1])/np.where(abs(rr[...,1])<1e-6,1e-6,rr[...,1]); X=rr[...,0]*T+e[0]-x; W=rr[...,2]*T+e[2]-zz; ok=(T>0)&(T<zb+.12)&(X>=0)&(X<1)&(W>=0)&(W<1); ok&=((np.floor(X*8).astype(int)*5+np.floor(W*8).astype(int)*3+x+zz*3)%7<(9 if n=='lily_pad' else 4 if n=='leaf_litter' else 3)); im[y0:y1,x0:x1][ok]=np.clip((Flat[i]*li*.82),0,1)*255; continue
        tx=P[i] if 판 is None else 칸판(i,zz,x)
        for sg in(1,-1):   # 두 판: (X)=sg*(Z)
            den=rr[...,0]-sg*rr[...,2]; T=(cx-sg*cz)/np.where(abs(den)<1e-6,1e-6,den); X=rr[...,0]*T-cx; Y=rr[...,1]*T+e[1]-y; ok=(T>.1)&(T<zb)&(abs(X)<.45)&(Y>=0)&(Y<1)
            if not ok.any(): continue
            uu=((X[ok]/.9+.5)*16).astype(int).clip(0,15); vv=((1-Y[ok])*16).astype(int).clip(0,15); q4=tx[vv,uu]; a=q4[:,3]>100; J=np.argwhere(ok)[a]; fg=np.clip(dd/far-.75,0,1)*2; col=((q4[a,:3]/255)**2*li*1.12).clip(0,1)**.5*255; B=im[y0:y1,x0:x1]; B[J[:,0],J[:,1]]=col*(1-fg)+B[J[:,0],J[:,1]]*fg
    im=im.reshape(size[1],ss,size[0],ss,3).mean((1,3)); return Image.fromarray(im.clip(0,255).astype(np.uint8))
