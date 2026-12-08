"""흔적·틈 시안 그림(읽기만). python -I -X utf8 t3_그림.py 판 구역판
→ Preview/15-2/흔적틈_<판>_지도.png(번호 지도), _모음.png(9종 눈높이), _틈1~3.png(비탈에서 본 그림 + 세로 단면)"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).parent; ZO = OUT.parent / '구역칠'; sys.path.insert(0, str(OUT)); sys.path.insert(0, str(ZO))
import t_공통 as TC
import z_tint as T
R = T.R
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2')
VER, ZV = sys.argv[1], sys.argv[2]
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
P = json.load(open(OUT / f'자리_{VER}.json', encoding='utf8')); AF = TC.After(VER, ZV)
D = np.load(ZO / '판독.npz'); OX, OZ = [int(v) for v in D['origin']]; BX0, BZ0 = [int(v) for v in D['bio_origin']]; H, W = D['g'].shape
E = np.load(ZO / f'설계_{ZV}.npz'); G1, F1 = T.tint_maps(E['after'])
COL = {'창무덤': (230, 60, 60), '녹슨투구': (240, 140, 40), '무너진벽': (150, 150, 150), '모닥불자리': (255, 220, 60), '뼈조각': (250, 250, 250),
       '부서진수레': (150, 100, 60), '돌무지': (120, 200, 255), '쓰러진기둥': (200, 200, 240), '묻힌톱니': (60, 200, 150)}
# ---------- 1. 번호 지도: 구역칠 지도 아래 판을 바탕으로
base = Image.open(PV / f'구역칠_{ZV}_지도.png'); top = H // 2 + 60
mp = base.crop((0, top, W // 2, top + H // 2)).convert('RGB')
x0m, z0m, x1m, z1m = 1400, 1850, 3850, 2900
mp = mp.crop(((x0m - OX) // 2, (z0m - OZ) // 2, (x1m - OX) // 2, (z1m - OZ) // 2)); dr = ImageDraw.Draw(mp)
def pm(x, z): return ((x - x0m) / 2, (z - z0m) / 2)
for t in P['흔적']:
    px, py = pm(t['x'], t['z']); c = COL[t['종류']]
    dr.ellipse((px - 7, py - 7, px + 7, py + 7), fill=c, outline=(0, 0, 0), width=2)
    dr.text((px + 8, py - 9), str(t['번호']), fill=(255, 255, 255), font=F(15), stroke_width=2, stroke_fill=(0, 0, 0))
for ci in P['틈']:
    if 'x' not in ci: continue
    L_, a = ci['길이'], math.radians(ci['각']); dx, dz = math.cos(a) * L_ / 2, math.sin(a) * L_ / 2
    dr.line((*pm(ci['x'] - dx, ci['z'] - dz), *pm(ci['x'] + dx, ci['z'] + dz)), fill=(0, 0, 0), width=7)
    dr.line((*pm(ci['x'] - dx, ci['z'] - dz), *pm(ci['x'] + dx, ci['z'] + dz)), fill=(255, 40, 200), width=4)
    px, py = pm(ci['x'], ci['z']); dr.text((px + 10, py + 6), ci['이름'], fill=(255, 40, 200), font=F(16), stroke_width=2, stroke_fill=(0, 0, 0))
cv = Image.new('RGB', (mp.width, mp.height + 70), (255, 255, 255)); cv.paste(mp, (0, 70)); d2 = ImageDraw.Draw(cv)
d2.text((6, 4), f'흔적·틈 시안 {VER}판(구역 칠 {ZV}판 위, 세계 쓰기 0) · x{x0m}–{x1m}, z{z0m}–{z1m}, 1px=2칸, 위가 북 · 번호 = 흔적, 분홍 막대 = 틈', fill=(0, 0, 0), font=F(17))
xx = 6
for k, c in COL.items():
    d2.ellipse((xx, 40, xx + 14, 54), fill=c, outline=(0, 0, 0)); d2.text((xx + 18, 36), k, fill=(0, 0, 0), font=F(15)); xx += 30 + 15 * len(k)
cv.save(PV / f'흔적틈_{VER}_지도.png'); print('지도', cv.size, flush=True)
# ---------- 공용: 눈높이 그림
GEN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush'}
def view(cx, cz, tx, ty, tz, lift, md, fov, Wd, Hd, cy=None, zone=True, trace=True):
    dx, dz = tx - cx, tz - cz; hd = math.hypot(dx, dz)
    x0, x1 = int(min(cx, tx)) - md // 2, int(max(cx, tx)) + md // 2; z0, z1 = int(min(cz, tz)) - md // 2, int(max(cz, tz)) + md // 2
    y0, y1 = int(ty) - 40, int(ty) + 50
    A0, A1, K = AF.crop(x0, z0, x1, z1, y0, y1, with_zone=zone, with_trace=trace)
    sn = np.array([R.short(k) for k in K]); AIRI = K.index('minecraft:air') if 'minecraft:air' in K else 0
    A = np.where(np.isin(sn, list(GEN))[A1], AIRI, A1)
    if cy is None:
        col = A[:, int(cz) - z0, int(cx) - x0]; sol = ~np.char.endswith(sn.astype(str), 'air')[col] & ~np.isin(sn, list(T.SMALL | {'pale_moss_carpet', 'lantern'}))[col]
        cy = y0 + int(np.nonzero(sol)[0].max()) + 1 + 1.62 + lift
    pitch = -math.degrees(math.atan2(ty - cy, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    im = T.raycast_t(A, K, (cx + 0.5, cy, cz + 0.5), yaw, pitch, Wd, Hd, fov, md, 0.25, (x0, y0, z0), G1, F1, (BX0, BZ0))
    return im, cy
# ---------- 2. 9종 모음
seen = {}
for t in P['흔적']:
    seen.setdefault(t['종류'], t)
tiles = []
for kd, t in seen.items():
    best = None
    for ang in range(0, 360, 45):                     # 앞이 트인 쪽에서 봄(땅 높이가 비슷하고 나무 없는 쪽)
        a = math.radians(ang); cx, cz = int(t['x'] + 10 * math.cos(a)), int(t['z'] + 10 * math.sin(a))
        gz, gx = cz - OZ, cx - OX
        if not (0 <= gz < H and 0 <= gx < W): continue
        sc = abs(int(D['g'][gz, gx]) - t['땅']) + (20 if D['tree3'][max(0, gz - 3):gz + 4, max(0, gx - 3):gx + 4].any() else 0)
        if best is None or sc < best[0]: best = (sc, cx, cz)
    _, cx, cz = best
    im, cy = view(cx, cz, t['x'], t['땅'] + 1.5, t['z'], 1.2, 70, 60, 440, 300)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 440, 26), fill=(0, 0, 0))
    d.text((6, 2), f"{t['번호']} {kd} · {t['구역']} · /tp {t['x']} {t['땅'] + 1} {t['z']}", fill=(255, 255, 255), font=F(15))
    tiles.append(im); print('모음', kd, flush=True)
cols = 3; rows = math.ceil(len(tiles) / cols)
cv = Image.new('RGB', (cols * 444, rows * 304 + 34), (255, 255, 255))
for i, im in enumerate(tiles): cv.paste(im, ((i % cols) * 444, 34 + (i // cols) * 304))
ImageDraw.Draw(cv).text((6, 6), f'흔적 9종(시안 {VER}판, 세계 쓰기 0) · 흔적에서 10칸 떨어진 눈높이 · 흔한 풀은 걷고 그림 · 풀 색은 바이옴 근사', fill=(0, 0, 0), font=F(16))
cv.save(PV / f'흔적틈_{VER}_모음.png'); print('모음 저장', flush=True)
# ---------- 3. 틈: 비탈 위에서 방 쪽으로 + 세로 단면(중심선)
for k, ci in enumerate(P['틈']):
    if '방중심' not in ci: continue
    sx, sy, sz = ci['비탈시작']; rx, ry, rz = ci['방중심']
    ux, uz = rx - sx, rz - sz; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n
    cx, cz = int(round(sx - ux * 8)), int(round(sz - uz * 8))
    im1, cy = view(cx, cz, rx, ry, rz, 1.5, 90, 70, 640, 400)
    im0, _ = view(cx, cz, rx, ry, rz, 1.5, 90, 70, 640, 400, cy=cy, trace=False)
    # 단면: 비탈 시작 10칸 앞 → 방 너머 10칸, 높이 바닥최저-4 ~ 땅+6
    y0, y1 = ci['바닥최저'] - 4, sy + 8
    pts = [(sx - ux * 10 + ux * s, sz - uz * 10 + uz * s) for s in range(int(n) + 24)]
    xs = [int(round(p[0])) for p in pts]; zs = [int(round(p[1])) for p in pts]
    A0, A1, K = AF.crop(min(xs), min(zs), max(xs), max(zs), y0, y1)
    Lc = R.lut(K); sn = np.array([R.short(k) for k in K]); airm = np.char.endswith(sn.astype(str), 'air')
    sec = np.zeros((y1 - y0 + 1, len(pts), 3), np.uint8)
    for j, (x, z) in enumerate(zip(xs, zs)):
        c = A1[:, z - min(zs), x - min(xs)]; c0 = A0[:, z - min(zs), x - min(xs)]
        colr = Lc[c].astype(np.float32); colr[airm[c]] = (200, 225, 245)
        dug = airm[c] & ~airm[c0]; colr[dug] = (255, 200, 120)          # 파낸 칸(공기가 된 칸)은 살구색
        sec[::-1, j] = np.uint8(np.clip(colr, 0, 255))
    S_ = 6; simg = Image.fromarray(sec).resize((sec.shape[1] * S_, sec.shape[0] * S_), Image.Resampling.NEAREST)
    ds = ImageDraw.Draw(simg)
    for yy in range(y0, y1 + 1, 5): ds.text((2, (y1 - yy) * S_ - 7), f'Y{yy}', fill=(0, 0, 0), font=F(11))
    wd = 640 * 2 + 8; cv = Image.new('RGB', (max(wd, simg.width + 8), 34 + 400 + 30 + simg.height + 8), (255, 255, 255))
    for i, (tag, im) in enumerate((('전(구역 칠만)', im0), ('후', im1))):
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 150, 26), fill=(0, 0, 0)); d.text((6, 2), tag, fill=(255, 255, 255), font=F(15)); cv.paste(im, (i * 648, 34))
    cv.paste(simg, (0, 34 + 400 + 30))
    dc = ImageDraw.Draw(cv)
    dc.text((6, 6), f"{ci['이름']} · 비탈 시작 /tp {sx} {sy} {sz} · 방 가운데 {rx} {ry} {rz} · 깊이 최대 {ci['깊이최대']}칸 · 카메라 비탈 뒤 8칸 눈높이(세계 쓰기 0)", fill=(0, 0, 0), font=F(15))
    dc.text((6, 34 + 400 + 6), f'세로 단면(비탈 시작 10칸 앞 → 방 너머, 1칸=6px, 왼쪽이 비탈 쪽). 살구색 = 파낸 칸, 하늘색 = 원래 공기', fill=(0, 0, 0), font=F(14))
    cv.save(PV / f'흔적틈_{VER}_틈{k + 1}.png'); print('틈', k + 1, flush=True)
