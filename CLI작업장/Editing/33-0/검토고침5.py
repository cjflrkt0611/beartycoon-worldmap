from 도구 import *
def small(V,A,O):
    s=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,k=ND.label(s,np.ones((3,3,3))); ed=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); f=s&~np.isin(lb,ed); return [(int(x)+O[0],int(y)+O[1],int(z)+O[2],nx(V[y,z,x])) for y,z,x in np.argwhere(f)]
# 골짜기 산장
b=(3980,4040,290,350,10,70); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V
R=[(4005,34,z) for z in range(314,318)]+[(4006,35,z) for z in range(314,318)]+[(x,37,z) for x in(4008,4011) for z in range(314,318)]+[(x,38,z) for x in(4009,4010) for z in range(314,317)]+[(x,39,z) for x in(4009,4010) for z in(314,315)]+[(4009,37,315),(4010,37,315)]
print('지붕 조각',len(R),collections.Counter(str(B.g(*p)) for p in R)); print('보',[str(B.g(x,35,318)) for x in(4009,4010)])
G=[(4005,34,318),(4006,35,318),(4007,36,318),(4008,37,318),(4011,37,318),(4012,36,318),(4009,38,317),(4010,38,317),(4009,39,316),(4010,39,316)]; print('틈',collections.Counter(str(B.g(*p)) for p in G))
be=A.copy(); f0=small(A,A,O)
for p in R: 
    if B.g(*p)!='air': B.s(*p,'air')
for x in(4009,4010): B.s(x,35,318,'air')
for p in G: B.s(*p,'dark_oak_planks')
print('새 뜬 칸',[f for f in small(V,A,O) if f not in f0])
def reach(W):
    ys=[y for y in range(33,37) if B.g(4009,y,316)=='air' and B.g(4009,y+1,316)=='air']; d=walk(W,(ys[0]-O[1],316-O[2],4009-O[0]))[0]; return int((d[33-O[1]:36-O[1],319-O[2]:325-O[2],4007-O[0]:4013-O[0]]>=0).any(0).sum())
print('침실 닿는 칸 전',reach(A),'후',reach(V)); lst('합_고침5_골짜기산장',A,V,O)
eyes(V,O,[('본채 2층에서 침실 쪽',(4009,35,313),(4009,35,322),85),('침실에서 본채 쪽',(4010,35,323),(4009,35,314),85),('바깥 남동',(4030,44,338),(4009,34,316),75),('바깥 북서',(3988,44,300),(4008,34,318),75)],'_고침_골짜기산장.png')
# 호숫가 산장 낚시 자리
b=(3665,3725,495,545,35,75); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; n=names(V); keep={(3686,49,518),(3703,49,526),(3692,49,528)}
L=[(int(x)+O[0],int(y)+O[1],int(z)+O[2],str(n[y,z,x])) for y,z,x in np.argwhere(np.isin(n,['lantern','soul_lantern','campfire','torch','wall_torch','sea_lantern','glowstone','shroomlight'])) if abs(y+O[1]-50)<=6]; print('불빛',L); c=collections.Counter()
for z in range(496,544):
    for x in range(3666,3724):
        if (x,49,z) in keep: continue
        if str(B.g(x,49,z)) in('ice','water') and any(abs(x-a)+abs(49-q)+abs(z-e)<=5 for a,q,e,_ in L): c[str(B.g(x,49,z))]+=1; B.s(x,49,z,'packed_ice')
print('바꾼 칸',c,'구멍',[str(B.g(*p)) for p in keep]); lst('합_고침5_낚시',A,V,O)
eyes(V,O,[('낚시 자리',(3712,57,540),(3696,49,524),80),('위에서',(3696,72,526),(3696,49,524),80)],'_고침_낚시.png')
