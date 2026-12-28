"""29-6 고침2 ④: 마른 강 폭·끝, 날 선 모래언덕 몇, 구덩이 금. 땅고침.py <강|언덕|금>"""
from 공용 import *; from scipy.interpolate import CubicSpline; w_=sys.argv[1]; r=np.random.default_rng(2966); t0=time.time()
def nsf(Z,X,s): a=ND.gaussian_filter(r.standard_normal((Z,X)).astype(np.float32),s,mode='wrap'); return a/a.std()
def names(): return np.array(io.REG.names+['?']).astype(str)
def tops(V,skip): s=~np.isin(names(),skip)[V]; return np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),0)
PLA=['air','short_dry_grass','tall_dry_grass','dead_bush']
if w_=='강':
    b=(4690,5100,2850,3070,-30,24); V=C.load_box(AR,*b); O=(b[0],b[4],b[2]); W=V.copy(); H,Z,X=V.shape; B=Bd(V[:1,:1,:1],O); I=B.id; c,q0,a=rdl('합_사막.npz'); m=inb(c,b); c,q0,a=c[m]-[O[0],O[1],O[2]],q0[m],a[m]; N=names(); cz=((a==AIR)&(N[q0]=='sand'))|(np.isin(N[a],['terracotta','packed_mud','coarse_dirt','gravel'])&np.isin(N[q0],['sand','sandstone'])); old=np.zeros((Z,X),bool); old[c[cz][:,2],c[cz][:,0]]=1; l,k=ND.label(ND.binary_dilation(old,iterations=2)); big=np.bincount(l.ravel())[1:].argmax()+1; old&=l==big
    m=old[c[:,2],c[:,0]]; V[c[m][:,1],c[m][:,2],c[m][:,0]]=q0[m]; print('되돌린 열',int(old.sum())); h=tops(V,PLA)
    pts=np.array([(4726,2884),(4752,2925),(4790,2972),(4868,2958),(4945,3008),(5000,2990),(5046,3022),(5072,3020)],float); q=CubicSpline(np.arange(8),pts)(np.linspace(0,7,2400)); S=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; wo=ND.gaussian_filter1d(r.standard_normal(2400),130); wo/=np.abs(wo).max(); from scipy.spatial import cKDTree; zz,xx=np.mgrid[0:Z,0:X]; D,ix=cKDTree(q-[O[0],O[2]]).query(np.stack([xx,zz],-1).reshape(-1,2)); D=D.reshape(Z,X); s=S[ix].reshape(Z,X); L_=S[-1]
    kn=np.linspace(0,L_,11); wk=CubicSpline(kn,[2.5,4,11,5,14,6,9,3.6,12,5,2.5])(s); n1=nsf(Z,X,5); n2=nsf(Z,X,2.4); hw=np.clip(wk,2.5,15)+1.7*n1; ed=np.clip(np.minimum(s/42,(L_-s)/55),0,1); bar=np.isin(names(),['acacia_log','stripped_acacia_log','cut_sandstone'])[V].any(0); bad=ND.binary_dilation(bar,iterations=3); art=np.load('../29-0/지도_사막.npz'); mo=art['o']; bad|=ND.binary_dilation(art['art'][O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]>0,iterations=4)
    N=names(); sand=N[np.take_along_axis(V,h[None],0)[0]]=='sand'; riv=(D<hw)&sand&~bad; dep=np.clip((hw-D)/2.6,0,3)*np.clip(ed*1.15+.05,0,1)*(1-.4*np.clip((n1-.6)/1.2,0,1)); d=np.rint(dep).astype(int)*riv
    for _ in range(3): d=np.where(riv,np.minimum(d,ND.maximum_filter(np.where(riv,0,0),3)+np.rint(ND.distance_transform_edt(riv)).astype(int)),0)
    mix=np.clip(D/np.maximum(hw,1),0,1)**2*.75+(1-ed)*.8+.18*n2; cn=0
    for i,j in np.argwhere(riv):
        k=h[i,j]; e=d[i,j]; V[k-e+1:k+3,i,j]=AIR; 
        if mix[i,j]>.78: v='sand' if e==0 or V[k-e-1,i,j]!=AIR else 'sandstone'
        else: v='packed_mud' if n1[i,j]>.75 else 'smooth_sandstone' if n1[i,j]>-.1 else 'gravel' if n2[i,j]>.7 else 'sandstone' if n1[i,j]>-1.2 else 'coarse_dirt'
        V[k-e,i,j]=I(v); cn+=1
        if N[V[k-e-1,i,j]]=='sand' and v!='sand': V[k-e-1,i,j]=I('sandstone')
    bk=(D<hw+6)&~riv&sand&~bad&(n1>.0)&(r.random((Z,X))<.22)
    for i,j in np.argwhere(bk):
        if V[h[i,j]+1,i,j]==AIR: V[h[i,j]+1,i,j]=I('short_dry_grass' if r.random()<.8 else 'dead_bush')
    ww=[2*np.sum((riv)[max(0,int(p[1]-O[2])-25):int(p[1]-O[2])+26,int(p[0]-O[0])])/2 for p in q[200:2200:60]]; print('강 칸',cn,'남북으로 잰 폭',np.percentile(ww,[0,10,50,90,100]))
elif w_=='언덕':
    b=(4300,5600,2900,4070,-24,46); V=C.load_box(AR,*b); O=(b[0],b[4],b[2]); W=V.copy(); H,Z,X=V.shape; B=Bd(V[:1,:1,:1],O); I=B.id; N=names(); h=tops(V,PLA); zz,xx=np.mgrid[0:Z,0:X]; XX,ZZ=xx+O[0],zz+O[2]; topn=np.take_along_axis(V,h[None],0)[0]; sand=(N[topn]=='sand')&(h+O[1]<14); M=np.load('../29-0/지도_사막.npz'); mo=M['o']; art=M['art'][O[2]-mo[1]:O[2]-mo[1]+Z,O[0]-mo[0]:O[0]-mo[0]+X]>0; cs=np.isin(N,['cactus','cut_sandstone','smooth_sandstone','chiseled_sandstone','packed_mud','gravel','acacia_log','stripped_acacia_log'])[V].any(0)|np.char.endswith(N,'terracotta')[topn]
    bad=ND.binary_dilation(art,iterations=5)|ND.binary_dilation(cs&sand,iterations=2)|~sand; free=ND.distance_transform_edt(~bad); wd=np.radians(35); wob=nsf(Z,X,9); P=[]; dn_=np.zeros((Z,X),np.float32); cl=ND.distance_transform_edt(~(ND.binary_dilation(art,iterations=3)|(~sand)))
    for cx,cz in((4640,3560),(5310,3700),(5200,3420),(4800,3900),(4900,3100),(4470,3400)):
        e=np.where((cl>62),-np.hypot(XX-cx,ZZ-cz),-1e9); i,j=np.unravel_index(e.argmax(),e.shape); 
        if e[i,j]<-150: print('자리 없음',cx,cz); continue
        for g in range(2 if len(P)%2==0 else 1):
            px,pz=XX[i,j]+g*46,ZZ[i,j]+g*30; Lg=float(r.uniform(40,54))*(1-.35*g); ht=Lg*.33; a=r.normal(0,.12); u=(XX-px)*np.cos(wd+a)+(ZZ-pz)*np.sin(wd+a); v=-(XX-px)*np.sin(wd+a)+(ZZ-pz)*np.cos(wd+a); cc=u-(v*v)/(Lg*1.5)+wob*Lg*.05; ww=np.clip(1-(v/(Lg*.95))**2,0,1); up=np.clip((cc+Lg*1.35)/(Lg*1.35),0,1); dw=np.clip(1-cc/(Lg*.36),0,1); dn_=np.maximum(dn_,ht*ww**1.1*np.where(cc<0,up**1.5,dw))
        P.append((int(XX[i,j]),int(ZZ[i,j])))
    dn_*=np.clip((free-1)/14,0,1); hb=ND.gaussian_filter(h.astype(float),6); nh=np.maximum(h,np.where(dn_>.8,np.rint(hb+dn_),h)).astype(int); cr=ND.generate_binary_structure(2,1); up=(nh>h)&~bad; nh=np.where(up,nh,h)
    for _ in range(24): nh=np.where(up,np.maximum(h,np.minimum(nh,ND.minimum_filter(nh,footprint=cr)+1)),nh)
    up=nh>h; SD,SS=I('sand'),I('sandstone')
    for i,j in np.argwhere(up):
        a,e=h[i,j],nh[i,j]; V[a+1:e+1,i,j]=SD; 
        if e-a>4: V[a+1:e-3,i,j]=SS
        if N[V[e+1,i,j]] in PLA: V[e+1:e+3,i,j]=AIR
    print('언덕 자리',P,'돋운 열',int(up.sum()),'가장 많이',int((nh-h).max()),'꼭대기 y',int(nh[up].max()+O[1]))
else:
    b=(2820,2930,1560,1660,-64,20); V=C.load_box(AR,*b); O=(b[0],b[4],b[2]); W=V.copy(); H,Z,X=V.shape; B=Bd(V[:1,:1,:1],O); I=B.id; c,q0,a=rdl('합_황혼.npz'); N=names(); m=inb(c,b)&np.isin(N[a],['obsidian','crying_obsidian']); c,q0=c[m]-[O[0],O[1],O[2]],q0[m]; M2=np.zeros((Z,X),bool); M2[c[:,2],c[:,0]]=1; thick=ND.binary_dilation(ND.binary_opening(M2,np.ones((3,3))),iterations=2); zz,xx=np.mgrid[0:Z,0:X]; far=np.hypot(xx+O[0]-2879,zz+O[2]-1608)>6; m=(far&~thick)[c[:,2],c[:,0]]; V[c[m][:,1],c[m][:,2],c[m][:,0]]=q0[m]; print('지운 금',int(m.sum())); h=tops(V,['air','cave_air','water','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','short_dry_grass','dead_bush','oak_leaves','dark_oak_leaves','spruce_leaves','jungle_leaves','oak_wood','dark_oak_wood','spruce_wood','jungle_wood','oak_log'])
    done=0
    def crack(x,z,a,L_,dep=0):
        global done
        t=0; turn=0
        while t<L_:
            seg=int(r.integers(2,6)); a+=r.choice([-1,1])*r.uniform(.35,1.05) if turn else 0; turn=1
            for _ in range(seg):
                x+=np.cos(a); z+=np.sin(a); t+=1; i,j=int(z)-O[2],int(x)-O[0]
                if not(1<i<Z-2 and 1<j<X-2): return
                if r.random()<.16+.25*t/L_: continue
                k=h[i,j]
                if names()[V[k,i,j]] in('stone','grass_block','dirt','tuff','andesite','coarse_dirt','blackstone','deepslate','podzol'): V[k,i,j]=I('crying_obsidian' if r.random()<max(.08,.45-t/30) else 'obsidian' if t<L_*.6 else 'blackstone'); done+=1
                if V[k+1,i,j]!=AIR and names()[V[k+1,i,j]] in PLA+['short_grass','fern','bush','leaf_litter']: V[k+1,i,j]=AIR
            if dep<2 and r.random()<.33: crack(x,z,a+r.choice([-1,1])*r.uniform(.6,1.2),(L_-t)*r.uniform(.3,.6),dep+1)
    for a,L_ in((.3,14),(1.2,9),(1.9,19),(2.9,12),(3.7,22),(4.6,8),(5.0,15),(5.9,20)): crack(2879+4*np.cos(a),1608+4*np.sin(a),a+r.normal(0,.3),L_)
    print('새 금',done)
sd=np.isin(names(),['sand','red_sand','gravel'])[V]; u=np.zeros_like(sd); u[1:]=K.tabs()['pas'][V[:-1]]; m=sd&u&(V!=W); V[m]=I('sandstone'); 
S_=support(V,V!=W); d=diff(W,V,O); wrl(f'고침2_{w_}.npz',*d); print(w_,'바뀐 칸',len(d[0]),'모래 바꿈',int(m.sum()),'받침',S_,f'{time.time()-t0:.0f}s')
