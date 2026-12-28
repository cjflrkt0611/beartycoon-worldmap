"""계획_땅.npz + 덧칸.npz → 새리전/r.*.mca (지금 정본에서 바뀐 청크만 새로). 정본에는 쓰지 않음. 짓기.py [프로세스]"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json,struct,hashlib,time; from concurrent.futures import ProcessPoolExecutor
X0,NX,NZ=3400,2500,1500; NEWD=ED.parent/'30-0'/'새리전'; G_=mod('G',WS/'Source/15-1_고침.py'); I4=lambda n:(3,struct.pack('>i',int(n)))
SNOWY={'snowy_plains','snowy_taiga','frozen_river','snowy_beach','ice_spikes'}
def noise(s,seed):
    r=np.random.default_rng(seed); n=ndi.zoom(r.standard_normal((int(NZ/s)+5,int(NX/s)+5)),s,order=3)[int(s):int(s)+NZ,int(s):int(s)+NX]; return (n/n.std()).astype(np.float32)
def surface():
    """윗면·겉 재질 번호(0 눈 1 돌 2 안산암 3 응회암 4 자갈 5 얼음 6 단단한 얼음 7 옛 겉 그대로 8 온천 바위 9 거친 흙 10 포드졸 11 잔디)"""
    D=np.load('계획_땅.npz'); m,H=D['m'],D['H']; f=np.where(m,D['f'],H).astype(np.float32); g=np.hypot(*np.gradient(ndi.gaussian_filter(f,1.3))); n1,n2=noise(9,201),noise(4,202); r=np.random.default_rng(7).random(m.shape)
    t=np.zeros(m.shape,np.int8); hutz=np.zeros_like(m); hutz[290:470,250:460]=1; rock=(g>1.36+noise(20,203)*.14+hutz*.5)|D['bluff']; lb_,k_=ndi.label(D['bluff']); big=(np.bincount(lb_.ravel())>90)[lb_]; mx=np.where(n1+n2*.5>.55,2,np.where(n1+n2*.5<-1.0,3,1)); t[rock]=mx[rock]; t[~rock&(g>.9)&(n2>.3)]=4
    hgsnow=(D['bluff']&big&(g<.8)&(n2>-.2)); t[hgsnow]=0
    tr=np.zeros(m.shape,bool); T=np.load('나무자리.npy'); tr[T[:,1],T[:,0]-X0]=1; near=ndi.distance_transform_edt(~tr)<5; pat=near&(noise(6,204)>.75)&(t==0); t[pat]=np.where(n2[pat]>0,10,9)
    t[D['pond']]=np.where((n1>.2)|(n2>1),6,5)[D['pond']]; t[D['sled']]=6; t[D['rim']]=8; w=D['warm']; t[w]=np.where(n2>.6,4,np.where(n1>0,11,9))[w]
    di=ndi.distance_transform_edt(m); keep=m&(np.abs(H-D['nat'])<=3)&(di<20+noise(11,205)*9)&(D['rig']==0)&~D['sled']&(D['water']<-900)&~D['rim']&(D['bank']>11); keep[600:800,60:290]=0; t[keep]=7
    return D,t
ERS=json.load(open('지울칸.json')) if Path('지울칸.json').exists() else []
if True: D_,TOP=surface(); O=np.load('덧칸.npz')
def work(a):
    rx,rz=a; f=Path('바탕리전')/f'r.{rx}.{rz}.mca'; raw=f.read_bytes(); cnt=collections.Counter(); Y=np.arange(-64,320)[:,None,None]; R=lambda s:int(ids(['minecraft:'+s])[0]); AIR=R('air')
    mat=np.array([R(s) for s in('snow_block','stone','andesite','tuff','gravel','ice','packed_ice','stone','smooth_basalt','coarse_dirt','podzol[snowy=false]','grass_block[snowy=false]')]); SN=[AIR]+[R(f'snow[layers={i}]') for i in range(1,8)]; SN=np.array(SN); ST=R('stone'); DI=R('dirt'); FERN,BUSH,GR,LL=R('fern'),R('sweet_berry_bush[age=2]'),R('short_grass'),R('leaf_litter[facing=north,segment_amount=3]'); PDS=R('podzol[snowy=true]')
    kid=ids(O['keys']); c=O['c']; q=(c[:,0]>>9==rx)&(c[:,2]>>9==rz); c=c[q]; s=kid[O['s'][q]]; e=O['clear']; q=(e[:,0]>>9==rx)&(e[:,2]>>9==rz); e=e[q]
    ch=lambda w:((w[:,2]&511)>>4)*32+((w[:,0]&511)>>4); co=ch(c); eo=ch(e); BE=json.load(open('덧엔티티.json')); P={}; seen=0; diff=[]
    for i in range(1024):
        cz,cx=rz*512+(i//32)*16,rx*512+(i%32)*16; sx,sz=cx-X0,cz; m=np.zeros((16,16),bool); inside=0<=sx and sx+16<=NX and sz+16<=NZ and sz>=0
        W=np.s_[max(sz,0):max(min(sz+16,NZ),0),max(sx,0):max(min(sx+16,NX),0)]; off=np.s_[max(-sz,0):max(-sz,0)+(W[0].stop-W[0].start),max(-sx,0):max(-sx,0)+(W[1].stop-W[1].start)]
        if W[0].stop>W[0].start and W[1].stop>W[1].start: m[off]=D['m'][W]
        ci,ei=np.flatnonzero(co==i),np.flatnonzero(eo==i)
        if not m.any() and not len(ci) and not len(ei): continue
        def g(k,fill=0): z=np.full((16,16),fill,D[k].dtype); z[off]=D[k][W]; return z
        nm,root=io.parse(io.payload(raw,i)); v=io.chunk_volume(root).copy(); old=v.copy(); T=C.tables(); hg=C.colmaps(v)['hg'].astype(int)-64; H=g('H'); rig=g('rig'); dy=g('dyc'); fr=g('fr'); wt=g('water',-999); t=np.zeros((16,16),np.int8); t[off]=TOP[W]; nat=g('nat')
        pl=m&(rig==0); solid=~(T['air'][v]|T['plant'][v]|T['fluid'][v]|T['tree'][v]); topold=np.take_along_axis(v,(hg+64)[None],0)[0]; ab=np.take_along_axis(v,(hg+65)[None],0)[0]; ab2=np.take_along_axis(v,(hg+66)[None],0)[0]
        # 맨땅 열
        in_=(Y<=H)&pl; v=np.where(in_&((Y>H-4)|(Y>np.minimum(hg,nat)-2)|~solid),ST,v); v=np.where((Y>H)&pl,AIR,v)
        tp=np.where(t==7,np.where(solid[(hg+64).clip(0,383),np.arange(16)[:,None],np.arange(16)],topold,mat[0]),mat[t]); zz,xx=np.nonzero(pl); v[H[zz,xx]+64,zz,xx]=tp[zz,xx]
        rs=np.random.default_rng((rx*31+rz)*1024+i).random((16,16)); up=np.where(np.isin(t,(0,1,2,3,4,9)),SN[fr],AIR); up=np.where((t==0)&(fr==0)&(rs<.12),SN[1],up); up=np.where((t==10),np.where(rs<.35,FERN,np.where(rs<.45,BUSH,np.where(rs<.6,SN[1],AIR))),up); up=np.where((t==9)&(rs<.3),LL,up); up=np.where((t==11),np.where(rs<.45,GR,np.where(rs<.6,FERN,AIR)),up); up=np.where((t==9)&(rs>.55)&(fr==0),SN[1],up); nk=T['plant'][ab]&~T['plant'][ab2]; up=np.where((t==7),np.where(nk,ab,AIR),up); up=np.where((t==4)&(fr>2),SN[2],up)
        up=np.where(np.isin(t,(1,2,3))&(rs<.5),AIR,up); v[H[zz,xx]+65,zz,xx]=up[zz,xx]
        # 통째로 옮기는 열
        for z,x in np.argwhere(m&(rig>0)):
            d=int(dy[z,x]); b=int(min(hg[z,x],nat[z,x]))-12+64; col=old[:,z,x]; n=col.copy()
            if d<0: n[b+d:384+d]=col[b:]; n[384+d:]=AIR
            elif d>0: n[b+d:]=col[b:384-d]; n[b:b+d]=ST
            v[:,z,x]=n
        for A,val in((e[ei],None),(c[ci],s[ci])):
            if len(A): 
                yy,z_,x_=A[:,1]+64,A[:,2]&15,A[:,0]&15
                if val is None: k=~(m[z_,x_]); v[yy[k],z_[k],x_[k]]=AIR
                else: v[yy,z_,x_]=val
        for x,y,z in ERS:
            if x>>4==cx>>4 and z>>4==cz>>4: v[y+64,z&15,x&15]=AIR
        # 뜬 눈 겹·풀 정리: 바뀐 열에서 밑이 빈 것
        T=C.tables(); ch_=(v!=old).any(0); pln=T['plant'][v]&~T['tallp'][v]; bad=pln.copy(); bad[1:]&=T['air'][v[:-1]]; bad&=ch_; 
        for _ in range(3): v[bad]=AIR; pln=T['plant'][v]&~T['tallp'][v]; bad=pln; bad[1:]&=T['air'][v[:-1]]; bad&=ch_
        ic=T['ice'][v] if 'ice' in T else np.isin(np.array(io.REG.names),['ice','packed_ice','blue_ice'])[v]; s_=np.isin(np.array(io.REG.names),['snow'])[v]; b_=np.zeros_like(s_); b_[1:]=s_[1:]&ic[:-1]; b_&=ch_; v[b_]=AIR
        dd=v!=old
        # 엔티티 블록
        et,arr=root['block_entities'][1] if 'block_entities' in root else (10,[]); na=[]
        for b_ in arr:
            x,y,z=[io.gint(b_,k) for k in 'xyz']; zi,xi=z&15,x&15
            if m[zi,xi] and rig[zi,xi]>0 and y>=min(hg[zi,xi],nat[zi,xi])-12: b_=dict(b_); b_['y']=I4(y+int(dy[zi,xi])); na.append(b_); cnt['BE옮김']+=1
            elif not dd[y+64,zi,xi]: na.append(b_)
            else: cnt['BE지움']+=1
        for n_,x,y,z,it in BE:
            if x>>4==cx>>4 and z>>4==cz>>4: q_=G_.be_new({'후':n_,'x':x,'y':y,'z':z}); na.append(q_); cnt['BE새']+=1; it and q_.__setitem__('Items',(9,(10,[{'Slot':(1,bytes([k*2+1])),'id':(8,'minecraft:'+w),'count':I4(n)} for k,(w,n) in enumerate(it)])))
        root['block_entities']=(9,(10,na))
        for k in('fluid_ticks','block_ticks'):
            if k in root: et,ar=root[k][1]; root[k]=(9,(et,[q for q in ar if not dd[io.gint(q,'y')+64,io.gint(q,'z')&15,io.gint(q,'x')&15]]))
        # 바이옴: 새 눈밭 위는 눈 내리는 들로
        qm=((m&(t!=7)).reshape(4,4,4,4).sum((1,3))>=8).ravel(); ob=io.chunk_biomes(root); bb=ob.copy(); names=io.BIO.names; sp=io.BIO.get('snowy_plains')
        lu=np.array([sp if b.split(':')[1] not in SNOWY else k for k,b in enumerate(names)]); 
        for k in np.flatnonzero(qm): w=bb[:,k::16]; bb[:,k::16]=np.where(w>=0,lu[w],w)
        if (bb!=ob).any(): cnt['바이옴 섹션']+=io.store_biomes(root,bb,ob)
        if not dd.any() and (bb==ob).all(): continue
        io.store_volume(root,v,old); na_=~T['air'][v]; h_=384-np.argmax(na_[::-1],axis=0); h_[~na_.any(0)]=0; hms=root['Heightmaps'][1]; hms['WORLD_SURFACE']=(12,io.pack_heightmap(h_)); [hms.pop(k,None) for k in('MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES','OCEAN_FLOOR')]
        for sc in root['sections'][1][1]: [sc.pop(k,None) for k in('BlockLight','SkyLight')]
        root['isLightOn']=(1,b'\x00'); P[i]=io.serialize(nm,root); cnt['칸']+=int(dd.sum()); cnt['청크']+=1
        w=T['water'][v]&(ch_[None]); sd=T['air'][v]; lk=(w[:,1:]&sd[:,:-1]).sum()+(w[:,:-1]&sd[:,1:]).sum()+(w[:,:,1:]&sd[:,:,:-1]).sum()+(w[:,:,:-1]&sd[:,:,1:]).sum()+(w[1:]&sd[:-1]).sum(); cnt['물 옆 빈칸']+=int(lk); f_=T['fall'][v]; cnt['뜬 자갈']+=int((f_[1:]&T['air'][v[:-1]]&ch_).sum())
    if P: NEWD.mkdir(exist_ok=True); g_=NEWD/f.name; g_.write_bytes(raw); io.write_region(g_,raw,P)
    return f.name,hashlib.sha256(raw).hexdigest(),dict(cnt)
D={k:D_[k] for k in D_.files}
if __name__=='__main__':
    t0=time.time(); H_={}; tot=collections.Counter()
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 6) as ex:
        for n,h,c in ex.map(work,[(x,z) for x in range(6,12) for z in range(3)]):
            if c.get('청크'): H_[n]=h
            tot.update(c)
    json.dump(H_,open('바탕해시.json','w'),indent=1); np.save('겉.npy',TOP); print(dict(tot),'리전',len(H_),round(time.time()-t0),'초')
