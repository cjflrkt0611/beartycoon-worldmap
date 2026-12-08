"""구역 칠 시안 눈높이 그림(읽기만): 왼쪽 지금 / 오른쪽 시안. 풀·잎은 바이옴 색(근사).
python -I -X utf8 z6_그림.py [판] [보기...] → Preview/15-2/구역칠_<판>_<보기>.png"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT)); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
import z_tint as T, h_read as HR
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'); VER = sys.argv[1] if len(sys.argv) > 1 else '1'
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{VER}.npz'); BX0, BZ0 = [int(v) for v in D['bio_origin']]
plan = json.load(open(OUT / f'plan_구역칠_{VER}.json', encoding='utf8'))['칸']
PX = np.array([c['x'] for c in plan]); PY = np.array([c['y'] for c in plan]); PZ = np.array([c['z'] for c in plan]); PS = [c['후'] for c in plan]
G0, F0 = T.tint_maps(E['cur']); G1, F1 = T.tint_maps(E['after'])
VIEWS = {   # 카메라 x, y(None=땅+1.62), z, 목표 x, y, z, 설명, 거리, 화각
    '가_뼈': (2560, None, 2275, 2752, 92, 2085, '가 쓰러진 거인 들: 남서쪽 들 땅 위 10칸에서 뼈를 봄(약 270칸)', 420, 70),
    '가_가까이': (2635, None, 2025, 2665, 77, 1995, '가 가까이: 뼈 서쪽 마른 풀·거친 흙', 140, 75),
    '나_성문': (2470, None, 2470, 2110, 74, 2700, '나 옛 왕국 전쟁터: 북동쪽 땅 위 8칸에서 성문 너머 영묘 쪽', 520, 70),
    '나_가까이': (2100, None, 2615, 2130, 79, 2585, '나 가까이: 성문 서쪽 밟힌 땅·창백한 이끼', 140, 75),
    '다_가까이': (1630, None, 2055, 1660, 110, 2025, '다 가까이: 꽃 무리', 140, 75) if VER < '8' else (1618, None, 2158, 1588, 94, 2186, '다 가까이: 꽃 가장 몰린 곳', 140, 75),
    '다_꽃들': (1880, None, 2085, 1650, 72, 1990, '다 녹슨 기계 꽃들: 동쪽 땅 위 6칸에서 서쪽으로', 360, 70) if VER < '8' else (1642, None, 2119, 1560, 92, 2190, '다 녹슨 기계 꽃들: 동쪽 언덕 땅 위 6칸에서 남서쪽 꽃 무리로', 360, 70),
    '언덕에서_남서': (1940, None, 2215, 1860, 72, 2600, '왕의 언덕 남쪽 비탈 땅 위 4칸에서 남서쪽(나)을 내려다봄', 620, 80),
}
names = sys.argv[2:] or list(VIEWS)
LIFT = {'가_뼈': 10, '나_성문': 8, '다_꽃들': 6, '언덕에서_남서': 4}   # 먼 보기는 땅 위로 몇 칸 띄워 봄(설명에 적음)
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
    ImageDraw.Draw(cv).text((6, 6), f'구역 칠 시안 {VER}판 · {desc}  카메라 /tp {cx} {cy:.0f} {cz}  왼쪽 지금(정본) / 오른쪽 시안(세계 쓰기 0), 풀·잎 색은 바이옴 근사, 흔한 풀은 걷고 그림', fill=(0, 0, 0), font=F(15))
    cv.save(PV / f'구역칠_{VER}_{nmv}.png'); print(nmv, 'yaw', round(yaw), 'pitch', round(pitch, 1), 'cy', round(cy, 1), flush=True)
