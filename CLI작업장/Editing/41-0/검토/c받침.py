from 기본 import *
ch=N!=V; near=ND.binary_dilation(ch,np.ones((3,3,3)),iterations=1); A=AIRt[N]; W=WATt[N]; P=PLt[N]; n=NM[N]
sol=~(AIRt|PLt|TREt|m(lambda a,b:a in('water','lantern','iron_chain')))[N]; U=lambda a,k=1:np.roll(a,k,0) # U(a)=아래칸의 값
def sh(t,q,l=10): p=np.argwhere(q); print(t,len(p),[(C(a),K[N[tuple(a)]].replace('minecraft:','')[:40]) for a in p][:l])
g=np.isin(n,['gravel','sand','red_sand','suspicious_sand','suspicious_gravel']); sh('밑 빈 자갈·모래',g&U(A|W|P)&near)
gr=m(lambda a,b:a in('short_grass','tall_grass','fern','large_fern','poppy','cornflower','dandelion','azure_bluet','oxeye_daisy','allium','lily_of_the_valley','pink_petals','wildflowers','bush','firefly_bush') or a.endswith('_tulip'))[N]
soil=np.isin(n,['grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','mud','farmland']); up=m(lambda a,b:'half=upper' in b)[N]
sh('흙 아닌 데 꽃·풀',gr&~up&~U(soil)&near); sh('윗쪽만 남은 두칸풀',gr&up&~U(gr)&near); lo=m(lambda a,b:'half=lower' in b and a in('tall_grass','large_fern','sunflower','lilac','rose_bush','peony'))[N]; sh('아랫쪽만',lo&~np.roll(up,-1,0)&near)
cp=np.isin(n,['moss_carpet','leaf_litter','candle']); sh('깔개·초 밑 빔',cp&U(A|W)&near); print('초 밑',collections.Counter(NM[N[np.argwhere((n=='candle')&ch)[:,0]-1,np.argwhere((n=='candle')&ch)[:,1],np.argwhere((n=='candle')&ch)[:,2]]].tolist()))
pd=n=='pointed_dripstone'; upn=np.roll(n,-1,0); sh('종유석 위 받침 없음',pd&~np.isin(upn,['pointed_dripstone'])&~np.roll(sol,-1,0)&near)
fr=m(lambda a,b:'thickness=frustum' in b)[N]; tip=m(lambda a,b:'thickness=tip' in b)[N]; sh('밑동인데 끝 없음',fr&~U(tip)&near)
cv=np.isin(n,['cave_vines','cave_vines_plant']); sh('덩굴 위 받침 없음',cv&~np.isin(upn,['cave_vines_plant'])&~np.roll(sol,-1,0)&near)
# 이끼빛
bad=[]
for p in np.argwhere((n=='glow_lichen')&near):
    b=K[N[tuple(p)]]; 
    for f,d in (('down',(-1,0,0)),('up',(1,0,0)),('north',(0,-1,0)),('south',(0,1,0)),('east',(0,0,1)),('west',(0,0,-1))):
        if f+'=true' in b and not sol[tuple(p+d)]: bad.append((C(p),f,n[tuple(p+d)]))
print('이끼빛 받침 없음',len(bad),bad[:8])
L=(n=='lantern')&near
for p in np.argwhere(L):
    b=K[N[tuple(p)]]; h='hanging=true' in b; q=n[p[0]+(1 if h else -1),p[1],p[2]]; t=p[0]
    while n[t+1,p[1],p[2]]=='iron_chain': t+=1
    a=n[t+1,p[1],p[2]] if h else q
    if h: ok=sol[t+1,p[1],p[2]]
    else: ok=q not in('air','water')
    if not ok: print('등 받침 없음',C(p),b,a)
print('등 수',int(L.sum())); 
# 뜬 블록(빈칸·물에 뜬 덩이): 식물 뺀 것
B=~(A|P)&~np.isin(n,['water']); bx=np.argwhere(near); a,b=bx.min(0)-12,bx.max(0)+13; a=np.maximum(a,0); s=np.s_[a[0]:b[0],a[1]:b[1],a[2]:b[2]]
for nm,cn in (('6이웃',None),):
    l,k=ND.label(B[s]); cnt=np.bincount(l.ravel()); e=np.unique(np.r_[l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])
    f=[i for i in range(1,k+1) if i not in e]; nr=near[s]
    for i in f:
        q=l==i
        if (q&nr).any(): p=np.argwhere(q)+a; pv=int((V[tuple(p.T)]==N[tuple(p.T)]).sum()); print('뜬 덩이',cnt[i],C(p.min(0)),C(p.max(0)),collections.Counter(n[tuple(p.T)].tolist()).most_common(3),'안 바뀐 칸',pv)
# 한두 칸 혹
so6=sum(np.roll(B,k,ax).astype(int) for ax in(0,1,2) for k in(1,-1)); nb=B&(so6<=1)&near&~np.isin(n,['lantern','iron_chain','spruce_fence','stripped_spruce_log'])&~TREt[N]; sh('이웃 하나뿐인 돌기',nb,20)
# 나무
lg=m(lambda a,b:a.endswith(('_log','_wood')) and 'stripped' not in a)[N]; lv=m(lambda a,b:a.endswith('_leaves'))[N]; lgV=m(lambda a,b:a.endswith(('_log','_wood')) and 'stripped' not in a)[V]; lvV=m(lambda a,b:a.endswith('_leaves'))[V]
print('줄기 없앰',int((lgV&~lg).sum()),[C(p) for p in np.argwhere(lgV&~lg)][:20],'잎 없앰',int((lvV&~lv).sum()),[C(p) for p in np.argwhere(lvV&~lv)][:10])
cut=lg&U(A|W|P)&near; sh('줄기 밑 빔',cut)
d=ND.distance_transform_cdt(~lg,'taxicab'); nr2=ND.binary_dilation(ch.any(0),iterations=8)[None]; d0=ND.distance_transform_cdt(~lgV,'taxicab'); sh('새로 멀어진 잎(>6)',lv&(d>6)&(d0<=6)&nr2)
# 못 바뀐 굴 벽 물 밑 기둥, 잔디 위 막힘
gb=(n=='grass_block')&np.roll(sol&~np.isin(n,['spruce_slab','stone_brick_slab','mossy_stone_brick_slab','spruce_fence','stripped_spruce_log']),-1,0)&near&ch; sh('새 잔디 위가 막힘',gb)
dt=(n=='dirt')&np.roll(A|P,-1,0)&near; sh('겉에 드러난 흙',dt,20)
gu=(n=='grass_block')&np.roll(W,-1,0)&near; sh('물 밑 잔디',gu)
