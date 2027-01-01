import numpy as np, json, collections, os
from scipy import ndimage as ND
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../'
V=np.load(D+'_V.npy'); N=np.load(D+'_N.npy'); K=json.load(open(D+'_N_이름.json')); NM=np.array([k.split('[')[0].replace('minecraft:','') for k in K]); ks=np.array(K)
OX,OY,OZ=3040,40,3080
C=lambda p:(int(p[2])+OX,int(p[0])+OY,int(p[1])+OZ)
def m(f): return np.array([bool(f(a,b)) for a,b in zip(NM,K)])
AIRt=m(lambda a,b:a in('air','cave_air','void_air'))
WATt=m(lambda a,b:a in('water','seagrass','tall_seagrass','kelp','kelp_plant','bubble_column') or 'waterlogged=true' in b)
PLt=m(lambda a,b:a in('short_grass','tall_grass','fern','large_fern','poppy','cornflower','dandelion','azure_bluet','oxeye_daisy','allium','lily_of_the_valley','pink_petals','wildflowers','leaf_litter','bush','firefly_bush','dead_bush','sweet_berry_bush','moss_carpet','lily_pad','glow_lichen','vine','cave_vines','cave_vines_plant','sugar_cane','candle','torch','wall_torch','seagrass','tall_seagrass','pointed_dripstone','hanging_roots','spore_blossom','rose_bush','peony','lilac','sunflower','pink_tulip','red_tulip','white_tulip','orange_tulip','blue_orchid','snow','brown_mushroom','red_mushroom','short_dry_grass','tall_dry_grass','cactus_flower','ladder') or a.endswith(('_button','_sign','_pressure_plate','rail','_sapling','_carpet','_banner','_tulip')))
TREt=m(lambda a,b:a.endswith(('_log','_leaves','_wood')))
