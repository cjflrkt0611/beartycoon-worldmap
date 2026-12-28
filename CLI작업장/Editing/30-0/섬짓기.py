"""30-3 네 섬. 섬짓기.py <녹슨|물방울|베른|꽃바람>"""
from 짓기도구 import *
A=sys.argv[1]; BX={'녹슨':(2800,3350,4160,4710,-60,90),'물방울':(3430,4000,4150,4700,-60,70),'베른':(2820,3420,4820,5350,-60,100),'꽃바람':(3560,4120,4750,5350,-60,80)}
s=T_(BX[A]); s.PF='_섬_'; B=s.B; xx,zz,h=s.xx,s.zz,s.g.copy(); shp=h.shape; SEA=-18; sd={'녹슨':1,'물방울':2,'베른':3,'꽃바람':4}[A]*100; R=random.Random(sd); rg=np.random.default_rng(sd); no=lambda k,i:ndnoise(shp,k,sd+i); G=ndi.gaussian_filter; ed=ndi.distance_transform_edt; I_=lambda k:int(ids(['minecraft:'+k])[0]); top=s.NM[s.V[h-B[4],np.arange(shp[0])[:,None],np.arange(shp[1])]]
land0=ndi.binary_opening(h>SEA,iterations=2); lb,k=ndi.label(land0); sz=np.bincount(lb.ravel()); sz[0]=0; I=lb==sz.argmax(); FI=ndi.binary_fill_holes(I|(ndi.binary_closing(np.pad(I,40),iterations=22)[40:-40,40:-40] if A=='물방울' else I)); _r=ndi.binary_dilation(I,iterations=4)&(h==SEA)&(s.w<-900); I|=_r; FI|=_r; da=ed(~s.art); wa=np.clip((da-5)/11,0,1); H=h.astype(float); d=ed(FI); o=ed(~FI); n=no(85,1)+no(30,2)*.35; n9=no(9,3); n5=no(5,4); n14=no(14,5); n40=no(40,6); surf={}; sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); sand=np.isin(top,['sand','sandstone','sandstone_stairs','sandstone_slab','white_terracotta'])
ROCK={'녹슨':(['brown_terracotta','terracotta','granite','brown_terracotta','packed_mud','terracotta','coarse_dirt'],3),'물방울':(['stone','andesite','stone','tuff','mossy_cobblestone','andesite'],4),'꽃바람':(['diorite','stone','calcite','andesite','diorite','stone'],3),'베른':(['red_terracotta','terracotta','orange_terracotta','red_terracotta','brown_terracotta','terracotta','white_terracotta','red_terracotta'],3)}[A]
RID=np.array([I_(k) for k in ROCK[0]]); wob=no(30,7)*2.2+no(8,8)*.7
def strata(y,z,x):
    q=(y+wob[z,x]+40)/ROCK[1]; r=rg.random(len(y)); return RID[(np.floor(q+(r-.5)*.35).astype(int))%len(RID)]
rock=np.zeros(shp,bool); newsand=np.zeros(shp,bool)
# ── 해안: 벼랑·만·모래톱·얕은 바다·바위섬 ──
if A!='베른':
    CV={'녹슨':[(2902,4392,34,24),(3246,4432,30,26),(3060,4622,30,20)],'물방울':[(3908,4345,24,34),(3790,4668,34,20)],'꽃바람':[(4046,4965,26,32),(3770,5272,34,24),(3618,4990,22,28)]}[A]
    for x,z,a,b in CV:   # 만
        q=np.hypot((xx-x)/a,(zz-z)/b)+n14*.10+n9*.05; t=sm((q-.55)/.75); w=np.where(da<9,0,np.clip((da-9)/8,0,1)); tgt=np.where(q<.55,-23+q*6,-19.5+t*3.2); H=np.where((q<1.3)&I,H*(1-w)+np.minimum(H,np.where(q<.9,tgt,tgt+(H-tgt)*sm((q-.9)/.4)))*w,H); newsand|=(q<1.12)&I&(w>.6)
    cv=np.ones(shp)*9
    for x,z,a,b in CV: cv=np.minimum(cv,np.hypot((xx-x)/a,(zz-z)/b))
    C_=FI&I&(cv>1.35); hc=np.clip((n-.0)*17+6,0,22)*np.clip((cv-1.35)/.35,0,1); hc=np.where(n>.0,hc,0)+np.where(n>.12,n9*1.6+n5*.7,0); t=np.where(d<24,1,1-sm((d-24)/26)); crest=SEA+4+hc; raise_=np.where(C_&(hc>1),np.maximum(crest-H,0)*t*wa,0); lip=np.clip(d/3.2,0,1)**.5; H=H+raise_*np.where(d<3.2,lip,1); rock=C_&(raise_>2.2)&(d<13)
    # 얕은 바다와 모래톱
    ap=np.clip(17-n*15+n40*5,8,52); ap=np.where(s.V.shape[0],ap,ap); sea_=~FI&(h<SEA); t=sm(o/ap); w2=np.clip((da-4)/8,0,1); tg=(-19.4-1.6*np.clip(o/ap,0,1))*(1-t)+H*t; H=np.where(sea_&(o<ap),np.maximum(H,H*(1-w2)+tg*w2),H); newsand|=sea_&(o<ap*.85)&(H>h+.5)
    os_=G(o,3); gz,gx=np.gradient(os_); cs=np.argwhere((o>0)&(o<1.6)&(n<.0)&(cv>2.1)&(da>18)&~((A=='물방울')&(zz<4300))&~((A=='꽃바람')&(xx<3720)&(zz>4960)&(zz<5110))); SP=[]
    for j in rg.permutation(len(cs)):   # 모래 곶: 한쪽 끝은 해안에 붙고 비스듬히 벌어짐
        z,x=cs[j]
        if any((z-a)**2+(x-b)**2<105**2 for a,b in SP): continue
        a=np.arctan2(gz[z,x],gx[z,x]); sg=R.choice((-1,1)); a+=sg*R.uniform(.55,.95); L_=R.randint(26,44); u,v=float(x),float(z); pts=[]; ok=True
        for i in range(L_):
            u+=np.cos(a); v+=np.sin(a); a+=sg*R.uniform(-.004,.022); iz,ix=int(v),int(u)
            if not(8<iz<shp[0]-8 and 8<ix<shp[1]-8) or da[iz,ix]<14 or (i>8 and o[iz,ix]<i*.35): ok=False; break
            pts.append((u,v,(5.2 if i<8 else 5.2*(1-i/L_)+1.5)))
        if not ok: continue
        SP.append((z,x)); m0=np.zeros(shp,bool)
        for i,(u,v,w) in enumerate(pts):
            z0,z1,x0,x1=int(v)-14,int(v)+15,int(u)-14,int(u)+15; z0,x0=max(z0,0),max(x0,0); q=np.hypot(xx[z0:z1,x0:x1]-B[0]-u,zz[z0:z1,x0:x1]-B[2]-v)+n9[z0:z1,x0:x1]*1.1; t_=np.where(q<w,-16.6-i/L_*1.0+n5[z0:z1,x0:x1]*.25,-17.6-(q-w)*.75); m=(t_>H[z0:z1,x0:x1])&~FI[z0:z1,x0:x1]&(da[z0:z1,x0:x1]>6)&(q<w+8); H[z0:z1,x0:x1]=np.where(m,t_,H[z0:z1,x0:x1]); m0[z0:z1,x0:x1]|=m
        newsand|=m0
        if len(SP)>=5: break
    print('모래 곶',[(int(b+B[0]),int(a+B[2])) for a,b in SP])
    # 모래사장 폭을 들쭉날쭉하게
    bw=np.clip(6+n14*4.5-n*5,1.2,17); beach=I&(da>3)&~rock&(cv>1.15); gs=beach&sand&(d>bw)&(H>SEA+1); ns_=beach&~sand&(d<bw)&(H<SEA+9)&np.isin(top,['grass_block','dirt','coarse_dirt']); newsand|=ns_; surf[I_('grass_block[snowy=false]')]=gs
    # 바위섬
    cand=np.argwhere(~FI&(o>13)&(o<62)&(n>.15)&(h<-20)&(da>22)); ST_=[]
    for j in rg.permutation(len(cand)):
        z,x=cand[j]; r=R.uniform(2.6,7.5)
        if any((z-a)**2+(x-b)**2<(r+c+R.uniform(1,22))**2 for a,b,c in ST_): continue
        ST_.append((z,x,r)); hh=r*R.uniform(1.3,3.3); a=R.uniform(0,3.14); e=R.uniform(1,1.7); u=(xx-B[0]-x)*np.cos(a)+(zz-B[2]-z)*np.sin(a); v=-(xx-B[0]-x)*np.sin(a)+(zz-B[2]-z)*np.cos(a); q=np.hypot(u/e**.5,v*e**.5)/r+n5*.09+n9*.10; p=np.where(q<1,SEA+1+(hh)*np.clip(1-q**2.2,0,1)**.7,SEA+1-(q-1)*r*3.0); k3=R.random(); u2=u+n9*1.2; p=np.where(u2>r*.25,np.minimum(p,SEA+1-(u2-r*.25)*3.5),p) if k3<.45 else p; qq=np.hypot(u-r*1.3,v+r*.5)/(r*.62)+n5*.1; p=np.maximum(p,np.where(qq<1,SEA+1+hh*.45*np.clip(1-qq**3,0,1),SEA+1-(qq-1)*r*2.6)) if .45<=k3<.75 else p; m=(p>H)&(q<3.0); H=np.where(m,p,H); rock|=m
        if len(ST_)>=17: break
    print(A,'바위섬',len(ST_))
if A=='녹슨':   # 난파선 밑 바위와 모래 언덕
    ya=np.radians(152); a_,b_=xx-2868,zz-4566; u=a_*np.cos(ya)+b_*np.sin(ya); v=-a_*np.sin(ya)+b_*np.cos(ya); uc=np.clip(u,-30,31); q=np.hypot(u-uc,v)+n9*1.3; kb=SEA-3+uc*np.tan(np.radians(7.5))*.9-.6; t_=kb-np.clip(q-3.5,0,99)*(.62+.12*n14); m=(t_>H)&~FI&(q<46); H=np.where(m,t_,H); newsand|=m&(n9<.7); rock|=m&(n9>=.7)&(q>5)
if A=='꽃바람':   # 북쪽에 남은 옛 땅 조각 줄은 바다 밑으로, 가운데 언덕
    a,b=4764-B[2],4818-B[2]; x0,x1=3690-B[0],4024-B[0]; t=np.linspace(0,1,b-a)[:,None]; H[a:b,x0:x1]=np.minimum(H[a:b,x0:x1],H[a,x0:x1]*(1-t)+H[b,x0:x1]*t+n9[a:b,x0:x1]*.6); s.drop[a:b,x0:x1]=1; rock[a:b,x0:x1]=0; newsand[a:b,x0:x1]=0
    HX,HZ=3815,5108; q=np.hypot((xx-HX)/62,(zz-HZ)/54)+n40*.05; hill=15*np.exp(-(q*1.55)**2); w=np.clip((da-6)/16,0,1); H=H+hill*w*I
if A=='물방울':   # 만 입구 북쪽 가는 모래 줄
    for a,b in((3658,3674),(3732,3750)):
        m=(xx>=a)&(xx<b)&(zz<4204)&(h>-26)&~ndi.binary_opening(h>SEA,iterations=3)&(zz<4260); H=np.where(m&(h>SEA-1),-25+n9,H); newsand&=~m
FB=[]; fallw=[]; wl=np.where(s.w>-900,np.maximum(s.w,SEA),SEA)
if A=='물방울':
    LK={'위':(3660,4582,5),'오른':(3752,4495,-3),'왼':(3645,4442,-11)}
    for U,Lw,a,b,dt in(((3700,4548),(3713,4522),5,-3,.62),((3718,4474),(3697,4459),-3,-11,.5),((3658,4430),(3661,4404),-11,-18,.55)):
        U,Lw=np.array(U,float),np.array(Lw,float); v=Lw-U; ln=np.hypot(*v); t=((xx-U[0])*v[0]+(zz-U[1])*v[1])/ln**2; off=((xx-U[0])*-v[1]+(zz-U[1])*v[0])/ln; w=4.6+n5*.9+n9*.8; ch=(np.abs(off)<w)&(t>-.02)&(t<1.02); print('폭포',U,Lw,'가까운 사람 손 칸',round(float(da[ch].min()),1)); hi=t<dt+n5*.02; up_=ch&hi; lo_=ch&~hi; H=np.where(up_,a-2,np.where(lo_,b-3,H)); sh=(np.abs(off)>=w)&(np.abs(off)<w+4.5)&(t>-.02)&(t<dt+.16)&(H>-40); lowside=(off>0)==(Lw[0]>3700); sh&=(t<dt+np.where(lowside,.04,.2)+n9*.03); hh_=np.where(lowside,a+.6+n5*.5,a+2.2+n5*1.0+n9*.6); hh_=np.where(t>dt,hh_-(t-dt)*ln*np.where(lowside,1.6,.55),hh_); H=np.where(sh&(da>2),np.maximum(H,hh_-np.clip(np.abs(off)-w-1.0,0,9)*.45),H); FB.append((U,Lw,v/ln,a,b,ln,dt,lowside)); sh2=(np.abs(off)>=w)&(np.abs(off)<w+2.5+n5)&(t>=dt+.16)&(t<1.02)&(h>b-1); H=np.where(sh2&(da>2),np.maximum(H,b+.8),H); rock|=(sh|sh2)&(da>2); fallw.append((up_,lo_,a,b)); s.drop|=ch|sh; wl=np.where(up_,a,np.where(lo_,b,wl)); od=~ch&ndi.binary_dilation(ch|sh,iterations=6)&(s.w>b)&(s.w<a); H=np.where(od,np.maximum(H,s.w+1),H); wl=np.where(od,SEA,wl); surf[I_('grass_block[snowy=false]')]=surf.get(I_('grass_block[snowy=false]'),np.zeros(shp,bool))|od; print('메운 옛 물 열',int(od.sum()))
    IS=[]
    for x,z,r,l in((3642,4437,6,-11),(3752,4498,9,-3),(3778,4478,5,-3),(3652,4572,9,5),(3692,4582,5.5,5),(3630,4590,4,5)):
        q=np.hypot((xx-x)/r,(zz-z)/r/1.15)+n5*.08+n9*.1; m=(q<1.5)&(da>4); H=np.where(m,np.maximum(H,np.where(q<1,l+.6+(1-q)*3.2,l-(q-1)*7)),H); IS.append((x,z,r,l)); surf[I_('grass_block[snowy=false]')]=surf.get(I_('grass_block[snowy=false]'),np.zeros(shp,bool))|((q<1)&m)
if A=='베른':   # 골짜기 폭 바꾸기
    from scipy import sparse; from scipy.sparse.csgraph import connected_components
    def walk(Hh):   # 드나들 수 있는 큰 덩이
        a,b=Hh.shape; Q=np.arange(a*b).reshape(a,b); I1=[];I2=[]
        for p,q,x_,y_ in((Q[:-1],Q[1:],Hh[:-1],Hh[1:]),(Q[:,:-1],Q[:,1:],Hh[:,:-1],Hh[:,1:])):
            e=(y_-x_).ravel(); p,q=p.ravel(),q.ravel()
            for i_,j_,e_ in((p,q,e),(q,p,-e)): k_=(e_<=1)&(e_>=-3); I1.append(i_[k_]); I2.append(j_[k_])
        i_,j_=np.concatenate(I1),np.concatenate(I2); _,l=connected_components(sparse.csr_matrix((np.ones(len(i_),np.int8),(i_,j_)),(a*b,)*2),connection='strong'); return (l==np.bincount(l).argmax()).reshape(a,b)
    LM=G(ndi.percentile_filter(h[::4,::4],80,17).repeat(4,0).repeat(4,1)[:shp[0],:shp[1]].astype(float),6); fl=I&(h<LM-11)&(ed(I)>10)&(h<4); fl=ndi.binary_opening(fl,iterations=2); lb2,k=ndi.label(fl); z2=np.bincount(lb2.ravel()); fl=np.isin(lb2,[i for i in range(1,k+1) if z2[i]>500]); dc,ix=ed(~fl,return_indices=True); hf=h[ix[0],ix[1]]; nw=no(24,20)+no(9,21)*.35; w=np.clip((nw-.05)*11,0,12); cw=I&~fl&(dc<w+4)&(wa>.75)&(ed(I)>14); tgw=np.where(dc<w-1,hf+n5*.6+.5,hf+(dc-w+1)*4.5); H=np.where(cw,np.minimum(H,tgw),H); rock|=cw&(H<h-1)&(dc>w-2); redf=cw&(dc<=w-2)&(H<h-1)
    df=ed(fl); tl=np.clip((-nw-.15)*8,0,8); ta=fl&(df<tl)&(wa>.6)&(da>7); H=np.where(ta,H+(tl-df)*1.05+n5*.5,H); tal=ta&(tl-df>.8); print('넓힌 열',int((cw&(H<h-1)).sum()),'흘러내린 자락',int(tal.sum()))
    wl_=np.where(s.w>-900,s.w,-999); O_=np.where(s.art,300,np.maximum(h,wl_)).astype(int); ow=walk(O_); H0=H.copy(); kp=np.zeros(shp,bool)
    for it in range(14):   # 고원으로 오르던 옛 비탈은 그대로
        N_=np.where(s.art,300,np.maximum(np.floor(H+.5),wl_)).astype(int); nw_=walk(N_); b0=ow&~nw_&I&~s.art; lb,k_=ndi.label(b0,np.ones((3,3))); z_=np.bincount(lb.ravel()); c=0; add=np.zeros(shp,bool)
        for g_ in np.flatnonzero(z_[1:]>=12)+1:
            q=lb==g_; j_=np.logical_or.reduce([np.roll(q,a,(0,1))&(abs(O_-np.roll(O_,a,(0,1)))<=1) for a in((0,1),(1,0),(0,-1),(-1,0))])&ow&~q&~s.art; add|=j_&(kp==0) if z_[g_]>400 else q; c+=1
        print('비탈 되돌림',it,c,int(b0.sum()),end=' | ')
        if not c: break
        kp|=ed(~add)<(5+it*.5); t_=np.clip((ed(~kp))/3,0,1); H=np.where(ed(~kp)<3,h*(1-t_)+H0*t_,H0)
    redf&=np.abs(H-h)>1; tal&=np.abs(H-h)>.8; print()
if A=='꽃바람':
    q=I&(d<19)&~rock&(da>4)&(cv>1.2); k_=np.clip((19-d)/6,0,1)*np.clip((da-4)/5,0,1); H=np.where(q,H*(1-k_)+G(H,4.2)*k_,H); newsand|=q&(d<bw)&(H<SEA+8); surf[I_('grass_block[snowy=false]')]|=q&(d>=bw)&sand&(H>SEA+1)
H=np.where((da<3)&~s.drop,h,H); H=np.floor(H+.5).astype(int); H=np.where(np.abs(H-h)==0,h,H); rock&=(H!=h)|(ndi.maximum_filter(H,3)!=ndi.minimum_filter(H,3)); newsand&=~rock&(H<=SEA+10)&(da>1)
SI=I_('sand'); surf[SI]=newsand&(n5<1.5); surf[I_('gravel')]=newsand&(n5>=1.5)&(H<SEA)
fill=np.full(shp,I_('red_terracotta' if A=='베른' else 'stone')); fill[rock]=RID[0]; fill[newsand]=I_('sandstone'); s.rk=rock

for q in fallw: H=np.where((q[0]|q[1])&(H==h),H-1,H)
wl0=np.where(s.w>-900,s.w,-999); s.wl=wl; s.reshape(H,fill,SEA,surf); H=s.g
cap=rock&(n9+n5*.4>-.35)&(ndi.maximum_filter(H,3)-ndi.minimum_filter(H,3)<5)&(H>SEA+3)&~((H<h)&I)
s.V[H-B[4],np.arange(shp[0])[:,None],np.arange(shp[1])]=np.where(cap,I_('grass_block[snowy=false]'),s.V[H-B[4],np.arange(shp[0])[:,None],np.arange(shp[1])])
s.faces(rock|((np.abs(H-h)>1)&(ndi.maximum_filter(H,3)-H.astype(int)*0-ndi.minimum_filter(H,3)>3)&(da>3)&(ed(s.wl<=SEA)<1)&((A!='물방울')|(o<1)&(d<30))),strata,cap); s.refresh(); H=s.g
_t=s.NM[s.V[H-B[4],np.arange(shp[0])[:,None],np.arange(shp[1])]]; _lo=ndi.minimum_filter(H,3); q=np.isin(_t,['sand','sandstone'])&I&(da>1); f_=q[None]&(s.Y<H)&(s.Y>=_lo-1)&np.isin(s.NM,['dirt','coarse_dirt','stone','andesite','rooted_dirt'] if A=='꽃바람' else ['dirt','coarse_dirt','rooted_dirt'])[s.V]; s.V[f_]=I_('sandstone'); s.refresh(); H=s.g
P_=lambda x,z:(int(x),int(z)); gb=lambda:np.array([k=='grass_block' for k in s.NM])[s.V[H-B[4],np.arange(shp[0])[:,None],np.arange(shp[1])]]
WAT='water[level=0]'
for up_,lo_,a,b in fallw:   # 폭포 물
    ed_=lo_&ndi.binary_dilation(up_,iterations=1)
    for z,x in np.argwhere(up_): [s.put(x+B[0],y,z+B[2],WAT) for y in range(s.G(x+B[0],z+B[2])+1,a+1)]
    for z,x in np.argwhere(lo_):
        X,Z=x+B[0],z+B[2]; [s.put(X,y,Z,WAT) for y in range(s.G(X,Z)+1,b+1)]
        for y in range(b+1,a+2): s.put(X,y,Z,'air')
        if ed_[z,x]: s.put(X,a,Z,'water[level=1]'); [s.put(X,y,Z,'water[level=8]') for y in range(b+1,a)]
for up_,lo_,a,b in fallw:   # 물길 옆 빈칸은 바위로
    c_=up_|lo_
    for z,x in np.argwhere(ndi.binary_dilation(c_)&~c_):
        X,Z=x+B[0],z+B[2]; t=a if (up_[max(z-1,0):z+2,x].any() or up_[z,max(x-1,0):x+2].any()) else b
        nl=lo_[max(z-1,0):z+2,x].any() or lo_[z,max(x-1,0):x+2].any()
        if s.w[z,x]>b and nl: t=max(t,int(s.w[z,x]))
        elif s.w[z,x]>=t: continue
        for y in range(s.G(X,Z)+1,t+1):
            if s.get(X,y,Z) in('air','water') or C.PLANT(s.get(X,y,Z)): s.put(X,y,Z,R.choice(('stone','andesite','mossy_cobblestone')))
g_=gb(); fre=g_&~ndi.binary_dilation(s.tree.any(0),iterations=1)&(ed(~s.art)>2)
def setsurf(m,k,pl=None):
    for z,x in np.argwhere(m):
        X,Z=x+B[0],z+B[2]; y=int(H[z,x]); q=k() if callable(k) else k
        if q: s.put(X,y,Z,q)
        a=s.old(X,y+1,Z)
        if pl:
            p=pl()
            if a in('air',) or C.PLANT(a):
                if s.old(X,y+2,Z) in('tall_grass','large_fern','peony','lilac','sunflower','rose_bush'): s.put(X,y+2,Z,'air')
                if p in('peony','lilac','sunflower','tall_grass','rose_bush'): s.put(X,y+1,Z,f'{p}[half=lower]'); s.put(X,y+2,Z,f'{p}[half=upper]')
                else: s.put(X,y+1,Z,p or 'air')
        elif q and q.split('[')[0] in('terracotta','orange_terracotta','red_terracotta') and C.PLANT(a): s.put(X,y+1,Z,'air')
# ── 섬마다 ──
if A=='녹슨':
    n1=n40+no(12,30)*.45; n2=no(28,31)+no(9,32)*.5
    setsurf(fre&(n2>1.0),lambda:R.choices(('coarse_dirt','rooted_dirt','packed_mud','terracotta'),(5,2,2,1))[0],lambda:R.choices(('dead_bush','short_dry_grass','leaf_litter[facing=north,segment_amount=2]',None),(1,2,1,7))[0])
    setsurf(fre&(n2<=1.0)&(n1>-.2),None,lambda:R.choices(('short_dry_grass','tall_dry_grass','bush','dead_bush' if 0 else 'short_dry_grass',None),(6,4,1,1,5))[0])
    m=np.zeros(shp,np.int8)+0; np.savez_compressed('바_녹슨.npz',o=np.array([B[0],B[2]]),m=FI,p=(n2>.35)&FI)
    # 난파선: 녹슨 증기선. 뱃머리를 모래에 걸치고 오른쪽으로 기움
    cx,cz=2868,4566; ya,pi_,ro=np.radians(152),np.radians(7.5),np.radians(11); ca,sa=np.cos(ya),np.sin(ya); HL=[(R.uniform(-28,26),R.uniform(2,8),R.uniform(1.4,3.0)) for _ in range(9)]
    SK=lambda:R.choices(('waxed_exposed_copper','brown_terracotta','granite','terracotta','waxed_exposed_cut_copper','waxed_weathered_copper'),(6,4,3,2,3,1))[0]; hull=set()
    for X in range(cx-40,cx+41):
        for Z in range(cz-40,cz+41):
            for y in range(-30,22):
                a,b,c=X-cx,Z-cz,y-(SEA+1); u=a*ca+b*sa; v=-a*sa+b*ca; c2=c-u*np.tan(pi_)*.9; v2=v*np.cos(ro)+c2*np.sin(ro); w=-v*np.sin(ro)+c2*np.cos(ro)+4   # w: 용골에서 높이
                if abs(u)>33.5 or not -.5<=w<22 or not s.inn(X,Z): continue
                bw_=8.2*(1-(abs(u)/33.8)**(2.2 if u>0 else 3.4)); pr=np.clip(w/4.5,0,1)**.55; hw=bw_*pr
                if w<=10.4+(1.6 if u>22 else 0):
                    if abs(v2)<=hw+.5:
                        sh=abs(v2)>hw-.85 or w<.8 or abs(u)>32.2; hole=any(np.hypot(u-p,w-q)<r+R.uniform(-.4,.4) for p,q,r in HL) 
                        if sh: 
                            if not hole or w<.8: s.put(X,y,Z,SK()); hull.add((X,y,Z))
                            else: s.put(X,y,Z,'air' if y>SEA else WAT)
                        elif 8.6<=w<9.6: 
                            if not(3<u<10 and abs(v2)<4) and not(-20<u<-15 and abs(v2)<2) and (R.random()<.93 or np.hypot(u-18,v2)<3): s.put(X,y,Z,R.choice(('spruce_planks','dark_oak_planks','stripped_spruce_wood[axis=x]')))
                            else: s.put(X,y,Z,'air' if y>SEA else WAT)
                        elif abs(u+9)<.5 or abs(u-13)<.5: s.put(X,y,Z,SK() if not(abs(v2)<1.1 and 1<w<5) else ('air' if y>SEA else WAT))
                        else: s.put(X,y,Z,'air' if y>SEA else WAT)
                elif -21<u<-8 and abs(v2)<=4.6 and w<=15.6:   # 갑판실
                    sh=abs(v2)>3.7 or u<-20 or u>-9 or w>14.6; win=11.8<w<13.4 and int(u)%3==0 and abs(v2)>3.7; dr=u>-9.2 and abs(v2)<.9 and w<13
                    s.put(X,y,Z,('air' if (win or dr or not sh or (R.random()<.10 and w>13)) else R.choice(('waxed_exposed_cut_copper','smooth_sandstone','terracotta','waxed_exposed_copper'))))
                elif np.hypot(u+3,v2)<2.6 and w<21-abs(v2): s.put(X,y,Z,SK() if np.hypot(u+3,v2)>1.5 else 'air')
                elif np.hypot(u-18,v2)<.98 and w<21: s.put(X,y,Z,'stripped_dark_oak_log[axis=y]')
                elif abs(w-17)<.5 and abs(u-18)<.6 and abs(v2)<5: s.put(X,y,Z,'stripped_dark_oak_log[axis=x]')
    # 기중기 둘
    def crane(x,z,H_,dr,broken,lean=0):
        cu=lambda:R.choices(('waxed_exposed_copper','waxed_exposed_cut_copper','waxed_copper_block','waxed_weathered_copper','brown_terracotta'),(5,4,2,1,2))[0]; y0=max(s.G(x+a,z+b) for a in(-3,3) for b in(-3,3)); dx,dz=dr
        for a in(-3,3):
            for b in(-3,3):
                for y in range(s.G(x+a,z+b)+1,y0+H_+1): s.put(x+a,y,z+b,cu())
        for y in range(y0+1,y0+H_+1):
            q=(y-y0)%6; 
            for t in range(-2,3):
                for a,b in((t,-3),(t,3),(-3,t),(3,t)):
                    if q==0: s.put(x+a,y,z+b,cu())
                    elif q-3==t and R.random()<.93: s.put(x+a,y,z+b,'waxed_exposed_copper_grate[waterlogged=false]')
        for y in range(s.G(x-2,z)+1,y0+H_+1): s.put(x-2,y,z,'ladder[facing=east,waterlogged=false]'); s.put(x-3,y,z,cu())
        yt=y0+H_+1
        for a in range(-4,5):
            for b in range(-4,5):
                if (a,b)!=(-2,0): s.put(x+a,yt,z+b,'waxed_exposed_cut_copper' if abs(a)==4 or abs(b)==4 else 'waxed_exposed_copper_grate[waterlogged=false]')
        for a in range(-4,5):
            for b in range(-4,5):
                if max(abs(a),abs(b))==4 and R.random()<.85: s.put(x+a,yt+1,z+b,'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]')
        for a in range(-1,2):   # 운전실
            for b in range(-1,2):
                for y in range(1,4): s.put(x+a+dx*0,yt+y,z+b,'air' if (a==b==0 or (a,b)==(-1,0)) and y<3 else (cu() if y!=2 or abs(a)==abs(b) else 'glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]'))
        L_=9 if broken else 24
        for i in range(-9,L_+1):
            if abs(i)<2: 
                for y in(4,5): s.put(x+dx*i,yt+y,z+dz*i,cu())
                continue
            r_=i/6.5 if i>0 else 0; y=yt+4+int(r_)
            for w in(-1,1): s.put(x+dx*i+dz*w,y,z+dz*i+dx*w,cu()); 
            if i%2==0: s.put(x+dx*i,y,z+dz*i,cu()); 
            s.put(x+dx*i,y+2,z+dz*i,cu()) if i%3 else [s.put(x+dx*i,y+q,z+dz*i,cu()) for q in(1,2)]
            if i%3==0: s.put(x+dx*i,y,z+dz*i,cu())
        for w in(-1,0,1):
            for q in(0,1,2): [s.put(x-dx*i+dz*w,yt+3-q,z-dz*i+dx*w,'terracotta') for i in(8,9)]
        if not broken:
            ex=20; y=yt+4+int(ex/6.5); X,Z=x+dx*ex,z+dz*ex; s.put(X,y,Z,cu())
            for q in range(1,15): s.put(X,y-q,Z,'iron_chain[axis=y,waterlogged=false]')
            for a in(-1,0,1): s.put(X+a,y-15,Z,cu()); 
            s.put(X,y-15,Z,cu()); s.put(X,y-16,Z,'lantern[hanging=true,waterlogged=false]')
        else:   # 부러져 떨어진 팔
            for i in range(12,26):
                X,Z=x+dx*i,z+dz*i
                if s.inn(X,Z): y=max(s.G(X,Z),SEA-1)+1+(1 if i<16 else 0); s.put(X,y,Z,cu()); i%3==0 and [s.put(X+dz*w,y,Z+dx*w,cu()) for w in(-1,1)]; 
        print('기중기',x,yt,z)
    crane(3268,4546,21,(1,0),False); crane(2934,4566,17,(-1,0),True)
    for k in range(26):   # 떠밀려 온 쇳조각·통
        z,x=R.choice(np.argwhere(I&(d<9)&(H<-10)&(da>6)&(H>SEA)).tolist()); X,Z=x+B[0],z+B[2]; y=int(H[z,x])+1
        if s.old(X,y,Z)!='air': continue
        c=k%4
        if c==0: s.put(X,y,Z,'barrel[facing=up,open=false]'); s.BE.append(['barrel',X,y,Z])
        elif c==1: [s.put(X+q,y,Z,'waxed_exposed_cut_copper_slab[type=bottom,waterlogged=false]') for q in range(R.randint(2,4)) if s.G(X+q,Z)==y-1]
        elif c==2: [s.put(X,y,Z+q,'stripped_dark_oak_log[axis=z]') for q in range(R.randint(2,5)) if s.inn(X,Z+q) and s.G(X,Z+q)==y-1]
        else: s.put(X,y,Z,R.choice(('waxed_exposed_copper','brown_terracotta')))
if A=='물방울':
    def tree(X,Z,y,t,r,lf,lg):
        for q in range(1,t+1): s.put(X,y+q,Z,LG(lg))
        for u,v,c0,rr in [(0,0,t,r)]+[(R.uniform(-r*.8,r*.8),R.uniform(-r*.8,r*.8),t+R.uniform(-1.6,.6),r*R.uniform(.55,.8)) for _ in range(4)]:
            m=int(rr)+2
            for a in range(-m,m+1):
                for b in range(-m,m+1):
                    for c in range(-m,m+1):
                        e=(a**2+b**2)/rr**2+c**2/(rr*.75)**2
                        if e<1 and not(e>.72 and R.random()<.3): s.put(X+round(u)+a,y+round(c0)+c,Z+round(v)+b,LV(lf() if callable(lf) else lf),soft=True)
    for x,z,r,l in IS:
        y=s.G(x,z); 
        if r>5: tree(x,z,y,R.randint(5,7),R.uniform(2.6,3.4),lambda:R.choice(('azalea','azalea','flowering_azalea')),'oak_log')
        else: s.put(x,y+1,z,'flowering_azalea')
        for _ in range(int(r*7)):
            X,Z=int(x+R.gauss(0,r*.5)),int(z+R.gauss(0,r*.5)); y=s.G(X,Z)
            if s.old(X,y,Z)=='grass_block' and s.get(X,y+1,Z)=='air': s.put(X,y+1,Z,R.choice(('fern','short_grass','blue_orchid','azalea','pink_petals[facing=north,flower_amount=4]','firefly_bush')))
    lk=np.isin(s.w,[5,-3,-11])&FI; dl=ed(lk); 
    for z,x in np.argwhere(lk&(((dl<8)&(n9>.35))|(n5>1.7)|(dl<3)&(n9>-.4))&(ed(~s.art)>2)):
        X,Z=x+B[0],z+B[2]; y=int(s.w[z,x])
        if R.random()<.38 and s.get(X,y,Z)=='water' and s.get(X,y+1,Z)=='air' and not any(q[0][z,x] or q[1][z,x] for q in fallw): s.put(X,y+1,Z,'lily_pad')
        elif R.random()<.02 and dl[z,x]<3 and s.G(X,Z)==y-1: s.put(X,y,Z,'big_dripleaf[facing=north,tilt=none,waterlogged=true]')
    for U,Lw,vd,a,b,ln,dt,ls in FB:   # 낮은 쪽 옆벽에서 흘러내린 바위
        for _ in range(26):
            t=R.uniform(dt*ln-1,ln+5); o_=R.uniform(4.5,10)*(1 if ls[s.i(int(U[0]+vd[0]*ln*.5-vd[1]*8),int(U[1]+vd[1]*ln*.5+vd[0]*8))] else -1); X,Z=int(U[0]+vd[0]*t-vd[1]*o_),int(U[1]+vd[1]*t+vd[0]*o_)
            if not s.inn(X,Z) or s.art[s.i(X,Z)] or s.tree[(slice(None),)+s.i(X,Z)].any(): continue
            rr=R.choice((0,1,1,2)); y=s.G(X,Z)
            for p in range(-rr,rr+1):
                for q in range(-rr,rr+1):
                    if np.hypot(p,q)<=rr*.8+.3 and s.inn(X+p,Z+q) and da[s.i(X+p,Z+q)]>3: [s.put(X+p,w_,Z+q,R.choice(('stone','andesite','mossy_cobblestone'))) for w_ in range(s.G(X+p,Z+q)+1,min(y+1+(rr>1 and abs(p)+abs(q)<2),s.G(X+p,Z+q)+4))]
    def steps(p,q,l):   # 징검다리
        m=int(max(abs(p[0]-q[0]),abs(p[1]-q[1]))); c=0
        for i in range(0,m,2):
            X=round(p[0]+(q[0]-p[0])*i/m+np.sin(i*.35)*1.2); Z=round(p[1]+(q[1]-p[1])*i/m+np.cos(i*.3)*1.0)
            if s.W(X,Z)!=l: continue
            for a,b in((0,0),)+(((1,0),) if i%4==0 else ((0,1),)):
                if s.W(X+a,Z+b)==l: [s.put(X+a,y,Z+b,R.choice(('stone','mossy_cobblestone','andesite','cobblestone'))) for y in range(s.G(X+a,Z+b)+1,l+1)]; s.get(X+a,l+1,Z+b)=='lily_pad' and s.put(X+a,l+1,Z+b,'air')
            c+=1
        print('징검다리',p,q,c)
    steps((3703,4492),(3744,4498),-3); steps((3650,4545),(3652,4564),5); steps((3612,4438),(3637,4437),-11)
    for z,x in np.argwhere(ndi.binary_dilation(lk,iterations=3)&~lk&fre&(n9+n5*.5>1.15)):   # 물가 바위
        X,Z=x+B[0],z+B[2]; y=int(H[z,x]); [s.put(X,y+q,Z,R.choice(('stone','andesite','mossy_cobblestone'))) for q in range(0,R.randint(1,3))]
    setsurf(fre&(n40+n9*.4>.9),None,lambda:R.choices(('fern','large_fern' if 0 else 'fern','blue_orchid','bush','short_grass',None),(4,2,1,1,3,4))[0])
if A=='베른':
    for z,x in np.argwhere(redf|tal):
        X,Z=x+B[0],z+B[2]; y=int(H[z,x]); s.put(X,y,Z,R.choices(('red_terracotta','orange_terracotta','terracotta','coarse_dirt','red_sand'),(3,2,3,3,2))[0]); a=s.old(X,y+1,Z); C.PLANT(a) and s.put(X,y+1,Z,'air'); R.random()<.06 and s.put(X,y+1,Z,R.choice(('dead_bush','short_dry_grass','tall_dry_grass')))
    m1=n40+no(11,30)*.5; ok=fre&(H>-6)
    setsurf(ok&(m1>.45),lambda:R.choices(('coarse_dirt','red_sand','terracotta','orange_terracotta','rooted_dirt'),(5,4,2,2,1))[0],lambda:R.choices(('dead_bush','short_dry_grass','tall_dry_grass',None),(1,2,1,9))[0])
    setsurf(ok&(m1<=.45)&(m1>-.5),None,lambda:R.choices(('short_dry_grass','tall_dry_grass','bush',None),(5,3,1,5))[0])
    # 층무늬 바위기둥: 골짜기 바닥과 자락에 두셋씩
    PG=np.where(s.art,300,np.maximum(H,s.w)).astype(int)
    tr=ed(~s.tree.any(0)); dfl=ed(fl); da2=ed(~s.art); JJ=np.argwhere((fl&(dfl>5)&(da2>9)&(H<4))|(I&~fl&(dc<9)&(dc>3)&(da2>12)&(H<LM-3))); PL=[]; NB=[0]
    for j in rg.permutation(len(JJ)):
        z,x=JJ[j]; near=[p for p in PL if (p[0]-z)**2+(p[1]-x)**2<18**2]
        if len(near)>2 or any((p[0]-z)**2+(p[1]-x)**2<(p[2]+6.5)**2 for p in near) or (not near and any((p[0]-z)**2+(p[1]-x)**2<34**2 for p in PL)): continue
        r=min(R.uniform(2.6,5.2),dfl[z,x]-2.2 if fl[z,x] else 4.2); 
        if r<2.3: continue
        w0=np.s_[max(z-90,0):z+90,max(x-90,0):x+90]; T_1=PG.copy(); T_1[np.hypot(zz-B[2]-z,xx-B[0]-x)<r*1.45+1.2]=200
        if int(walk(PG[w0]).sum())-int(walk(T_1[w0]).sum())>np.pi*(r*1.45+1.2)**2+14: NB[0]+=1; continue
        PL.append((z,x,r)); t=int(LM[z,x])+R.randint(-10,9); y0=int(H[z,x]); hh=max(t-y0,9); e=R.uniform(.75,1.3); lx,lz=R.uniform(-.06,.06),R.uniform(-.06,.06); ph=R.uniform(0,6)
        for y in range(y0-2,y0+hh+1):
            f=(y-y0)/hh; band=np.floor((y+40)/3); rr=r*(1.22-.46*f)+.38*np.sin(band*2.3+ph)+(.35 if .86<f<.95 else -.9 if f>=.95 else 0); m=int(rr)+3
            for a in range(-m,m+1):
                for b in range(-m,m+1):
                    X,Z=x+B[0]+a+round(lx*(y-y0)),z+B[2]+b+round(lz*(y-y0))
                    if not s.inn(X,Z): continue
                    th=np.arctan2(b,a)
                    if np.hypot(a*e,b/e)+n5[s.i(X,Z)]*.55+r*.17*np.sin(2*th+ph)+r*.13*np.sin(3*th+ph*2+f*2.5)<=rr and (y>s.G(X,Z) or y>=y0): s.put(X,y,Z,io.REG.keys[int(strata(np.array([y]),np.array([Z-B[2]]),np.array([X-B[0]]))[0])].split(':')[1],soft=y<=s.G(X,Z)); PG[s.i(X,Z)]=200 if y>s.G(X,Z)+1 else PG[s.i(X,Z)]
        for a in range(-1,2): R.random()<.4 and s.get(x+B[0]+a,y0+hh,z+B[2])=='air'
        if len(PL)>=34: break
    print('길 막아 뺀 기둥',NB[0]); ow=walk(np.where(s.art,300,np.maximum(h,wl0)).astype(int)); FL_={}
    for it in range(14):   # 새로 갇히는 웅덩이: 가장 낮은 턱에서 안쪽으로 흘러내린 돌비탈
        nw_=walk(PG); bad=ow&~nw_&I&(PG<150)&~s.art; lb,k=ndi.label(bad); c=0
        for i,o_ in enumerate(ndi.find_objects(lb)):
            o_=tuple(slice(max(u.start-12,0),u.stop+12) for u in o_); q=lb[o_]==i+1
            if q.sum()<3: continue
            c+=1; P1=PG[o_]; F1=nw_[o_]&(P1<150)&~s.art[o_]; best=None
            for a_,b_ in((0,1),(1,0),(0,-1),(-1,0)):   # 가장 낮은 턱 하나
                rq=np.roll(q,(a_,b_),(0,1))&F1; 
                for zz_,xx_ in np.argwhere(rq):
                    pz,px=zz_-a_,xx_-b_
                    if not(0<=pz<q.shape[0] and 0<=px<q.shape[1]) or not q[pz,px]: continue
                    df=int(P1[zz_,xx_]-P1[pz,px]); kk=(abs(df)+R.random()*.5,zz_,xx_,pz,px,df)
                    if best is None or kk<best: best=kk
            if best is None or abs(best[5])>16: continue
            _,zz_,xx_,pz,px,df=best; ZZ,XX=np.mgrid[0:q.shape[0],0:q.shape[1]]
            if df>0: D1=np.hypot(ZZ-zz_,XX-xx_); tg=np.ceil(P1[zz_,xx_]-D1*.8).astype(int); up=q&(tg>P1)
            else: D1=np.hypot(ZZ-pz,XX-px); tg=np.ceil(P1[pz,px]-D1*.8).astype(int); up=F1&(tg>P1)&(D1<30)
            for zz_,xx_ in np.argwhere(up): FL_[(zz_+o_[0].start,xx_+o_[1].start)]=(int(tg[zz_,xx_]))
            P1[up]=tg[up]
        print('갇힘',c,int(bad.sum()),sorted(np.bincount(lb.ravel())[1:].tolist())[-3:],end=' | ')
        if not c: break
    for (z,x),y in FL_.items():
        X,Z=x+B[0],z+B[2]
        if s.tree[:,z,x].any(): continue
        for q in range(s.G(X,Z)+1,y+1): s.put(X,q,Z,R.choice(('red_terracotta','terracotta','orange_terracotta','red_terracotta','coarse_dirt')) if q==y else 'red_terracotta')
        s.put(X,s.G(X,Z),Z,'red_terracotta'); [C.PLANT(s.old(X,y+q,Z)) and (X,y+q,Z) not in s.O and s.put(X,y+q,Z,'air') for q in(1,2)]
    print('비탈 열',len(FL_)); print('바위기둥',len(PL),[(int(p[1]+B[0]),int(p[0]+B[2])) for p in PL[:8]])
if A=='꽃바람':
    band=np.sin(((xx-3600)*.42+(zz-4870)*.9)/13+no(60,19)*1.9); on=no(48,20)+no(15,21)*.35>-.35; n3=no(3.2,22); f2=g_&(ed(~s.art)>2)&(H>SEA+3)
    for lo,hi,c in((-1,-.6,('pink_tulip','pink_petals[facing=north,flower_amount=4]','pink_tulip','peony')),(-.35,-.02,('dandelion','dandelion','sunflower','golden_dandelion' if 0 else 'dandelion')),(.22,.55,('allium','allium','lilac','cornflower')),(.8,1.01,('oxeye_daisy','azure_bluet','white_tulip','lily_of_the_valley'))):
        m=f2&on&(band>=lo)&(band<hi)&(n3>-1.1); setsurf(m&(rg.random(shp)<.72),None,lambda c=c:R.choices(c,(5,5,3,1))[0]); print('꽃띠',int(m.sum()))
    X,Z=3815,5108; y=s.G(X,Z)   # 큰 꽃나무
    if s.tree[(slice(None),)+s.i(X,Z)].any(): print('꼭대기에 옛 나무 있음')
    TH=17; tip=[]
    for q in range(-2,TH+1):
        r=3.4*(1-q/TH)**1.3+1.5; cx=X+round(np.sin(q*.16)*1.6); cz=Z+round(np.cos(q*.2)*1.2-1.2)
        for a in range(-5,6):
            for b in range(-5,6):
                if np.hypot(a,b)+R.uniform(-.25,.25)<r: s.put(cx+a,y+q,cz+b,'cherry_wood[axis=y]')
    for k in range(9):
        a=k*.7+R.uniform(-.2,.2); u,v,w=float(X),float(y+TH-R.randint(1,7)),float(Z); L_=R.randint(8,14); el=R.uniform(.25,.6)
        for i in range(L_):
            u+=np.cos(a); w+=np.sin(a); v+=el*(1-i/L_*.7); [s.put(round(u)+p,round(v)+q,round(w),'cherry_wood[axis=y]') for p,q in((0,0),(0,-1) if i<L_*.6 else (0,0))]
        tip.append((u,v+1,w,R.uniform(5,7.2)))
        a2=k*.7+.35; 
    for k in range(7):   # 뿌리
        a=k*.9+R.uniform(-.2,.2); 
        for i in range(3,R.randint(7,11)): X_,Z_=round(X+np.cos(a)*i),round(Z+np.sin(a)*i); s.put(X_,s.G(X_,Z_)+(1 if i<7 else 0),Z_,'cherry_wood[axis=y]')
    tip+=[(X,y+TH+5,Z,8.0),(X+3,y+TH+8,Z-2,5.6),(X-4,y+TH+7,Z+3,5.6)]; LF=set()
    for u,v,w,r in tip:
        m=int(r)+2
        for a in range(-m,m+1):
            for b in range(-m,m+1):
                for c in range(-m,m+1):
                    e=(a*a+b*b)/r**2+(c/(r*.58))**2
                    if e<1 and not(e>.75 and R.random()<.28): LF.add((round(u)+a,round(v)+c,round(w)+b))
    for a,b,c in LF: s.put(a,b,c,LV('cherry'),soft=True)
    for a,b,c in list(LF):
        if (a,b-1,c) in LF or R.random()>.2: continue
        for q in range(1,R.randint(2,5)):
            if s.get(a,b-q,c)!='air' or b-q<=y+4: break
            s.put(a,b-q,c,LV('cherry'))
    rr=np.hypot(xx-X,zz-Z)
    for z,x in np.argwhere((rr<20+n9*4)&g_&(rr>3)):
        a,c=x+B[0],z+B[2]; yy=int(H[z,x])
        if s.get(a,yy+1,c)=='air' or C.PLANT(s.get(a,yy+1,c)) and s.get(a,yy+1,c) not in('air',) and s.get(a,yy+2,c)=='air':
            if R.random()<.5 and (a,yy,c) not in s.O: s.put(a,yy+1,c,f'pink_petals[facing={R.choice(("north","south","east","west"))},flower_amount={R.randint(1,4)}]')
    print('큰 꽃나무',X,y+1,Z)
s.done(A)
V_={'녹슨':[((2826,14,4604),(2875,-8,4562)),((2905,16,4602),(2866,-10,4566)),((3305,0,4590),(3270,2,4540)),((2850,14,4330),(2920,-10,4400)),((3130,20,4700),(3080,-8,4600)),((2960,2,4520),(3010,-6,4470))],
 '물방울':[((3728,8,4500),(3706,-1,4540)),((3680,2,4445),(3706,-6,4468)),((3668,0,4385),(3659,-14,4418)),((3790,12,4520),(3752,-3,4497)),((3870,16,4690),(3800,-10,4640)),((3650,14,4545),(3652,5,4575))],
 '베른':[((3036,30,5010),(3050,-2,5085)),((3052,-4,5120),(3046,4,5060)),((3010,44,5190),(3060,0,5140)),((3200,44,5000),(3225,0,5090)),((3240,40,5230),(3150,0,5150)),((2960,26,4920),(3000,-4,4980))],
 '꽃바람':[((3760,24,5150),(3815,22,5108)),((3856,34,5210),(3800,6,5110)),((3700,20,5250),(3760,2,5180)),((4080,6,5010),(4010,-10,4960)),((3820,10,4840),(3860,-5,4900)),((3880,40,5150),(3816,18,5108))]}[A]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda k:s.eye(f'{A}{k}',*V_[k],size=(640,390)),range(len(V_))))
grid_im([Image.open(f'../../Preview/30-0/_섬_{A}{k}.png') for k in range(len(V_))]).save(f'../../Preview/30-0/_섬모음_{A}.png')
