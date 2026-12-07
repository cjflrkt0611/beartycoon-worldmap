"""15-1 독립 검토(뼈 5차) 1단계: 정본·설치 직전 상태 복원·설계도 다시 만들기 → npz. 세계는 읽기만."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
RV = WS.parent/'review/claude/07-2_마을건축'; sys.path[1:1] = [str(RV), str(RV.parent/'07-1_경유구조물')]
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-1/검토_뼈'
x0, x1, z0, z1 = 2600, 2880, 1820, 2350
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
P5, _ = L.read_box(x0, z0, x1, z1, base=WS/'백업/15-0/뼈5차_전/region')
B0, _ = L.read_box(x0, z0, x1, z1, base=WS/'백업/15-0/가운데들_전/region')
# 되돌림 재현(15-0_뼈5차되돌림.py 와 같은 규칙)
rx0, rx1, rz0, rz1 = 2680 - 24, 2825 + 24, 1864 - 24, 2296 + 24
d = np.load(WS/'Editing/15-0/길/길칸.npz'); ox_, oz_ = d['origin']
RD = d['ROAD'][Z0 - oz_:Z0 - oz_ + V.shape[1], X0 - ox_:X0 - ox_ + V.shape[2]]
road = nd.binary_dilation(RD, iterations=2)
inbox = np.zeros(V.shape[1:], bool)
inbox[(rz0 // 16 * 16) - Z0:(rz1 // 16 * 16 + 16) - Z0, (rx0 // 16 * 16) - X0:(rx1 // 16 * 16 + 16) - X0] = True
diff = (P5 != B0).any(0) & ~road & inbox
PRE = P5.copy(); PRE[:, diff] = B0[:, diff]
# 설계도(설치 스크립트와 같은 돌림)
import designs09, pipe09
ENT = {e[1]: e for e in designs09.all_designs()}
b, _ = pipe09.build(ENT['cen_giant_bones'])
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def turn_props(p, R):
    p = dict(p)
    for _ in range(R % 4):
        q = dict(p)
        for a in ('north', 'east', 'south', 'west'):
            if a in p: q[CW[a]] = p[a]
        if p.get('facing') in CW: q['facing'] = CW[p['facing']]
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        if 'rotation' in p: q['rotation'] = str((int(p['rotation']) + 4) % 16)
        p = q
    return p
cells = []
for (x, y, z), s in b.b.items():
    if s is None: continue
    s = s.replace('minecraft:', '')
    n, p = (s, {}) if '[' not in s else (s[:-1].split('[', 1)[0], dict(kv.split('=', 1) for kv in s[:-1].split('[', 1)[1].split(',')))
    dx, dz = -z, x
    cells.append((dx, y, dz, n, io.REG.get(n, **turn_props(p, 1))))
cx, cz = 2740, 2088; ox, oz = cx - X0, cz - Z0
# 설계도 칸 → 세계 칸: 설치와 같은 판 높이(줄마다) 재현
NATN = ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone',
        'mossy_cobblestone', 'clay', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'deepslate', 'calcite', 'packed_mud', 'snow_block', 'powder_snow', 'packed_ice', 'ice',
        'dripstone_block', 'pale_moss_block', 'mycelium', 'smooth_basalt', 'basalt', 'blackstone', 'magma_block', 'suspicious_sand', 'suspicious_gravel', 'dirt_path', 'farmland')
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
nat = np.array([n in NATN or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore') for n in nm])
S3 = nat[PRE]; G = (383 - np.argmax(S3[::-1], 0)).astype(int)
SZ, SX = V.shape[1:]
surf = np.zeros((SZ, SX), bool)
for (dx, dy, dz, n, v) in cells:
    if dy >= -1 and n not in ('air', 'cave_air'): surf[oz + dz, ox + dx] = True
pad = nd.binary_dilation(surf, iterations=2)
rows = np.array([np.median(G[i][pad[i]]) if pad[i].any() else np.nan for i in range(SZ)]); ok = ~np.isnan(rows)
rows = np.interp(np.arange(SZ), np.nonzero(ok)[0], rows[ok]); rows = nd.gaussian_filter1d(rows, 18, mode='nearest')
foot = np.round(rows).astype(int) + 1
DM = np.zeros(V.shape, np.int32) - 1                    # 설계도가 정한 블록 id(-1 = 정하지 않음)
for (dx, dy, dz, n, v) in cells:
    if n in ('air', 'cave_air'): continue
    i, j = oz + dz, ox + dx; DM[foot[i] + dy, i, j] = v
dm = DM >= 0
match = int((V[dm] == DM[dm]).sum())
miss = [(int(X0 + j), int(y - 64), int(Z0 + i), io.REG.keys[int(DM[y, i, j])], io.REG.keys[int(V[y, i, j])]) for y, i, j in zip(*np.nonzero(dm & (V != DM)))][:40]
st = dict(origin=[X0, Z0], 설계도칸=int(dm.sum()), 일치=match, 일치율=round(match / dm.sum(), 5), 불일치예=miss, 되돌림열=int(diff.sum()),
          바뀐열_설치=int((V != PRE).any(0).sum()), 설계도범위=dict(x=[int(X0 + np.nonzero(dm.any((0, 1)))[0].min()), int(X0 + np.nonzero(dm.any((0, 1)))[0].max())],
                                                       z=[int(Z0 + np.nonzero(dm.any((0, 2)))[0].min()), int(Z0 + np.nonzero(dm.any((0, 2)))[0].max())],
                                                       y=[int(np.nonzero(dm.any((1, 2)))[0].min() - 64), int(np.nonzero(dm.any((1, 2)))[0].max() - 64)]))
print(json.dumps(st, ensure_ascii=False, indent=1))
json.dump(st, open(OUT/'a_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
Y0 = 100
np.savez_compressed(OUT/'vol.npz', V=V[Y0:230], PRE=PRE[Y0:230], B0=B0[Y0:230], DM=DM[Y0:230], Y0=Y0, origin=np.array([X0, Z0]), foot=foot, G=G, pad=pad, road=RD)
names = list(io.REG.keys); json.dump(names, open(OUT/'names.json', 'w', encoding='utf8'))
print('끝', V.shape)
