"""D1 다리 설치 뒤 검사(읽기만): 설계도 일치, 갑판 걷기(가운데 줄 머리 위 2칸), 물샘, 뜬 덩어리(바뀐 곳), 걸린 모래, 남은 옛 다리 블록. + 45° 그림."""
import sys, json, re, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(1, str(WS.parent/'review/claude/07-1_경유구조물'))
import b31_io as io, b94_lib as L, schemlib
D = json.load(open(WS/'QA/15-0/D1다리_설계.json', encoding='utf8'))['블록']
V, (X0, Z0) = L.read_box(3860, 2500, 4220, 2790); B, _ = L.read_box(3860, 2500, 4220, 2790, base=WS/'백업/15-0/D1다리_전/region')
N = io.REG.names; nm = [n.split('[')[0] for n in N]
ok = 0
for k, s in D.items():
    x, y, z = map(int, k.split(',')); ok += N[V[y + 64, z - Z0, x - X0]].replace('minecraft:', '') == s or nm[V[y + 64, z - Z0, x - X0]] == s.split('[')[0]
st = dict(설계도일치=round(ok / len(D), 4))
# 걷기: z2750 줄 x3933–4112, 걷는 칸(가장 높은 설계 칸 위) 위 2칸 공기
blocked = []
for x in range(3933, 4113):
    ys = [int(k.split(',')[1]) for k in D if k.startswith(f'{x},') and k.endswith(',2750')]
    y = max(ys) + 1
    if any(nm[V[y + 64 + d, 2750 - Z0, x - X0]] not in ('air', 'cave_air') for d in (0, 1)): blocked.append((x, y))
st['갑판막힘'] = len(blocked)
air = np.array([n in ('air', 'cave_air') for n in nm])[V]; wat = np.array([n == 'water' for n in nm])[V]
Dm = V != B; zone = nd.binary_dilation(Dm, iterations=2)
side = np.zeros_like(air)
for a_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(air, s_, a_)
side[1:] |= air[:-1]
st['물샐자리'] = int((wat & side & zone).sum())
fall = np.array([n in ('sand', 'red_sand', 'gravel') for n in nm])[V]
st['걸린모래자갈'] = int((fall[1:] & air[:-1] & zone[1:]).sum())
solid = ~(air | wat)
lab, n = nd.label(solid & zone, np.ones((3, 3, 3)))
ground = nd.binary_dilation(~zone, np.ones((3, 3, 3))) | (np.arange(384)[:, None, None] < 60)
keep = np.unique(lab[ground & (lab > 0)]); fl = np.isin(lab, keep, invert=True) & (lab > 0) & Dm
st['뜬칸'] = int(fl.sum()); st['뜬예'] = [(int(X0 + c), int(a - 64), int(Z0 + b), nm[V[a, b, c]]) for a, b, c in zip(*np.nonzero(fl))][:8]
old = np.isin(V, [i for i, b in enumerate(nm) if b in ('dark_oak_planks', 'dark_oak_fence')]); old[:, :, :] &= False
sub = V[:, 2530 - Z0:2551 - Z0, 4000 - X0:4141 - X0]; st['북쪽다리남음'] = int(np.isin(sub, [i for i, b in enumerate(nm) if b in ('dark_oak_planks', 'dark_oak_fence')]).sum())
sub = V[64 + 60:64 + 90, 2756 - Z0:2767 - Z0, 3870 - X0:4136 - X0]; st['남쪽다리남음'] = int(np.isin(sub, [i for i, b in enumerate(nm) if b in ('stone_bricks', 'mossy_stone_bricks')]).sum())
st['갑판막힌곳'] = blocked[:8]
print(json.dumps(st, ensure_ascii=False))
json.dump(st, open(WS/'QA/15-0/D1다리_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 그림: 다리 둘레 지형 포함 45°
schemlib.COL.update({'grass_block': (98, 142, 62), 'dirt': (122, 88, 60), 'coarse_dirt': (110, 82, 58), 'sand': (218, 206, 160), 'gravel': (130, 124, 122), 'water': (60, 100, 200),
                     'dirt_path': (148, 122, 66), 'clay': (160, 166, 178), 'sandstone': (210, 196, 150), 'terracotta': (152, 94, 68), 'mossy_cobblestone_slab': (104, 122, 96), 'sandstone_slab': (210, 196, 150)})
xa, xb, za, zb = 3900, 4150, 2725, 2780
sub = V[:, za - Z0:zb - Z0 + 1, xa - X0:xb - X0 + 1]
blocks = {}
skip = ('short_grass', 'tall_grass', 'fern', 'leaf_litter', 'bush', 'seagrass', 'tall_seagrass', 'wildflowers', 'kelp', 'kelp_plant')
for y in range(64 + 55, 64 + 90):
    for i in range(sub.shape[1]):
        for j in range(sub.shape[2]):
            b = nm[sub[y, i, j]]
            if b in ('air', 'cave_air') or b in skip: continue
            if y < 64 + 90 and not (air[y + 1, i + za - Z0, j + xa - X0] or wat[y + 1, i + za - Z0, j + xa - X0] or b not in ('stone', 'dirt')): continue
            blocks[(j - (xb - xa) // 2, y - 64 - 55, i - (zb - za) // 2)] = N[sub[y, i, j]].replace('minecraft:', '')
schemlib.render(blocks, str(WS/'Preview/15-0/D1다리_설치후.png'), 'D1 새 석재 다리 — 정본 설치 뒤(둘레 땅·물 포함, 위 = 북)', a=5)
print('그림', len(blocks))
