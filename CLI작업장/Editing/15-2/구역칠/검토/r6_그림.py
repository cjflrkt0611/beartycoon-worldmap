"""검토용 다른 카메라 눈높이 그림(읽기만, z6_그림.py 복사). python -I -X utf8 r6_그림.py 7"""
"""구역 칠 시안 눈높이 그림(읽기만): 왼쪽 지금 / 오른쪽 시안. 풀·잎은 바이옴 색(근사).
python -I -X utf8 z6_그림.py [판] [보기...] → Preview/15-2/구역칠_<판>_<보기>.png"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).parent.parent; sys.path.insert(0, str(OUT)); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
import z_tint as T, h_read as HR
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'); VER = sys.argv[1] if len(sys.argv) > 1 else '1'
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{VER}.npz'); BX0, BZ0 = [int(v) for v in D['bio_origin']]
plan = json.load(open(OUT / f'plan_구역칠_{VER}.json', encoding='utf8'))['칸']
PX = np.array([c['x'] for c in plan]); PY = np.array([c['y'] for c in plan]); PZ = np.array([c['z'] for c in plan]); PS = [c['후'] for c in plan]
G0, F0 = T.tint_maps(E['cur']); G1, F1 = T.tint_maps(E['after'])
VIEWS = {
    '샘에서_가': (2505, None, 1873, 2740, 85, 2040, '분홍 샘 둘레 땅 위 6칸에서 남동쪽 거인 뼈·가 구역', 420, 75),
    '언덕서쪽_다': (1905, None, 2160, 1640, 100, 2060, '왕의 언덕 서쪽 어깨 땅 위 3칸에서 서북서(다 구역)', 450, 75),
    '언덕남쪽_나': (1965, None, 2235, 1950, 75, 2650, '왕의 언덕 남쪽 비탈 땅 위 3칸에서 남쪽(나 구역)', 600, 80),
    '가_개울경계': (2880, None, 1960, 2830, 80, 1890, '가 동쪽 개울가(구역 경계가 개울을 따라 도는 곳) 북서쪽으로', 200, 75),
}
names = sys.argv[2:] or list(VIEWS)
LIFT = {'샘에서_가': 6, '언덕서쪽_다': 3, '언덕남쪽_나': 3, '가_개울경계': 3}   # 먼 보기는 땅 위로 몇 칸 띄워 봄(설명에 적음)
for nmv in names:
    cx, cy, cz, tx, ty, tz, desc, md, fov = VIEWS[nmv]
    dx, dz = tx - cx, tz - cz; hd = math.hypot(dx, dz); ux, uz = dx / hd, dz / hd
    far = (cx + ux * md, cz + uz * md)
    x0, x1 = int(min(cx, tx, far[0])) - 80, int(max(cx, tx, far[0])) + 80; z0, z1 = int(min(cz, tz, far[1])) - 80, int(max(cz, tz, far[1])) + 80
    y0, y1 = 55, 185
    A0 = HR.read_crop(x0, z0, x1, z1, y0, y1)
    KEYS = list(HR.keys()); idx = {k: i for i, k in enumerate(KEYS)}
    def kid(s):
        if s not in idx: idx[s] = len(KEYS); KEYS.append(s)
        return idx[s]
    A1 = A0.copy()
    m = (PX >= x0) & (PX <= x1) & (PZ >= z0) & (PZ <= z1) & (PY >= y0) & (PY <= y1)
    sid = np.array([kid(PS[i]) for i in np.nonzero(m)[0]], np.int16)
    A1[PY[m] - y0, PZ[m] - z0, PX[m] - x0] = sid
    if cy is None:
        air = np.array([k.split('[')[0].endswith('air') for k in KEYS]); cls = T.classify(KEYS)
        col = A0[:, cz - z0, cx - x0]; sol = ~air[col] & ~np.isin(np.array([T.R.short(k) for k in KEYS])[col], list(T.GRASSPL - {'grass_block'}))
        cy = y0 + int(np.nonzero(sol)[0].max()) + 1 + 1.62 + LIFT.get(nmv, 0)
    pitch = -math.degrees(math.atan2(ty - cy, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    GEN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush'}   # 흔한 풀은 둘 다 걷고 그림(바뀐 장식이 보이게)
    gen = np.array([T.R.short(k) in GEN for k in KEYS]); AIRI = kid('minecraft:air')
    gen = np.array([T.R.short(k) in GEN for k in KEYS])
    A0 = np.where(gen[A0], AIRI, A0).astype(np.int16); A1 = np.where(gen[A1], AIRI, A1).astype(np.int16)
    # 창백한 이끼 깔개는 얇으므로 그림에서는 밑 칸을 이끼 색으로 칠하고 깔개 칸은 비움
    PMB = kid('minecraft:pale_moss_block'); car = np.array([T.R.short(k) == 'pale_moss_carpet' for k in KEYS])
    for A_ in (A0, A1):
        yy, zz, xx = np.nonzero(car[A_]); A_[yy, zz, xx] = AIRI; ok_ = yy > 0; A_[yy[ok_] - 1, zz[ok_], xx[ok_]] = PMB
    gen = np.array([T.R.short(k) in GEN for k in KEYS])
    ims = []
    for tag, A, Gm, Fm in (('전', A0, G0, F0), ('후', A1, G1, F1)):
        im = T.raycast_t(A, KEYS, (cx + 0.5, cy, cz + 0.5), yaw, pitch, 760, 460, fov, md, 0.3, (x0, y0, z0), Gm, Fm, (BX0, BZ0))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 70, 30), fill=(0, 0, 0)); dr.text((8, 2), tag, fill=(255, 255, 255), font=F(20)); ims.append(im)
    cv = Image.new('RGB', (760 * 2 + 8, 460 + 34), (255, 255, 255)); cv.paste(ims[0], (0, 34)); cv.paste(ims[1], (768, 34))
    ImageDraw.Draw(cv).text((6, 6), f'[검토] 구역 칠 {VER}판 · {desc}  카메라 /tp {cx} {cy:.0f} {cz}  왼쪽 지금(정본) / 오른쪽 시안(세계 쓰기 0), 풀·잎 색은 바이옴 근사, 흔한 풀은 걷고 그림', fill=(0, 0, 0), font=F(15))
    cv.save(PV / f'구역칠검토_{nmv}.png'); print(nmv, 'yaw', round(yaw), 'pitch', round(pitch, 1), 'cy', round(cy, 1), flush=True)
