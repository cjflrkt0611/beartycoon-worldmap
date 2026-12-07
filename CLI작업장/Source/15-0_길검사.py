"""15-0 길 검사(14-2_길검사.py 복사)·그림(읽기만): 다시 읽어 길 칸 윗면·높이 일치, 길 둘레 뜬 블록, 물 샐 자리, 눈높이 전후 그림.
실행: python -I -X utf8 Source/14-2_길검사.py [after=리전폴더] [before=리전폴더]"""
import sys, json, importlib.util, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
AFTER = Path(ARG.get('after', L.AR)); BEFORE = Path(ARG['before']) if 'before' in ARG else None
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
C = np.load(WS/'Editing/15-0/길/길칸.npz'); X0, Z0 = [int(v) for v in C['origin']]
ROAD, RH = C['ROAD'], C['RH']
SZ, SX = ROAD.shape
TOPOK = ('dirt_path', 'gravel', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'snow_block', 'packed_mud', 'mossy_cobblestone', 'cobblestone', 'tuff_bricks', 'sandstone', 'smooth_sandstone', 'sand', 'red_sand', 'mud', 'pale_moss_block', 'podzol') + tuple(n for n in ('terracotta','white_terracotta','orange_terracotta','yellow_terracotta','red_terracotta','brown_terracotta','light_gray_terracotta'))
st = collections.Counter(); bad = []; floats = []; leaks = []
TILE = 512
for tz in range(Z0, Z0 + SZ, TILE):
    for tx in range(X0, X0 + SX, TILE):
        sub = ROAD[tz - Z0:tz - Z0 + TILE, tx - X0:tx - X0 + TILE]
        if not sub.any(): continue
        x1, z1 = min(tx + TILE, X0 + SX) - 1, min(tz + TILE, Z0 + SZ) - 1
        V, (vx, vz) = L.read_box(tx - 4, tz - 4, x1 + 4, z1 + 4, base=AFTER); N = io.REG.names
        zs, xs = np.nonzero(sub)
        for z, x in zip((zs + tz - Z0).tolist(), (xs + tx - X0).tolist()):
            col = V[:, z + Z0 - vz, x + X0 - vx]; y = int(RH[z, x]) + 64
            st['길칸'] += 1
            n = N[col[y]]
            if n not in TOPOK: st['윗면다름'] += 1; bad.append((x + X0, y - 64, z + Z0, n)) if len(bad) < 10 else None
            if N[col[y + 2]] not in ('air', 'cave_air') or N[col[y + 3]] not in ('air', 'cave_air'): st['머리위막힘'] += 1
        # 길 둘레 6칸 안 뜬 덩어리(자연·인공 고체, 면 이음, 상자 테두리에 안 닿음)
        solid = np.array([n not in ('air', 'cave_air', 'water', 'snow', 'short_grass', 'tall_grass', 'fern', 'leaf_litter', 'bush') for n in N])[V]
        Rm = np.zeros(V.shape[1:], bool); Rm[tz - vz:tz - vz + sub.shape[0], tx - vx:tx - vx + sub.shape[1]] = sub
        near = nd.binary_dilation(Rm, iterations=6)
        rs = RH[tz - Z0:tz - Z0 + TILE, tx - X0:tx - X0 + TILE][sub]
        yl = max(0, int(rs.min()) + 64 - 4); yh = min(383, int(rs.max()) + 64 + 12)
        lab, n_ = nd.label(solid[yl:yh], nd.generate_binary_structure(3, 1))
        edge = set(np.unique(lab[0])) | set(np.unique(lab[-1])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
        cnt = np.bincount(lab.ravel())
        for c in range(1, n_ + 1):
            if c in edge or cnt[c] > 400: continue
            q = np.argwhere(lab == c)
            if near[q[:, 1], q[:, 2]].any(): p = q[0]; floats.append((int(p[2] + vx), int(p[0] + yl - 64), int(p[1] + vz), int(cnt[c]), N[V[p[0] + yl, p[1], p[2]]]))
        wat = np.array([n == 'water' for n in N])[V]; air = np.array([n in ('air', 'cave_air') for n in N])[V]
        cut = np.zeros(V.shape[1:], bool)
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(air, dz, 1), dx, 2)
            m = wat & sh & nd.binary_dilation(Rm, iterations=4)[None]
            if m.any(): leaks += [tuple(int(v) for v in (q[2] + vx, q[0] - 64, q[1] + vz)) for q in np.argwhere(m)[:3]]
        del V
st['뜬덩어리'] = len(floats); st['물샘의심'] = len(leaks)
res = dict(통계=dict(st), 윗면다름예=bad, 뜬예=floats[:20], 물샘예=leaks[:10])
json.dump(res, open(WS/f'QA/15-0/길검사{"_작업본" if "after" in ARG else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(res, ensure_ascii=False, default=int)[:1500])
# ---------------------------------------------------------------- 눈높이 전후
if BEFORE:
    ft = ImageFont.truetype('malgun.ttf', 18)
    def on_road(x, z):
        zs, xs = np.nonzero(ROAD); k = np.argmin((xs + X0 - x) ** 2 + (zs + Z0 - z) ** 2); return int(xs[k] + X0), int(zs[k] + Z0)
    CAMS = [('J1 엘프 호수 남쪽 갈림길에서 서쪽', 1470, 3130, 1200, 3150), ('엘프 서쪽 틈 마을 안 길(랜턴)', 771, 2850, 923, 2862), ('뼈 가지 길', 2700, 2088, 2740, 2088),
            ('성문 가지 길', 2401, 2480, 2401, 2557), ('늪 쪽 학원 길', 1790, 4300, 1790, 4400), ('화산 아랫마을 남쪽 길', 1085, 1720, 1050, 1540),
            ('사막 협곡 관문 → 사막 마을', 4600, 3060, 5070, 3080), ('J4에서 유성의 폭포 동굴 쪽', 4200, 2600, 4314, 1977)]
    rows = []
    for nm, px, pz, qx, qz in CAMS:
        x, z = on_road(px, pz); x, z = on_road(x - 0.0, z); yaw = float(np.degrees(np.arctan2(-(qx - x), (qz - z))) % 360)
        cy = int(RH[z - Z0, x - X0]) + 14
        pair = []
        for base in (BEFORE, AFTER):
            V, (vx, vz) = L.read_box(x - 200, z - 200, x + 200, z + 200, base=base)
            pair.append(g.eye_img(V, vx, -64, vz, (x + 0.5, cy, z + 0.5), yaw, 35, W=560, H=315, fov=80, far=200)); del V
        rows.append((f'{nm}  /tp @s {x} {int(RH[z - Z0, x - X0]) + 1} {z}', pair))
    for part in range(0, len(rows), 4):
        rs = rows[part:part + 4]
        cv = Image.new('RGB', (560 * 2 + 10, len(rs) * (315 + 30) + 36), (250, 250, 250)); d = ImageDraw.Draw(cv)
        d.text((8, 6), '왼쪽: 길 깔기 전(백업) / 오른쪽: 길 깐 뒤 정본 — 길 위 14칸 높이에서 35° 내려다봄', fill=(0, 0, 0), font=ft)
        for k, (t, (a, b)) in enumerate(rs):
            y0 = 36 + k * (315 + 30); d.text((8, y0), t, fill=(0, 0, 0), font=ft); cv.paste(a, (0, y0 + 26)); cv.paste(b, (570, y0 + 26))
        cv.save(WS/f'Preview/15-0/길_눈높이_전후{part // 4 + 1}.png')
    print('그림 저장')
