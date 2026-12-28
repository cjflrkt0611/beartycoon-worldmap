"""검토가 찾은 작은 것들. 인자: 계단줄 | 흙길 | 다리끝 | 홈 → 합_고침_<인자><번호>.npz"""
from 공 import *
k=sys.argv[1]; T=TT; SOFT=['coarse_dirt','dirt_path','packed_mud','rooted_dirt','dirt']
def load(b): A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); return A,O,B,B.V
def ground(V): s=~(T['air']|T['plant']|T['tree'])[V]; s[-1]=False; return V.shape[0]-1-s[::-1].argmax(0)
def plants(V,B,g,m,rn,add=1.0):
    ii,jj=np.mgrid[:V.shape[1],:V.shape[2]]; top=names(V[g,ii,jj]); ab=V[(g+1).clip(0,V.shape[0]-1),ii,jj]; ring=ND.binary_dilation(m,iterations=10)&~m&(top=='grass_block'); pl=T['plant'][ab]&(ab!=AIR); nm=names(ab); C=collections.Counter(nm[ring&pl].tolist()); one=[(a,c) for a,c in C.items() if a in('short_grass','fern','bush','dandelion','azure_bluet','oxeye_daisy','cornflower','poppy')]; dn=float(pl[ring].mean()) if ring.any() else 0; n_=0
    if one:
        p=np.array([c for _,c in one],float); p/=p.sum()
        for i,j in np.argwhere(m&(ab==AIR)&(top=='grass_block')):
            if rn.random()<dn*add: V[g[i,j]+1,i,j]=B.id(one[rn.choice(len(one),p=p)][0]); n_+=1
    return n_,round(dn,2)
def out(nm,A,V,O): print('  물·나무 바뀜',int(((T['fluid']|T['tree'])[A]&(V!=A)).sum())); lst(nm,A,V,O)
rn=np.random.default_rng(77)
if k=='계단줄':
    b=(4890,4965,1920,1962,140,185); A,O,B,V=load(b); n=names(A); q=np.argwhere(n=='stone_brick_stairs'); print(collections.Counter((int(x)+O[0]>4910,int(x)+O[0]>4940) for y,z,x in q),len(q))
    m=np.zeros(V.shape[1:],bool)
    for y,z,x in q:
        nb=[int(ground(A)[z+dz,x+dx]) for dz in(-3,3) for dx in(-3,3) if 0<=z+dz<V.shape[1] and 0<=x+dx<V.shape[2]]
        if T['air'][A[y+1,z,x]] or T['plant'][A[y+1,z,x]]: V[y,z,x]=B.id('grass_block') if np.median(nb)>=y-.25 else AIR; m[z,x]=True; 
        else: V[y,z,x]=B.id('dirt')
        if V[y,z,x]==AIR: V[y-1,z,x]=B.id('grass_block')
    g=ground(V); print('풀',plants(V,B,g,m,rn)); out('합_고침_계단줄',A,V,O)
if k=='흙길':
    BX=[(4324,4326,2145,2151),(4326,4328,2206,2206),(4244,4249,1853,1856),(5387,5390,2375,2387),(5380,5390,2397,2411),(5380,5391,2435,2451),(4235,4262,1695,1850),(4273,4283,2031,2043),(4322,4327,2040,2050),(4543,4554,1562,1569),(4264,4282,2573,2580),(4304,4316,1999,2033)]
    q=np.load('../33-0/합_입구길1.npz')['c']; way=set(map(tuple,np.unique(q[:,[0,2]],axis=0).tolist())); grp={}
    for bx in BX: grp.setdefault((bx[0]//400,bx[2]//250),[]).append(bx)
    for gi,(key,L) in enumerate(grp.items()):
        L=np.array(L); b=(int(L[:,0].min())-14,int(L[:,1].max())+15,int(L[:,2].min())-14,int(L[:,3].max())+15,-40,120); A,O,B,V=load(b); g=ground(V); ii,jj=np.mgrid[:V.shape[1],:V.shape[2]]; xx,zz=jj+O[0],ii+O[2]; top=names(V[g,ii,jj]); m=np.zeros(top.shape,bool)
        for x0,x1,z0,z1 in L: m|=(xx>=x0-1)&(xx<=x1+1)&(zz>=z0-1)&(zz<=z1+1)
        inw=np.array([[ (int(xx[i,j]),int(zz[i,j])) in way for j in range(m.shape[1])] for i in range(m.shape[0])]); m&=np.isin(top,SOFT)&~inw; ro=np.isin(top,['stone','andesite','tuff','smooth_basalt','calcite']); fr=ND.uniform_filter(ro.astype(float),7); gg=ND.uniform_filter((top=='grass_block').astype(float),7); toR=m&(fr>gg)
        if toR.any(): V[g[toR],ii[toR],jj[toR]]=B.id('andesite')
        G=m&~toR; V[g[G],ii[G],jj[G]]=B.id('grass_block'); u=names(V[(g-1).clip(0),ii,jj]); c=m&np.isin(u,['coarse_dirt','dirt_path','packed_mud']); V[(g-1)[c],ii[c],jj[c]]=B.id('dirt'); ab=T['plant'][V[(g+1),ii,jj]]&(V[g+1,ii,jj]!=AIR)&toR; V[(g+1)[ab],ii[ab],jj[ab]]=AIR
        print(gi,b[:4],'지운 칸',int(m.sum()),'돌로',int(toR.sum()),'굴 앞길이라 둠',int((inw&np.isin(top,SOFT)).sum()),'풀',plants(V,B,g,G,rn)); out(f'합_고침_흙길{gi}',A,V,O)
if k=='다리끝':
    i_=int(sys.argv[2]); d=np.load(f'합_다리{i_}.npz'); K=np.array([s.split('[')[0].split(':')[-1] for s in d['keys']]); c=d['c'][K[d['a']]=='grass_block']; 
    lb=(c[:,2] if i_ not in(2,6) else c[:,0]); mid=(lb.min()+lb.max())/2
    for e,sel in enumerate((lb<mid,lb>=mid) if lb.max()-lb.min()>30 else (lb<=lb.max(),)):
        p=c[sel]
        if not len(p): continue
        b=(int(p[:,0].min())-14,int(p[:,0].max())+15,int(p[:,2].min())-14,int(p[:,2].max())+15,int(p[:,1].min())-45,int(p[:,1].max())+18); A,O,B,V=load(b); n=names(A); g=ground(V); L=int(p[:,1].max()); ii,jj=np.mgrid[:V.shape[1],:V.shape[2]]; pad=np.zeros(g.shape,bool); pad[p[:,2]-O[2],p[:,0]-O[0]]=True; top=names(V[g,ii,jj]); deck=np.isin(top,['spruce_planks','spruce_slab','spruce_fence','spruce_log']); nat=np.isin(top,['grass_block','dirt','coarse_dirt','stone','andesite','tuff','gravel','cobblestone']); ds=ND.distance_transform_edt(~pad); nz=ND.gaussian_filter(rn.normal(0,1,g.shape),1.5); nz/=nz.std(); gy=g+O[1]
        want=np.round(L-np.maximum(0,ds-1.2-nz*1.1)*1.0+.2).astype(int); up=~pad&~deck&nat&(ds<=6)&(gy<L)&(gy>=L-11)&(want>gy)&~ND.binary_dilation(deck,iterations=1)
        for i,j in np.argwhere(up):
            t=want[i,j]-O[1]; V[g[i,j]:t,i,j]=B.id('stone'); V[t,i,j]=B.id('grass_block'); 
            if t-g[i,j]>=2: V[t-1,i,j]=B.id('dirt')
            w=np.arange(g[i,j]+1,t); V[t+1,i,j]=V[t+1,i,j] if (T['tree'][V[t+1,i,j]] or T['air'][V[t+1,i,j]]) else AIR
        # 밑이 빈 메운 칸 받치기
        hol=0
        for i,j in np.argwhere(pad):
            y=g[i,j]
            while y>0 and not (T['air']|T['plant'])[V[y,i,j]]: y-=1
            y1=y
            while y1>0 and (T['air']|T['plant'])[V[y1,i,j]]: y1-=1
            if g[i,j]-y<=9 and 0<y-y1<=14: V[y1+1:y+1,i,j]=B.id('stone'); hol+=1
        # 고원 가장자리 메운 네모의 모서리 깎기: 허공을 두 쪽 이상 만나는 칸
        g2=ground(V); void=(g2+O[1]<L-11); cn=ND.uniform_filter(void.astype(float),3)*9; cut=pad&(cn>=4.5)&~ND.binary_dilation(deck,iterations=2)
        for i,j in np.argwhere(cut): dd=int(rn.integers(1,4)); V[g[i,j]-dd+1:g[i,j]+1,i,j]=AIR; V[g[i,j]-dd,i,j]=B.id('grass_block')
        g3=ground(V); print(i_,e,'메운 잔디',int(pad.sum()),'둘레 높임',int(up.sum()),'밑 받침',hol,'모서리 깎음',int(cut.sum()),'풀',plants(V,B,g3,(pad|up)&(names(V[g3,ii,jj])=='grass_block'),rn),'다리 바뀜',int((np.isin(n,['spruce_planks','spruce_slab','spruce_fence','spruce_log'])&(V!=A)).sum())); out(f'합_고침_다리{i_}{"앞뒤"[e]}',A,V,O)
if k=='홈':
    b=(5532,5562,2208,2242,50,102); A,O,B,V=load(b); s=~(T['air']|T['plant'])[A]; c=np.zeros_like(s); 
    pad=np.pad(s,((8,8),(0,0),(0,0)),mode='edge'); c=ND.binary_closing(pad,np.ones((9,1,1)))[8:-8]&~s; w=np.zeros(s.shape,bool)
    for x0,x1,y0,y1,z0,z1 in((5537,5544,56,95,2230,2239),(5548,5557,64,97,2212,2221)): w[y0-O[1]:y1-O[1],z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]=True
    c&=w; V[c]=B.id('stone'); print('메운 홈',int(c.sum())); out('합_고침_홈',A,V,O)
if k=='옛조각':
    b=(5040,5072,2105,2140,115,150); A,O,B,V=load(b); n=names(A)
    for y,z,x in np.argwhere(np.isin(n,['spruce_planks','spruce_log'])):
        X_,Y_,Z_=x+O[0],y+O[1],z+O[2]
        if (Z_==2125 and 5056<=X_<=5058 and Y_==132) or (2121<=Z_<=2122 and 5053<=X_<=5057 and Y_ in(130,131)): V[y,z,x]=B.id('cobblestone') if Z_==2125 else B.id('stone')
    print('바꿈',int((V!=A).sum())); out('합_고침_옛조각',A,V,O)
