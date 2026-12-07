"""15-0 4번 설치 뒤 확인(읽기만): 같은 동선 점에서 공백·250칸 지표 다시 재기 + 자리별 실제 눈높이 전후 그림.
입력: 판독_전체_20261207(전)·_삼각후(후), 삼각_조사.json(동선 점), QA/15-0/삼각설치.json(꼭대기), 삼각_설치자리.json(건물 높이).
결과: QA/15-0/삼각_설치후.json, Preview/15-0/삼각_설치후_1..3.png"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS/'Editing/12-2'))
import os; os.environ.setdefault('C12_REGION', '.')
import c12
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
def load(nm):
    d = np.load(WS/f'Editing/12-2/판독_{nm}.npz')
    GR = d['ground'].astype(np.int32); TOP = d['top'].astype(np.int32); FL = d['fluid'].astype(np.int32)
    GR[GR == GR.min()] = -64; H = np.where(FL > GR, FL, GR)
    return dict(d=d, GR=GR, TOP=TOP, H=H, TOPV=np.maximum(TOP, H), RGB=c12.surf_rgb(d['names'], d['gname'], d['above'], d['biomes'], d['biome']))
A = load('전체_20261207'); B = load('전체_20261207_삼각후')
J = json.load(open(WS/'Editing/15-0/삼각_조사.json', encoding='utf8'))
routes = J['routes']; SG = J['sights']
TOPS = {r['번호']: r for r in json.load(open(WS/'QA/15-0/삼각설치.json', encoding='utf8'))['자리별']}
SITE = {s['no']: s for s in json.load(open(WS/'Editing/15-0/삼각_설치자리.json', encoding='utf8'))}
NAME = {r['번호']: r['건물'] for r in TOPS.values()}
new_s = [dict(id=f'T{k}', x=r['꼭대기'][0], z=r['꼭대기'][2], y=r['꼭대기'][1] + SITE[k]['bh']) for k, r in TOPS.items()]
def metric(M, sights):
    SX = np.array([s['x'] for s in sights]); SZ = np.array([s['z'] for s in sights]); SY = np.array([s['y'] for s in sights], float)
    def los(px, pz, py, tx, tz, ty, skip=6):
        L_ = math.hypot(tx - px, tz - pz); k = max(2, int(L_ / 2)); t = np.linspace(0, 1, k)[1:-1]; t = t[(t * L_ > 3) & ((1 - t) * L_ > skip)]
        xs = np.clip((px + (tx - px) * t).astype(int), 0, 5999); zs = np.clip((pz + (tz - pz) * t).astype(int), 0, 5999)
        return bool((M['TOPV'][zs, xs] < py + (ty - py) * t + 0.01).all())
    out = {}; tot = new = gap = 0; per = {}
    for name, pts in routes.items():
        vis = []
        for x, z in pts:
            py = M['H'][z, x] + 1.6
            vis.append([sights[j]['id'] for j in np.nonzero(np.hypot(SX - x, SZ - z) <= 320)[0] if los(x, z, py, SX[j], SZ[j], SY[j])])
        prev = set()
        for i in range(0, len(pts), 10):
            v = set(vis[i]); tot += 1; new += bool(v - prev); prev |= v
        g = sum(1 for v in vis if not v); gap += g; per[name] = g; out[name] = vis
    return dict(지점=tot, 새볼거리=new, 공백점=gap, 동선별공백=per), out
m0, _ = metric(A, SG)
m1, vis1 = metric(B, SG + new_s)
print('전', m0, '\n후', m1, flush=True)
# 자리별 보이는 동선 점 수
seen_by = {k: 0 for k in TOPS}
for name, vis in vis1.items():
    for v in vis:
        for s in v:
            if s.startswith('T'): seen_by[int(s[1:])] += 1
print('자리별 보이는 동선 점', seen_by, flush=True)
# 눈높이 전후: 그 자리를 보는 동선 점 중 200–300칸, 머리 위 가림 없는 곳
allpts = [(x, z) for pts in routes.values() for x, z in pts]
cards = []; info = []
for k in sorted(TOPS):
    r = TOPS[k]; px, fy, pz = r['꼭대기']; ty = fy + SITE[k]['bh']
    best = None
    for name, pts in routes.items():
        for (x, z), v in zip(pts, vis1[name]):
            if f'T{k}' not in v: continue
            dd = math.hypot(px - x, pz - z)
            if (B['TOPV'][max(0, z - 3):z + 4, max(0, x - 3):x + 4] > B['H'][z, x] + 2).any(): continue
            sc = abs(dd - 220)
            if best is None or sc < best[0]: best = (sc, x, z, dd)
    if best is None:
        dd_ = [(math.hypot(px - x, pz - z), x, z) for x, z in allpts]; dmin = min(dd_); best = (0, dmin[1], dmin[2], dmin[0]); vis_ok = False
    else: vis_ok = True
    _, cx, cz, dist = best
    X0, Z0 = max(0, min(cx, px) - 140), max(0, min(cz, pz) - 140); X1, Z1 = min(6000, max(cx, px) + 140), min(6000, max(cz, pz) + 140)
    ims = []
    for M in (A, B):
        d = M['d']; art = d['art'][Z0:Z1, X0:X1]; tr = d['tree'][Z0:Z1, X0:X1]
        h = np.where(art & ~tr, M['TOP'][Z0:Z1, X0:X1], M['GR'][Z0:Z1, X0:X1]); tp = M['TOP'][Z0:Z1, X0:X1]
        rgb = M['RGB'][Z0:Z1, X0:X1].copy(); rgb[art & ~tr] = (110, 80, 62)
        can = (np.where(tr, h + 2, 999), np.where(tr, tp, -999))
        cam = (cx + 0.5, M['H'][cz, cx] + 1.6, cz + 0.5)
        yaw = (math.degrees(math.atan2(-(px - cx), pz - cz))) % 360
        ims.append(c12.eye_render(h, rgb, X0, Z0, cam, yaw, pitch=2, W=440, H=230, fov=70, maxd=min(360, dist + 80), canopy=can))
    card = Image.new('RGB', (896, 270), (25, 25, 25)); card.paste(ims[0], (0, 34)); card.paste(ims[1], (448, 34)); dc = ImageDraw.Draw(card)
    dc.text((6, 6), f"{k}번 {NAME[k]} · 꼭대기 ({px}, {fy}, {pz}) · 동선 ({cx},{cz})에서 {int(dist)}칸 · 보이는 동선 점 {seen_by[k]}" + ('' if vis_ok else ' · 동선에서 안 보임(가장 가까운 점)'), fill=(255, 255, 255), font=F(14, True))
    dc.text((6, 38), '설치 전', fill=(255, 255, 255), font=F(13), stroke_width=2, stroke_fill=(0, 0, 0))
    dc.text((454, 38), '설치 뒤(실제 판독)', fill=(255, 255, 255), font=F(13), stroke_width=2, stroke_fill=(0, 0, 0))
    cards.append(card); info.append(dict(no=k, 꼭대기=r['꼭대기'], 시점=(cx, cz), 거리=int(dist), 보이는동선점=seen_by[k], 동선에서보임=vis_ok))
    print(info[-1], flush=True)
for i in range(0, len(cards), 6):
    grp = cards[i:i + 6]; out = Image.new('RGB', (896, sum(c.size[1] + 6 for c in grp)), (0, 0, 0)); y = 0
    for c in grp: out.paste(c, (0, y)); y += c.size[1] + 6
    out.save(WS/f'Preview/15-0/삼각_설치후_{i // 6 + 1}.png')
json.dump(dict(전=m0, 후=m1, 자리=info), open(WS/'QA/15-0/삼각_설치후.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
