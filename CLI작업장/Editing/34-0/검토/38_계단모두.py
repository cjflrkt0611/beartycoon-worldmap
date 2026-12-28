"""고원 여섯 곳 둘레 전체에서 계단·반블록 덩이(건물 밖 흙·돌 위에 바로 놓인 것)"""
from 공통검 import *
import json
i=int(sys.argv[1]); X=list(range(4230,5700,300)); Z=list(range(1250,2430,300)); C=[(x,z) for x in X for z in Z]; R=[]
NAT=['stone','andesite','tuff','cobblestone','mossy_cobblestone','dirt','coarse_dirt','grass_block','gravel','moss_block','diorite','granite','calcite','deepslate','dirt_path','podzol','rooted_dirt']
for x0,z0 in C[i::4]:
    b=(x0-8,min(x0+308,5710),z0-8,min(z0+308,2440),-40,215); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V).astype(str)
    S=np.char.endswith(n,'_stairs')|np.char.endswith(n,'_slab'); nat=np.isin(n,NAT); u=np.zeros_like(S); u[1:]=S[1:]&(nat[:-1]|S[:-1])
    l,k=ND.label(ND.binary_dilation(S,np.ones((3,3,3)),iterations=3)); l*=S
    for j,s in enumerate(ND.find_objects(l),1):
        if s is None: continue
        q=l[s]==j; m=int(q.sum())
        if m<6: continue
        big=tuple(slice(max(0,a.start-3),a.stop+3) for a in s); nb=n[big]; T=TT; W=V[big]; so=~(T['air']|T['plant']|T['tree']|T['fluid'])[W]; art=so&~np.isin(nb,NAT+['coal_ore','iron_ore','copper_ore','emerald_ore','lapis_ore','sand','clay','mud','snow_block'])&~(np.char.endswith(nb,'_stairs')|np.char.endswith(nb,'_slab'))
        R.append((m,int(art.sum()),[int(s[2].start+O[0]),int(s[2].stop-1+O[0])],[int(s[0].start+O[1]),int(s[0].stop-1+O[1])],[int(s[1].start+O[2]),int(s[1].stop-1+O[2])],collections.Counter(n[s][q].tolist()).most_common(2)))
json.dump(R,open(f'검토/_계단{i}.json','w',encoding='utf8'),ensure_ascii=False)
