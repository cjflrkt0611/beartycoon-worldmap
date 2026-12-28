import numpy as np,glob,collections,re
def grp(n):
    if n.endswith('_leaves') or n in('nether_wart_block','warped_wart_block'): return '잎'
    if n.endswith(('_log','_wood','_stem','_hyphae')) : return '줄기'
    if 'glass' in n: return '유리'
    if n in('lantern','soul_lantern','glowstone','sea_lantern','shroomlight','end_rod','torch','campfire','redstone_lamp') or n.endswith(('froglight','_lantern','candle')): return '조명'
    if n.endswith(('_fence','iron_chain','chain','_planks','_slab','_stairs','_trapdoor','ladder')): return '나무부재'
    return '그밖'
if __name__=='__main__':
    R=[]
    for f in glob.glob('뜬_*.npz'):
        d=np.load(f); k=np.array([s.split(':')[1].split('[')[0] for s in d['keys']]); c,v,l=d['c'],d['v'],d['k']
        if not len(l): continue
        s=np.flatnonzero(np.r_[True,l[1:]!=l[:-1]]); e=np.r_[s[1:],len(l)]
        for a,b in zip(s,e): n=collections.Counter(k[v[a:b]].tolist()); g=collections.Counter(); [g.update({grp(q):w}) for q,w in n.items()]; R.append((f[2:-4],b-a,c[a:b].min(0).tolist(),c[a:b].max(0).tolist(),g,n))
    print('덩이',len(R),'칸',sum(r[1] for r in R))
    T=collections.defaultdict(lambda:[0,0]); 
    for r in R: t=r[4].most_common(1)[0][0]; T[t][0]+=1; T[t][1]+=r[1]
    print(dict(T)); by=collections.Counter(); 
    for r in R: by[r[0]]+=1
    print(by.most_common(60))
    R.sort(key=lambda r:-r[1]); 
    for r in R[:70]: print(r[0],r[1],r[2],r[3],dict(r[4]),r[5].most_common(3))
