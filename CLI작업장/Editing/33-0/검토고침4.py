from 도구 import *
# 기계 6 둘레 뜬 잎 19, 숲마을 홀로 뜬 통나무 1
F=[(386,-8,3156),(387,-7,3156),(386,-6,3156),(387,-6,3156),(387,-5,3155),(386,-8,3158),(385,-7,3159),(386,-6,3158),(384,-6,3159),(385,-6,3159),(386,-5,3158),(384,-5,3159),(387,-3,3155),(387,-2,3154),(386,-2,3156),(358,-7,3092),(357,-6,3092),(386,0,3156),(363,3,3094)]
b=(340,400,3080,3175,-30,30); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); c=collections.Counter(str(B.g(*p)) for p in F); print(c); [B.s(*p,'air') for p in F if B.g(*p).endswith('_leaves')]; lst('합_고침4_잎',A,B.V,O)
b=(1410,1435,2720,2745,-20,15); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); d=np.load('합_숲동선.npz',allow_pickle=True); q=(d['c'][:,0]==1422)&(d['c'][:,2]==2732); print('숲 전',[(int(y),str(d['keys'][i])[:40]) for y,i in zip(d['c'][q,1],d['b'][q])],[B.g(1422,y,2732) for y in range(-8,-2)])
B.s(1422,-5,2732,'air'); lst('합_고침4_숲',A,B.V,O)
# 기계 2 자리 풀 덮개
b=(1770,1906,4386,4522,-40,60); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; n=names(V); g=hmap(V,O); H,Z,X=V.shape; D=np.load('../32-0/합_기계철거.npz',allow_pickle=True); c=D['c']; k=(c[:,0]>=1790)&(c[:,0]<=1885)&(c[:,2]>=4406)&(c[:,2]<=4502); M=np.zeros((Z,X),bool); M[c[k,2]-O[2],c[k,0]-O[0]]=True
ii,jj=np.mgrid[:Z,:X]; gy=(g-O[1]).clip(1,H-3); top=n[gy,ii,jj]; up=V[gy+1,ii,jj]; gr=(top=='grass_block'); pl=TT['plant'][up]&(up!=AIR); ring=ND.binary_dilation(M,iterations=14)&~M
print('바뀐 열',int(M.sum()),'풀 덮개 안',round(float(pl[M&gr].mean()),2),'둘레',round(float(pl[ring&gr].mean()),2)); cnt=collections.Counter(n[gy+1,ii,jj][ring&gr&pl].tolist()); print(cnt.most_common(12))
rn=np.random.default_rng(12); s1=ND.gaussian_filter(rn.normal(0,1,(Z,X)),2.6); s1/=s1.std(); s2=ND.gaussian_filter(rn.normal(0,1,(Z,X)),3.5); s2/=s2.std(); c0=0
for i,j in np.argwhere(M&gr&(up==AIR)):
    if rn.random()>np.clip(.43+s1[i,j]*.22,.12,.95): continue
    x,z,y=j+O[0],i+O[2],int(gy[i,j])+1+O[1]; r=rn.random(); t=s2[i,j]
    nm='fern' if t>-.25 and r<.62 else 'bush' if t<-1.2 and r<.35 else 'firefly_bush' if t<-1.5 and r<.5 else 'short_grass'
    if r>.9 and V[gy[i,j]+2,i,j]==AIR: a='large_fern' if t>.2 else 'tall_grass'; B.s(x,y,z,a,half='lower'); B.s(x,y+1,z,a,half='upper')
    else: B.s(x,y,z,nm)
    c0+=1
print('심음',c0); lst('합_고침4_풀',A,V,O)
