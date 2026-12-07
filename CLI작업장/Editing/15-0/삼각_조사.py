"""15-0 4번 삼각형 배치 — 1단계 후보 지도(월드 쓰기 없음).
입력: Editing/12-2/판독_전체_20261207.npz(정본 전체 열 판독), Editing/15-0/설치목록.json(설치 기록 161건), 12-0 자리목록(마을 11·랜드마크 22).
① 주 동선 근사: 8칸 격자에서 "걷기 쉬운 길"(경사·물 비용) 최단 경로 — 12-0 W1-다와 같은 생각.
② 동선 25칸마다 눈높이(땅+1.6)에서 320칸 안 볼거리(마을·랜드마크·놓인 건물 묶음)가 보이는지 시선 계산(잎·건물 포함 윗면).
③ 볼거리 0인 칸 = 공백. 공백을 가장 많이 덮는 자리부터 욕심 선택(서로 250칸↑, 동선에서 50–220칸, 마을·건물 120칸 밖, 물 아님).
   자리마다 언덕 높이(+15–40)와 건물 높이를 가정해 꼭대기가 보이는지 다시 계산 → 대·중·소 나눔(동선 구간마다 대 1개 이하).
결과: Editing/15-0/삼각_조사.json, Preview/15-0/삼각_후보지도.png"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', s)
d = np.load(WS/'Editing/12-2/판독_전체_20261207.npz')
GR = d['ground'].astype(np.int32); TOP = d['top'].astype(np.int32); FL = d['fluid'].astype(np.int32); ART = d['art']
NONE = GR.min()
GR[GR == NONE] = -64
WET = FL > GR
H = np.where(WET, FL, GR)                 # 걷는(헤엄) 면
TOPV = np.maximum(TOP, H)                 # 가림 면(잎·건물 포함)
S = 8; n = 6000 // S
Hs = H[:n * S, :n * S].reshape(n, S, n, S).mean((1, 3)); Ws = WET[:n * S, :n * S].reshape(n, S, n, S).mean((1, 3)) > 0.5
# ---------------- ① 동선
idx = np.arange(n * n).reshape(n, n); rows, cols, vals = [], [], []
for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = idx[0:n - dz, max(0, -dx):n - max(0, dx)]; b = idx[dz:n, max(0, dx):n - max(0, -dx)]
    ha = Hs.ravel()[a.ravel()]; hb = Hs.ravel()[b.ravel()]
    L_ = S * math.hypot(dx, dz); slope = np.abs(ha - hb) / L_
    c = L_ * (1 + 25 * np.clip(slope - 0.15, 0, None) ** 1.5 + 200 * (slope > 0.9))
    c = c * (1 + 3 * (Ws.ravel()[a.ravel()] | Ws.ravel()[b.ravel()]))
    rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [c, c]
M = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n * n, n * n))
P = dict(로비서=(2874, 3251), 로비=(3088, 3219), 로비동=(3705, 3287), 엘프=(1072, 2918), 화산=(1190, 1255), 운석호=(2943, 1526), 성채=(4420, 600),
         보스제단=(1768, 3852), 학원=(1783, 4440), 바람동굴=(4365, 1967), 사막협곡=(4497, 3000), 사막=(5160, 3700))
RT = [('R1 로비', ['로비서', '로비', '로비동']), ('R2·3 로비→엘프', ['로비서', '엘프']), ('R4 엘프→화산', ['엘프', '화산']),
      ('R5·6 →운석호', ['J2', '운석호']), ('R7 운석호→성채', ['운석호', '성채']), ('R8 엘프→늪', ['엘프', '보스제단', '학원']),
      ('R9·10 로비→바람', ['로비동', '바람동굴']), ('R11 로비→사막', ['로비동', '사막협곡', '사막']), ('R12 성채→바람', ['성채', '바람동굴'])]
node = lambda p: (p[1] // S) * n + p[0] // S
cache = {}
def path(a, b):
    if a not in cache:
        cache[a] = dijkstra(M, indices=node(P[a]), return_predecessors=True)
    dist, pred = cache[a]; t = node(P[b]); out = [t]
    while out[-1] != node(P[a]) and out[-1] >= 0: out.append(pred[out[-1]])
    return [(int(v % n * S + S // 2), int(v // n * S + S // 2)) for v in out[::-1]]
routes = {}
for name, stops in RT:
    if stops[0] == 'J2':
        p = routes['R4 엘프→화산']; P['J2'] = p[len(p) // 3]
    pts = []
    for a, b in zip(stops[:-1], stops[1:]): pts += path(a, b)
    # 25칸 간격으로 다시 찍기
    pts = np.array(pts, float); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    tt = np.arange(0, seg[-1], 25); routes[name] = [(int(np.interp(t, seg, pts[:, 0])), int(np.interp(t, seg, pts[:, 1]))) for t in tt]
    print(name, '길이', int(seg[-1]), flush=True)
# ---------------- ② 볼거리
sights = []
SL = [('V01', 3088, 3219, 205), ('V02', 1190, 1255, 279), ('V03', 1030, 2870, 269), ('V04', 4420, 600, 189), ('V05', 5030, 1760, 244), ('V06', 5160, 3700, 72),
      ('V07', 1783, 4440, 83), ('L01', 1048, 1204, 300), ('L02', 1115, 404, 77), ('L03', 995, 695, 95), ('L04', 1125, 2745, 273), ('L05', 1460, 2900, 77),
      ('L06', 2930, 1490, 103), ('L07', 2750, 1512, 87), ('L08', 3699, 1549, 88), ('L09', 3664, 340, 309), ('L10', 4069, 614, 137), ('L11', 3947, 862, 112),
      ('L12', 4694, 1894, 238), ('L13', 5252, 1640, 248), ('L14', 4968, 3492, 176), ('L15', 5185, 3450, 120), ('L16', 5520, 3430, 164), ('L17', 5015, 3975, 139),
      ('L18', 1748, 3792, 248), ('L19', 1838, 3787, 235), ('L20', 1844, 3865, 181), ('L21', 1768, 3852, 229), ('L22', 2277, 2179, 101)]
for s_ in SL: sights.append(dict(id=s_[0], x=s_[1], z=s_[2], y=s_[3]))
for i, b in enumerate(json.load(open(WS/'Editing/15-0/설치목록.json', encoding='utf8'))):
    cx, cz = (b['x1'] + b['x2']) // 2, (b['z1'] + b['z2']) // 2
    if any(math.hypot(cx - s_['x'], cz - s_['z']) < 48 for s_ in sights): continue
    sights.append(dict(id=f'B{i}', x=cx, z=cz, y=b['y2'], label=b['label']))
SX = np.array([s_['x'] for s_ in sights]); SZ_ = np.array([s_['z'] for s_ in sights]); SY = np.array([s_['y'] for s_ in sights], float)
def los(px, pz, py, tx, tz, ty, skip=6):
    L_ = math.hypot(tx - px, tz - pz); k = max(2, int(L_ / 2))
    t = np.linspace(0, 1, k)[1:-1]; t = t[(t * L_ > 3) & ((1 - t) * L_ > skip)]
    xs = np.clip((px + (tx - px) * t).astype(int), 0, 5999); zs = np.clip((pz + (tz - pz) * t).astype(int), 0, 5999)
    return bool((TOPV[zs, xs] < py + (ty - py) * t + 0.01).all())
def seen(px, pz, extra=()):
    py = H[pz, px] + 1.6; out = []
    for j in np.nonzero(np.hypot(SX - px, SZ_ - pz) <= 320)[0]:
        if los(px, pz, py, SX[j], SZ_[j], SY[j]): out.append(sights[j]['id'])
    return out
R = {}
for name, pts in routes.items():
    vis = [seen(x, z) for x, z in pts]; R[name] = dict(pts=pts, vis=vis)
    print(name, '점', len(pts), '공백', sum(1 for v in vis if not v), flush=True)
# 250칸 지표(12-0과 비교)
tot = new = 0
for name, r in R.items():
    prev = set()
    for i in range(0, len(r['pts']), 10):
        v = set(r['vis'][i]); tot += 1; new += bool(v - prev); prev |= v
gap_pts = [(name, i, x, z) for name, r in R.items() for i, (x, z) in enumerate(r['pts']) if not r['vis'][i]]
print('250칸 지점', tot, '새 볼거리', new, '공백점(25칸)', len(gap_pts), flush=True)
# ---------------- ③ 후보 자리
GX = np.array([g[2] for g in gap_pts]); GZ = np.array([g[3] for g in gap_pts])
allp = np.array([p for r in R.values() for p in r['pts']])
cand = []
blocked = nd.binary_dilation(ART[::8, ::8], iterations=15)     # 건물·인공 120칸
for (vx, vz) in [(s_['x'], s_['z']) for s_ in sights if s_['id'].startswith('V')]:
    zz, xx = np.ogrid[0:750, 0:750]; blocked |= np.hypot(xx * 8 - vx, zz * 8 - vz) < 200
for cz in range(8, 6000, 16):
    for cx in range(8, 6000, 16):
        if blocked[cz // 8, cx // 8] or WET[cz, cx] or H[cz, cx] < 64: continue
        dr = np.hypot(allp[:, 0] - cx, allp[:, 1] - cz).min()
        if not (50 <= dr <= 220): continue
        sub = WET[max(0, cz - 20):cz + 20, max(0, cx - 20):cx + 20]
        if sub.mean() > 0.1: continue
        cand.append((cx, cz, float(dr)))
print('후보 칸', len(cand), flush=True)
SIZE = {'대': (35, 36), '중': (22, 20), '소': (10, 12)}      # 언덕 높이, 건물 높이
covered = np.zeros(len(gap_pts), bool); picks = []
def cover(cx, cz, top):
    j = np.nonzero((np.hypot(GX - cx, GZ - cz) <= 320) & ~covered)[0]; out = []
    for k in j:
        px, pz = GX[k], GZ[k]
        if los(px, pz, H[pz, px] + 1.6, cx, cz, top, skip=40): out.append(k)
    return out
while True:
    best = None
    for (cx, cz, dr) in cand:
        if any(math.hypot(cx - p['x'], cz - p['z']) < 250 for p in picks): continue
        g = H[cz, cx]
        near = np.hypot(GX - cx, GZ - cz) <= 320
        if not (near & ~covered).any(): continue
        if best and (near & ~covered).sum() <= best[0]: continue
        c = cover(cx, cz, g + 35 + 36)
        if not best or len(c) > best[0]: best = (len(c), cx, cz, dr, c)
    if not best or best[0] < 4: break
    k, cx, cz, dr, c = best
    g = int(H[cz, cx])
    size = '대' if k >= 24 else '중' if k >= 10 else '소'
    hh, bh = SIZE[size]
    c2 = cover(cx, cz, g + hh + bh)
    if len(c2) < k * 0.6 and size != '대': size = '대'; hh, bh = SIZE['대']; c2 = c
    covered[c2] = True
    rts = sorted({gap_pts[i][0] for i in c2})
    picks.append(dict(no=len(picks) + 1, x=cx, z=cz, 땅Y=g, 크기=size, 언덕높이=hh, 건물높이=bh, 덮는공백점=len(c2), 동선=rts, 동선거리=int(dr)))
    print(picks[-1], flush=True)
# 대는 동선마다 1개 이하: 넘치면 중으로
for rn in R:
    big = [p for p in picks if p['크기'] == '대' and p['동선'][0] == rn]
    for p in sorted(big, key=lambda p: -p['덮는공백점'])[1:]: p['크기'] = '중'; p['언덕높이'], p['건물높이'] = SIZE['중']
st = dict(동선={k: dict(길이점=len(v['pts']), 공백점=sum(1 for q in v['vis'] if not q)) for k, v in R.items()}, 지표250=dict(지점=tot, 새볼거리=new),
          공백점=len(gap_pts), 덮음=int(covered.sum()), 후보=picks)
json.dump(dict(st=st, routes={k: v['pts'] for k, v in R.items()}, gaps=[g[:2] + (int(g[2]), int(g[3])) for g in gap_pts], covered=covered.tolist(), sights=sights),
          open(WS/'Editing/15-0/삼각_조사.json', 'w', encoding='utf8'), ensure_ascii=False, default=int)
# ---------------- 그림
k = 6; Hd = H[::k, ::k].astype(float)
gy, gx = np.gradient(Hd); sh = np.clip(0.75 - 0.5 * gx / k - 0.5 * gy / k, 0.25, 1.2)
img = np.zeros(Hd.shape + (3,)); img[...] = (150, 170, 120); img[Hd > 120] = (165, 150, 120); img[Hd > 200] = (220, 220, 225)
img *= sh[..., None]; img[WET[::k, ::k]] = (60, 100, 170)
im = Image.fromarray(img.clip(0, 255).astype(np.uint8)); dr_ = ImageDraw.Draw(im)
RC = [(230, 60, 60), (240, 150, 30), (240, 220, 40), (60, 200, 80), (40, 200, 220), (70, 110, 240), (170, 80, 230), (240, 90, 190), (255, 255, 255)]
cv = iter(covered)
for (name, r), c in zip(R.items(), RC):
    pts = r['pts']; dr_.line([(x / k, z / k) for x, z in pts], fill=c, width=3)
for (name, i, x, z), cvd in zip(gap_pts, covered):
    dr_.ellipse([x / k - 3, z / k - 3, x / k + 3, z / k + 3], fill=(40, 200, 40) if cvd else (220, 0, 0))
for s_ in sights:
    if s_['id'][0] in 'VL': dr_.rectangle([s_['x'] / k - 4, s_['z'] / k - 4, s_['x'] / k + 4, s_['z'] / k + 4], fill=(255, 255, 255), outline=(0, 0, 0))
for p in picks:
    r_ = {'대': 14, '중': 10, '소': 7}[p['크기']]; x, z = p['x'] / k, p['z'] / k
    dr_.polygon([(x, z - r_), (x - r_, z + r_ * 0.8), (x + r_, z + r_ * 0.8)], fill=(120, 60, 20), outline=(255, 255, 255))
    dr_.text((x + r_ + 2, z - 9), f"{p['no']}{p['크기']}", fill=(255, 255, 255), font=F(15, True), stroke_width=2, stroke_fill=(0, 0, 0))
leg = Image.new('RGB', (im.size[0], 120), (20, 20, 20)); dl = ImageDraw.Draw(leg)
for i, ((name, r), c) in enumerate(zip(R.items(), RC)):
    dl.line([(10 + (i % 5) * 200, 18 + (i // 5) * 26), (40 + (i % 5) * 200, 18 + (i // 5) * 26)], fill=c, width=4); dl.text((46 + (i % 5) * 200, 8 + (i // 5) * 26), name, fill=(255, 255, 255), font=F(14))
dl.text((10, 66), f'빨간 점 = 동선 위 320칸 안 볼거리 0(25칸마다, {len(gap_pts) - int(covered.sum())}곳 남음)   초록 점 = 새 언덕·건물로 보이게 될 곳({int(covered.sum())}곳)', fill=(255, 255, 255), font=F(14))
dl.text((10, 90), f'▲ 후보 자리(대·중·소, 번호)   흰 네모 = 마을·랜드마크   지금 250칸 지점 {tot}곳 중 새 볼거리 {new}곳', fill=(255, 255, 255), font=F(14))
out = Image.new('RGB', (im.size[0], im.size[1] + 120)); out.paste(im, (0, 0)); out.paste(leg, (0, im.size[1]))
out.save(WS/'Preview/15-0/삼각_후보지도.png')
print('끝', len(picks), '후보, 덮음', int(covered.sum()), '/', len(gap_pts))
