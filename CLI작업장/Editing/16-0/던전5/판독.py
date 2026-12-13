r"""16-0 던전5 판독(정본 읽기만, 게임 꺼짐): x2848–2959, z1264–1375 → 판독_d5.npz, names_d5.json, d5_G.npy(땅 높이: 나무·풀·지은 것 뺀 자연 땅), 기준월드/region/r.5.2.mca(복사본)"""
import sys, json, os, collections, shutil, subprocess
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS / 'Source'))
assert b'javaw.exe' not in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(), '게임 켜짐'
import b94_lib as L, b31_io as io
R = HERE / '기준월드/region'; R.mkdir(parents=True, exist_ok=True); shutil.copy2(Path(L.AR) / 'r.5.2.mca', R / 'r.5.2.mca'); print('정본', L.AR)
V, (X0, Z0) = L.read_box(2848, 1264, 2959, 1375, base=R)
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_d5.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_d5.json', 'w', encoding='utf8'))
GK = {'stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'coarse_dirt', 'rooted_dirt', 'bedrock', 'moss_block'}
g = np.array([b in GK for b in base])[V]; top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'd5_G.npy', top.astype(np.int16))
print(X0, Z0, V.shape, top.min(), top.max())
zz, xx = np.indices(top.shape); print('겉', collections.Counter(np.array(base)[V[top + 64, zz, xx]].ravel().tolist()).most_common(12))
print('겉 위', collections.Counter(np.array(base)[V[top + 65, zz, xx]].ravel().tolist()).most_common(25))
s = V[40 + 64:73 + 64, 1300 - Z0:1348 - Z0, 2882 - X0:2934 - X0]; print('Y40–72', collections.Counter(base[i] for i in s.ravel()).most_common(6))
A = [b for b in sorted(set(base[i] for i in np.unique(V[60 + 64:]))) ]; print(A)
for z in range(1284, 1326, 2): print(z, ' '.join(str(top[z - Z0, x - X0]) for x in range(2884, 2934, 2)))
