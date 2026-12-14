"""맵 안(x,z 0..5999) 청크에서 낮춤으로 없어진 것: 옛 y-64..-17 블록(새 세계 밖), 옛 y-16..-12 중 기반암으로 바뀐 블록, BE·개체."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from collections import Counter
from multiprocessing import Pool
BED = io.REG.get('bedrock')
NAT = set('deepslate stone tuff bedrock air cave_air void_air lava water gravel clay basalt blackstone smooth_basalt calcite amethyst_block budding_amethyst terracotta sandstone dirt granite diorite andesite cobbled_deepslate magma_block obsidian packed_ice ice snow_block glow_lichen pointed_dripstone dripstone_block moss_block moss_carpet sculk sculk_vein sculk_sensor sculk_catalyst sculk_shrieker sand red_sand red_sandstone infested_deepslate infested_stone small_amethyst_bud medium_amethyst_bud large_amethyst_bud amethyst_cluster cave_vines cave_vines_plant rooted_dirt hanging_roots azalea flowering_azalea clay seagrass tall_seagrass kelp kelp_plant big_dripleaf big_dripleaf_stem small_dripleaf spore_blossom coarse_dirt grass_block'.split())
def isnat(nm): return nm in NAT or nm.endswith('_ore') or 'terracotta' in nm
def job(rel):
    po, pn = OLD/rel, NEW/rel
    rx, rz = map(int, po.name.split('.')[1:3])
    if not (0 <= rx <= 11 and 0 <= rz <= 11): return rel, Counter(), [], Counter()
    nc = dict(chunks(pn)) if pn.exists() else {}
    lost = Counter(); bes = []; bed = Counter()
    for i, o in chunks(po):
        cx, cz = rx*32+i%32, rz*32+i//32
        if not (0 <= cx*16 < 6000 and 0 <= cz*16 < 6000): continue
        vo = io.chunk_volume(o)
        u, c = np.unique(vo[0:48], return_counts=True)
        for g, k in zip(u, c):
            nm = io.REG.names[int(g)]
            if not isnat(nm): lost[nm] += int(k)
        if i in nc:
            vn = io.chunk_volume(nc[i])
            m = (vn[0:5] == BED) & (vo[48:53] != BED)
            u, c = np.unique(vo[48:53][m], return_counts=True)
            for g, k in zip(u, c):
                nm = io.REG.names[int(g)]
                if not isnat(nm): bed[nm] += int(k)
        for e in plain(9, o['block_entities'][1]) if 'block_entities' in o else []:
            if e['y'] <= -12: bes.append((e['id'], e['x'], e['y'], e['z']))
    return rel, lost, bes, bed
if __name__ == '__main__':
    jobs = sorted(f'dimensions/minecraft/overworld/region/{p.name}' for p in (OLD/'dimensions/minecraft/overworld/region').glob('*.mca'))
    L = Counter(); byreg = {}; B = []; BD = Counter()
    with Pool(10) as pool:
        for rel, lost, bes, bed in pool.imap_unordered(job, jobs):
            L.update(lost); B += bes; BD.update(bed)
            if lost: byreg[rel.split('/')[-1]] = dict(lost.most_common(8))
    print('맵안 잃은 비자연 블록(옛 y-64..-17)', json.dumps(L.most_common(), ensure_ascii=False))
    print('맵안 기반암으로 덮인 비자연 블록(옛 y-16..-12)', json.dumps(BD.most_common(), ensure_ascii=False))
    print('리전별', json.dumps(byreg, ensure_ascii=False))
    print('맵안 BE(옛 y<=-12, 사라짐)', len(B), Counter(b[0] for b in B)); print(json.dumps(sorted(B, key=lambda b:(b[1],b[3])), ensure_ascii=False))
