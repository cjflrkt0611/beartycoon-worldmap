"""세 곳 시안(본/승인판)에 독립 검토에서 나온 것을 좌표로만 고쳐 본/ 에 다시 씀. 난수로 놓은 풀·꽃·나무 자리는 그대로. python 마무리.py"""
import numpy as np, json, collections, re, math
def 점(s): return [tuple(map(int,q.split(','))) for q in s.split()]
class 본:
    def __init__(s,n):
        d=np.load(f'본/승인판/_{n}.npz',allow_pickle=True); s.n=n; s.d=dict(d); s.V=d['V'].copy(); s.V0=d['V']; s.A=d['A']; s.O=[int(v) for v in d['O']]; s.K=[str(k) for k in d['keys']]
    def i(s,x,y,z): return y-s.O[1],z-s.O[2],x-s.O[0]
    def g(s,x,y,z): return s.K[s.V[s.i(x,y,z)]].split('[')[0][10:]
    def p(s,x,y,z,n,**k):
        if n=='spruce_slab' or n.endswith('_slab'): k={'type':'bottom','waterlogged':'false',**k}
        if n=='oak_fence': k={**{q:'false' for q in('east','north','south','waterlogged','west')},**k}
        if n=='water': k={'level':'0'}
        if n=='grass_block': k={'snowy':'false'}
        t='minecraft:'+n+('['+','.join(f'{a}={k[a]}' for a in sorted(k))+']' if k else '')
        if t not in s.K: print('새 이름',t); s.K.append(t)
        s.V[s.i(x,y,z)]=s.K.index(t)
    def 옛(s,x,y,z): s.V[s.i(x,y,z)]=s.A[s.i(x,y,z)]
    def 끝(s):
        s.d.update(V=s.V,keys=np.array(s.K)); np.savez_compressed(f'본/_{s.n}.npz',**s.d); C=np.argwhere(s.V!=s.A); F=[dict(x=int(x)+s.O[0],y=int(y)+s.O[1],z=int(z)+s.O[2],전=s.K[s.A[y,z,x]],후=s.K[s.V[y,z,x]]) for y,z,x in C]; json.dump(F,open(f'본/{s.n}.json','w',encoding='utf8'),ensure_ascii=False)
        e=s.V!=s.V0; print(s.n,'바뀐 칸',len(F),'승인판과 다른 칸',int(e.sum()),collections.Counter(s.K[a].split('[')[0][10:]+'→'+s.K[b].split('[')[0][10:] for a,b in zip(s.V0[e],s.V[e])).most_common(14))
물=('water','seagrass','tall_seagrass')
b=본('물가'); ids=[k.split('[')[0][10:] for k in b.K]; G=np.array([k=='gravel' for k in ids]); PL=np.array([k in('short_grass','tall_grass','fern','large_fern','sugar_cane','cornflower','azure_bluet','oxeye_daisy','blue_orchid','firefly_bush') for k in ids]); n=0
for y,z,x in np.argwhere(G[b.V[:-1]]&PL[b.V[1:]]&((b.V[:-1]!=b.A[:-1])|(b.V[1:]!=b.A[1:]))): b.p(x+b.O[0],y+b.O[1],z+b.O[2],'grass_block'); n+=1
print('자갈 위 식물 밑',n)
M=['mossy_stone_bricks','stone_bricks','mossy_cobblestone','mossy_stone_bricks']
for x in range(3513,3519):   # 교각을 강바닥까지 세 칸 두께로
    for z in(2551,2552,2553):
        for y in range(-20,-11): b.g(x,y,z) in 물+('air',) and b.p(x,y,z,M[(x*7+y*3+z*5)%4])
돌=('stone_bricks','mossy_stone_bricks','mossy_cobblestone','cobblestone','cracked_stone_bricks')
for cx,cz in((3500,2542),(3520,2546),(3510,2548),(3521,2553),(3508,2553),(3511,2556),(3517,2557),(3523,2558)):   # 물 위 타일처럼 보이던 돌: 가운데는 한 칸 솟고 가장자리는 잠김
    c=sorted((math.hypot(x-cx,z-cz),x,z) for x in range(cx-3,cx+4) for z in range(cz-3,cz+4) if b.g(x,-13,z) in 돌 and b.g(x,-12,z)=='air' and b.V[b.i(x,-13,z)]!=b.A[b.i(x,-13,z)] and not(3513<=x<=3518 and 2551<=z<=2553))
    for j,(r,x,z) in enumerate(c):
        if j==0 or j==1 and len(c)>4: b.p(x,-12,z,'mossy_cobblestone' if (x+z)%2 else 'cobblestone')
        elif j%2 and b.g(x,-14,z) not in 물: b.p(x,-13,z,'water')
lf=next(k for k in b.K if k.startswith('minecraft:oak_leaves') and 'persistent=true' in k and 'waterlogged=false' in k)
for q in 점('3553,-11,2528 3555,-10,2524 3554,-9,2524 3557,-9,2526 3553,-9,2529 3554,-8,2528 3554,-7,2525 3554,-7,2527 3557,-7,2527 3556,-6,2527'): assert b.g(*q)=='spruce_leaves',q; b.V[b.i(*q)]=b.K.index(lf)
# 물이 안 닿는 바닥에 심긴 갈대는 뺌
ids=np.array([k.split('[')[0][10:] for k in b.K]); k=0
for y,z,x in np.argwhere((ids=='sugar_cane')[b.V]&(b.V!=b.A)):
    X,Y,Z=x+b.O[0],y+b.O[1],z+b.O[2]
    if b.g(X,Y-1,Z)=='sugar_cane': continue
    if b.g(X,Y-1,Z) not in('grass_block','dirt','coarse_dirt','sand','podzol','moss_block') or not any(b.g(X+a,Y-1,Z+c) in 물 for a,c in((1,0),(-1,0),(0,1),(0,-1))):
        while b.g(X,Y,Z)=='sugar_cane': b.p(X,Y,Z,'air'); Y+=1; k+=1
print('뺀 갈대',k); b.끝()
b=본('과수')
[b.p(x,-1,z,'water') for x in(3481,3482,3483) for z in(3695,3696,3697)]
for x in range(3483,3488): b.p(x,2,3677,'air'); b.p(x,1,3677,'spruce_slab')
b.p(3484,1,3696,'oak_fence'); b.p(3484,2,3696,'oak_fence'); [b.p(x,3,3696,'stripped_oak_log',axis='x') for x in(3483,3484)]; b.p(3485,-2,3676,'dirt'); b.끝()
b=본('바위숲'); ids=np.array([k.split('[')[0][10:] for k in b.K]); ch=b.V!=b.A; oak=np.isin(ids,['oak_leaves','oak_wood','oak_log'])[b.V]&ch; z0,x0=2668-b.O[2],2684-b.O[0]; zz,xx=np.ogrid[:b.V.shape[1],:b.V.shape[2]]; oak&=(np.hypot(zz-z0,xx-x0)<16)[None]; tr=np.isin(ids,['oak_wood','oak_log'])[b.V]&oak; dt=np.zeros_like(oak); dt[:-1]=tr[1:]; dt&=ch&(ids=='dirt')[b.V]; b.V[oak|dt]=b.A[oak|dt]; print('뺀 참나무',int(oak.sum()),'밑 흙',int(dt.sum()))
[b.p(2724,-4,z,'rooted_dirt') for z in(2644,2645,2646)]; b.p(2724,-3,2644,'air'); print('동쪽 입구 위',[b.g(2724,y,z) for z in(2644,2645,2646) for y in(-3,-2)]); b.끝()
