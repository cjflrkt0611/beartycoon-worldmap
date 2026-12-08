"""재검토7(읽기만): 틈 셋을 6판·7판 같은 자리 눈높이로 그림. 건너편 테두리에서 벽 보기(양쪽), 틈 바닥에서 굴 입구 보기, 방 지붕 위에서 틈 내려다보기.
python -I -X utf8 m2_눈높이.py → 눈높이_틈{1,2,3}.png"""
import sys, json, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; TT = HERE.parent.parent; ZO = TT.parent / '구역칠'
sys.path.insert(0, str(TT)); sys.path.insert(0, str(ZO))
import t_공통 as TC
import z_tint as T
R = T.R
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
D = np.load(ZO / '판독.npz'); OX, OZ = [int(v) for v in D['origin']]; BX0, BZ0 = [int(v) for v in D['bio_origin']]
GEN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush'}
VERS = [('6', '9'), ('7', '10')]
AF = {v: TC.After(v, z) for v, z in VERS}
TINT = {v: T.tint_maps(np.load(ZO / f'설계_{z}.npz')['after']) for v, z in VERS}
PL = {v: json.load(open(TT / f'자리_{v}.json', encoding='utf8')) for v, _ in VERS}
Wd, Hd = 520, 330
def view(v, cx, cz, tx, ty, tz, cy_abs=None, lift=1.0, md=80, fov=70):
    dx, dz = tx - cx, tz - cz; hd = math.hypot(dx, dz)
    x0, x1 = int(min(cx, tx)) - md // 2, int(max(cx, tx)) + md // 2; z0, z1 = int(min(cz, tz)) - md // 2, int(max(cz, tz)) + md // 2
    y0, y1 = int(ty) - 30, int(ty) + 45
    A0, A1, K = AF[v].crop(x0, z0, x1, z1, y0, y1)
    sn = np.array([R.short(k) for k in K]); AIRI = K.index('minecraft:air') if 'minecraft:air' in K else 0
    A = np.where(np.isin(sn, list(GEN))[A1], AIRI, A1)
    if cy_abs is None:
        col = A[:, int(cz) - z0, int(cx) - x0]; sol = ~np.char.endswith(sn.astype(str), 'air')[col] & ~np.isin(sn, list(T.SMALL | {'pale_moss_carpet', 'lantern'}))[col]
        cy_abs = y0 + int(np.nonzero(sol)[0].max()) + 1 + 1.62 + lift
    pitch = -math.degrees(math.atan2(ty - cy_abs, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    G1, F1 = TINT[v]
    im = T.raycast_t(A, K, (cx + 0.5, cy_abs, cz + 0.5), yaw, pitch, Wd, Hd, fov, md, 0.25, (x0, y0, z0), G1, F1, (BX0, BZ0))
    return im, cy_abs
for k in range(3):
    rows = []
    c7 = PL['7']['틈'][k]
    a = math.radians(c7['각']); ax = (math.cos(a), math.sin(a)); pe = (-ax[1], ax[0]); L = c7['길이']
    mx, mz = c7['x'], c7['z']; rcx, rcy, rcz = c7['방중심']; fl = c7['바닥최저']
    VIEWS = []
    for sgn, tag in ((1, '건너편 테두리 A에서 벽 B 보기'), (-1, '건너편 테두리 B에서 벽 A 보기')):
        for f in (0.35, 0.65):
            s = f * L - L / 2; px, pz = mx + ax[0] * s, mz + ax[1] * s
            cx, cz = px + pe[0] * sgn * 15, pz + pe[1] * sgn * 15; tx, tz = px - pe[0] * sgn * 6, pz - pe[1] * sgn * 6
            VIEWS.append((f'{tag} ({int(f * 100)}% 자리)', cx, cz, tx, fl + 6, tz, None, 1.0))
    s = 0.62 * L - L / 2; px, pz = mx + ax[0] * s, mz + ax[1] * s
    VIEWS.append(('틈 바닥(62%)에서 굴 입구 보기', px, pz, rcx, rcy + 1, rcz, None, -0.5))
    bx, bz = rcx + ax[0] * 9, rcz + ax[1] * 9
    VIEWS.append(('방 너머 지붕 위에서 틈 내려다보기', bx, bz, mx, fl + 4, mz, None, 1.0))
    for (tag, cx, cz, tx, ty, tz, cy, lift) in VIEWS:
        pair = []; cyv = None
        for v, _ in VERS:
            if tag.startswith('틈 바닥'):
                im, cyv = view(v, int(round(cx)), int(round(cz)), tx, ty, tz, None, lift)
            else:
                im, cyv = view(v, int(round(cx)), int(round(cz)), tx, ty, tz, cyv, lift)
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 330, 22), fill=(0, 0, 0))
            d.text((4, 2), f'{v}판 · {tag}', fill=(255, 255, 255), font=F(13)); pair.append(im)
        rows.append((pair, f'카메라 /tp {int(round(cx))} {int(cyv - 1.62)} {int(round(cz))} → 보는 곳 {int(tx)} {int(ty)} {int(tz)}'))
        print(k + 1, tag, flush=True)
    cv = Image.new('RGB', (2 * Wd + 10, len(rows) * (Hd + 24) + 30), (255, 255, 255)); dc = ImageDraw.Draw(cv)
    dc.text((4, 4), f"{c7['이름']} 눈높이(흔한 풀 걷음, 풀색 근사) 왼쪽 6판 / 오른쪽 7판, 같은 카메라", fill=(0, 0, 0), font=F(14))
    for i, (pair, cap) in enumerate(rows):
        y = 30 + i * (Hd + 24)
        dc.text((4, y), cap, fill=(0, 0, 0), font=F(12))
        for j, im in enumerate(pair): cv.paste(im, (j * (Wd + 10), y + 20))
    cv.save(HERE / f'눈높이_틈{k + 1}.png')
