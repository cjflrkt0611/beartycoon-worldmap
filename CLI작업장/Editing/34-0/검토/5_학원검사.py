from 공통검 import *
b=(1650,1950,4660,4990,-30,152); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,['학원바위']); H,Z,X=V.shape; T=TT; nA,nV=names(A),names(V); ch=V!=A
at=lambda p:(int(p[2]+O[0]),int(p[0]+O[1]),int(p[1]+O[2]))
eA,eV=E(A),E(V)
# 건물 재료: 바뀌기 전 블록이 자연 땅이 아닌 것
NAT=set('dirt grass_block air short_grass stone andesite dripstone_block mud packed_mud tuff fern large_fern coarse_dirt granite moss_carpet azalea moss_block cobblestone mossy_cobblestone firefly_bush vine cornflower bush rooted_dirt coal_ore dandelion leaf_litter blue_orchid tall_grass podzol copper_ore iron_ore dead_bush'.split())
q=ch&~np.isin(nA,list(NAT)); print('자연 땅이 아닌 블록이 바뀜',int(q.sum()),collections.Counter(nA[q].tolist()))
bm=np.isin(nA,['stone_bricks','andesite_wall','stone_stairs','stone_slab','andesite_stairs','light_gray_concrete','deepslate_bricks','light_gray_wool','cracked_stone_bricks','stone_brick_wall','stone_brick_stairs','polished_andesite','cobblestone_wall','deepslate_brick_stairs'])
nb=ND.convolve(bm.astype(np.int16),np.ones((3,3,3),np.int16),mode='constant')
for n in('stone','andesite','moss_block','vine','packed_mud','coal_ore','copper_ore','iron_ore','cobblestone','granite','dripstone_block','azalea','moss_carpet'):
    m=ch&(nA==n); print(n,'바뀐',int(m.sum()),'건물재 이웃 6↑',int((m&(nb>=6)).sum()),'→',collections.Counter(nV[m].tolist()).most_common(5),[at(p) for p in np.argwhere(m&(nb>=8))[:4]])
# 옛 건축 안(지붕 밑) 막힘: 서는 칸
def st(W,e): a=~e&~T['fluid'][W]; s=np.zeros_like(e); s[1:-1]=e[1:-1]&e[2:]&a[:-2]; return s
S0,S1=st(A,eA),st(V,eV); fl=np.zeros_like(bm); fl[1:]=bm[:-1]; print('건물재 바닥 서는 칸 전/후',int((S0&fl).sum()),int((S1&fl).sum()))
lost=S0&fl&~eV; l,k=ND.label(ND.binary_dilation(lost,iterations=2)&(S0&fl|lost)); print('메워진 건물 바닥 칸',int(lost.sum()),collections.Counter(nV[lost].tolist()).most_common(6)); 
l,k=ND.label(lost,np.ones((3,3,3))); z=np.bincount(l.ravel()); z[0]=0
for j in z.argsort()[::-1][:8]:
    if z[j]: p=np.argwhere(l==j); print('   ',int(z[j]),at(p.min(0)),at(p.max(0)))
# 창·문
w=np.char.endswith(nA,'pane')|np.char.endswith(nA,'glass')|np.char.endswith(nA,'_door')|(nA=='iron_bars')|np.char.endswith(nA,'_trapdoor')|np.char.endswith(nA,'lantern'); 
c=ND.binary_dilation(w,ND.generate_binary_structure(3,1))&eA&~eV; print('창·문·창살·등 바로 앞 새로 막힘',int(c.sum()),[at(p) for p in np.argwhere(c)[:12]])
# 아치 등 빈 굴에 새로 찬 칸: 지붕 있는 빈칸 → 고체
sky=np.cumprod(eA[::-1],0)[::-1].astype(bool); ins=ch&eA&~eV&~sky; print('지붕 밑 빈칸이 새로 찬 칸',int(ins.sum())); l,k=ND.label(ins,np.ones((3,3,3))); z=np.bincount(l.ravel()); z[0]=0
for j in z.argsort()[::-1][:10]:
    if z[j]>20: p=np.argwhere(l==j); nn=int((nb[l==j]>0).sum()); print('   ',int(z[j]),'건물 닿음',nn,at(p.min(0)),at(p.max(0)))
# 나무
lg=np.array([k.endswith(('_log','_wood','_stem')) for k in io.REG.names]+[False]); LA,LV=lg[A],lg[V]; print('줄기 바뀜',int((LA!=LV).sum()),'나무 칸 바뀜',int((ch&(T['tree'][A]|T['tree'][V])).sum()))
adj=ND.binary_dilation(ch&~eV&eA,ND.generate_binary_structure(3,1))&LV; l,k=ND.label(LV,np.ones((3,3,3))); hit=np.unique(l[adj]); print('새로 찬 칸에 옆이 닿은 줄기 덩이',len(hit[hit>0]))
for j in hit[hit>0]:
    p=np.argwhere(l==j); bottom=p[p[:,0]==p[:,0].min()][0]; y,z_,x=bottom; 
    # 줄기 밑동 옆 네 방향이 몇 칸 묻혔나
    def bury(e): 
        c=0
        for yy in range(y,min(y+12,H)):
            r=[not e[yy,z_+dz,x+dx] and not T['tree'][V[yy,z_+dz,x+dx]] for dz,dx in((3,0),(-3,0),(0,3),(0,-3)) if 0<=z_+dz<Z and 0<=x+dx<X]
            if sum(r)>=2: c+=1
            else: break
        return c
    b0,b1=bury(eA),bury(eV)
    if b1>b0: print('   나무',at(bottom),'줄기 칸',len(p),'묻힘 전/후',b0,b1)
und=np.zeros_like(LV); und[1:]=LV[1:]&eV[:-1]; und0=np.zeros_like(LV); und0[1:]=LA[1:]&eA[:-1]; l,k=ND.label(LV,np.ones((3,3,3))); so=~eV&~T['tree'][V]&~T['fluid'][V]; on=np.zeros_like(LV); 
s26=ND.binary_dilation(so,np.ones((3,3,3))); ok=np.unique(l[LV&s26]); print('땅·건물에 안 닿는 줄기 덩이',[ (at(np.argwhere(l==j)[0]),int((l==j).sum())) for j in range(1,k+1) if j not in ok][:10])
# 뜬 블록
def flo(W):
    s=~(eA if W is A else eV)&~T['fluid'][W]; l,k=ND.label(s,np.ones((3,3,3))); ed=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel(),l[-1].ravel()]); return s&~np.isin(l,ed)
f0,f1=flo(A),flo(V); n=f1&~f0; print('뜬 칸 전/후',int(f0.sum()),int(f1.sum()),'새로',int(n.sum()),[(at(p),nV[tuple(p)]) for p in np.argwhere(n)[:12]])
# 6방향으로만 본 튀어나온 외톨이(바뀐 칸 중 여섯 면 다섯이 빈 것)
c=np.zeros(V.shape,np.int8)
for ax in range(3):
    for s in(1,-1): c+=np.roll(eV,s,ax)
o=(ch&~eV&(c>=5)); print('외톨이 돌(다섯 면 빔)',int(o.sum()),[(at(p),nV[tuple(p)]) for p in np.argwhere(o)[:15]])
# 물
wa=nV=='water'; e1=eV&~eA&ch; d=np.zeros_like(wa); 
for ax,s in((1,1),(1,-1),(2,1),(2,-1),(0,-1)): d|=np.roll(wa,s,ax)&eV
d0=np.zeros_like(wa); wa0=nA=='water'
for ax,s in((1,1),(1,-1),(2,1),(2,-1),(0,-1)): d0|=np.roll(wa0,s,ax)&eA
print('물 옆·밑 빈칸 전/후',int(d0.sum()),int(d.sum()),'새로',int((d&~d0).sum()),[at(p) for p in np.argwhere(d&~d0)[:10]],'물 바뀜',int((wa!=wa0).sum()))
# 풀이 돌 위에
p=np.isin(nV,['short_grass','fern','large_fern','tall_grass','bush','cornflower','dandelion','azalea','firefly_bush','blue_orchid']); q=np.zeros_like(p); q[1:]=p[1:]&~np.isin(nV[:-1],['grass_block','dirt','coarse_dirt','rooted_dirt','podzol','moss_block','mud','farmland','clay','muddy_mangrove_roots','short_grass','fern','large_fern','tall_grass','cornflower','pale_moss_block']); print('흙 아닌 곳의 풀',int(q.sum()),[(at(t),nV[tuple(t)],nV[t[0]-1,t[1],t[2]]) for t in np.argwhere(q)[:8]])
