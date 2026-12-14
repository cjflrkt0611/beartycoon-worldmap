r"""16-0 던전새 6호 판독(정본 읽기만): r.1.5·r.0.5 를 기준월드/region 에 복사 + 판독_6.npz(V,X0,Z0), names_6.json, G6.npy(자연 땅 윗면 Y, 잎·풀·줄기 제외)
python -I -X utf8 판독.py"""
import sys, json, collections, shutil, hashlib
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
for fn in ('r.1.5.mca', 'r.0.5.mca'):
    f = L.AR / fn
    if f.exists(): print('정본', fn, hashlib.sha256(f.read_bytes()).hexdigest()[:16]); shutil.copyfile(f, HERE / '기준월드/region' / fn)
V, (X0, Z0) = L.read_box(464, 2656, 655, 2847, base=HERE / '기준월드/region')
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_6.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_6.json', 'w', encoding='utf8'))
SOFT = lambda b: b in ('air', 'cave_air', 'void_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'snow', 'vine', 'glow_lichen', 'moss_carpet', 'bush', 'firefly_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'cave_vines', 'cave_vines_plant', 'hanging_roots', 'pale_moss_carpet') \
    or b.endswith(('_leaves', 'flower', '_sapling', 'tulip', 'orchid', 'bluet', 'daisy', 'allium', 'petals', 'mushroom', '_log', '_wood', 'poppy', 'dandelion', 'cornflower', 'lily_of_the_valley', 'propagule', '_roots', 'vine', 'dripleaf'))
soft = np.array([SOFT(b) for b in base])
hard = ~soft[V]; top = 383 - np.argmax(hard[::-1], axis=0) - 64; np.save(HERE / 'G6.npy', top.astype(np.int16))
print('상자', V.shape, X0, Z0)
for z in range(2680, 2830, 6): print(z, ' '.join(f'{top[z - Z0, x - X0]:3d}' for x in range(480, 640, 6)))
print('x:  ', ' '.join(f'{x:3d}' for x in range(480, 640, 6)))
# 땅 위(자연 아님) 것
NAT = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'coal_ore', 'iron_ore', 'copper_ore', 'bedrock', 'sandstone', 'water', 'lava')
ab = collections.Counter(); pos = collections.defaultdict(list)
for z in range(2690, 2830):
    for x in range(480, 640):
        t = top[z - Z0, x - X0]
        for y in range(t - 30, t + 40):
            b = base[V[y + 64, z - Z0, x - X0]]
            if b in ('air', 'cave_air') or SOFT(b) or b in NAT or b.endswith('_ore'): continue
            ab[b] += 1; pos[b].append((x, y, z))
print('자연 아닌 것', ab.most_common(40))
for k, v in pos.items():
    xs = [p[0] for p in v]; zs = [p[2] for p in v]; ys = [p[1] for p in v]
    print(k, len(v), 'x', min(xs), max(xs), 'y', min(ys), max(ys), 'z', min(zs), max(zs))
