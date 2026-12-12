r"""16-0 던전3 판독(정본은 안 읽음 — 게임이 켜져 있어 훅이 정본 복사를 막음).
근거: 백업 16-0_길지우기_툰드라_전/r.8.1.mca(12/11 18:32) + 그 뒤 r.8.1 에 쓴 칸 목록(길지우기/칸_툰드라.json) = 지금 정본으로 추정.
→ 기준월드/region/r.8.1.mca(기준 복사본), 판독_d3.npz, names_d3.json, d3_G.npy. 던전7/자리_3.npz(정본 12/11 밤 판독)와 지면 높이·겉 재질 대조.
python -I -X utf8 판독.py"""
import sys, json, collections, shutil
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]
sys.path.insert(0, str(WS / 'Source')); sys.path.insert(0, str(HERE))
import b31_io as io, b94_lib as L
import 칸넣기
R = HERE / '기준월드/region'; R.mkdir(parents=True, exist_ok=True); f = R / 'r.8.1.mca'
shutil.copyfile(WS / '백업/16-0/16-0_길지우기_툰드라_전/region/r.8.1.mca', f)
c = json.load(open(HERE.parent / '길지우기/칸_툰드라.json', encoding='utf8'))['칸']
c = [x for x in c if x['x'] >> 9 == 8 and x['z'] >> 9 == 1]
print('길 지우기 칸(r.8.1)', len(c), 칸넣기.put(f, c))
V, (X0, Z0) = L.read_box(4480, 864, 4575, 975, base=R)
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_d3.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_d3.json', 'w', encoding='utf8'))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'terracotta', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'snow_block', 'ice', 'podzol', 'bedrock')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[V]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'd3_G.npy', top.astype(np.int16))
d = np.load(HERE.parent / '던전7/자리_3.npz'); dt = d['top']; m = dt != top
print('X0Z0', X0, Z0, int(d['X0']), int(d['Z0']), '지면 높이 다른 열(정본 12/11 밤 판독 대비)', int(m.sum()), '/', m.size)
if m.any(): zz, xx = np.nonzero(m); print([(int(x + X0), int(z + Z0), int(dt[z, x]), int(top[z, x])) for z, x in list(zip(zz, xx))[:20]])
zz, xx = np.indices(top.shape); sf = np.array(base)[V[top + 64, zz, xx]]; ne = sf != d['surf']
print('겉 재질 다른 열', int(ne.sum()), collections.Counter(zip(sf[ne].tolist(), d['surf'][ne].tolist())).most_common(5))
sub = V[78 + 64:108 + 64, 890 - Z0:942 - Z0, 4500 - X0:4552 - X0]; print('Y78–107 지하', collections.Counter(base[i] for i in sub.ravel()).most_common(8))
for z in range(930, 945): print(z, ' '.join(f"{top[z-Z0,x-X0]}{base[V[top[z-Z0,x-X0]+65,z-Z0,x-X0]][:3] if base[V[top[z-Z0,x-X0]+65,z-Z0,x-X0]]!='air' else '...'}" for x in range(4524, 4540)))
