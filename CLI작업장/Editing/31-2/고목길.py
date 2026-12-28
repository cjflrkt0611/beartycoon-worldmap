"""폭포 쪽 입구 뭍(1212,2782) → 고목 남문 돌마당(1022,2906) 길. _숲되돌림.npz 위에 → 안_고목길.npz (정본 쓰기 0)"""
import sys,time,json,heapq; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; t0=time.time()
V,O=rd('_숲되돌림.npz'); A,_=rd('_고목지금.npz'); X0,Y0,Z0=O; B=Bd(V,O); V=B.V; H,Z,X=V.shape; r=np.random.default_rng(7); TT=C.tables(); pick=lambda l:l[r.integers(len(l))]
class _nx:
    def __getitem__(s,i): return io.REG.names[int(i)]
nx=_nx()
W_=(slice(0,110),slice(2720-Z0,2960-Z0),slice(980-X0,1260-X0)); zz0,xx0=2720-Z0,980-X0
op=(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V[W_]]; N=Nm(V[W_]); soil=N.isin(['grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt','mossy_cobblestone','cobblestone','stone','andesite','gravel','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','tuff','mud','stone_brick_slab','mossy_cobblestone_slab'])
s=~op; G=len(s)-1-np.argmax(s[::-1],0); wat=N.isin(['water']); ww=wat.any(0)&(len(s)-1-np.argmax(wat[::-1],0)>=G); gt=soil[G,np.arange(G.shape[0])[:,None],np.arange(G.shape[1])[None]]
low=soil&(np.arange(110)[:,None,None]<=42); Gs=np.where(low.any(0),109-np.argmax(low[::-1],0),0)                       # 뿌리 아래 땅
wood=N.end(('_log','_wood','_planks','_stairs','_fence','_slab'))|N.end(('_glass',)); hd=np.zeros(G.shape,bool)
for k in range(1,6): hd|=np.take_along_axis(wood|(s&~soil),np.minimum(Gs+k,109)[None],0)[0]
blk=hd|ww|(Gs<20); near=ND.distance_transform_edt(~blk); road0=np.isin(NM[V[W_][G,np.arange(G.shape[0])[:,None],np.arange(G.shape[1])[None]]],['mossy_cobblestone','cobblestone']); print('막힌 칸',int(blk.sum()))
gy,gx=np.gradient(ND.gaussian_filter(Gs.astype(float),1.5)); sl=np.hypot(gy,gx); no=ND.gaussian_filter(r.standard_normal(G.shape),9); no/=no.std(); cost=1+sl*5+np.where(near<4,(4-near)*2.2,0)+np.clip(no,-1,1)*.45-np.where(road0,.2,0); cost=np.maximum(cost,.35); cost[blk]=60
def path(a,b):
    s_=(a[1]-2720,a[0]-980); e_=(b[1]-2720,b[0]-980); D={s_:0}; pr={}; q=[(0,s_)]
    while q:
        d,c=heapq.heappop(q)
        if c==e_: break
        if d>D[c]: continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                n=(c[0]+di,c[1]+dj)
                if (di or dj) and 0<=n[0]<G.shape[0] and 0<=n[1]<G.shape[1]:
                    w=d+np.hypot(di,dj)*cost[n]*(1+2*max(0,abs(int(Gs[n])-int(Gs[c]))-1))
                    if w<D.get(n,1e18): D[n]=w; pr[n]=c; heapq.heappush(q,(w,n))
    o=[e_]
    while o[-1] in pr: o.append(pr[o[-1]])
    return o[::-1]
PTS=[(1212,2782),(1022,2908)]; R=path(*PTS); Q=np.array(R,float); Q=np.c_[ND.gaussian_filter1d(Q[:,0],4,mode='nearest'),ND.gaussian_filter1d(Q[:,1],4,mode='nearest')]; print('길 길이',round(float(np.hypot(*np.diff(Q,axis=0).T).sum())),'막힌 칸 지남',int(sum(blk[a] for a in R)))
hh=ND.gaussian_filter1d(np.array([Gs[int(round(a)),int(round(b))] for a,b in Q],float),5,mode='nearest')
yy,xx=np.mgrid[0:G.shape[0],0:G.shape[1]]; from scipy.spatial import cKDTree; dd,ii=cKDTree(Q).query(np.c_[yy.ravel(),xx.ravel()],distance_upper_bound=12); dd=dd.reshape(G.shape); ii=np.where(np.isinf(dd),0,ii.reshape(G.shape)); n2=ND.gaussian_filter(r.standard_normal(G.shape),1.6); n2/=n2.std()
wd=np.maximum(2.3+.45*n2,1.75); road=(dd<=wd)&~blk; skirt=(dd<=6.5)&~blk&~road; T=np.where(dd<12,hh[ii],Gs); lv=Gs.copy().astype(float); lv[road]=T[road]; k=np.clip((dd-2.3)/4.2,0,1); lv[skirt]=(T*(1-k)+Gs*k)[skirt]; lv=np.round(lv).astype(int); keep=ND.binary_dilation(hd,iterations=1); lv[keep&~road]=Gs[keep&~road]
ROAD=['mossy_cobblestone','mossy_cobblestone','cobblestone','moss_block','coarse_dirt','rooted_dirt','coarse_dirt']; LN=np.zeros(G.shape,bool); PL=['air']+STAND+['pink_petals','wildflowers','vine','hanging_roots']; mv=0; cut=0
for i,j in np.argwhere(road|skirt):
    x,z=j+980,i+2720; g0,g1=int(Gs[i,j]),int(lv[i,j])
    if g1!=g0 and not nx[V[g0+1,i+zz0,j+xx0]].endswith(('_log','_wood')):
        mv+=1; tp=V[g0,i+zz0,j+xx0]
        for y in range(g0,g1): B.s(x,y+Y0,z,'dirt')
        for y in range(g1+1,g0+1): B.s(x,y+Y0,z,'air')
        V[g1,i+zz0,j+xx0]=tp if nx[tp] in('grass_block','podzol','moss_block') else B.id('grass_block',snowy='false')
        q=nx[V[g1+1,i+zz0,j+xx0]]
        if q in PL and q!='air' or g1<g0: B.s(x,g1+1+Y0,z,'air'); nx[V[g1+2,i+zz0,j+xx0]] in('large_fern','tall_grass') and B.s(x,g1+2+Y0,z,'air')
    else: g1=g0
    if road[i,j]:
        LN[i,j]=1; e=min(dd[i,j]/2.3,1.2)
        if r.random()<1.15-.6*e*e: B.s(x,g1+Y0,z,pick(ROAD))
        for y in range(g1+1,g1+7):
            q=nx[V[y,i+zz0,j+xx0]]
            if q in PL or q.endswith('_leaves') or q.endswith('_carpet'): V[y,i+zz0,j+xx0]=AIR; cut+=q.endswith('_leaves')
    Gs[i,j]=g1
print('길 칸',int(LN.sum()),'땅 고른 열',mv,'걷은 잎',cut)
# 길가: 등(뿌리 갈고리 등·이끼 덮은 빛), 큰 버섯 대신 고사리·꽃, 뿌리 문 하나
n=len(Q); lamps=[]; tan=np.gradient(Q,axis=0); tan/=np.hypot(*tan.T)[:,None]+1e-9
def lamp2(x,y,z,a,b):
    B.s(x,y+1,z,'stripped_oak_log',axis='y'); [B.s(x,y+h,z,'spruce_fence') for h in(2,3,4)]; B.s(x+a,y+4,z+b,'spruce_fence'); B.s(x+a,y+3,z+b,'lantern',hanging='true')
def free(i,j,h=6): return 0<=i<G.shape[0] and 0<=j<G.shape[1] and not blk[i,j] and not LN[i,j] and nx[V[Gs[i,j],i+zz0,j+xx0]] in('grass_block','podzol','moss_block','dirt','coarse_dirt','rooted_dirt') and all(nx[V[Gs[i,j]+k,i+zz0,j+xx0]] in PL or nx[V[Gs[i,j]+k,i+zz0,j+xx0]].endswith('_leaves') for k in range(1,h))
side=1; last=-99
for k in range(8,n-6):
    if k-last<13: continue
    for sd in(side,-side):
        a,b=Q[k][0]+tan[k][1]*3.7*sd,Q[k][1]-tan[k][0]*3.7*sd; i,j=int(round(a)),int(round(b)); v=(-tan[k][1]*sd,tan[k][0]*sd); di,dj=(int(np.sign(v[0])),0) if abs(v[0])>abs(v[1]) else (0,int(np.sign(v[1])))
        if free(i,j) and nx[V[Gs[i,j]+3,i+di+zz0,j+dj+xx0]] in('air',) or free(i,j) and nx[V[Gs[i,j]+3,i+di+zz0,j+dj+xx0]].endswith('_leaves'):
            for h in range(1,6): B.s(j+980,int(Gs[i,j])+h+Y0,i+2720,'air'); B.s(j+dj+980,int(Gs[i,j])+h+Y0,i+di+2720,'air') if nx[V[Gs[i,j]+h,i+di+zz0,j+dj+xx0]] in PL or nx[V[Gs[i,j]+h,i+di+zz0,j+dj+xx0]].endswith('_leaves') else None
            lamp2(j+980,int(Gs[i,j])+Y0,i+2720,dj,di); lamps.append((j+980,int(Gs[i,j])+Y0,i+2720)); side=-sd; last=k; break
gl=0; FL=['fern','fern','fern','large_fern','azure_bluet','oxeye_daisy','lily_of_the_valley','short_grass']
for i,j in np.argwhere((dd>2.2)&(dd<6)&~LN&~blk):
    if not free(i,j,3): continue
    y=int(Gs[i,j]); x,z=j+980,i+2720; q=r.random()
    if q<.012 and dd[i,j]<4 and gl<16 and nx[V[y+1,i+zz0,j+xx0]] in PL: B.s(x,y+Y0,z,'shroomlight'); B.s(x,y+1+Y0,z,'moss_carpet'); gl+=1
    elif q<.26 and nx[V[y+1,i+zz0,j+xx0]]=='air' and nx[V[y,i+zz0,j+xx0]] in('grass_block','podzol','moss_block','dirt','coarse_dirt','rooted_dirt'):
        f=pick(FL)
        if f=='large_fern':
            if nx[V[y+2,i+zz0,j+xx0]]=='air': B.s(x,y+1+Y0,z,f,half='lower'); B.s(x,y+2+Y0,z,f,half='upper')
        else: B.s(x,y+1+Y0,z,f)
# 뿌리 문: 숲마을 끝의 뿌리 문과 같은 모양으로 들머리와 고목 앞에 하나씩
def arch2(k,Hh,kk):
    c=Q[k]; nn=np.array([tan[k][1],-tan[k][0]]); p,q=c+nn*4.6,c-nn*4.6; ya,yb=[int(Gs[int(round(a[0])),int(round(a[1]))]) for a in(p,q)]; cells=0
    for t in np.linspace(0,1,70):
        h=(ya*(1-t)+yb*t)-1.5+np.sin(np.pi*t)*(Hh+1.5); a,b=p*(1-t)+q*t; rad=kk*(1.15-.35*np.sin(np.pi*t))
        for e in range(-2,3):
            for f in range(-2,3):
                for g in range(-2,3):
                    if e*e+f*f+g*g<=rad*rad+.3:
                        y,i,j=int(round(h+e)),int(round(a+f)),int(round(b+g))
                        if LN[i,j] and y<=Gs[i,j]+4: continue
                        q_=nx[V[y,i+zz0,j+xx0]]
                        if q_ in PL or q_.endswith('_leaves') or q_ in('grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt'): B.s(j+980,y+Y0,i+2720,'dark_oak_wood' if r.random()<.86 else 'moss_block'); cells+=1
    i,j=int(round(c[0])),int(round(c[1])); y=int(Gs[i,j])+5
    while nx[V[y,i+zz0,j+xx0]]=='air' and y<Gs[i,j]+16: y+=1
    B.s(j+980,y-1+Y0,i+2720,'iron_chain',axis='y',waterlogged='false'); B.s(j+980,y-2+Y0,i+2720,'lantern',hanging='true'); return cells,(j+980,i+2720)
LAM=[arch2(14,9,1.5),arch2(int(n*.62),9,1.6)]; print('등',len(lamps),'이끼 빛',gl,'뿌리 문',LAM)
ch=V!=A; print('이음',connect(V,ch)); print('받침 없는 것',support(V,ch)); l2,n2=ND.label(solidmask(V),np.ones((3,3,3))); z2=np.bincount(l2.ravel(),minlength=n2+1); z2[0]=0; q2=ch&(l2!=z2.argmax())&(l2>0); print('뜬 칸 지움',int(q2.sum())); V[q2]=AIR
np.savez_compressed('_고목길.npz',Q=Q+[2720,980],LN=LN,Gs=Gs+Y0,lamps=np.array(lamps),arch=np.array([a[1] for a in LAM])); save('안_고목길.npz',B); ch=V!=A; print('바뀐 칸',int(ch.sum()),round(time.time()-t0,1))
