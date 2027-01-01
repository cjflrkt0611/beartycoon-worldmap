"""42-0 물가 설계: 물.py <자리> → _<자리>.npz(바뀔 칸), _V/_N 배열, 블록_<자리>.png. 정본은 읽기만 (41-1 평면·강·꾸미기를 자리마다 쓰게 묶음)"""
from 공 import *
import re
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator, splprep, splev
import 자리
SN=lambda n,**p:io.REG.get(n,**p)
def NM(): return np.array(io.REG.names+['?']).astype(str)
NATS='stone andesite diorite granite tuff deepslate dirt grass_block coarse_dirt gravel moss_block rooted_dirt podzol mud clay sand calcite snow snow_block powder_snow ice packed_ice blue_ice red_sand sandstone basalt smooth_basalt blackstone magma_block pale_moss_block mycelium dripstone_block pointed_dripstone sulfur cinnabar bedrock glow_lichen moss_carpet pale_moss_carpet leaf_litter cobweb bee_nest shroomlight mangrove_roots muddy_mangrove_roots hanging_roots obsidian amethyst_block budding_amethyst'.split()
def natural():
    nm=NM(); return np.isin(nm,NATS)|np.array([k.endswith(('_ore','_leaves','_log','_wood','_stem')) for k in nm])|TT['air']|TT['plant']|TT['tree']|TT['fluid']
def jpos(x0,x1,z0,z1):
    J=[]
    def walk(o):
        if isinstance(o,(list,tuple)):
            if len(o)>=3 and all(isinstance(a,(int,float)) and not isinstance(a,bool) for a in o[:3]) and x0-30<o[0]<x1+30 and z0-30<o[2]<z1+30: J.append((o[0],o[2]))
            else: [walk(a) for a in o]
        elif isinstance(o,dict): [walk(a) for a in o.values()]
    for f in ('../40-1/자리.json','../37-1/자리39.json','../37-1/방랑자자리.json','../37-1/새자리.json','../39-0/길목_자리.json','../39-0/앞마당_자리.json','../39-0/길목.json'): walk(json.load(open(f,encoding='utf8')))
    import struct
    for a in range(x0>>9,(x1>>9)+1):
        for b in range(z0>>9,(z1>>9)+1):
            f=L.AR.parent/'entities'/f'r.{a}.{b}.mca'
            if not f.exists() or not f.stat().st_size: continue
            r=f.read_bytes()
            for i in range(1024):
                cx,cz=a*512+(i%32)*16,b*512+(i//32)*16
                if cx+16<x0 or cx>x1 or cz+16<z0 or cz>z1: continue
                p=io.payload(r,i); R=io.parse(p)[1] if p else {}
                for e in (R['Entities'][1][1] if 'Entities' in R else []):
                    id_=e['id'][1]; id_=id_.decode() if isinstance(id_,bytes) else str(id_)
                    if re.search('display|interaction|marker|armor_stand|frame|painting|villager|mannequin',id_): q=[struct.unpack('>d',v)[0] if isinstance(v,bytes) else float(v) for v in e['Pos'][1][1]]; J.append((q[0],q[2]))
    return np.unique(np.round(np.array(J or [(1e6,1e6)],float),1),axis=0)
def curve(P):
    P=[tuple(p)+(.5,)*(5-len(p)) for p in P]; P=np.array(P,float); (tck,u)=splprep(P[:,:2].T,s=len(P)*.5,k=3); t=np.linspace(0,1,6000); c=np.array(splev(t,tck)).T; q=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; s=np.arange(0,q[-1],.5); c=np.c_[np.interp(s,q,c[:,0]),np.interp(s,q,c[:,1])]; su=np.interp(u,t,q); i=np.clip(np.searchsorted(su,s+3,side='right')-1,0,len(P)-1); return np.c_[c,PchipInterpolator(su,P[:,2])(s),P[i,3],np.interp(s,su,P[:,4])]
def plan(k,V,O):
    c=자리.S[k]; x0,x1,z0,z1,y0,y1=c['box']; H,W=z1-z0,x1-x0; zz,xx=np.mgrid[z0:z1,x0:x1]; sd_=c['seed']*100; nm=NM(); nat=natural(); fe=np.char.endswith(nm,'_fence')
    def n2(s,seed): a=ND.gaussian_filter(np.random.default_rng(sd_+seed).standard_normal((H,W)),s); return a/a.std()
    so=~(TT['air']|TT['plant']|TT['tree']|TT['fluid']|fe|np.isin(nm,['leaf_litter','moss_carpet','snow','cobweb','glow_lichen','bee_nest','shroomlight']))[V]; top=len(V)-1-np.argmax(so[::-1],0); g=top+y0; tn=nm[np.take_along_axis(V,top[None],0)[0]]
    wa=TT['water'][V]; wt_=np.where(wa.any(0),len(V)-1-np.argmax(wa[::-1],0)+y0,-999); wold=np.where(wt_>=g,wt_,-999)
    art=~nat[V]&~fe[V]; ys=np.arange(len(V))[:,None,None]; built=(art&(ys>=top-3)).any(0); fb=(fe[V]).any(0); built|=fb&(ND.uniform_filter((built|fb).astype(np.float32),15)>=.12)&~(fb&~built&(ND.uniform_filter(built.astype(np.float32),15)<.02))
    l,n=ND.label(ND.binary_dilation(built,np.ones((3,3))),np.ones((3,3))); l=np.where(built,l,0); a=np.bincount(l.ravel(),minlength=n+1); hard=np.bincount(l[built&~np.isin(tn,['dirt_path','mossy_cobblestone','cobblestone','smooth_basalt'])],minlength=n+1); sm=(a<=14)&(hard==0); sm[0]=False; small=sm[l]&built; built&=~small
    gs=ND.gaussian_filter(ND.median_filter(g,7).astype(float),2)
    wat=np.zeros((H,W),bool); LV=np.full((H,W),-999); SL=np.full((H,W),.5); hw=np.full((H,W),99.); inner=np.zeros((H,W)); best=np.full((H,W),1e9); Cs=[]
    for ri,r in enumerate(c['rivers']):
        C=curve(r['P']); Cs.append(C); T=ND.gaussian_filter1d(np.gradient(C[:,:2],axis=0),6,axis=0); T/=np.hypot(*T.T)[:,None]; an=np.unwrap(np.arctan2(T[:,1],T[:,0])); kv=ND.gaussian_filter1d(np.gradient(an),30)/.5
        d,i=cKDTree(C[:,:2]).query(np.c_[xx.ravel(),zz.ravel()]); d=d.reshape(H,W); i=i.reshape(H,W); side=np.sign((xx-C[i,0])*T[i,1]-(zz-C[i,1])*T[i,0]); inn=np.clip(ND.gaussian_filter(side*-kv[i]*25,3),-1,1); h=C[i,2]; j=np.clip(i+np.round(2*(1.5*n2(2.4,81+ri)+1.0*n2(6,91+ri))).astype(int),0,len(C)-1); lv=C[j,3].astype(int)
        m=d-h-np.clip(h/8,.35,1.1)*(1.25*n2(6,1+ri)+1.0*n2(2.4,21+ri))<=0; b=(d-h)<best; LV=np.where(b,lv,LV); SL=np.where(b,C[i,4],SL); hw=np.where(b,h,hw); inner=np.where(b,inn,inner); best=np.where(b,d-h,best); wat|=m
    pm=np.zeros((H,W),bool)
    for p in c['ponds']:
        sx,sz=p['seed']; R=np.hypot(xx-sx,zz-sz); m=(gs+.35*n2(7,40)+.25*n2(3,41)+np.maximum(0,R-p['R']*.75)*.25<=p['cut'])&(R<p['R']*1.15)
        if 'ell' in p: ex,ez,ea,eb,rot=p['ell']; u=(xx-ex)*np.cos(rot)+(zz-ez)*np.sin(rot); v=-(xx-ex)*np.sin(rot)+(zz-ez)*np.cos(rot); th=np.arctan2(v/eb,u/ea); m=(m&('only' not in p))|(np.hypot(u/ea,v/eb)+.10*np.sin(2*th+sx)+.13*np.sin(3*th+sz)+.06*np.sin(5*th+sx)+.07*n2(9,42)+.05*n2(4,44)<.95)
        m=ND.gaussian_filter(m.astype(float),2.2)+.07*n2(3,43)>.5; l,_=ND.label(m); s=l==np.bincount(l[zz.shape[0]*0:][ (R<12)&m ].ravel(),minlength=2)[1:].argmax()+1 if ((R<12)&m).any() else m; s=ND.binary_fill_holes(s) if 'ell' not in p else s
        pm|=s; LV=np.where(ND.binary_dilation(s,iterations=40)&((best>6)|s),p['L'],LV); SL=np.where(s,.5,SL); wat|=s
    def run(m):                      # 가장 긴 곧은 물가
        r=0
        for ax in(0,1):
            for sg in(1,-1):
                a=m&~np.roll(m,sg,ax); a=(a if ax==0 else a.T).astype(np.int32); q=np.cumsum(a,1); r=max(r,int((q-np.maximum.accumulate(np.where(a==0,q,0),1)).max()))
        return r
    e1,e2=ND.distance_transform_edt(~wat)<4.5,ND.distance_transform_edt(wat)>7; gw=ND.gaussian_filter(wat.astype(float),1.6); cd=[ND.binary_opening(((gw+.19*n2(2.1,600+t)+.15*n2(4.0,700+t)>.5)&e1|e2)&(LV>-900),np.ones((3,3))) for t in range(10)]; rs=[run(m) for m in cd]; wat=cd[int(np.argmin(rs))]; print('  곧은 물가',rs)
    pm=wat&ND.binary_dilation(pm,iterations=7)&(best>3)|pm&wat
    isl=np.zeros((H,W),bool)
    for x,z,a,b in c['islands']: isl|=((xx-x)/a)**2+((zz-z)/b)**2+.35*n2(2.5,50)<1
    # 물 단 바위
    wl=np.where(wat,LV,999); hi=np.where(wat,LV,-999); lp=wat&(ND.minimum_filter(wl,5)<LV); big=wat&(LV-ND.minimum_filter(wl,5)>=12); lipr=lp&(n2(1.5,83)>np.where(big,c.get('lip',.85),.95)); isl|=lipr
    db=ND.distance_transform_edt(~built); wat&=~isl&(wold==-999); wat=ND.binary_opening(wat|(wold>-999),np.ones((3,3)))&(wold==-999)
    J=jpos(x0,x1,z0,z1); dj=cKDTree(J).query(np.c_[xx.ravel(),zz.ravel()])[0].reshape(H,W); near_keep=(db<=7)|(dj<8); print(k,c['name'],'| 지킬 것과 너무 가까워 뺀 물',int((wat&near_keep).sum()),'사람 등',len(J)); wat&=~near_keep; wat=ND.binary_opening(wat|(wold>-999),np.ones((3,3)))&(wold==-999)
    l,n=ND.label(wat|(wold>-999)); a=np.bincount(l[wat],minlength=n+1); wat&=a[l]>60; s_=ND.label(~(wat|(wold>-999)),np.ones((3,3)))[0]; a=np.bincount(s_.ravel()); land=~wat&(wold==-999); lipr|=land&(a[s_]<=14)&(s_>0); lipr|=land&ND.binary_dilation(lp,np.ones((3,3)),iterations=2)&ND.binary_dilation(wat,np.ones((3,3)),iterations=2); lipr&=land
    allw=wat|(wold>-999); LL=np.where(wold>-999,wold,LV); Do,ix=ND.distance_transform_edt(~wat,return_indices=True); Din=ND.distance_transform_edt(allw); Lw=LV[ix[0],ix[1]]; sl=SL[ix[0],ix[1]]; pn=pm[ix[0],ix[1]]; inn=np.where(pn,.45+.35*n2(14,9),inner+.25*n2(18,10))
    shelf=np.clip(2.4+3.8*inn+1.2*n2(7,11),.6,8.5)*np.clip(1.6-sl*1.1,.15,1); slope=np.where(sl>.55,sl*(1+.15*n2(6,12)),np.clip(.50-.30*inn+.13*n2(10,12),.2,1.1)); e=np.maximum(0,Do-shelf); G=Lw+np.maximum(0,slope*e+.012*slope*e**2+.6*n2(3.5,13)*np.clip(e/4,0,1)); G=np.where(lipr,Lw+(n2(1.2,84)>.2),G)
    lim=np.where(pn,c.get('lim',26 if c['theme']=='눈' else 34),55); G=G+np.maximum(0,Do-.5*lim)*.6*(Lw>-900); G=np.where(Do<lim,G,9999); cut=np.minimum(g,np.round(G)); lev=Lw-np.round(.45*np.maximum(0,Do-4+1.2*n2(4,15))); G2=np.where((Do<22)&(g<lev)&(lev-g<=6)&(sl<.7),lev,cut).astype(int); G2=np.where(wat,g,G2)
    kb=ND.binary_dilation(built,np.ones((3,3)),iterations=2); dk,ik=ND.distance_transform_edt(~kb,return_indices=True); gk=np.round(g[ik[0],ik[1]]-.62*dk-.5*n2(3,85)).astype(int); G2=np.where(~wat&(dk<16),np.maximum(G2,np.minimum(g,gk)),G2)
    if 'cone' in c:                  # 깎은 면이 위 땅에서 한 줄로 뚝 떨어지지 않게: 위 땅에서 비탈로 물려 내림(원래 땅보다 높이지는 않음)
        q=np.arange(-14,15); cz_,cx_=np.meshgrid(q,q,indexing='ij'); dd_=np.hypot(cz_,cx_); src=np.where(wat|(wold>-999),-999.,G2.astype(float)+1.6*n2(3,86)+1.2*n2(1.3,87)); co=np.full((H,W),-999.)
        for a_,b_,d_ in zip(cz_.ravel(),cx_.ravel(),dd_.ravel()):
            if 0<d_<=14: co=np.maximum(co,np.roll(src,(a_,b_),(0,1))-c['cone']*d_*(1+.22*n2c) if (n2c:=c.setdefault('_n',n2(5,88))) is not None else co)
        G2=np.where(~wat&(wold==-999)&(G2<g),np.maximum(G2,np.minimum(g,np.round(co))),G2).astype(int)
    mx=ND.maximum_filter(np.where(wat,LV,-99),3); rim=~wat&(G2<mx)&(wold==-999); print('  둑 높인 열',int(rim.sum()),int((mx-g)[rim].max(initial=0))); G2=np.where(rim,mx,G2)
    for C in Cs:
        q=allw[np.clip(C[:,1].astype(int)-z0,0,H-1),np.clip(C[:,0].astype(int)-x0,0,W-1)]; l,n=ND.label(~q); print('  끊긴 데',[(int(C[v[0].start,0]),int(C[v[0].start,1]),(v[0].stop-v[0].start)//2,int(C[v[0].start,3])) for v in ND.find_objects(l) if v[0].stop-v[0].start>5])
    dep=np.clip(np.round(1.5+.42*Din+.35*n2(4,16)),1,6).astype(int); ford=np.zeros((H,W),bool)
    for x,z,_ in c['fords']: ford|=np.hypot(xx-x,zz-z)<10
    mn=ND.minimum_filter(np.where(allw,LL,999),3); dep=np.where((ford&wat)|(mn<LV),1,dep)
    keep=kb|(dj<3.5)|(wold>-999); ch=(wat|(G2!=g)|lipr)&(Do<lim)&~keep; assert not (wat&keep).any()
    ed=ch&~wat; print('  물 칸',int(wat.sum()),'깎는 열',int((ed&(G2<g)).sum()),'평균',round(float((g-G2)[ed&(G2<g)].mean()),1),'최대',int((g-G2)[ed].max()),'돋운 열',int((ed&(G2>g)).sum()),int((G2-g)[ed].max()),'물 평균 깎기',round(float((g-LV)[wat].mean()),1),'길이',[len(C)//2 for C in Cs])
    return dict(g=g,G=np.where(ch,G2,g),wat=wat,LV=np.where(wat,LV,Lw),dep=dep,ch=ch,inn=inn,Do=Do,Din=Din,lipr=lipr&ch,sl=sl,ford=ford,wold=wold,LL=LL,allw=allw,built=built,top=top,tn=tn,J=J,small=small)
def build(k):
    c=자리.S[k]; B=c['box']; O=(B[0],B[4],B[2]); V=rdw(*B); assert V.min()>=0 and V.max()<65535; V=V.astype(np.uint16); P=plan(k,V,O); th=c['theme']; H,Z,X=V.shape; sh=(Z,X)
    nz=lambda s,seed:(lambda a:a/a.std())(ND.gaussian_filter(np.random.default_rng(c['seed']*7+seed).standard_normal(sh),s)); N=V.copy(); Y=np.arange(H)[:,None]; z,x=np.nonzero(P['ch']); A=V[:,z,x].copy(); R=A.copy(); g,G,LV=[P[q][z,x]-O[1] for q in('g','G','LV')]; wt=P['wat'][z,x]; dep=P['dep'][z,x]; LR=P['lipr'][z,x]
    fen=np.char.endswith(NM(),'_fence')[A]; T={q:TT[q][A] for q in('air','plant','tree','fluid')}; T['tree']|=fen; sol=~(T['air']|T['plant']|T['tree']|T['fluid']); top=np.where(wt,LV,G); bed=LV-dep
    STONE,AND,TUF,DIRT,GRASS,GRAV,CLAY,SAND,WATER=[SN(q) for q in('stone','andesite','tuff','dirt')]+[SN('grass_block',snowy='false')]+[SN('gravel'),SN('clay'),SN('sand'),SN('water',level='0')]; SUL=SN('sulfur') if th=='유황' else None
    R[(Y>top)&~T['tree']&(Y<=np.maximum(g,top)+4)]=AIR; R[(Y>np.minimum(top,g))&(Y<=g)&(Y>top)]=AIR; R[wt&(Y<=LV)&(Y>bed)]=WATER
    rk=nz(3.5,31)[z,x]+.5*np.sin((Y+nz(9,32)[z,x]*3)/3.1); rock=np.where(rk>1.25,AND,np.where(rk<-1.45,TUF,STONE)).astype(np.uint16)
    bm=np.where((nz(6,33)[z,x]>1.45)&(dep>=3),CLAY,GRAV) if th!='유황' else np.full(len(z),SUL); e=wt&(Y==bed); R[e]=np.broadcast_to(bm,R.shape)[e]; e=wt&(Y<bed)&(Y>=np.minimum(bed-4,g-1))&~sol; R[e]=rock[e]; e=wt&(Y==bed-1); R[e]=(np.where(sol&~np.isin(A,[GRAV,SAND]),A,rock) if th!='유황' else np.full(R.shape,SUL))[e]
    GF=np.where(P['wat'],P['LV'],np.where(P['ch'],P['G'],P['g'])).astype(float); gy,gx=np.gradient(ND.gaussian_filter(GF,.8)); steep=((np.hypot(gx,gy)+.15*nz(2,34))>1.05)[z,x]&~wt|LR
    # 겉흙은 원래 그 자리 겉(잔디·눈)을 그대로 이어 씀
    t0=V[np.clip(P['top'],0,H-1)[z,x],z,x]; nm=NM(); snowy=nm[t0]=='snow_block'; base=np.where(snowy,SN('snow_block'),GRASS) 
    Do=P['Do'][z,x]; bar=((P['inn']>.38)&(P['Do']<1.5+4.5*P['inn']+1.2*nz(3,35))&(nz(9,36)>-.5))[z,x]&(G<=LV+1)&~wt; rimS=(P['Do']<3.2+2.0*nz(6,37).clip(-1,1.6)+.8*nz(2,38))[z,x]&~wt
    chg=~wt; e=chg&(Y<=G)&(Y>G-4); cov=np.where(Y==G,base,DIRT)
    if th=='유황':
        q=np.where(P['allw'],P['LL'],-999); q2=np.where(P['allw'],P['LL'],999); st=ND.maximum_filter(q,13)>ND.minimum_filter(q2,13); rimS|=(st&(P['Do']<5.5+nz(3,39)))[z,x]; cov=np.where(rimS|steep,SUL,cov)
    else: cov=np.where(steep,rock,np.where(bar&(Y>=G-1)&(th=='풀'),GRAV,cov))
    R[e]=cov[e]; e=chg&(Y<=G-4)&(Y>np.minimum(g,G)-6)&~sol; R[e]=rock[e]; e=chg&(Y<=G-4)&(Y>g-1); R[e]=STONE
    # 큰 물떨어짐 뒤 벽: 윗물 밑을 아래 물 바닥까지 채움
    lo=ND.minimum_filter(np.where(P['allw'],P['LL'],999),7)[z,x]-O[1]; fz=(wt|LR)&(LV-lo>2)&(lo<900); b2=np.where(LR,G,bed); e=fz&(Y<=b2)&(Y>lo-2)&(~sol|(Y>=b2-1)); R[e]=(rock if SUL is None else np.full(R.shape,SUL))[e]
    N[:,z,x]=R; cc=(N!=V).any(0)
    for a in range(0,Z,128):
        for b in range(0,X,128):
            if not cc[a:a+128,b:b+128].any() or not TT['tree'][V[:,max(0,a-24):a+152,max(0,b-24):b+152]].any(): continue
            s=np.s_[:,max(0,a-24):a+152,max(0,b-24):b+152]; N[s]=treefix(N[s].astype(np.int32),V[s].astype(np.int32),cc[s[1:]],O)
    nm=NM(); fe=np.char.endswith(nm,'_fence'); near=ND.binary_dilation(cc,iterations=8); fc=np.argwhere(fe[N]&near[None]&fe[V]&~P['built'][None]); tr=TT['tree']; ea=TT['air']|TT['plant']|TT['fluid']
    for _ in range(4):
        d=[p for p in fc if p[0]>0 and fe[N[tuple(p)]] and not tr[N[p[0]-1:p[0]+2,max(0,p[1]-1):p[1]+2,max(0,p[2]-1):p[2]+2]].any() and (ea[N[p[0]-1,p[1],p[2]]] or fe[N[p[0]-1,p[1],p[2]]])]
        for p in d: N[tuple(p)]=AIR
        if not d: break
    def fl(A): l,n=ND.label(~(TT['air']|TT['plant']|TT['fluid'])[A],np.ones((3,3,3))); m=np.bincount(l.ravel(),minlength=n+1); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); m[e]=0; m[0]=0; return m[l]>0
    a=fl(N)&~fl(V); bad=a&~(TT['tree']|fe)[N]; print('  뜬 잎 걷음',int(a.sum()),'나무 아닌 뜬 것',collections.Counter(nm[N[bad]].tolist()).most_common(4)); N[a]=AIR
    return V,N,O,P,GF
def deco(k):
    c=자리.S[k]; th=c['theme']; V,N,O,P,GF=build(k); H,Z,X=V.shape; W=P['wat']; LV=P['LV']-O[1]; log=collections.Counter(); J=P['J']; rng=np.random.default_rng(c['seed']); at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); air=lambda p:bool(TT['air'][N[p]]); plant=lambda p:bool(TT['plant'][N[p]]); sh=(Z,X)
    nz=lambda s,seed:(lambda a:a/a.std())(ND.gaussian_filter(np.random.default_rng(c['seed']*13+seed).standard_normal(sh),s))
    def put(x,y,z,n,**p): N[at(x,y,z)]=SN(n,**p)
    SRC,F1,F8=[SN('water',level=str(i)) for i in(0,1,8)]; bad=[]; ap=lambda:TT['air']|TT['plant']
    for z,x in np.argwhere(W):
        y=LV[z,x]
        for a,b in((0,1),(0,-1),(1,0),(-1,0)):
            q,l=z+a,x+b
            if not(0<=q<Z and 0<=l<X) or not ap()[N[y,q,l]]: continue
            h=y-1
            while h>0 and ap()[N[h,q,l]]: h-=1
            if N[h,q,l]==SRC and h<y-1: N[h+1:y,q,l]=F8; N[y,q,l]=F1; log['흐르는 물 기둥']+=1
            elif N[h,q,l]!=F8: bad.append((int(l)+O[0],int(y)+O[1],int(q)+O[2],int(h)+O[1],nx(N[h,q,l])))
    print('  물이 샐 자리',len(bad),bad[:6]); fl=ND.binary_dilation(((N==F1)|(N==F8)).any(0),iterations=2); gnd=np.where(W|(P['wold']>-999),-1,GF.astype(int)-O[1]); ch=P['ch']; Do,inn,Din,dep=P['Do'],P['inn'],P['Din'],P['dep']; used=np.zeros(sh,bool); dd=lambda x,z:float(np.min(np.hypot(J[:,0]-x,J[:,1]-z))); PI=[]
    _w=np.where(P['allw'],P['LL'],999); _v=np.where(P['allw'],P['LL'],-999); stp=(ND.minimum_filter(_w,7)<P['LV'])|(ND.maximum_filter(_v,7)>P['LV'])
    for (x,z),(dx,dz),ln in c['piers']:
        q=np.argwhere(W&(Din>3.5)&~ND.binary_dilation(stp,iterations=4)); q=q[np.argmin(np.hypot(q[:,0]+O[2]-z,q[:,1]+O[0]-x))]; z,x=int(q[0])+O[2],int(q[1])+O[0]
        while W[z-O[2],x-O[0]]: x-=dx; z-=dz
        if P['wold'][z-O[2],x-O[0]]>-999: print('  잔교 못 놓음',x,z); continue
        y=int(LV[z+dz-O[2],x+dx-O[0]])+O[1]+1; px,pz=-dz,dx; log['잔교']+=1
        for i in range(-1,ln+1):
            for s in(-1,0,1):
                a,b=x+dx*i+px*s,z+dz*i+pz*s; p=at(a,y,b)
                if air(p) or plant(p): put(a,y,b,'spruce_slab',type='bottom',waterlogged='false'); used[b-O[2],a-O[0]]=1
                if plant(at(a,y+1,b)): N[at(a,y+1,b)]=AIR
        for i in(ln-3,ln):
            for s in(-2,2):
                a,b=x+dx*i+px*s,z+dz*i+pz*s
                if not W[b-O[2],a-O[0]]: continue
                h=y-1
                while TT['water'][N[at(a,h,b)]]: put(a,h,b,'stripped_spruce_log',axis='y'); h-=1
                put(a,y,b,'stripped_spruce_log',axis='y'); used[b-O[2],a-O[0]]=1
                if i==ln and s==2: put(a,y+1,b,'lantern',hanging='false',waterlogged='false')
        PI.append((x+dx*(ln-1),y+1,z+dz*(ln-1)))
    STN=[SN('stone'),SN('andesite'),SN('mossy_cobblestone'),SN('cobblestone')]; ST2=['stone','mossy_cobblestone','andesite','cobblestone']
    for cx,cz,ax in c['fords']:
        m=0
        for q in range(-19,20):
            for o in(0,1):
                w=int(round(1.6*np.sin(q/3.))); x,z=(cx+w+o,cz+q) if ax=='z' else (cx+q,cz+w+o)
                if W[z-O[2],x-O[0]] and q%4!=3 and not stp[z-O[2],x-O[0]]:
                    h=int(LV[z-O[2],x-O[0]])+O[1]
                    while TT['water'][N[at(x,h,z)]]: put(x,h,z,ST2[int(rng.integers(4))]); h-=1
                    m+=1; used[z-O[2],x-O[0]]=1
        log['디딤돌']+=m; log['여울']+=m>0
    if 'holes' in c:       # 얼음판과 낚시 구멍
        zz,xx=np.mgrid[O[2]:O[2]+Z,O[0]:O[0]+X]; op=np.zeros(sh,bool); lan=[]
        for hx,hz,r in c['holes']:
            q=np.argwhere(W&(Din>min(r+3,13 if r<10 else 18))); q=q[np.argmin(np.hypot(q[:,0]+O[2]-hz,q[:,1]+O[0]-hx))]; z0,x0=int(q[0]),int(q[1]); d=np.hypot(zz-O[2]-z0,(xx-O[0]-x0)*.88); h=(d+r*.20*nz(3.2,5)+r*.16*nz(1.8,9)-r*.16*np.cos(2*np.arctan2(zz-O[2]-z0,xx-O[0]-x0)-hx)<r)&W; h=ND.gaussian_filter(h.astype(float),.7)>.5; lb_=ND.label(h)[0]; h=lb_==lb_[z0,x0]; h=ND.binary_opening(h,np.ones((3,3))); op|=h
            if r<10:
                eg=ND.binary_dilation(h)&~h&W; left=h&~ND.binary_erosion(h); E=np.argwhere(eg); LE=[tuple(p) for p in np.argwhere(left)]
                while LE:
                    e=max(E.tolist(),key=lambda p:sum(abs(p[0]-a)+abs(p[1]-b)<=4 for a,b in LE)); n0=len(LE); LE=[p for p in LE if abs(e[0]-p[0])+abs(e[1]-p[1])>4]; lan.append(e)
                    if len(LE)==n0: break
                PI.append((int(x0),int(z0)))
        op=ND.binary_dilation(op,iterations=0) if 0 else op; ice=W&~op&~used; 
        if th=='살얼음': ice&=(Din<5.5+2.2*nz(7,6)+1.0*nz(3,7)); ice&=~ND.binary_dilation(used,iterations=4); l,n=ND.label(ice); a_=np.bincount(l.ravel()); ice&=a_[l]>25
        pk=np.zeros(sh,bool)
        if lan: pk=ND.gaussian_filter((ND.distance_transform_edt(~op)<9.5+1.5*nz(6,8)+1.3*nz(3,10)).astype(float),1.5)>.5
        for a,b in lan: pk|=(np.abs(zz-O[2]-a)+np.abs(xx-O[0]-b))<=5
        for z,x in np.argwhere(ice): N[LV[z,x],z,x]=SN('packed_ice') if pk[z,x] else SN('ice')
        for a,b in lan: N[LV[a,b]+1,a,b]=SN('lantern',hanging='false',waterlogged='false'); log['등']+=1
        for n_,p_ in enumerate(PI):      # 구멍 북쪽, 등이 없는 얼음 위 낚시 자리
            if len(p_)==2:
                x0,z0=p_; z_=z0
                while not ice[z_,x0]: z_-=1
                f=[(z_-d_,x0+e_) for d_ in(0,1) for e_ in(0,1,-1,2,-2) if ice[z_-d_,x0+e_] and not any((a,b)==(z_-d_,x0+e_) for a,b in lan)][0]; PI[n_]=(f[1]+O[0],int(LV[f])+O[1]+1,f[0]+O[2])
        log['얼음']=int(ice.sum()); log['열린 물']=int((W&~ice).sum()); used|=ice
    cand=np.argwhere(ch&~W&(Do<3)&(inn<.25)&~used&~fl); cand=cand[rng.permutation(len(cand))]; got=[]; main=SN('sulfur') if th=='유황' else None
    for z,x in cand:
        if len(got)>=c['rocks']: break
        if any(np.hypot(z-a,x-b)<24 for a,b in got) or dd(x+O[0],z+O[2])<9 or z<5 or x<5 or z>Z-6 or x>X-6 or used[z-3:z+4,x-3:x+4].any(): continue
        got.append((z,x)); RK=[]; r=rng.uniform(1.3,2.5); y0=int(LV[z,x])
        for a in range(-3,4):
            for b in range(-3,4):
                for q in range(-3,3):
                    if (a/r)**2+(b/(r*rng.uniform(.9,1.15)))**2+(q/(r*.8))**2<1+.2*rng.random():
                        p=(y0+q,z+a,x+b)
                        if (TT['air']|TT['plant']|TT['water'])[N[p]] and not TT['tree'][N[p]]: RK.append(p); N[p]=main if main is not None else STN[0] if rng.random()<.62 else STN[1] if rng.random()<.6 or th!='풀' else STN[2]
        for p in RK:
            h=p[0]-1
            while h>0 and (TT['water']|TT['plant'])[N[h,p[1],p[2]]]: N[h,p[1],p[2]]=main if main is not None else STN[0]; h-=1
        log['바위']+=1
    if th in('풀','살얼음'): 꾸밈풀(k,V,N,O,P,W,LV,fl,used,gnd,rng,nz,log,dd,SRC)
    lg_=np.array([q.endswith(('_log','_wood','_stem')) for q in NM()]); S3=np.ones((3,3,3)); l,n=ND.label(TT['tree'][N],S3); q=np.bincount(l.ravel(),minlength=n+1); h=np.bincount(l[lg_[N]],minlength=n+1); e=np.unique(np.r_[l[0].ravel(),l[-1].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); q=(q<60)&(h==0); q[e]=0; q[0]=0
    l0,n0=ND.label(TT['tree'][V],S3); h0=np.bincount(l0[lg_[V]],minlength=n0+1); old=np.unique(l[(TT['tree'][V])&(h0[l0]==0)]); q[old]=0; log['줄기 없는 잎 걷음']=int(q[l].sum()); N[q[l]]=AIR
    for tx,tz in c.get('나무걷기',[]):  # 반쯤 잘려 보기 싫은 나무를 통째로 걷음
        s_=np.s_[:,max(0,tz-O[2]-26):tz-O[2]+27,max(0,tx-O[0]-26):tx-O[0]+27]; A_=N[s_]; lg=lg_[A_]; l,_=ND.label(lg,S3); v=l.copy(); zz_,xx_=np.mgrid[0:A_.shape[1],0:A_.shape[2]]; near_=np.hypot(zz_+max(0,tz-O[2]-26)-(tz-O[2]),xx_+max(0,tx-O[0]-26)-(tx-O[0]))<=5; v[:,~near_]=0; i=np.bincount(v[v>0]).argmax(); ix_=ND.distance_transform_edt(~lg,return_distances=False,return_indices=True); m=TT['tree'][A_]&(l[tuple(ix_)]==i); print('  나무 통째로',(tx,tz),'줄기',int((l==i).sum()),'모두',int(m.sum())); A_[m]=AIR; log['통째로 걷은 나무']+=1
    def 잎정리(st):                  # 줄기에 이어지지 않게 된 작은 잎 덩이(원래부터 그랬던 것은 둠)
        l,n=ND.label(TT['tree'][N],st); q=np.bincount(l.ravel(),minlength=n+1); h=np.bincount(l[lg_[N]],minlength=n+1); l0,n0=ND.label(TT['tree'][V],st); h0=np.bincount(l0[lg_[V]],minlength=n0+1); had=np.unique(l[TT['tree'][V]&(h0[l0]>0)]); z_=np.zeros(n+1,bool); z_[had]=1; z_[0]=0; q=(q<60)&(h==0)&z_; e=np.unique(np.r_[l[0].ravel(),l[-1].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]); q[e]=0; r=int(q[l].sum()); N[q[l]]=AIR; return r
    for st in(None,S3,None,S3): log['떨어진 잎 걷음']+=잎정리(st)
    for a0,a1_,b0,b1 in c.get('틈',[]):
        import 틈; s_=np.s_[:,b0-O[2]:b1-O[2],a0-O[0]:a1_-O[0]]; N[s_]=틈.fill(N[s_].astype(np.int32),V[s_].astype(np.int32),list(io.REG.keys),P['g'][s_[1:]]-O[1],SN('stone'),SN('stone'),np.zeros((b1-b0,a1_-a0),bool))
    b=TT['plant'][N[1:]]&TT['air'][N[:-1]]&(N!=V)[1:]; N[1:][b]=AIR
    for _ in range(2):
        K=list(io.REG.keys)+['?']; lo=np.array([bool(re.search('half=lower',q)) for q in K])&np.r_[TT['plant'],False][:len(K)]; hi=np.array([bool(re.search('half=upper',q)) for q in K])&np.r_[TT['plant'],False][:len(K)]; nr=ND.maximum_filter((N!=V).any(0),3); a=lo[N]; a[:-1]&=~hi[N[1:]]; b=hi[N]; b[1:]&=~lo[N[:-1]]; N[(a|b)&nr]=AIR
    nat=natural()|np.char.endswith(NM(),'_fence'); z_=(N!=V)&~nat[V]; print('  지은 것 바뀐 칸',int(z_.sum()),collections.Counter(NM()[V[z_]].tolist()).most_common(5),[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in np.argwhere(z_)[:5]]); print(' ',dict(log),'자리',PI); return V,N,O,P,PI
def 꾸밈풀(k,V,N,O,P,W,LV,fl,used,gnd,rng,nz,log,dd,SRC):
    H,Z,X=V.shape; ch=P['ch']; Do,Din,dep=P['Do'],P['Din'],P['dep']; nm=NM(); fe=np.char.endswith(nm,'_fence'); tr=TT['tree']|fe; lost=tr[V]&~tr[N]; logm=np.array([q.endswith(('_log','_wood')) for q in nm]); l,n=ND.label(tr[V],np.ones((3,3,3))); tot=np.bincount(l.ravel(),minlength=n+1); ls=np.bincount(l[lost],minlength=n+1); tpl=[]; so=~(TT['air']|TT['plant']|TT['fluid'])
    for a,s in enumerate(ND.find_objects(l),1):
        if tot[a]>4200 or tot[a]<60 or (ls[a]<40 and len(tpl)>14): continue
        m=l[s]==a; v=V[s]; lg=m&logm[v]; oy,oz,ox=s[0].start,s[1].start,s[2].start
        if lg.sum()<4 or oz<2 or ox<2 or s[1].stop>Z-2 or s[2].stop>X-2: continue
        bs=np.array([p for p in np.argwhere(lg) if p[0]+oy>0 and so[V[p[0]+oy-1,p[1]+oz,p[2]+ox]] and not tr[V[p[0]+oy-1,p[1]+oz,p[2]+ox]]])
        if not len(bs) or np.ptp(bs[:,1])>4 or np.ptp(bs[:,2])>4: continue
        if any('birch' in q for q in set(nm[v[m]].tolist())): continue
        b0=bs[np.argmin(bs[:,0])]; tpl.append((np.argwhere(m)-b0,v[m]))
    want=int((ls>=40).sum()); pl=[]
    if tpl and want:
        flat=ND.maximum_filter(gnd,5)-ND.minimum_filter(np.where(W,999,gnd),5)<=2; cand=np.argwhere(ch&~W&(Do>3.5)&(Do<28)&flat&~used&~fl); cand=cand[rng.permutation(len(cand))]; grass=SN('grass_block',snowy='false')
        for z,x in cand:
            if len(pl)>=want: break
            y=int(gnd[z,x])
            if N[y,z,x]!=grass or dd(x+O[0],z+O[2])<12 or any(np.hypot(z-a,x-b)<11 for a,b in pl): continue
            c_,v=tpl[int(rng.integers(len(tpl)))]; p=c_+[y+1,z,x]
            if p[:,0].max()>=H or p[:,0].min()<0 or p[:,1].min()<1 or p[:,2].min()<1 or p[:,1].max()>=Z-1 or p[:,2].max()>=X-1: continue
            T_=N[p[:,0],p[:,1],p[:,2]]; hit=~(TT['air']|TT['plant'])[T_]; lg=logm[v]
            if (hit&lg&(c_[:,0]>0)).any() or hit.sum()>len(c_)*.04 or (used[p[:,1],p[:,2]]&(c_[:,0]<7)).any(): continue
            q=~hit; N[p[q,0],p[q,1],p[q,2]]=v[q]
            for q_ in p[lg&(c_[:,0]<=0)]:
                h=q_[0]-1
                while h>0 and (TT['air']|TT['plant'])[N[h,q_[1],q_[2]]]: N[h,q_[1],q_[2]]=SN('dirt'); h-=1
            pl.append((z,x))
    log['걷힌 나무']=want; log['옮겨 심은 나무']=len(pl); a1,a2,a3,a4=[nz(s,700+i) for i,s in enumerate((5,4,6,9))]; u=rng.random((Z,X)); SG,LP,SC,GV=SN('seagrass'),SN('lily_pad'),SN('sugar_cane',age='0'),SN('gravel'); fl_=['oxeye_daisy','cornflower','poppy','azure_bluet','dandelion']; cold=자리.S[k]['theme']!='풀'
    for z,x in np.argwhere(ch):
        if used[z,x]: continue
        y=LV[z,x]; A=TT['air']
        if W[z,x]:
            if fl[z,x] or N[y,z,x]!=SRC: continue
            b=y-dep[z,x]
            if dep[z,x]>=2 and a1[z,x]>.15 and u[z,x]<.34 and N[b+1,z,x]==SRC: N[b+1,z,x]=SG; log['물풀']+=1
            elif not cold and a2[z,x]>1.25 and Din[z,x]<6 and u[z,x]>.72 and A[N[y+1,z,x]]: N[y+1,z,x]=LP; log['연잎']+=1
            continue
        h=int(gnd[z,x])
        if h<0 or h+4>=H or not A[N[h+1,z,x]]: continue
        s=nx(N[h,z,x])
        if not cold and s in('grass_block','gravel') and h==y and a3[z,x]>.75 and u[z,x]<.62 and any(0<=z+a<Z and 0<=x+b<X and W[z+a,x+b] and N[y,z+a,x+b]==SRC for a,b in((0,1),(1,0),(0,-1),(-1,0))):
            if s=='gravel': N[h,z,x]=SN('dirt')
            for q in range(1,2+int(rng.integers(1,3))):
                if A[N[h+q,z,x]]: N[h+q,z,x]=SC
                else: break
            log['사탕수수']+=1
        elif s=='grass_block':
            if u[z,x]<.46: N[h+1,z,x]=SN('short_grass'); log['풀']+=1
            elif u[z,x]<.55 and A[N[h+2,z,x]]: N[h+1,z,x]=SN('tall_grass',half='lower'); N[h+2,z,x]=SN('tall_grass',half='upper'); log['키 큰 풀']+=1
            elif not cold and a4[z,x]>.7 and u[z,x]<.63: N[h+1,z,x]=SN(fl_[int(a1[z,x]*3+10)%5]); log['꽃']+=1
if __name__=='__main__':
    for k in sys.argv[1:]:
        t0=time.time(); V,N,O,P,PI=deco(k); y,z,x=np.nonzero(N!=V); u,i=np.unique(np.r_[V[y,z,x],N[y,z,x]],return_inverse=True); n=len(y)
        np.savez_compressed(f'_{k}.npz',c=np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); np.save(f'_V{k}.npy',V); np.save(f'_N{k}.npy',N); json.dump(list(io.REG.keys),open(f'_이름{k}.json','w')); np.savez_compressed(f'_면{k}.npz',**{q:P[q] for q in('g','G','wat','LV','dep','ch','allw','wold','built','Din','lipr')},PI=np.array(PI or [(0,0,0)]))
        topmap(N.astype(np.int32),O,f'블록_{k}.png',2 if k in'12' else 5,50 if k in'12' else 20); print(k,'칸',n,'리전',sorted({(int(a)>>9,int(b)>>9) for a,b in zip(x+O[0],z+O[2])}),round(time.time()-t0),'초')
