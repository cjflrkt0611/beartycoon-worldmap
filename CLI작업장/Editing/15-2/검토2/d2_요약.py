"""검토2-2: 단계별 바뀐 칸 분류. 지형 상자 밖 변경, 상자 안 인공 블록 변경, 나무 단계 블록 종류."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2')
keys = json.load(open(OUT/'keys.json', encoding='utf8'))
names = [k.split('[')[0].split(':')[-1] for k in keys]
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'snow_block', 'pale_moss_block', 'red_sand', 'bedrock', 'diorite', 'calcite', 'dirt_path', 'farmland', 'sandstone', 'terracotta', 'mycelium', 'packed_ice', 'ice', 'powder_snow'}
def cls(n):
    if n in ('air', 'cave_air'): return '공기'
    if n in ('water', 'lava', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column'): return '물'
    if n.endswith(('_leaves', '_log', '_wood')) or n in ('vine', 'cocoa', 'bee_nest', 'mangrove_roots', 'muddy_mangrove_roots') or (n.endswith('_fence') and 'nether' not in n): return '나무'
    if n in NAT or n.endswith('_ore'): return '자연'
    if n.endswith(('_sapling', '_petals', '_tulip', '_mushroom', '_carpet', 'grass', 'fern', '_bush', 'bush', 'flowers', 'flower', 'blossom', 'litter', 'moss')) or n in (
            'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'snow', 'peony', 'rose_bush', 'lilac', 'sunflower',
            'pale_hanging_moss', 'hanging_roots', 'glow_lichen', 'sugar_cane', 'lily_pad', 'cactus', 'pink_petals', 'leaf_litter', 'wildflowers', 'firefly_bush', 'pitcher_plant', 'spore_blossom', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf'):
        return '풀'
    return '인공'
C = np.array([cls(n) for n in names])
res = {}
for st in ('황혼', '엘프', '지형'):
    d = np.load(OUT/f'diff_{st}.npz'); x, y, z, a, b = d['x'], d['y'], d['z'], d['a'], d['b']
    r = {'칸': int(len(x)), 'x': [int(x.min()), int(x.max())], 'z': [int(z.min()), int(z.max())], 'y': [int(y.min()), int(y.max())]}
    pair = collections.Counter(zip(C[a].tolist(), C[b].tolist())); r['분류쌍'] = {f'{p}→{q}': v for (p, q), v in pair.most_common()}
    nb = collections.Counter(zip(np.array(names)[a].tolist(), np.array(names)[b].tolist())); r['이름쌍_상위'] = {f'{p}→{q}': v for (p, q), v in nb.most_common(60)}
    art = (C[a] == '인공') | (C[b] == '인공')
    r['인공칸'] = int(art.sum()); r['인공이름쌍'] = {f'{p}→{q}': v for (p, q), v in collections.Counter(zip(np.array(names)[a[art]].tolist(), np.array(names)[b[art]].tolist())).most_common(60)}
    # 인공 변경 무리(16칸 격자로 묶어 자리)
    if art.any():
        g = collections.Counter(zip((x[art]//8*8).tolist(), (z[art]//8*8).tolist()))
        r['인공자리_8칸'] = [f'{k[0]},{k[1]}:{v}' for k, v in g.most_common(40)]
    birch_b = np.array(['birch' in n for n in names])
    r['자작_후에생김'] = int((birch_b[b] & ~birch_b[a]).sum()); r['자작_전에있다없어짐'] = int((birch_b[a] & ~birch_b[b]).sum())
    if st == '지형':
        out = (x < 1640) | (x >= 3280) | (z < 1800) | (z >= 2440)
        r['상자밖칸'] = int(out.sum())
        r['상자밖_분류쌍'] = {f'{p}→{q}': v for (p, q), v in collections.Counter(zip(C[a[out]].tolist(), C[b[out]].tolist())).most_common()}
        r['상자밖_이름쌍'] = {f'{p}→{q}': v for (p, q), v in collections.Counter(zip(np.array(names)[a[out]].tolist(), np.array(names)[b[out]].tolist())).most_common(30)}
        r['상자밖_범위'] = [int(x[out].min()), int(z[out].min()), int(x[out].max()), int(z[out].max())] if out.any() else None
        r['상자밖_최대거리'] = int(np.maximum.reduce([1640-x[out], x[out]-3279, 1800-z[out], z[out]-2439]).max()) if out.any() else 0
        if out.any():
            g = collections.Counter(zip((x[out]//16*16).tolist(), (z[out]//16*16).tolist()))
            r['상자밖자리_16칸'] = [f'{k[0]},{k[1]}:{v}' for k, v in g.most_common(30)]
    res[st] = r
    print(st, json.dumps({k: v for k, v in r.items() if k in ('칸', 'x', 'z', 'y', '분류쌍', '인공칸', '자작_후에생김', '상자밖칸', '상자밖_분류쌍', '상자밖_최대거리')}, ensure_ascii=False))
json.dump(res, open(OUT/'d2_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
