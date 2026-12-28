"""고목 둘레 빈터(예전 큰 수관 밑)를 둘레 숲과 같은 나무로 채움: 안_고목길.npz → 안_고목숲길.npz (정본 쓰기 0)"""
import sys,time,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; from scipy.spatial import cKDTree; t0=time.time()
V,O=rd('안_고목길.npz'); A,_=rd('_고목지금.npz'); X0,Y0,Z0=O; H,Z,X=V.shape; r=np.random.default_rng(31); S8=np.ones((3,3,3)); TT=C.tables()
N=Nm(V); wood=N.end(('_log','_wood')); leaf=N.end(('_leaves',)); small=wood&~N.isin(['dark_oak_wood','dark_oak_log'])
air=(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]|leaf|wood; soilN=['grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt','stone','andesite','tuff','gravel','mud','mossy_cobblestone','cobblestone','calcite','granite','diorite','sand','clay','snow_block']
soil=N.isin(soilN); G=np.where(soil[:130].any(0),129-np.argmax(soil[:130][::-1],0),0); built=(~air&~soil)&(np.arange(H)[:,None,None]>G[None]-1)&(np.arange(H)[:,None,None]<G[None]+14); built2=ND.binary_opening(built.any(0),np.ones((2,2))); print('만든 것 열',int(built2.sum()))
tp=np.take_along_axis(V,G[None],0)[0]; road=np.isin(NM[tp],['mossy_cobblestone','cobblestone','stone_bricks','mossy_stone_bricks']); d=np.load('_고목길.npz'); LN=np.zeros((Z,X),bool); LN[2720-Z0:2960-Z0,980-X0:1260-X0]=d['LN']; wat=N.isin(['water']).any(0)
# 본보기 나무: 작은 나무 줄기 덩이 + 6칸 안 가장 가까운 줄기의 잎
lb,n=ND.label(small,S8); sl=ND.find_objects(lb); cnt=np.bincount(lb.ravel()); T=[]
canopy=(leaf|wood).any(0)
for i in range(1,n+1):
    if not 14<=cnt[i]<=420: continue
    s=sl[i-1]; h=s[0].stop-s[0].start; w=max(s[1].stop-s[1].start,s[2].stop-s[2].start)
    if not(7<=h<=24 and w<=19): continue
    m=9; y0,y1=s[0].start,min(H,s[0].stop+7); z0,z1=s[1].start-m,s[1].stop+m; x0,x1=s[2].start-m,s[2].stop+m
    if z0<0 or x0<0 or z1>Z or x1>X: continue
    L_=lb[y0:y1,z0:z1,x0:x1]; own=L_==i; oth=(wood[y0:y1,z0:z1,x0:x1])&~own; lf=leaf[y0:y1,z0:z1,x0:x1]; da=ND.distance_transform_edt(~own); do=ND.distance_transform_edt(~oth) if oth.any() else np.full(own.shape,99.); mine=lf&(da<=6.5)&(da<=do); foreign=lf&(da<=3)&(do<da)
    base=np.argwhere(own[:3].any(0)); c=base.mean(0); yb=y0; g=G[z0:z1,x0:x1][int(c[0]),int(c[1])]
    if abs(g-yb)>3 or mine.sum()<60 or foreign.sum()>mine.sum()*.12: continue
    l2,k2=ND.label(own|mine,S8); keep=(l2==np.bincount(l2.ravel())[1:].argmax()+1); q=np.argwhere(keep&(own|mine)); ids_=V[y0:y1,z0:z1,x0:x1][tuple(q.T)]; q=q-[0,int(round(c[0])),int(round(c[1]))]; q[:,0]+=y0-g; R_=np.percentile(np.hypot(q[:,1],q[:,2]),92); T.append((q,ids_,R_,h,int(cnt[i])))
print('본보기 나무',len(T),'반지름',np.percentile([t[2] for t in T],[0,50,100]).round(1),'높이',np.percentile([t[3] for t in T],[0,50,100]),round(time.time()-t0,1))
# 채울 자리: 고목 중심 둘레 분지(절벽 안쪽), 수관·만든 것·길·물에서 떨어진 곳
yy,xx=np.mgrid[0:Z,0:X]; rr=np.hypot(xx+X0-1022,yy+Z0-2868); g_=G+Y0; gy,gx=np.gradient(ND.gaussian_filter(G.astype(float),2)); slope=np.hypot(gy,gx); ring=(rr<255)&(g_<6)&(slope<.75)&~wat; ring=ND.binary_opening(ring,np.ones((5,5))); 
low=(leaf|wood)&(np.arange(H)[:,None,None]<G[None]+30); cov=low.any(0); out=(rr>262)&(rr<310)&(slope<.75)&~wat; print('수관 덮임: 분지',round(float(cov[ring].mean()),2),'바깥 숲',round(float(cov[out].mean()),2))
trunk=(small&(np.arange(H)[:,None,None]<G[None]+5)).any(0)|((wood&~small)&(np.arange(H)[:,None,None]<G[None]+7)).any(0); dT=ND.distance_transform_edt(~trunk); dB=ND.distance_transform_edt(~ND.binary_dilation(built2,iterations=1)); dR=ND.distance_transform_edt(~(LN|road)); dW=ND.distance_transform_edt(~wat); dC=ND.distance_transform_edt(~cov)
ok=ring&np.isin(NM[tp],['grass_block','podzol','dirt','moss_block','coarse_dirt','rooted_dirt']); crown=((wood&~small)|N.isin(['dark_oak_leaves']))[95:].any(0); crown=ND.binary_erosion(crown,iterations=10); nz_=ND.gaussian_filter(r.standard_normal((Z,X)),11); nz_/=nz_.std(); glade=nz_>.75; print('고목 수관 밑',round(float(crown[ring].mean()),2)); pts=np.argwhere(ok&(dT>6)&(dB>8)&(dR>4)&(dW>6)&(dC>2.5)&~glade&~(crown&(nz_>-.6))); r.shuffle(pts); pts=pts[np.argsort(-dC[pts[:,0],pts[:,1]]//4,kind='stable')]; R=V.copy(); free=(TT['air']|TT['plant'])[R]|N.isin(['leaf_litter','moss_carpet','vine']); occ=cov.copy(); dcn=dC.copy()
REG=io.REG
def rotid(i):
    nme=NM[i]
    if not nme.endswith(('_log','_wood')): return i
    for ax,bx in(('x','z'),('z','x')):
        if REG.get(nme,axis=ax)==i: return REG.get(nme,axis=bx)
    return i
rot={}; placed=[]; used=np.zeros((0,2)); 
for p in pts:
    a,b=p; rad=dcn[a,b]
    if len(placed) and np.min(np.hypot(*(used-p).T))<9.5+2.2*nz_[a,b]+r.random()*3: continue
    if occ[a,b]: continue
    cand=[k for k in range(len(T)) if T[k][2]<=min(rad+2.2,10.5)]
    if not cand: continue
    k=cand[r.integers(len(cand))]; q,idd,Rd,h,_c=T[k]; q=q.copy(); idd=idd.copy(); ro=int(r.integers(4)); 
    for _ in range(ro): q=np.c_[q[:,0],q[:,2],-q[:,1]]; idd=np.array([rot.setdefault(int(u),rotid(int(u))) for u in idd])
    if r.random()<.5: q=np.c_[q[:,0],-q[:,1],q[:,2]]
    P=np.c_[q[:,0]+G[a,b],q[:,1]+a,q[:,2]+b]; wd=np.array([NM[u].endswith(('_log','_wood')) for u in idd]); inb=(P[:,1]>=0)&(P[:,1]<Z)&(P[:,2]>=0)&(P[:,2]<X)&(P[:,0]>0)&(P[:,0]<H)
    if not inb.all(): continue
    gp=G[P[:,1],P[:,2]]; bur=P[:,0]<=gp; fr=free[tuple(P.T)]
    if (wd&~bur&~fr).any() or ((~wd)&~fr&~bur).sum()>12: continue
    low_=P[wd&(P[:,0]<=G[a,b]+1)]
    if len(low_) and (np.abs(G[low_[:,1],low_[:,2]]-G[a,b])>2).any(): continue
    hr=(P[:,0]<gp+7)&(P[:,0]>gp)&(LN|road)[P[:,1],P[:,2]]
    if (hr&wd).any(): continue
    put=np.where(wd,fr|bur&soil[tuple(P.T)]&(P[:,0]>gp-3),fr&~bur&~hr); Q_=P[put]; R[tuple(Q_.T)]=idd[put]; free[tuple(Q_.T)]=0
    for c in P[wd&(P[:,0]<=gp+1)]:                       # 줄기 밑 틈 메움
        y=c[0]-1
        while y>gp.min()-4 and y>0 and y>G[c[1],c[2]]: R[y,c[1],c[2]]=REG.get('oak_wood',axis='y'); y-=1
    top=R[G[a,b],a,b]; placed.append((int(b+X0),int(G[a,b]+Y0),int(a+Z0),int(h),k)); used=np.vstack([used,p]); disc=np.hypot(yy[max(0,a-14):a+15,max(0,b-14):b+15]-a,xx[max(0,a-14):a+15,max(0,b-14):b+15]-b); o=occ[max(0,a-14):a+15,max(0,b-14):b+15]; o|=disc<=Rd*.85; dd_=dcn[max(0,a-14):a+15,max(0,b-14):b+15]; np.minimum(dd_,np.maximum(disc-Rd*.85,0),out=dd_)
print('새 나무',len(placed),'본보기 가짓수',len({p[4] for p in placed}),round(time.time()-t0,1))
# 밑에 깔린 두 칸 풀 반쪽·받침
B=Bd(R,O); R=B.V; ch=R!=V; print('받침 없는 것',support(R,ch)); l2,n2=ND.label(solidmask(R),S8); z2=np.bincount(l2.ravel(),minlength=n2+1); z2[0]=0; q2=ch&(l2!=z2.argmax())&(l2>0); R[q2]=AIR; print('안 이어진 새 칸 지움',int(q2.sum()))
NR=Nm(R); cov2=((NR.end(('_leaves','_log','_wood')))&(np.arange(H)[:,None,None]<G[None]+30)).any(0); print('수관 덮임 뒤: 분지',round(float(cov2[ring].mean()),2)); dc2=ND.distance_transform_edt(~cov2)*ring; l,k=ND.label(ND.binary_opening(ring&~cov2,np.ones((9,9)))); z=np.bincount(l.ravel()); print('남은 큰 빈터(열)',sorted(z[1:].tolist())[::-1][:8])
save('안_고목숲길.npz',B); json.dump(placed,open('_빈터나무.json','w')); ch=R!=A; print('바뀐 칸(정본과)',int(ch.sum()),round(time.time()-t0,1))
import 고목땅그림 as Gm; hs,zs,xs=A.shape; ims=[Gm.label(Gm.shade(q_[:200]).resize((xs*3//2,zs*3//2)),s_,26) for s_,q_ in (('지금',A),('나무 채우고 길 놓음',R))]; Gm.grid_im(ims,2).save('../../Preview/31-3/_위_채움.png'); print(round(time.time()-t0,1))
