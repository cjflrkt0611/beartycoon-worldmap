"""고원 둘레 상자에서 사람이 놓은 블록 덩이를 모두 찾아 목록으로. 인자: 조각 번호 0~19 (x 5칸 x z 4칸)"""
from 공통검 import *
import json
k=int(sys.argv[1]); i,j=k%5,k//5; x0=4230+i*294; z0=1250+j*293; b=(x0,x0+294,z0,z0+293)
ART=('ladder','spruce_planks','spruce_slab','spruce_stairs','spruce_fence','spruce_fence_gate','spruce_log','stripped_spruce_log','spruce_wood','stripped_spruce_wood','spruce_trapdoor','lantern','soul_lantern','iron_chain','chain','torch','wall_torch','oak_planks','oak_slab','oak_stairs','oak_fence','oak_log','scaffolding','dirt_path','campfire','stone_brick_stairs','stone_stairs','cobblestone_stairs','andesite_stairs','stone_slab','cobblestone_slab','stone_brick_slab','andesite_slab','polished_andesite','polished_andesite_slab','polished_andesite_stairs','cobblestone_wall','stone_brick_wall','andesite_wall','mossy_cobblestone_stairs','mossy_cobblestone_slab','mossy_cobblestone_wall','mossy_stone_brick_stairs','tuff_stairs','tuff_slab','tuff_wall','stone_bricks','smooth_stone','smooth_stone_slab','cobbled_deepslate_stairs','cobbled_deepslate_slab','dark_oak_planks','dark_oak_slab','dark_oak_fence','dark_oak_stairs','dark_oak_log','iron_bars','white_wool','red_wool','blue_wool','yellow_wool','green_wool','rail')
R=[]
for y0,y1 in((-40,110),(110,260)):
    V=rdw(*b,y0,y1); O=(x0,y0,z0); n=names(V); m=np.isin(n,ART); g=hmap(V,O); l,q=ND.label(ND.binary_dilation(m,np.ones((3,3,3)),iterations=2)); l=np.where(m,l,0)
    e=E(V); ex=np.zeros_like(m); 
    for ax in range(3):
        for s in(1,-1): ex|=np.roll(e,s,ax)
    for t,sl in enumerate(ND.find_objects(l),1):
        if sl is None: continue
        w=(l[sl]==t); c=collections.Counter(n[sl][w].tolist()); vis=int((w&ex[sl]).sum())
        if vis: R.append(dict(n=int(w.sum()),vis=vis,x=[sl[2].start+x0,sl[2].stop+x0-1],y=[sl[0].start+y0,sl[0].stop+y0-1],z=[sl[1].start+z0,sl[1].stop+z0-1],c=c.most_common(5)))
json.dump(R,open(f'_흔적{k}.json','w',encoding='utf8'),ensure_ascii=False); print(k,len(R))
