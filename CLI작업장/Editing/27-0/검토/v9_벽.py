from 공 import *
yy=np.arange(264)[:,None,None]-64; r=np.maximum(abs(np.arange(341)-170)[None,:,None],abs(np.arange(341)-170)[None,None,:]); hh=np.array([half(q) for q in range(-64,200)])[:,None,None]
air=N=='air'; l,_=ndi.label(air&(r<hh-4)); inn=l==l[I(0,20,5)]
out=(r>hh)&(yy>0)|(yy>110); d=ndi.distance_transform_cdt(~np.broadcast_to(out,V.shape),'chessboard')
for nm,(a,b) in {'1층 Y4~23':(4,23),'2층 Y24~45':(24,45),'Y46~63':(46,63),'왕의 방 Y64~81':(64,81),'별의 방 Y84~92':(84,92)}.items():
    m=inn&(yy>=a)&(yy<=b)&~((np.arange(341)-170>70)[None,:,None]&(abs(np.arange(341)-170)<=6)[None,None,:]); q=np.where(m,d,999); k=np.unravel_index(q.argmin(),q.shape); print(nm,'겉 비탈까지 가장 얇은 벽',int(q.min())-1,rel(k))
# 등끼리 너무 가까운 것(전당)
P=[rel(p) for p in np.argwhere(N=='lantern') if abs(p[2]-170)<=18 and 50<=p[1]-170<=69 and p[0]-64<20]; print('수호자의 전당 등',len(P)); print(sorted(P,key=lambda a:(a[2],a[0])))
print('가까운 쌍(3칸 이하)',[(a,b) for i,a in enumerate(P) for b in P[i+1:] if abs(a[0]-b[0])+abs(a[2]-b[2])<=4])
# 대회랑 위쪽 끝·우물 테두리: 바닥 구멍 난간, 옛 모래사다리 남음
print('사다리·거미줄·모래 남음',Counter(N[64:165,72:262,80:261][np.isin(N[64:165,72:262,80:261],['ladder','cobweb','sand','red_sand','gravel','suspicious_sand','stone_pressure_plate','tripwire','lava','magma_block'])].tolist()))
