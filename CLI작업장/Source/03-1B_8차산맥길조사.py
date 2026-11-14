"""8차 조사: 3차 산맥길·끝 패드·NW 다리 남끝의 실제 블록(겉면 재질·높이·폭)과 산맥 위 나무·인공 블록을 백업 원본에서 읽는다. 월드는 읽기만 한다.
출력: Editing/03-1B_8차산맥길.npz (box 안 열마다 겉면 블록 번호·높이·맨 위 블록), Editing/03-1B_8차산맥길.json (재질 집계, 인공 블록 목록)
실행: python -I Source/03-1B_8차산맥길조사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-1'
X0, X1, Z0, Z1 = 4440, 5000, 250, 1420
H, W = Z1-Z0, X1-X0
GID = np.zeros((H, W), np.int32); GY = np.full((H, W), -64, np.int32); TID = GID.copy(); TY = GY.copy(); ABOVE = GID.copy()
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'sand', 'snow_block', 'snow', 'ice', 'packed_ice', 'blue_ice',
       'tuff', 'calcite', 'cobblestone', 'mossy_cobblestone', 'deepslate', 'clay', 'powder_snow', 'water', 'lava', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'air',
       'spruce_log', 'spruce_leaves', 'oak_log', 'oak_leaves', 'dark_oak_log', 'dark_oak_leaves', 'birch_log', 'birch_leaves', 'stripped_spruce_log', 'sweet_berry_bush',
       'dandelion', 'poppy', 'dead_bush', 'cave_air', 'mud', 'rooted_dirt', 'moss_block', 'mossy_cobblestone', 'smooth_basalt', 'basalt', 'blackstone', 'obsidian',
       'bedrock', 'copper_ore', 'iron_ore', 'coal_ore', 'gold_ore', 'lapis_ore', 'redstone_ore', 'diamond_ore', 'emerald_ore', 'deepslate_iron_ore', 'deepslate_coal_ore',
       'deepslate_copper_ore', 'deepslate_gold_ore', 'deepslate_redstone_ore', 'deepslate_lapis_ore', 'deepslate_diamond_ore', 'glow_lichen', 'pointed_dripstone', 'dripstone_block',
       'cobweb', 'snow', 'bubble_column', 'seagrass', 'kelp', 'kelp_plant', 'tall_seagrass', 'moss_carpet', 'azalea', 'hanging_roots', 'cave_vines', 'cave_vines_plant', 'amethyst_block',
       'budding_amethyst', 'smooth_basalt', 'amethyst_cluster', 'small_amethyst_bud', 'medium_amethyst_bud', 'large_amethyst_bud', 'infested_stone', 'infested_deepslate', 'tuff', 'raw_iron_block'}
ART = {}
raws = {}
for cz in range(Z0//16, (Z1+15)//16):
    for cx in range(X0//16, (X1+15)//16):
        nm = f'r.{cx//32}.{cz//32}.mca'
        if nm not in raws: raws[nm] = (BK/nm).read_bytes() if (BK/nm).exists() else (REGION/nm).read_bytes()
        b = payload(raws[nm], 32*(cz % 32)+cx % 32)
        if b is None: continue
        _, root = parse(b); v = chunk_volume(root)
        names = REG.names
        nonair = np.array([not n.endswith('air') for n in names])[v]
        soft = np.array([n.endswith('air') or n in ('snow', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'water') or 'leaves' in n or n.endswith('_log') for n in names])[v]
        tgt = np.array([n not in NAT for n in names])
        zs, xs = cz*16-Z0, cx*16-X0
        for lz in range(16):
            for lx in range(16):
                gz_, gx_ = zs+lz, xs+lx
                if not (0 <= gz_ < H and 0 <= gx_ < W): continue
                col = ~soft[:, lz, lx]; ys = np.nonzero(col)[0]
                if len(ys):
                    GY[gz_, gx_] = ys.max()-64; GID[gz_, gx_] = v[ys.max(), lz, lx]
                    ABOVE[gz_, gx_] = v[ys.max()+1, lz, lx] if ys.max()+1 < 384 else AIR
                t = np.nonzero(nonair[:, lz, lx])[0]
                if len(t): TY[gz_, gx_] = t.max()-64; TID[gz_, gx_] = v[t.max(), lz, lx]
                # 지면 위(지면+1 이상) 인공 블록
                art = tgt[v[:, lz, lx]] & (np.arange(384)-64 >= GY[gz_, gx_]-3)
                for y in np.nonzero(art)[0]:
                    k = REG.keys[v[y, lz, lx]]
                    ART.setdefault(k.split('[')[0], []).append([cx*16+lx, int(y)-64, cz*16+lz])
np.savez_compressed(WS/'Editing/03-1B_8차산맥길.npz', gid=GID, gy=GY, tid=TID, ty=TY, above=ABOVE, box=np.array([X0, X1, Z0, Z1]))
(WS/'Editing/03-1B_8차산맥길_블록번호.json').write_text(json.dumps(REG.keys, ensure_ascii=False), encoding='utf8')
names = np.array(REG.names, dtype=object)
u, c = np.unique(GID, return_counts=True)
print('겉면 재질 상위', sorted([(names[a], int(n)) for a, n in zip(u, c)], key=lambda t: -t[1])[:25])
summ = {k: dict(수=len(v_), X=[min(p[0] for p in v_), max(p[0] for p in v_)], Y=[min(p[1] for p in v_), max(p[1] for p in v_)], Z=[min(p[2] for p in v_), max(p[2] for p in v_)]) for k, v_ in ART.items()}
print(json.dumps(summ, ensure_ascii=False, indent=0)[:5000])
(WS/'Editing/03-1B_8차산맥길.json').write_text(json.dumps(dict(인공블록=summ), ensure_ascii=False, indent=1), encoding='utf8')
