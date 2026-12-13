r"""16-0 던전4 판독(정본 읽기만): 정본 r.3.8 → 기준월드/region 복사본 → 판독_d4.npz, names_d4.json, d4_G.npy. python -I -X utf8 판독.py"""
import sys, json, collections, shutil, subprocess, os
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]
sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임 켜짐')
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
for s in ('region', 'entities'):
    R = HERE / '기준월드' / s; R.mkdir(parents=True, exist_ok=True)
    if (SAVE / s / 'r.3.8.mca').exists(): shutil.copyfile(SAVE / s / 'r.3.8.mca', R / 'r.3.8.mca')
R = HERE / '기준월드/region'
V, (X0, Z0) = L.read_box(1776, 4352, 1903, 4479, base=R)
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독_d4.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names_d4.json', 'w', encoding='utf8'))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'terracotta', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'moss_block', 'bedrock')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble', 'roots')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[V]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'd4_G.npy', top.astype(np.int16))
print('X0Z0', X0, Z0, V.shape)
sub = V[50 + 64:84 + 64, 4386 - Z0:4434 - Z0, 1808 - X0:1864 - X0]; print('Y50-83', collections.Counter(base[i] for i in sub.ravel()).most_common(25))
sub = V[50 + 64:76 + 64, 4386 - Z0:4434 - Z0, 1808 - X0:1864 - X0]; print('Y50-75', collections.Counter(base[i] for i in sub.ravel()).most_common(8))
for z in range(4400, 4446): print(z, ' '.join(f"{top[z-Z0,x-X0]}{(lambda b: '..' if b=='air' else b[:2])(base[V[top[z-Z0,x-X0]+65,z-Z0,x-X0]])}" for x in range(1818, 1860)))
zz, xx = np.indices(top.shape); sf = np.array(base)[V[top + 64, zz, xx]]; print(collections.Counter(sf[4386-Z0:4434-Z0, 1808-X0:1864-X0].ravel().tolist()).most_common(8))
from collections import Counter
m = V[76+64:130+64, 4424-Z0:4470-Z0, 1800-X0:1880-X0]; print('기계 둘레', Counter(base[i] for i in m.ravel()).most_common(30))
