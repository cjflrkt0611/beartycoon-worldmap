from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]
def col(x,z,y0,y1): print((x,z)); [print('  ',y,na[y-Y0,z-Z0,x-X0],'→',nv[y-Y0,z-Z0,x-X0],'| 후 네 옆',[str(nv[y-Y0,z-Z0+b,x-X0+a]) for a,b in((1,0),(-1,0),(0,1),(0,-1))]) for y in range(y1,y0-1,-1)]
col(1858,4629,-15,5)
which={}
for f in L:
    d=np.load(f'합_{f}.npz',allow_pickle=True); c=d['c']; q=(c[:,0]==1858)&(c[:,2]==4629)
    for a,p,r in zip(c[q].tolist(),np.asarray(d['keys'])[d['b'][q]],np.asarray(d['keys'])[d['a'][q]]): print(f,a,p,'→',r)
# 땅 높이가 6칸↑ 낮아진 열 모두
def top(W): s=~(E_(W)|TT['tree'][W]); s[-1]=False; return H-1-s[::-1].argmax(0)
gA,gV=top(A),top(V); q=gA-gV>=5; print('5칸↑ 낮아진 열',int(q.sum()),[(int(b+X0),int(gA[a,b]+Y0),int(gV[a,b]+Y0),int(a+Z0),str(na[gA[a,b],a,b])) for a,b in np.argwhere(q)][:40]); q=gV-gA>=5; print('5칸↑ 높아진 열',int(q.sum()),[(int(b+X0),int(gA[a,b]+Y0),int(gV[a,b]+Y0),int(a+Z0)) for a,b in np.argwhere(q)][:15])
# 건물 윗면·담 안쪽(원래 돌 바닥, 위로 하늘)에서 사라진 돌: 건물 블록과 붙은 칸
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet']
art=~(E_(A)|TT['tree'][A]|TT['fluid'][A]|np.isin(na,NAT)); nr=ND.binary_dilation(art,np.ones((3,3,3))); q=np.isin(na,['stone','andesite','tuff','cobblestone','mossy_cobblestone','gravel','diorite'])&E_(V)&nr; l,k=ND.label(q,np.ones((3,3,3))); print('건물에 붙은 돌이 사라진 칸',int(q.sum()),[(int((l==j).sum()),P(np.argwhere(l==j)[:1])[0]) for j in range(1,min(k,40)+1)])
# 떨어지면 못 나오는 구멍 전체 목록(1~4칸 넓이, 깊이 2↑)
h=gV; out=[]
FP=np.array([[0,1,0],[1,0,1],[0,1,0]],bool); mn=ND.minimum_filter(h,footprint=FP); m0=ND.minimum_filter(gA,footprint=FP); cM=(A!=V).any(0); q=(mn-h>=2)&ND.binary_dilation(cM,iterations=1)&~(m0-gA>=2); print('1x1 구멍 깊이 2↑ 새로',int(q.sum()),[(int(b+X0),int(h[a,b]+Y0+1),int(a+Z0),int((mn-h)[a,b]),str(nv[h[a,b]+1,a,b])) for a,b in np.argwhere(q)])
