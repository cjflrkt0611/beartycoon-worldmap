r"""16-0 던전7호 판독: 정본 r.5.8 을 읽어(읽기만) 기준월드/region 에 복사 + 판독_d7.npz, names_d7.json, d7_G.npy. python -I -X utf8 판독.py"""
import sys, json, collections, shutil, hashlib
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
f = L.AR / 'r.5.8.mca'; print('정본', L.AR, hashlib.sha256(f.read_bytes()).hexdigest()[:16]); shutil.copyfile(f, HERE / '기준월드/region/r.5.8.mca')
V, (X0, Z0) = L.read_box(2896, 4352, 3023, 4479, base=HERE / '기준월드/region')
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_d7.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_d7.json', 'w', encoding='utf8'))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'bedrock', 'moss_block')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[V]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'd7_G.npy', top.astype(np.int16))
zz, xx = np.indices(top.shape); sf = np.array(base)[V[top + 64, zz, xx]]
old = np.load(HERE.parent / '던전7/자리_7.npz'); print('옛 판독 상자', int(old['X0']), int(old['Z0']), old['top'].shape)
ox, oz = int(old['X0']), int(old['Z0']); a = top[oz - Z0:oz - Z0 + old['top'].shape[0], ox - X0:ox - X0 + old['top'].shape[1]]; m = a != old['top'][:a.shape[0], :a.shape[1]]
print('옛 조사와 지면 높이 다른 열', int(m.sum()), '/', m.size)
sl = (slice(4390 - Z0, 4434 - Z0), slice(2932 - X0, 2980 - X0)); print('상자 안 겉', collections.Counter(sf[sl].ravel().tolist()), '높이', top[sl].min(), top[sl].max())
ab = collections.Counter(); pos = collections.defaultdict(list)
for z in range(4385, 4439):
    for x in range(2927, 2985):
        t = top[z - Z0, x - X0]
        for y in range(t + 1, t + 40):
            b = base[V[y + 64, z - Z0, x - X0]]
            if b not in ('air', 'cave_air', 'short_grass', 'tall_grass'): ab[b] += 1; pos[b].append((x, y, z))
print('지면 위 것', ab); print({k: v[:6] for k, v in pos.items()})
print('지하', collections.Counter(base[i] for i in V[38 + 64:72 + 64][:, sl[0], sl[1]].ravel()).most_common(6))
for z in range(4388, 4436, 2): print(z, ' '.join(str(top[z - Z0, x - X0]) for x in range(2930, 2984, 2)))
