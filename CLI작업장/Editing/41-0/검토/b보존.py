from 기본 import *
ch=N!=V; W=WATt[N]; nw=W&ch
c=collections.Counter()
for ax,s in ((0,1),(0,-1),(2,1),(2,-1),(1,1),(1,-1)):
    r=np.roll(nw,s,ax)&~W; c.update(NM[N[r]].tolist())
print('새 물 이웃',c.most_common(40))
print('분수 어귀 벽 전', {(x,z):K[V[49,z-OZ,x-OX]] for x in(3139,3140,3141,3142) for z in(3217,3218,3219,3220,3221)})
# 전→후
print('없어진 것',collections.Counter(NM[V[ch]].tolist()).most_common(60))
print('생긴 것',collections.Counter(ks[N[ch]].tolist()).most_common(80))
nat=m(lambda a,b:a in 'stone andesite diorite granite tuff dirt grass_block coarse_dirt gravel moss_block rooted_dirt podzol clay sand deepslate calcite dripstone_block air water short_grass tall_grass fern large_fern'.split() or a.endswith(('_ore','_leaves','_log')) or PLt[K.index(b)])
b=ch&~nat[V]; 
for n,q in collections.Counter(ks[V[b]].tolist()).most_common(40):
    p=np.argwhere(b&(ks[V]==n)) if q<400 else np.argwhere(b&(V==K.index(n))); print(q,n,C(p.min(0)),C(p.max(0)))
w=np.load(D+'_우물굴.npy'); dist=ND.distance_transform_edt(~w); print('우물굴 바뀜',int((ch&w).sum()),'최소거리',dist[ch].min(),'빈/물로 바뀐 칸 최소',dist[ch&(AIRt|WATt)[N]].min(), '우물굴칸',int(w.sum()))
def walkj(j):
    for a,p in j.items():
        x,y,z=p[:3]; 
        yield a,x,y,z
        if len(p)>4 and isinstance(p[4],list): yield a+'_b',*p[4][:3]
j={}
for f in('자리39.json','새벽녘안자리.json'): j.update(json.load(open(D+'../37-1/'+f,encoding='utf8')))
dc=ND.distance_transform_edt(~ch); r=[]
for a,x,y,z in walkj(j):
    i=(int(np.floor(y))-OY,int(np.floor(z))-OZ,int(np.floor(x))-OX)
    if all(0<=i[k]<N.shape[k] for k in range(3)): r.append((round(float(dc[i]),1),a,(x,y,z),NM[N[i[0]-1,i[1],i[2]]],NM[N[i]]))
r.sort(); print('NPC',len(r),r[:12])
