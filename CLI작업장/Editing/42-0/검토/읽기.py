"""독립 검토 공통: 배열만 읽음 (설계 코드 import 안 함)"""
import os,sys,json,numpy as np,re
sys.stdout.reconfigure(encoding='utf8')
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H)
src=open('자리.py',encoding='utf8').read(); ns={}; exec(src,ns); S=ns['S']; KEYS=list(S)
class P:
    def __init__(s,k,box=None):
        s.k=k; b=S[k]['box']; s.O=(b[0],b[4],b[2]); s.B=b; s.V=np.load(f'_V{k}.npy'); s.N=np.load(f'_N{k}.npy'); s.K=json.load(open(f'_이름{k}.json',encoding='utf8')); s.F=np.load(f'_면{k}.npz')
        s.nm=np.array([q.split('[')[0].split(':')[-1] for q in s.K]); s.pr=[dict(a.split('=') for a in q[:-1].split('[')[1].split(',')) if '[' in q else {} for q in s.K]
    def T(s,f): return np.array([bool(f(n,p)) for n,p in zip(s.nm,s.pr)])
    def xyz(s,p): return [(int(x)+s.O[0],int(y)+s.O[1],int(z)+s.O[2]) for y,z,x in p]
AIR={'air','cave_air','void_air'}
PL=lambda n:n in('short_grass','tall_grass','fern','large_fern','dandelion','poppy','lily_pad','sugar_cane','snow','vine','dead_bush','bush','firefly_bush','leaf_litter','wildflowers','pink_petals','cactus_flower','short_dry_grass','tall_dry_grass','brown_mushroom','red_mushroom','sweet_berry_bush','hanging_roots','glow_lichen','sunflower','lilac','peony','rose_bush','nether_sprouts','crimson_roots','warped_roots','torch','wall_torch','seagrass','tall_seagrass','kelp','kelp_plant','cornflower','allium','azure_bluet','oxeye_daisy','lily_of_the_valley','blue_orchid','cobweb','fire','redstone_wire','rail','ladder','spore_blossom','small_dripleaf','sea_pickle') or n.endswith(('_tulip','_sapling','_carpet','_button','_pressure_plate','_sign','_banner','_torch','_rail'))
WT=lambda n,p:n in('water','seagrass','tall_seagrass','kelp','kelp_plant','bubble_column')
TREE=lambda n:n.endswith(('_leaves','_log','_wood','_stem','_hyphae'))
