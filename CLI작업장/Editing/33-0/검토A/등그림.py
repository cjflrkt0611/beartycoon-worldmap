import sys; sys.path.insert(0,'검토A'); from 공 import *
b=(890,1225,950,1320,-10,150); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_등줄이기'])
n=names(N); L0,L1=light(V),light(N)
cv=lambda A:np.isin(names(A),['air','cave_air'])
# 눈 자리: 걷는 칸 가운데 시야가 트인 곳
W=np.load('_등_걷는칸.npy'); p=np.c_[W[:,0]+6-O[1],W[:,1]+976-O[2],W[:,2]+796-O[0]]; ok=((p>=0)&(p<N.shape)).all(1); p=p[ok]
G=np.isin(n,['shroomlight','lantern','campfire']); G0=np.isin(names(V),['shroomlight','lantern','campfire'])
for lab,g in(('전',G0),('후',G)):
    d=ND.uniform_filter(g.astype(np.float32),(15,25,25))*15*25*25; v=d[tuple(p.T)]; print(lab,'걷는 자리 둘레(25칸) 등 수 평균',round(float(v.mean()),1),'최대',int(round(float(v.max()))),P(O,p[int(v.argmax())]))
for e in [(1100,64,1076),(1090,56,1090),(1045,55,1116),(1092,69,1020)]:
    q=np.abs(p-(np.array([e[1],e[2],e[0]])-np.array([O[1],O[2],O[0]]))).sum(1); print('몰림 둘레',e,P(O,p[int(q.argmin())]),collections.Counter(n[tuple(slice(max(0,c-6),c+7) for c in (e[1]-O[1],e[2]-O[2],e[0]-O[0]))][np.isin(n[tuple(slice(max(0,c-6),c+7) for c in (e[1]-O[1],e[2]-O[2],e[0]-O[0]))],['shroomlight','lantern','campfire','magma_block'])].tolist()))
