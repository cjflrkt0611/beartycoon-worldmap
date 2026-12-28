from 공통검 import *
b=(4760,4960,1880,2090,-30,215); V=rdw(*b); O=(b[0],b[4],b[2]); A=V.copy(); W=put(V.copy(),O,['옛계단'],'a'); n0,n1=names(A).astype(str),names(W).astype(str); T=TT
st=lambda n:np.char.endswith(n,'stone_brick_stairs'); print('돌벽돌 계단 전/후',int(st(n0).sum()),int(st(n1).sum()),'남은 것',[tuple(int(x) for x in (p[2]+O[0],p[0]+O[1],p[1]+O[2])) for p in np.argwhere(st(n1))[::4]][:14])
print('바뀐 칸',int((A!=W).sum()),'놓은 재질',collections.Counter(n1[A!=W].tolist()).most_common(8)); print('사라진 비자연',[(k,v) for k,v in collections.Counter(n0[A!=W].tolist()).most_common(20)])
h0,h1=hmap(A,O),hmap(W,O); m=h0!=h1; print('높이 바뀐 열',int(m.sum()),'후 높이',np.unique(h1[m],return_counts=True))
s=~(T['air']|T['plant']|T['tree'])[W]; h=h1; r=ND.maximum_filter(h,21)-h; print('메운 열 가운데 둘레 10칸보다 4칸↑ 낮은 열',int((m&(r>=4)&(h>130)).sum()))
f=lambda W:(lambda s:(lambda l:(l>0)&~np.isin(l,np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()]))))(ND.label(s)[0]))(~(T['air']|T['plant']|T['fluid'])[W]); q=f(W)&~f(A); print('새로 뜬 칸',int(q.sum()),'맨흙 윗면',int(np.isin(n1[np.clip(h1-O[1],0,None),*np.mgrid[:h1.shape[0],:h1.shape[1]]],['dirt','coarse_dirt'])[m].sum()))
eyes(W,O,[('메운 뒤(미리) 위에서',(4900,176,1950),(4835,155,1998),75),('절벽 앞에서',(4830,165,2060),(4850,150,1985),75)],'검토_계단메움미리.png',size=(900,600))
