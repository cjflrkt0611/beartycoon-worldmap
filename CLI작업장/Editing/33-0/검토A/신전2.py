import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(796,960,1040,1150,0,110); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_신전새얼굴']); n=names(N); nv=names(V)
print('담 기둥줄 (865,*,1095)',[(y,nv[y-O[1],1095-O[2],865-O[0]],n[y-O[1],1095-O[2],865-O[0]]) for y in range(30,62)])
for s,e in [((895,None,1095),(862,31,1095)),((890,26,1095),(830,31,1095)),((830,31,1095),(820,31,1101))]:
    for lab,A in(('전',V),('후',N)): print(lab); route(A,O,s,e)
q=np.isin(n,['bone_block','quartz_slab','black_concrete','tuff','tuff_bricks','polished_tuff','chiseled_tuff']); q[:30]=0; g=np.argwhere(q); g=g[(g[:,2]+O[0]>809)&(g[:,2]+O[0]<890)&(np.abs(g[:,1]+O[2]-1095)<22)]; print('남은 응회암·뼈',len(g),[P(O,p) for p in g[:10]])
C=np.where(n=='cave_air',AIR,N); D,_=walk(C,(26-O[1],1095-O[2],890-O[0])); L=light(C); w=D>=0; w&=(np.arange(b[0],b[1])<886)[None,None]&(np.abs(np.arange(b[2],b[3])-1095)<20)[None,:,None]; print('신전 안 걷는 칸',int(w.sum()),'빛0',int((w&(L==0)).sum()),'평균',round(float(L[w].mean()),1))
E=[('정면',(908,33,1097),(872,46,1095),85),('홀에서 성소',(866,33.6,1095),(820,38,1095),80),('성소',(832,33.6,1099),(816,38,1095),88),('홀 위 (떠 있는 담)',(872,34,1099),(865,40,1095),75)]
eyes(N,O,E,'_검토A_7안.png'); eyes(V,O,E[:3],'_검토A_7안전.png')
