"""3·4번: 뜬 블록, 풀 밑, 물, 구멍, 바늘 바위, 담·길 밑, 떨어질 블록, 묻힌 나무, 통행, 문"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); ch=A!=V; H,Z,X=V.shape; EA,EV=E_(A),E_(V); T=TT
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','smooth_basalt','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet']
art=~(EA|T['tree'][A]|T['fluid'][A]|np.isin(na,NAT)); print('건물 재료 바뀜',int((art&ch).sum()),'나무',int((T['tree'][A]&ch).sum()),collections.Counter(na[T['tree'][A]&ch].tolist()),'물',int((T['fluid'][A]!=T['fluid'][V]).sum()))
# 매달린 것
hv=np.isin(na,['vine','pale_hanging_moss','small_dripleaf','azalea'])&ch; print('덩굴·늘어진 이끼 사라짐',[(str(na[tuple(q)]),*P([q])[0]) for q in np.argwhere(hv)][:30])
# 뜬 것(26연결, 상자 아래·옆과 끊긴 덩이) 과 6연결
for nm_,st in(('26',np.ones((3,3,3))),('6',None)):
    def fl(W):
        s=~(T['air']|T['plant']|T['fluid'])[W]; l,k=ND.label(s,st); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
    f0,f1=fl(A),fl(V); q=f1&~f0; print('뜬 칸',nm_,'연결',int(f0.sum()),'→',int(f1.sum()),'새로',int(q.sum()),[(str(nv[tuple(a)]),*P([a])[0]) for a in np.argwhere(q)[:15]])
# 밑 없는 식물, 바위 위 식물
def under(n): B=np.full_like(n,'x'); B[1:]=n[:-1]; return B
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','blue_orchid','oxeye_daisy','cornflower','allium','firefly_bush','lily_of_the_valley','leaf_litter','moss_carpet','azalea','brown_mushroom','red_mushroom','sweet_berry_bush','wildflowers','pink_petals','dead_bush','spruce_sapling','oak_sapling','clover']
OK=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','clay','muddy_mangrove_roots','farmland']
for t,n in(('전',na),('후',nv)):
    B=under(n); p=np.isin(n,PL); bad=p&~np.isin(B,OK+PL); air=p&np.isin(B,['air','cave_air','water']); print(t,'식물 밑이 흙·이끼 아님',collections.Counter([f'{a}/{b_}' for a,b_ in zip(n[bad],B[bad])]).most_common(12),'밑이 빔',int(air.sum()))
    if t=='후':
        q=bad&(ND.binary_dilation(ch,iterations=1)); print('  이번에 바뀐 칸 옆',[(str(n[tuple(a)]),str(B[tuple(a)]),*P([a])[0]) for a in np.argwhere(q)[:12]])
    dbl=np.isin(n,['tall_grass','large_fern']); k=np.array(io.REG.keys+['']); 
# 두 칸 풀 반쪽
ks=np.array(io.REG.keys+['?']); lo=np.array(['half=lower' in q for q in ks]); up=np.array(['half=upper' in q for q in ks]); d2=np.isin(nv,['tall_grass','large_fern','peony','rose_bush','lilac','sunflower','small_dripleaf']); L_=lo[V]&d2; U_=up[V]&d2; print('반쪽 두 칸 풀',int((L_[:-1]&~U_[1:]).sum()),int((U_[1:]&~L_[:-1]).sum()))
# 잔디가 덮여 있음(윗칸이 꽉 찬 블록인데 grass_block)
sol=~(EV|T['fluid'][V]|T['tree'][V]); gb=np.isin(nv[:-1],['grass_block'])&sol[1:]; g0=np.isin(na[:-1],['grass_block'])&~(EA|T['fluid'][A]|T['tree'][A])[1:]; print('덮인 잔디',int(g0.sum()),'→',int(gb.sum()))
# 물: 새로 빈칸이 물과 닿음(위·옆)
W_=T['fluid'][V]; nb=np.zeros_like(W_); nb[:-1]|=W_[1:]; nb[:,1:]|=W_[:,:-1]; nb[:,:-1]|=W_[:,1:]; nb[:,:,1:]|=W_[:,:,:-1]; nb[:,:,:-1]|=W_[:,:,1:]; q=EV&~EA&nb; print('물이 새로 흐를 빈칸',int(q.sum()),P(np.argwhere(q)[:10]))
print('떨어질 블록 새로',int((ch&T['fall'][V]).sum()),'밑이 빈 모래·자갈',int((T['fall'][V][1:]&EV[:-1]).sum()),int((T['fall'][A][1:]&EA[:-1]).sum()))
# 나무 밑동 묻힘/드러남
hm=lambda W:(lambda s:H-1-s[::-1].argmax(0))(~(E_(W)|T['tree'][W]|T['fluid'][W])); h0,h1=hm(A),hm(V); lg=np.char.endswith(na,'_log')&T['tree'][A]; r=[]
for z,x in np.argwhere(lg.any(0)):
    y=int(np.argmax(lg[:,z,x]))
    c=ch[max(y-3,0):y+6,max(z-1,0):z+2,max(x-1,0):x+2]
    if c.any():
        b0=int((~EA[y:y+5,max(z-1,0):z+2,max(x-1,0):x+2]&~T['tree'][A][y:y+5,max(z-1,0):z+2,max(x-1,0):x+2]).sum()); b1=int((~EV[y:y+5,max(z-1,0):z+2,max(x-1,0):x+2]&~T['tree'][V][y:y+5,max(z-1,0):z+2,max(x-1,0):x+2]).sum())
        if abs(b1-b0)>=4: r.append((x+X0,y+Y0,z+Z0,b0,b1))
print('밑동 둘레 묻힘 달라진 줄기(전/후 둘레 땅 칸)',len(r),r[:12]); np.savez_compressed('검토2/_높이.npz',h0=h0+Y0,h1=h1+Y0)
