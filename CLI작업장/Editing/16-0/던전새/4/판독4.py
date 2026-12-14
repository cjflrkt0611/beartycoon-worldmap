r"""16-0 던전새 4호 판독(정본 읽기만): 정본 r.3.8 → 기준월드/ 복사본 → 판독4.npz, names4.json, G4.npy(자연 땅 꼭대기). python -I -X utf8 판독4.py"""
import sys, json, collections, shutil, subprocess, os
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]
sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임 켜짐')
SAVE = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
for s in ('region', 'entities'):
    R = HERE / '기준월드' / s; R.mkdir(parents=True, exist_ok=True)
    if (SAVE / s / 'r.3.8.mca').exists(): shutil.copyfile(SAVE / s / 'r.3.8.mca', R / 'r.3.8.mca')
R = HERE / '기준월드/region'
V, (X0, Z0) = L.read_box(1744, 4304, 1935, 4479, base=R)
keys = [str(k) for k in io.REG.keys]; base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
np.savez_compressed(HERE / '판독4.npz', V=V, X0=X0, Z0=Z0); json.dump(keys, open(HERE / 'names4.json', 'w', encoding='utf8'))
GK = ('stone', 'deepslate', 'dirt', 'grass_block', 'sand', 'terracotta', 'gravel', 'granite', 'diorite', 'andesite', 'tuff', 'calcite', 'mud', 'clay', 'podzol', 'moss_block', 'bedrock', '_ore')
BU = ('brick', 'planks', 'polished', 'chiseled', 'cut_', 'smooth_', 'stairs', 'slab', 'wall', 'fence', 'door', 'glass', 'lantern', 'chest', 'cobble', 'roots', 'packed_mud')
g = np.array([any(k in b for k in GK) and not any(k in b for k in BU) for b in base])[V]
top = 383 - np.argmax(g[::-1], axis=0) - 64; np.save(HERE / 'G4.npy', top.astype(np.int16))
print('X0Z0', X0, Z0, V.shape)
