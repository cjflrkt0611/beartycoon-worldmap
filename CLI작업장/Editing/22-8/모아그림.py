"""22-8 3·4·8번: 마을별 건물 모아 그림(정본에서 읽음, 남동 위에서 본 등각). 땅은 상자 안 지면째 그림. → Editing/22-8/모음_<마을>.png"""
import sys, json; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; RV = WS.parent/'review/claude'
for p in (WS/'Source', WS/'Editing/22-0', RV/'07-1_경유구조물', RV/'07-2_마을건축'): sys.path.insert(0, str(p))
import numpy as np, b31_io as io, b94_lib as L, 건물대조 as G, schemlib as S, scan151
try: import kit2
except Exception as e: print('kit2', e)
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s); COL = {k.split(':')[-1]: v for k, v in S.COL.items()}; miss = set()
import importlib.util as _u; _s = _u.spec_from_file_location('C', WS/'Source/12-13_공통.py'); _C = _u.module_from_spec(_s); _s.loader.exec_module(_C)
COL = {**{k: v for k, v in _C.COL.items()}, **COL, **{k: tuple(v)[:3] for k, v in getattr(kit2, 'COL', {}).items()}}
COL.update(amethyst_block=(133,97,191), glass=(190,220,225), glowstone=(230,190,110), gold_block=(246,208,61), iron_block=(220,220,220), cut_sandstone=(217,205,157), chiseled_sandstone=(216,202,154), cut_red_sandstone=(188,101,31), end_stone_bricks=(218,224,162), chiseled_tuff=(89,94,86), coal_block=(16,16,16), chiseled_tuff_bricks=(99,103,94), cyan_terracotta=(86,91,91), polished_blackstone_bricks=(48,42,49), cracked_polished_blackstone_bricks=(44,37,43))
def color(n):
    if n in COL: return COL[n][:3]
    for a, b in (('_stairs', ''), ('_slab', ''), ('_wall', ''), ('_fence', '_planks'), ('_stairs', 's'), ('_slab', 's'), ('_wall', 's'), ('_stairs', '_planks'), ('_slab', '_planks'), ('_fence_gate', '_planks'), ('_trapdoor', '_planks'), ('_door', '_planks'), ('_carpet', '_wool'), ('_wall_banner', '_wool'), ('_banner', '_wool'), ('waxed_', ''), ('_pane', ''), ('_bed', '_wool')):
        m = n.replace(a, b)
        if m != n and m in COL: return COL[m][:3]
    miss.add(n); c = _C.color_of(n); return (170, 150, 130) if c == (170, 80, 170) else c
def draw(b, a=4):
    x0, x1 = sorted((b['x1'], b['x2'])); z0, z1 = sorted((b['z1'], b['z2'])); V, (ox, oz) = L.read_box(x0, z0, x1, z1); V = V[b['y1']+63:b['y2']+65]; T = scan151.tables(); s = ~T['air'][V]
    p = np.pad(s, 1); ex = s & ~(p[2:, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, 1:-1, 2:]); y, z, x = np.nonzero(ex); o = np.argsort(x+y+z, kind='stable'); y, z, x = y[o], z[o], x[o]
    C = np.array([color(n) for n in io.REG.names], np.float32)[V[y, z, x]]; X, Z = V.shape[2], V.shape[1]; W, H = (X+Z)*a+4, (X+Z)*a//2+V.shape[0]*a+a+4
    im = np.full((H, W, 3), 246, np.float32); cx = (x-z)*a+Z*a; cy = (x+z)*a//2-y*a+V.shape[0]*a
    for dy in range(2*a):
        for dx in range(-a, a):
            u = abs(dx+.5)/2; top = u <= dy+.5 and dy+.5 <= a-u
            if top: k = 1.0
            elif dy+.5 > a-u and dy+.5 <= 2*a-u: k = .62 if dx >= 0 else .8
            else: continue
            Y_, X_ = np.clip(cy+dy, 0, H-1), np.clip(cx+dx, 0, W-1)
            tmp.append((Y_, X_, k))
    # 가까운 블록이 나중에 덮도록 블록 순서 유지: 픽셀마다 마지막 블록
    zb = np.full(H*W, -1); kb = np.zeros(H*W, np.float32)
    for Y_, X_, k in tmp:
        q = Y_*W+X_; cur = np.full(H*W, -1); np.maximum.at(cur, q, np.arange(len(q))); m = cur > zb; zb[m] = cur[m]; kb[m] = k
    tmp.clear(); im = np.full((H*W, 3), 246, np.float32); m = zb >= 0; im[m] = C[zb[m]]*kb[m][:, None]; return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8).reshape(H, W, 3))
tmp, buf = [], []
VIL = {'로비': [*range(0, 17), 20, 25], '스팀': [21, 22, 23, 24, 26, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131], '스팀_북': [*range(132, 145)], '엘프': [*range(30, 38), 44], '사막': [43, *range(45, 56)], '도적': [56, 58, 60, 61, 62, 63, 64, 65, 66, 156, 157, 158, 159, 160, 161], '화산': [*range(67, 86)], '바람천막': [*range(86, 91), 95, 96, 97, 98, 112, 113, 114, 115, 116, 117, 118, 119], '바람유목': [99, 100, 101, 102, 103, 104, 106, 107, 108, 109, 110, 111], '바다': [145, 146, 147, *range(149, 156)]}
E = G.log_entries()
for v in sys.argv[1:] or VIL:
    cells = []
    for i in VIL[v]:
        im = draw(E[i]['box']); im.thumbnail((370, 330)); c = Image.new('RGB', (380, 365), (246, 246, 246)); c.paste(im, ((380-im.width)//2, 360-im.height)); ImageDraw.Draw(c).text((6, 4), f"{i} {E[i]['label']}", font=F(17), fill='black'); cells.append(c)
    n = 5; s = Image.new('RGB', (380*n, 365*((len(cells)+n-1)//n)), 'white')
    for j, c in enumerate(cells): s.paste(c, (j % n*380, j//n*365))
    s.save(WS/f'Editing/22-8/모음_{v}.png'); print(v, len(cells), flush=True)
print('색 없음', sorted(miss)[:60])
