"""15-0 가운데 들 소재 7종 + 황혼 숲 꽃봉오리 샘 3곳 자리 고르기(읽기만).
조건: 발자국 반지름 + 완충 안에 건물·인공물·길(기존·시안) 없음, 물 없음, 높낮이 작음, 서로 떨어짐.
옛 성터(x3081–3379, z2133–2454)는 12/07 걷었으므로 빈 땅으로 친다. 앞(남쪽 +Z)은 가장 가까운 길을 보게 돌린다.
출력: Editing/15-0/가운데들_자리.json, Preview/15-0/가운데들_배치.png"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WS.parent/'review/claude/07-2_마을건축')); sys.path.insert(1, str(WS.parent/'review/claude/07-1_경유구조물'))
import central
d = np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
G = d['ground'].astype(int); F = d['fluid'].astype(int); A = d['art'].copy(); TR = d['tree']; BIO = d['biome']; BN = [str(b) for b in d['biomes']]
A[2133:2455, 3081:3380] = False                                                 # 걷은 옛 성터
A[533:663, 4320:4532] = False
S = 4; n = 6000 // S
art = A[:n*S, :n*S].reshape(n, S, n, S).any((1, 3))
wet = (F > G)[:n*S, :n*S].reshape(n, S, n, S).mean((1, 3)) > 0.05
Gs = G[:n*S:S, :n*S:S]
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8')); road = np.zeros((n, n), bool)
for r in J['노선']:
    for x, z in r['점']: road[z//S, x//S] = True
o = np.load(WS/'Editing/15-0/길/노선.npz'); K = int(o['K']); oo = o['origin']; zi, xi = np.nonzero(o['OLD']); road[(zi*K+oo[1])//S, (xi*K+oo[0])//S] = True
NM_ = [str(x) for x in d['names']]
soft = np.array([x.endswith(('_leaves', '_fence', '_log', '_wood')) for x in NM_])
A2 = A & ~soft[d['topname']]                                                    # 황혼 숲 나무의 울타리 가지·잎 밑은 인공물로 치지 않음
art2 = A2[:n*S, :n*S].reshape(n, S, n, S).any((1, 3)); d_art2 = nd.distance_transform_edt(~art2) * S
d_art = nd.distance_transform_edt(~art) * S; d_road = nd.distance_transform_edt(~road) * S; d_wet = nd.distance_transform_edt(~wet) * S
TWB = {'russet', 'maple', 'amber', 'olive', 'copper'}
twi = np.isin(BIO[:n*S:S, :n*S:S], [k for k, b in enumerate(BN) if b in TWB]); d_twi = nd.distance_transform_edt(twi) * S
ri, rj = nd.distance_transform_edt(~road, return_distances=False, return_indices=True)

def extent(key):
    b = dict(central.DESIGNS_BY_KEY[key]().b) if hasattr(central, 'DESIGNS_BY_KEY') else None
    for k, t, f in central.DESIGNS:
        if k == key: b = f().b
    xs = [p[0] for p, s in b.items() if p[1] >= -1]; zs = [p[2] for p, s in b.items() if p[1] >= -1]
    ax = [p[0] for p in b]; az = [p[2] for p in b]
    return math.ceil(max(max(abs(v) for v in xs), max(abs(v) for v in zs))), math.ceil(max(max(abs(v) for v in ax), max(abs(v) for v in az)))

PLAIN = (1350, 1650, 2800, 2900)
TWI = (2066, 890, 3492, 1950)
ITEMS = [  # key, 구역, 선호 자리(없으면 None), 바이옴 선호
    ('cen_giant_bones', PLAIN, (1928, 2228), None),
    ('cen_old_stump', PLAIN, None, None),
    ('cen_great_hole', PLAIN, None, None),
    ('cen_battlefield', PLAIN, (2444, 2464), None),
    ('cen_machine', PLAIN, None, None),
    ('cen_stone_head', PLAIN, None, None),
    ('cen_catacomb', PLAIN, (2116, 2744), None),
    ('cen_flower_spring_maple', TWI, (2350, 1330), 'maple'),
    ('cen_flower_spring_amber', TWI, (3050, 1330), 'amber'),
    ('cen_flower_spring_blush', TWI, (2560, 1820), 'russet'),
]
picks = []
for key, (x0, z0, x1, z1), pref, bio in ITEMS:
    R, Rall = extent(key)
    best = None
    for cz in range(z0 + R, z1 - R, 8):
        for cx in range(x0 + R, x1 - R, 8):
            i, j = cz // S, cx // S
            da = d_art2[i, j] if bio else d_art[i, j]
            if da < max(R + (12 if bio else 20), Rall + 6) or d_road[i, j] < R + 22 or d_wet[i, j] < R + 8: continue
            if any(math.hypot(cx - p['x'], cz - p['z']) < R + p['R'] + (250 if bio else 70) for p in picks): continue
            rr = max(1, R // S)
            g = Gs[max(0, i-rr):i+rr+1, max(0, j-rr):j+rr+1]
            relief = float(np.percentile(g, 95) - np.percentile(g, 5))
            if relief > (14 if R > 60 else 10 if bio else 9): continue
            if bio and d_twi[i, j] < 70: continue
            sc = -relief * 3 - 0.02 * abs(d_road[i, j] - (R + 60))                  # 평평 + 길에서 너무 멀지 않게(들르기 좋게)
            if pref: sc -= 0.15 * math.hypot(cx - pref[0], cz - pref[1])
            if bio:
                bb = BIO[cz-R:cz+R:3, cx-R:cx+R:3].ravel(); frac = float(np.mean([BN[k] == bio for k in bb]))
                if math.hypot(cx - pref[0], cz - pref[1]) > 260: continue
                sc += 20 * frac + 0.05 * min(d_twi[i, j], 200) - 0.6 * max(0, Gs[i, j] - 105)   # 능선 위보다 숲 바닥(골짜기) 쪽
            else:
                # 가운데 들은 고르게 퍼지게: 이미 고른 자리에서 멀수록 조금 가산
                if picks: sc += 0.03 * min(math.hypot(cx - p['x'], cz - p['z']) for p in picks)
            if best is None or sc > best[0]: best = (sc, cx, cz, relief)
    if best is None:
        print(key, '자리 없음', R); continue
    sc, cx, cz, relief = best
    i, j = cz // S, cx // S; rz, rx = ri[i, j] * S, rj[i, j] * S
    ang = math.atan2(rz - cz, rx - cx)
    face = ['east', 'south', 'west', 'north'][int(round(ang / (math.pi / 2))) % 4]
    picks.append(dict(key=key, x=int(cx), z=int(cz), R=int(R), R지하=int(Rall), 땅Y=int(np.median(G[cz-R//2:cz+R//2+1, cx-R//2:cx+R//2+1])),
                      높낮이=round(relief, 1), 길까지=int(d_road[i, j]), 인공물까지=int(d_art[i, j]), 앞=face,
                      바이옴=BN[np.bincount(BIO[cz-10:cz+10, cx-10:cx+10].ravel()).argmax()], 나무비율=round(float(TR[cz-R:cz+R, cx-R:cx+R].mean()), 2)))
    print(picks[-1], flush=True)
json.dump(picks, open(WS/'Editing/15-0/가운데들_자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

# 배치 지도
from PIL import Image, ImageDraw, ImageFont
X0, Z0, X1, Z1 = 1300, 850, 3550, 2950; sc_ = 0.45
import importlib.util
sp = importlib.util.spec_from_file_location('c12', WS/'Editing/12-2/c12.py')
c12 = importlib.util.module_from_spec(sp); sp.loader.exec_module(c12)
sub = {k: d[k][Z0:Z1, X0:X1] for k in ('ground', 'top', 'fluid', 'gname', 'above', 'topname', 'biome', 'lava', 'tree', 'trunk', 'art')}
rgb = c12.surf_rgb(d['names'], sub['gname'], sub['above'], d['biomes'], sub['biome'])
h = sub['ground'].astype(float); sh = np.clip(1 + 0.06 * (np.roll(h, 1, 1) - h), 0.6, 1.3)
rgb = np.clip(rgb * sh[..., None] * (255 if rgb.max() <= 1.5 else 1), 0, 255)
im = Image.fromarray(np.asarray(rgb, np.uint8)).resize((int((X1 - X0) * sc_), int((Z1 - Z0) * sc_)))
dr = ImageDraw.Draw(im)
try: fn = ImageFont.truetype('malgun.ttf', 16)
except Exception: fn = None
rz_, rx_ = np.nonzero(road[Z0//S:Z1//S, X0//S:X1//S])
for a, b_ in zip(rz_, rx_): dr.point(((b_ * S) * sc_, (a * S) * sc_), fill=(255, 230, 120))
NM = {'cen_giant_bones': '①뼈', 'cen_old_stump': '②거목 그루터기', 'cen_battlefield': '③전장', 'cen_catacomb': '④묘지', 'cen_machine': '⑥기계',
      'cen_stone_head': '⑦석상 머리', 'cen_great_hole': '⑧큰 구멍', 'cen_flower_spring_maple': '⑤샘(단풍)', 'cen_flower_spring_amber': '⑤샘(호박)', 'cen_flower_spring_blush': '⑤샘(분홍)'}
for p in picks:
    x, z, R = (p['x'] - X0) * sc_, (p['z'] - Z0) * sc_, p['R'] * sc_
    dr.ellipse((x - R, z - R, x + R, z + R), outline=(255, 40, 40), width=3)
    dr.text((x + R + 3, z - 8), NM[p['key']] + f" ({p['x']},{p['z']})", fill=(255, 255, 255), font=fn, stroke_width=2, stroke_fill=(0, 0, 0))
dr.text((8, 8), '15-0 가운데 들 소재 7곳 + 황혼 숲 꽃봉오리 샘 3곳 (빨간 원 = 차지 범위, 노란 점 = 길·시안 길, 위 = 북)', fill=(255, 255, 255), font=fn, stroke_width=2, stroke_fill=(0, 0, 0))
(WS/'Preview/15-0').mkdir(parents=True, exist_ok=True)
im.save(WS/'Preview/15-0/가운데들_배치.png'); print('그림 저장')
