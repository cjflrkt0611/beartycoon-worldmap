"""설계 뒤 정본이 바뀐 칸을 모두 보이고, 잔디·식물이 자란 것뿐이면 목록의 '전' 값만 지금 것으로 맞춤(설계는 그대로)"""
from 강 import *
d=dict(np.load('합_강과못.npz')); c=d['c']; K=[str(k) for k in d['keys']]; b=d['b'].copy(); ok=True; idx={tuple(p):i for i,p in enumerate(c.tolist())}; nat=('farmland','grass_block','dirt','sugar_cane','short_grass','tall_grass','vine','seagrass','tall_seagrass','kelp','wheat','carrots','potatoes','beetroots','air','cave_vines','leaf_litter','bamboo')
for t,B in BOX.items():
    k0=np.array(json.load(open(f'_V{t}_이름.json'))); V=np.load(f'_V{t}.npy'); N=rdw(*B); k1=np.array(io.REG.keys)
    u=np.unique(V); m0={int(a):k0[a] for a in u}; rk={k:i for i,k in enumerate(io.REG.keys)}; L=np.zeros(int(V.max())+1,int); L[u]=[rk[m0[int(a)]] for a in u]; D=np.argwhere(L[V]!=N); print(t,'달라진 칸',len(D))
    for y,z,x in D[:60]:
        p=(int(x)+B[0],int(y)+B[4],int(z)+B[2]); o,w=k0[V[y,z,x]],k1[N[y,z,x]]; i=idx.get(p); print(p,o,'→',w,'| 목록',K[d['a'][i]] if i is not None else '밖')
        if not all(q.split('[')[0].split(':')[-1] in nat for q in (o,w)): ok=False
        if i is not None:
            if w not in K: K.append(w)
            b[i]=K.index(w)
    ok&=len(D)<=60
if ok and '맞춤' in sys.argv: m=b!=d['a']; print('이미 설계와 같아 뺀 칸',int((~m).sum())); d.update(c=c[m],b=b[m],a=d['a'][m],keys=np.array(K)); np.savez_compressed('합_강과못.npz',**d); print('전 값 맞춤')
print('자란 것뿐',ok)
