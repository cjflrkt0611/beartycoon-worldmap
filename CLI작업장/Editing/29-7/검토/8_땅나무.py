from 공 import *
V,O=load(12); A,_=load(12,'전'); T=tabs(); N=names(); ch=A!=V; pas=T['pas']
tr=tab(lambda n,p:n.endswith(('_leaves','_log','_wood')) and not n.startswith('stripped')); lg=tab(lambda n,p:n.endswith(('_log','_wood')) and not n.startswith('stripped'))
soil=tab(lambda n,p:n in('grass_block','dirt','coarse_dirt','gravel','podzol','rooted_dirt'))
sg=lambda U:np.where(soil[U].any(0),U.shape[0]-1-np.argmax(soil[U][::-1],0),0)
g0,g1=sg(A),sg(V); dg=g1-g0; print('흙 윗면 높아진 양',collections.Counter(dg[dg!=0].tolist()))
# 나무 둘레 세로 단면
for x0,z0 in((4950,1963),(4931,1961),(4924,1918)):
    print('나무',x0,z0)
    for nm,U in(('전',A),('후',V)):
        print(nm); 
        for y in range(180,157,-1): print(y,''.join((lambda n:'.' if n=='air' or n.endswith('grass') else 'T' if lg[U[y-O[1],z0-O[2],x-O[0]]] else 'l' if n.endswith('leaves') else 'g' if n=='grass_block' else 'd' if n=='dirt' else 'w' if n.endswith('wool') else '#')(N[U[y-O[1],z0-O[2],x-O[0]]]) for x in range(x0-14,x0+15)),' ',''.join((lambda n:'.' if n=='air' or n.endswith('grass') else 'T' if lg[U[y-O[1],z-O[2],x0-O[0]]] else 'l' if n.endswith('leaves') else 'g' if n=='grass_block' else 'd' if n=='dirt' else 'w' if n.endswith('wool') else '#')(N[U[y-O[1],z-O[2],x0-O[0]]]) for z in range(z0-14,z0+15)))
# 돋운 흙이 나무를 묻음: 줄기 옆 칸이 전 빈칸 → 후 흙
bur=np.zeros(V.shape,bool); so=~pas[V]&~tr[V]&ch
for ax in(1,2):
    for s in(1,-1): bur|=np.roll(so,s,ax)
bl=bur&lg[V]; print('새 블록에 옆이 닿은 줄기 칸',int(bl.sum()),sorted({(int(x+O[0]),int(z+O[2])) for y,z,x in np.argwhere(bl)}))
# 가장자리 턱: 바뀐 둔덕 테두리에서 이웃 높이차
nat=np.abs(np.diff(g0,axis=0)).max(),np.abs(np.diff(g0,axis=1)).max(); print('전 최대 이웃 차',nat)
def step(g):
    s=np.zeros(g.shape,int)
    for ax in(0,1):
        for k in(1,-1): s=np.maximum(s,np.abs(g-np.roll(g,k,ax)))
    return s
s0,s1=step(g0),step(g1); new=(s1>=2)&(s0<2)&(ND.binary_dilation(dg!=0)); new[:2]=new[-2:]=0; new[:,:2]=new[:,-2:]=0; 
# 돌더미로 덮인 곳 제외
rock=(~pas[V]&~tr[V]&~soil[V]&ch); H=np.where(rock.any(0),1,0).astype(bool); print('흙 턱 2칸↑ 새로',int((new&~ND.binary_dilation(H)).sum()),[(int(x+O[0]),int(g1[z,x]+O[1]),int(z+O[2]),int(s1[z,x])) for z,x in np.argwhere(new&~ND.binary_dilation(H))][:40])
# 우물(4이웃 모두 높음)
pit=np.minimum.reduce([np.roll(g1,k,ax) for ax in(0,1) for k in(1,-1)])-g1; print('한 칸 우물',int(((pit>=1)&ch.any(0)).sum()),[(int(x+O[0]),int(g1[z,x]+O[1]),int(z+O[2]),int(pit[z,x])) for z,x in np.argwhere((pit>=1)&ch.any(0))][:20])
# 드러난 dirt(위 빈칸)
ex=ch.copy()&tab(lambda n,p:n=='dirt')[V]; up=np.zeros(V.shape,bool); up[:-1]=pas[V[1:]]; print('윗면 드러난 새 흙',int((ex&up).sum()),[(int(x+O[0]),int(y+O[1]),int(z+O[2])) for y,z,x in np.argwhere(ex&up)][:20])
sd=np.zeros(V.shape,bool)
for ax in(1,2):
    for k in(1,-1): sd|=pas[np.roll(V,k,ax)]
print('옆면 드러난 새 흙',int((ex&sd).sum()))
gb=tab(lambda n,p:n=='grass_block')[V]; cov=np.zeros(V.shape,bool); cov[:-1]=T['full'][V[1:]]; print('덮여 죽을 잔디(위가 꽉 찬 블록)',int((gb&cov&ch).sum()),int((gb&cov).sum()))
# 풀 덮개
mk=(dg>0); pl=tab(lambda n,p:n in TB.FLO and n not in('air','cave_air'))
def cover(U,m): 
    g=sg(U); zz,xx=np.nonzero(m); a=[pl[U[g[z,x]+1,z,x]] for z,x in zip(zz,xx) if N[U[g[z,x],z,x]]=='grass_block' and pas[U[g[z,x]+1,z,x]]]; return round(float(np.mean(a)),3),len(a)
print('돋운 자리 풀 덮개 전',cover(A,mk),'후',cover(V,mk),'| 안 바뀐 들',cover(V,~ND.binary_dilation(ch.any(0),iterations=3)))
