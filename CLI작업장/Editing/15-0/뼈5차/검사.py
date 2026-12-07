"""거인 뼈 5차 설치 뒤 정본 다시 읽기 검사(읽기만). 줄(남북)마다 높이가 다르므로 줄마다 가장 잘 맞는 발 높이를 찾아 설계도 일치를 잼.
기준(전) = 백업/15-0/가운데들_전(가운데 들 설치 전 자연 상태). 그림 Preview/15-0/뼈5차_설치후.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
RV = WS.parent/'review/claude/07-2_마을건축'; sys.path[1:1] = [str(RV), str(RV.parent/'07-1_경유구조물')]
import importlib.util
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
sys.argv = ['x', 'none', '__nothing__']; inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst)
import b31_io as io, b94_lib as L, schemlib
cells = inst.design('cen_giant_bones', 1); cx, cz = 2740, 2088
xs = [c[0] for c in cells]; zs = [c[2] for c in cells]
x0, x1, z0, z1 = cx + min(xs) - 14, cx + max(xs) + 14, cz + min(zs) - 14, cz + max(zs) + 14
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); B, _ = L.read_box(x0, z0, x1, z1, base=WS/'백업/15-0/가운데들_전/region')
T = inst.tables(); ox, oz = cx - X0, cz - Z0
rows = collections.defaultdict(list)
for c in cells:
    if c[3] not in ('air', 'cave_air'): rows[oz + c[2]].append(c)
ok = tot = 0; chest = 0; foots = {}
for i, cs in rows.items():
    best = max(range(64 + 55, 64 + 110), key=lambda f: sum(V[f + dy, i, ox + dx] == v for (dx, dy, dz, n, v) in cs))
    foots[i] = best
    m = sum(V[best + dy, i, ox + dx] == v for (dx, dy, dz, n, v) in cs); ok += m; tot += len(cs)
    chest += sum(1 for (dx, dy, dz, n, v) in cs if n == 'chest' and T['nm'][V[best + dy, i, ox + dx]] == 'chest')
fv = np.array([foots[i] for i in sorted(foots)]); jump = int(np.abs(np.diff(fv)).max())
D = V != B; zone = nd.binary_dilation(D, iterations=2)
air = T['air'][V]; wet = T['wet'][V]
side = np.zeros_like(air)
for a_, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(air, s_, a_)
side[1:] |= air[:-1]
leak = int((wet & side & zone).sum())
fall = int((T['fall'][V] & np.vstack([np.zeros((1,) + air.shape[1:], bool), air[:-1]]) & zone).sum())
solid = ~(air | wet)
lab, nl = nd.label(solid & zone, structure=np.ones((3, 3, 3)))
ground = nd.binary_dilation(~zone, structure=np.ones((3, 3, 3))) | (np.arange(384)[:, None, None] < 60)
keep = np.unique(lab[ground & (lab > 0)]); fl = np.isin(lab, keep, invert=True) & (lab > 0) & D
flist = [(int(X0 + c), int(a - 64), int(Z0 + b), T['nm'][V[a, b, c]]) for a, b, c in zip(*np.nonzero(fl))][:8]
nat = T['nat'][V]; G = (383 - np.argmax(nat[::-1], 0)).astype(int)
bone_id = [k for k, n in enumerate(T['nm']) if n == 'bone_block']
oldbone = int(np.isin(V[:, :, :], bone_id)[:, :, :].sum())
dd = lambda Q: np.maximum.reduce([np.abs(Q - np.roll(Q, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
Gb = (383 - np.argmax(T['nat'][B][::-1], 0)).astype(int)
ring = D.any(0) & ~nd.binary_erosion(D.any(0), iterations=1)
# tp: 서쪽 바깥 땅(몸통 옆), 가슴, 뻗은 손
def tp(x, z):
    i, j = z - Z0, x - X0
    for y in range(64 + 140, 0, -1):
        if not T['air'][V[y, i, j]] and not T['thin'][V[y, i, j]] and not T['leaf'][V[y, i, j]]:
            return f'/tp {x} {y - 64 + 1} {z}', T['nm'][V[y, i, j]]
r = dict(설계도일치=round(ok / tot, 4), 설계도칸=tot, 상자=chest, 줄발높이범위=[int(fv.min() - 64), int(fv.max() - 64)], 이웃줄발높이최대차=jump,
         물샐자리=leak, 걸린모래=fall, 뜬칸=int(fl.sum()), 뜬것=flist, 뼈블록=oldbone,
         바뀐열=int(D.any(0).sum()), 새3칸턱_가장자리=int(((dd(G) >= 3) & ring & ~(dd(Gb) >= 3)).sum()),
         tp_서쪽옆=tp(2650, 2088), tp_갈비안=tp(2744, 2048), tp_골반=tp(2740, 2135), tp_오른손=tp(2700, 1880))
print(json.dumps(r, ensure_ascii=False))
json.dump(r, open(WS/'QA/15-0/뼈5차_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 그림: 바뀐 열 + 둘레의 땅 윗면 2칸 + 그 위 전부
blk = {}; Dz = nd.binary_dilation(D.any(0), iterations=6); gmin = int(G[Dz].min())
nm = T['nm']
for i, j in zip(*np.nonzero(Dz)):
    g = int(G[i, j])
    for y in range(g - 1, min(383, g + 60)):
        n = nm[V[y, i, j]]
        if n in ('air', 'cave_air'): continue
        blk[(j, y - gmin, i)] = io.REG.names[V[y, i, j]].replace('minecraft:', '')
schemlib.render(blk, str(WS/'Preview/15-0/뼈5차_설치후.png'), '거인 뼈 5차 정본 설치 뒤(다시 읽음)', 3)
