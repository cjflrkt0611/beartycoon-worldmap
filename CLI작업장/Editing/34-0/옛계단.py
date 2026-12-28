from 공 import *
b=(4790,4920,1925,2030,60,190); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); T=TT
art=np.isin(n,['stone_bricks','stone_brick_stairs','stone_brick_slab','cobblestone','cobblestone_stairs','cobblestone_slab','mossy_cobblestone','cracked_stone_bricks','mossy_stone_bricks','stone_stairs','stone_slab','andesite_stairs','andesite_slab','polished_andesite','cobblestone_wall','stone_brick_wall','lantern','spruce_fence','spruce_planks','spruce_stairs','spruce_slab','ladder','cobbled_deepslate','cobbled_deepslate_stairs'])
q=np.argwhere(art); C=collections.Counter(n[art].tolist()); print(C)
g=hmap(V) if False else None; s=~(T['air']|T['plant']|T['tree'])[V]; h=V.shape[0]-1-s[::-1].argmax(0)+O[1]; top=names(V[h-O[1],np.arange(V.shape[1])[:,None],np.arange(V.shape[2])[None]])
for z in range(1940,2016,3): print(z,' '.join(f'{h[z-O[2],x-O[0]]:3d}'+{'coarse_dirt':'c','grass_block':'g','stone':'s','andesite':'a','cobblestone':'o','stone_bricks':'b'}.get(top[z-O[2],x-O[0]],'?') for x in range(4806,4906,4)))
eyes(V,O,[('옛 계단 위에서',(4850,235,2030),(4855,150,1975),60),('밖에서',(4825,165,2075),(4850,150,1975),60)],'_옛계단.png')
