r"""16-0 던전새 7호 판독: 정본 r.5.8 을 읽어(읽기만) 기준월드/region 에 복사 + 판독_7.npz, names_7.json, G_7.npy(땅 윗면), 겉 블록 표.
python -I -X utf8 판독.py"""
import sys, json, collections, shutil, hashlib
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
f = L.AR / 'r.5.8.mca'; print('정본', L.AR, hashlib.sha256(f.read_bytes()).hexdigest()[:16])
(HERE / '기준월드/region').mkdir(parents=True, exist_ok=True); shutil.copyfile(f, HERE / '기준월드/region/r.5.8.mca')
V, (X0, Z0) = L.read_box(2864, 4320, 3055, 4511, base=HERE / '기준월드/region')
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_7.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_7.json', 'w', encoding='utf8'))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'bedrock', 'moss_block', 'sandstone')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[V]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'G_7.npy', top.astype(np.int16))
# 물 윗면(바다)
w = np.array([b == 'water' for b in base])[V]; wt = np.where(w.any(0), 383 - np.argmax(w[::-1], axis=0) - 64, -99); np.save(HERE / 'W_7.npy', wt.astype(np.int16))
zz, xx = np.indices(top.shape); sf = np.array(base)[V[top + 64, zz, xx]]
print('상자', X0, Z0, top.shape)
for z in range(4330, 4510, 6): print(z, ' '.join(('~~' if wt[z - Z0, x - X0] > top[z - Z0, x - X0] else f'{top[z - Z0, x - X0]:2d}'[-2:]) for x in range(2870, 3050, 5)))
print('겉', collections.Counter(sf[60:150, 50:150].ravel().tolist()).most_common(12))
# 땅 위 것(풀 아닌)
ab = collections.Counter(); pos = collections.defaultdict(list)
for z in range(4340, 4490):
    for x in range(2880, 3030):
        t = top[z - Z0, x - X0]
        for y in range(t + 1, t + 30):
            b = base[V[y + 64, z - Z0, x - X0]]
            if b not in ('air', 'cave_air', 'short_grass', 'tall_grass', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'short_dry_grass', 'tall_dry_grass', 'bush', 'dead_bush'): ab[b] += 1; pos[b].append((x, y, z))
print('지면 위 것', ab.most_common(30)); print({k: (min(p[0] for p in v), max(p[0] for p in v), min(p[2] for p in v), max(p[2] for p in v)) for k, v in pos.items() if len(v) > 3})
print('지하 Y30-75', collections.Counter(base[i] for i in V[30 + 64:75 + 64, 4380 - Z0:4450 - Z0, 2920 - X0:3000 - X0].ravel()).most_common(12))
