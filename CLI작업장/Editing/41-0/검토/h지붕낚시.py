from 기본 import *
A=AIRt[N]; W=WATt[N]; P=PLt[N]; n=NM[N]; ch=N!=V
sol=~(A|W|P|np.isin(n,['lantern','iron_chain'])); soil=sol&~TREt[N]
w=np.load(D+'_판.npz'); tun=w['tun']; cave=w['cave']
# 지붕: 굴 칸 가운데 가장 위 빈칸 위의 이어진 고체 두께
r=[]; 
for z,x in np.argwhere(cave.any(0)):
    y=50
    if sol[y,z,x] : 
        ys=np.argwhere(cave[:,z,x]&~sol[:,z,x]); 
        if not len(ys): continue
        y=int(ys.max())
    while y<134 and not sol[y,z,x]: y+=1
    if y>=134: continue
    k=y
    while k<135 and sol[k,z,x]: k+=1
    r.append((k-y,x+OX,y+OY,z+OZ,n[min(k,134),z,x]))
t=np.array([a[0] for a in r]); print('지붕 두께 분포',{k:int((t==k).sum()) for k in range(1,9)},'최소',t.min(),'칸',len(t))
th=[a for a in r if a[0]<3]; print('3칸 미만',len(th),sorted(th)[:40])
# 지붕에 구멍(하늘)
sky=np.cumsum(sol[::-1],0)[::-1]==0; hole=tun&sky[50]; l,k=ND.label(hole,np.ones((3,3))); print('굴 자리인데 하늘 보이는 덩이',[(int((l==i).sum()),C((50,*np.argwhere(l==i).min(0))),C((50,*np.argwhere(l==i).max(0)))) for i in range(1,k+1)])
# 굴이 기존 빈 공간(건물 지하 등)과 이어졌나
old=AIRt[V]&~np.load(D+'_우물굴.npy'); skyV=np.cumsum((~AIRt[V]&~PLt[V]&~WATt[V])[::-1],0)[::-1]==0
ic=cave&ch; nb=ND.binary_dilation(ic)&old&~skyV&~ch; print('굴에 닿은 옛 땅속 빈칸',int(nb.sum()),[C(p) for p in np.argwhere(nb)][:12])
# 굴 천장~건물까지
built=~(np.isin(NM,['stone','andesite','diorite','granite','tuff','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','podzol','clay','sand','deepslate','calcite','dripstone_block'])|AIRt|PLt|TREt|m(lambda a,b:a=='water' or a.endswith('_ore') or a in('iron_chain','lantern')))
bv=built[V]; bv[:, :, :3160-OX]=0; d=ND.distance_transform_edt(~bv); q=ch&(AIRt|WATt)[N]; q[:,:,:3160-OX]=0; i=np.argmin(np.where(q,d,1e9)); i=np.unravel_index(i,q.shape); print('광장 밖 지은 블록까지 최소',d[i],C(i)); ix=ND.distance_transform_edt(~bv,return_indices=True)[1][(slice(None),*i)]; print(C(ix),NM[V[tuple(ix)]])
qq=cave&ch; print('굴 빈칸→지은 것 최소',d[qq].min())
bc=(ch&bv); print('지은 블록 바뀜(광장 밖)',int(bc.sum()),collections.Counter(NM[V[bc]].tolist()))
# 낚시
src=m(lambda a,b:a in('water','seagrass','kelp','kelp_plant') and ('level=0' in b or a!='water'))
lily=m(lambda a,b:a=='lily_pad')
def fish(M):
    a=(AIRt|lily)[M]; k=src[M]; f=lambda q:ND.minimum_filter(q.astype(np.uint8),size=(5,5),mode='constant')>0
    return f(k[49])&f(k[48])&f(a[50])&f(a[51])
x=np.arange(N.shape[2])+OX; zz=np.arange(N.shape[1])[:,None]+OZ
for t,M in(('지금',V),('뒤',N)):
    f=fish(M); print(t,'수로',int(f[:,(x>=3142)&(x<3160)].sum()),'서쪽 못',int(f[:,(x>=3160)&(x<3174)].sum()),'굴',int(f[:,(x>=3174)&(x<=3276)].sum()),'동쪽 못',int((f&(zz>3170))[:,(x>3276)&(x<3312)].sum()),'분수',int((f&(zz>3195)&(zz<3240))[:,(x>=3115)&(x<3142)].sum()),'호수쪽 x>=3312',int(f[:,x>=3312].sum()),'전체',int(f.sum()))
sf=WATt[N][49]&ch[49]; print('새 수면',int(sf.sum()))
f=fish(N); dep=np.zeros(f.shape,int)
for y in range(49,40,-1): dep+=(WATt[N][y]&(dep==49-y))
print('새 수면 깊이',collections.Counter(dep[sf].tolist()))
l,k=ND.label(f); print('낚시 덩이',[(int((l==i).sum()),C((49,*np.argwhere(l==i).min(0))),C((49,*np.argwhere(l==i).max(0)))) for i in range(1,k+1)])
if 1:
    # 등 매단 것 등 위 2칸 방해
    b=WATt[N][49]&tun&~(AIRt[N][50]&AIRt[N][51]); print('굴 수면 위 2칸 막힘',int(b.sum()),collections.Counter(NM[N[50][b]].tolist()))
