"""29-1 길에서 절벽 면을 만들 때 건물 블록을 베낀 칸을 바위로 → 고침1.npz (지금 정본 기준)"""
from 공용 import *
out=[]
for n in('골목','골짜기','비탈'):
    k0,k1=np.load(f'../29-1/지금_{n}.npz'),np.load(f'../29-1/길_{n}.npz'); A,R=ids(k0['keys'])[k0['v']],ids(k1['keys'])[k1['v']]; o=k1['o']; H,Z,X=R.shape; PT=ND.binary_dilation(np.load(f'../29-1/_줄_{n}.npz')['path'],iterations=1)
    V=C.load_box(AR,int(o[0]),int(o[0])+X,int(o[2]),int(o[2])+Z,int(o[1]),int(o[1])+H); N=np.array(io.REG.names+['?']).astype(str); ok=np.isin(N,['air','red_sand','stone','dead_bush','packed_mud','sand'])|np.char.endswith(N,'terracotta')
    bad=(A!=R)&(V==R)&~ok[R]&~PT[None]; 
    if n=='골목': y0=54-int(o[1]); bad[y0-1:,2966-int(o[2]):2982-int(o[2]),5268-int(o[0]):5286-int(o[0])]=0
    else: bad&=~np.isin(N,['red_sandstone','red_sandstone_wall','lantern','gravel'])[R]
    print(n,'바꿀 칸',int(bad.sum()),collections.Counter(N[R[bad]].tolist()).most_common(20)); W=V.copy(); ter=np.char.endswith(N,'terracotta'); 
    for y in np.unique(np.argwhere(bad)[:,0]):
        c=R[y][ter[R[y]]]; W[y][bad[y]]=int(np.bincount(c).argmax()) if len(c) else io.REG.get('terracotta')
    # 떨어질 모래 위 등은 그대로. 길 가장자리(1칸) 안의 가구류도
    fur=(A!=R)&(V==R)&PT[None]&np.isin(N,['chest','barrel','hay_block','acacia_fence','acacia_slab','acacia_planks','jungle_log','clay','orange_wool','white_wool','sandstone_slab'])[R]
    if n=='골목': fur[y0-1:]=0
    print('  길 둘레 가구류',int(fur.sum()),[(tuple(int(q) for q in p[[2,0,1]]+o),str(N[R[tuple(p)]])) for p in np.argwhere(fur)[:12]]); W[fur]=io.REG.get('smooth_sandstone')
    y,z,x=np.nonzero(W!=V); out.append((np.c_[x+o[0],y+o[1],z+o[2]].astype(np.int32),V[y,z,x],W[y,z,x]))
wrl('고침1.npz',*[np.concatenate([q[i] for q in out]) for i in range(3)]); d=np.load('고침1.npz'); print(len(d['c']),d['c'].min(0),d['c'].max(0))
