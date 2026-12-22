"""고른 고원 윗면이 1~4칸만 얕게 낮아진 열(벽이 아니라 윗면이 바뀐 것)과 길(gravel·cobblestone·dirt_path·tuff 좁은 띠) 끊김."""
from 공통 import *
import collections
tot=collections.Counter(); seen=set()
for n in B:
    A,N=get(n,'전'),get(n,'후'); nm=np.array(io.REG.names); h0,h1=topy(sol(A)),topy(sol(N)); i=np.indices(h0.shape); a0=nm[A[h0,i[0],i[1]]]; a1=nm[N[h1,i[0],i[1]]]; x0,_,z0,_=B[n]; y0=Y[n][0]; lim=120 if n[:2]=='바람' else 65
    flat=(h0+y0>lim)&(ndi.maximum_filter(h0,5)-ndi.minimum_filter(h0,5)<=(3 if n[:2]=='바람' else 5)); e=h1-h0; inn=ndi.distance_transform_edt(h0+y0>lim); rim=ndi.distance_transform_edt(h1+y0>lim-0)
    m=flat&(e<=-1)&(e>=-4); d1=ndi.distance_transform_edt(~(e<=-8)); sh=m; far=m&(d1>4)
    print(n,'얕게(1~4칸) 낮아진 고른 윗면',int(sh.sum()),'그중 새 벽에서 4칸 넘게 떨어진 것',int(far.sum()),'깊이 분포',collections.Counter((-e[m]).tolist()).most_common(4),'재질',collections.Counter((p+'→'+q) for p,q in zip(a0[m].tolist(),a1[m].tolist())).most_common(5))
    lb,k=ndi.label(ndi.binary_dilation(m,iterations=1)); sz=np.bincount((lb*m).ravel()); sz[0]=0
    print('   ',[(int(sz[j]),)+(lambda p:(int(p[1]+x0),int(h1[tuple(p)]+y0+1),int(p[0]+z0)))(np.argwhere(m&(lb==j))[sz[j]//2]) for j in np.argsort(sz)[::-1][:6] if sz[j]])
    pth=flat&np.isin(a0,['gravel','cobblestone','dirt_path','stone_bricks','mossy_cobblestone','cobblestone_slab']); c=pth&(e<0); lb,k=ndi.label(ndi.binary_dilation(c,iterations=2)); sz=np.bincount((lb*c).ravel()); sz[0]=0
    # 길로 볼 것: 이어진 길 무리 60칸↑ 이고 가늘 것
    L,K=ndi.label(ndi.binary_dilation(pth,iterations=1)); s2=np.bincount(L[pth],minlength=K+1); thick=ndi.distance_transform_edt(pth); 
    r=[]
    for j in np.argsort(sz)[::-1][:12]:
        if not sz[j]: continue
        p=np.argwhere(c&(lb==j)); q=p[len(p)//2]; g=L[tuple(q)]; r.append((int(sz[j]),(int(q[1]+x0),int(h0[tuple(q)]+y0+1),int(q[0]+z0)),'길무리',int(s2[g]),'반폭',round(float(thick[L==g].max()),1),'깊이',int(-e[c&(lb==j)].min()),int(-e[c&(lb==j)].max())))
    print('    길 재질 깎임',int(c.sum()),r)
