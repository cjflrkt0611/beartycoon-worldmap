"""15-0 가운데 들 소재 자리 2차(12/07 사용자 "옛 성 터 자리에 큰 구멍, 그루터기와 뼈 위치 바꿈, 기계는 맵 곳곳 9곳에 땅에 묻힌 느낌").
1차 자리(가운데들_자리.json)에서: ⑧ 큰 구멍 → 걷은 옛 성터 가운데(3230,2300) 둘레, ① 뼈 ↔ ② 그루터기 자리 맞바꿈, ⑥ 기계 1곳 → 맵 곳곳 9곳.
발자국은 설계도를 실제로 돌린 블록 열(땅 위·땅 윗면)로 잰다. 앞(입구)은 가장 가까운 길 쪽.
출력: Editing/15-0/가운데들_자리2.json, Preview/15-0/가운데들_배치2.png(가운데 들), 가운데들_기계9.png(맵 전체)"""
import json, math, sys, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[2]; RV = WS.parent/'review/claude/07-2_마을건축'
sys.path[:0] = [str(RV), str(RV.parent/'07-1_경유구조물')]
import central
d = np.load(WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
G = d['ground'].astype(int); F = d['fluid'].astype(int); A = d['art'].copy(); BIO = d['biome']; BN = [str(b) for b in d['biomes']]
NM_ = [str(x) for x in d['names']]
A[2133:2455, 3081:3380] = False; A[533:663, 4320:4532] = False                    # 걷은 두 성
soft = np.array([x.endswith(('_leaves', '_fence', '_log', '_wood')) for x in NM_])
A = A & ~soft[d['topname']]
WET = F > G
LAVA = d['lava'] if 'lava' in d.files else np.zeros_like(WET)
S = 4; n = 6000 // S
red = lambda M: M[:n*S, :n*S].reshape(n, S, n, S).any((1, 3))
art = red(A); wet = WET[:n*S, :n*S].reshape(n, S, n, S).mean((1, 3)) > 0.05; lava = red(LAVA.astype(bool))
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8')); road = np.zeros((n, n), bool)
for r in J['노선']:
    for x, z in r['점']: road[z//S, x//S] = True
o = np.load(WS/'Editing/15-0/길/노선.npz'); K = int(o['K']); oo = o['origin']; zi, xi = np.nonzero(o['OLD']); road[(zi*K+oo[1])//S, (xi*K+oo[0])//S] = True
d_art = nd.distance_transform_edt(~art) * S; d_road = nd.distance_transform_edt(~road) * S; d_wet = nd.distance_transform_edt(~(wet | lava)) * S
ri, rj = nd.distance_transform_edt(~road, return_distances=False, return_indices=True)
Gs = G[:n*S:S, :n*S:S]

def foot_of(key):
    for k, t, f in central.DESIGNS:
        if k == key: b = f().b
    cols = {(p[0], p[2]) for p, s in b.items() if p[1] >= -1 and not s.startswith(('air', 'cave_air'))}
    deep = {(p[0], p[2]) for p, s in b.items()}
    return np.array(sorted(cols)), np.array(sorted(deep))
def rot(x, z, R): return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def face_R(cx, cz):
    i, j = cz // S, cx // S; vz, vx = ri[i, j] * S - cz, rj[i, j] * S - cx
    return (0 if vz > 0 else 2) if abs(vz) >= abs(vx) else (3 if vx > 0 else 1)      # 설계도 앞(+Z)이 길 쪽을 보게 R(시계 90°×R)
def check(key, cx, cz, R, buf_art=20, buf_road=18):
    fc, fd = FOOT[key]
    pts = np.array([rot(x, z, R) for x, z in fc]) + (cx, cz); dps = np.array([rot(x, z, R) for x, z in fd]) + (cx, cz)
    if pts[:, 0].min() < 40 or pts[:, 1].min() < 40 or pts[:, 0].max() > 5960 or pts[:, 1].max() > 5960: return None
    ii, jj = pts[:, 1] // S, pts[:, 0] // S; di, dj = dps[:, 1] // S, dps[:, 0] // S
    if d_art[ii, jj].min() < buf_art or d_road[ii, jj].min() < buf_road or d_wet[ii, jj].min() < 6 or art[di, dj].any(): return None
    g = G[pts[:, 1], pts[:, 0]]
    return dict(relief=float(np.percentile(g, 95) - np.percentile(g, 5)), y=int(np.median(g)), 길까지=int(d_road[ii, jj].min()), 인공물까지=int(d_art[ii, jj].min()))
KEYS = ['cen_giant_bones', 'cen_old_stump', 'cen_great_hole', 'cen_battlefield', 'cen_catacomb', 'cen_stone_head', 'cen_machine',
        'cen_flower_spring_maple', 'cen_flower_spring_amber', 'cen_flower_spring_blush']
FOOT = {k: foot_of(k) for k in KEYS}
P1 = {p['key']: p for p in json.load(open(WS/'Editing/15-0/가운데들_자리.json', encoding='utf8'))}
TARGET = {'cen_giant_bones': (P1['cen_old_stump']['x'], P1['cen_old_stump']['z']), 'cen_old_stump': (P1['cen_giant_bones']['x'], P1['cen_giant_bones']['z']),
          'cen_great_hole': (3230, 2300)}
picks = []
def search(key, tx, tz, rad, maxrel, buf_art=20, buf_road=18):
    best = None
    for oz in range(-rad, rad + 1, 8):
        for ox in range(-rad, rad + 1, 8):
            cx, cz = tx + ox, tz + oz
            if any(math.hypot(cx - p['x'], cz - p['z']) < 60 + p['반지름'] for p in picks): continue
            R = face_R(cx, cz)
            for RR in (R, (R + 1) % 4, (R + 3) % 4) if key == 'cen_giant_bones' else (R,):
                c = check(key, cx, cz, RR, buf_art, buf_road)
                if not c or c['relief'] > maxrel: continue
                sc = -3 * c['relief'] - 0.08 * math.hypot(ox, oz) - (0 if RR == R else 6)
                if not best or sc > best[0]: best = (sc, cx, cz, RR, c)
    return best
for key in KEYS:
    if key == 'cen_machine': continue
    if key in TARGET: tx, tz = TARGET[key]
    else: tx, tz = P1[key]['x'], P1[key]['z']
    best = search(key, tx, tz, 120 if key in TARGET else 24, 14 if key in ('cen_giant_bones', 'cen_old_stump', 'cen_great_hole') else 10,
                  buf_art=12 if 'spring' in key else 20, buf_road=12 if 'spring' in key else 18)
    if not best: print(key, '자리 없음'); continue
    sc, cx, cz, R, c = best
    rad = int(np.abs(FOOT[key][0]).max())
    picks.append(dict(key=key, x=cx, z=cz, R=R, 땅Y=c['y'], 높낮이=round(c['relief'], 1), 길까지=c['길까지'], 인공물까지=c['인공물까지'], 반지름=rad, 묻힘=0,
                      바이옴=BN[np.bincount(BIO[cz-8:cz+8, cx-8:cx+8].ravel()).argmax()], 옮김=[cx - tx, cz - tz]))
    print(picks[-1], flush=True)
# 기계 9곳: 맵 전체에서 서로 600칸↑, 다른 자리·인공물에서 멀고, 평평하고, 마른 땅. 바다·강·용암·높은 눈 산 뺌
BADB = {'ocean', 'deep_ocean', 'cold_ocean', 'lukewarm_ocean', 'warm_ocean', 'frozen_ocean', 'deep_cold_ocean', 'deep_lukewarm_ocean', 'deep_frozen_ocean', 'river', 'frozen_river',
        'beach', 'snowy_beach', 'stony_shore', 'basalt_deltas'}
cand = []
for cz in range(350, 5650, 24):
    for cx in range(350, 5650, 24):
        i, j = cz // S, cx // S
        if d_art[i, j] < 90 or d_road[i, j] < 40 or d_wet[i, j] < 40 or BN[BIO[cz, cx]] in BADB: continue
        g = Gs[i-7:i+8, j-7:j+8]
        if g.max() - g.min() > 6 or Gs[i, j] > 150 or Gs[i, j] < 62: continue
        cand.append((cx, cz, float(g.max() - g.min()), d_road[i, j]))
print('기계 후보', len(cand), flush=True)
mach = []
rng = np.random.default_rng(1506)
others = [(p['x'], p['z']) for p in picks]
for k in range(9):
    best = None
    for (cx, cz, rel, dr) in cand:
        dmin = min([math.hypot(cx - x, cz - z) for x, z in mach + others] or [9999])
        if dmin < 450: continue
        sc = min(dmin, 1400) - 25 * rel - 0.3 * max(0, dr - 150)                   # 고르게 퍼짐 + 평평 + 길에서 너무 멀지 않게(들르기)
        if not best or sc > best[0]: best = (sc, cx, cz)
    if not best: break
    _, cx, cz = best
    R = int(rng.integers(0, 4))
    c = check('cen_machine', cx, cz, R, 30, 25)
    if not c: R = face_R(cx, cz); c = check('cen_machine', cx, cz, R, 30, 25)
    if not c: cand = [q for q in cand if (q[0], q[1]) != (cx, cz)]; continue
    mach.append((cx, cz))
    picks.append(dict(key='cen_machine', x=cx, z=cz, R=R, 땅Y=c['y'], 높낮이=round(c['relief'], 1), 길까지=c['길까지'], 인공물까지=c['인공물까지'], 반지름=24,
                      묻힘=int(rng.integers(4, 7)), 바이옴=BN[BIO[cz, cx]], 번호=len(mach)))
    print(picks[-1], flush=True)
json.dump(picks, open(WS/'Editing/15-0/가운데들_자리2.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

# ---- 그림
from PIL import Image, ImageDraw, ImageFont
sp = importlib.util.spec_from_file_location('c12', WS/'Editing/12-2/c12.py'); c12 = importlib.util.module_from_spec(sp); sp.loader.exec_module(c12)
try: fn = ImageFont.truetype('malgun.ttf', 16); fnb = ImageFont.truetype('malgunbd.ttf', 22)
except Exception: fn = fnb = None
NMK = {'cen_giant_bones': '①뼈', 'cen_old_stump': '②거목 그루터기', 'cen_battlefield': '③무너진 성문', 'cen_catacomb': '④팔각 영묘', 'cen_machine': '⑥기계',
       'cen_stone_head': '⑦왕의 거상', 'cen_great_hole': '⑧큰 구멍', 'cen_flower_spring_maple': '⑤샘(단풍)', 'cen_flower_spring_amber': '⑤샘(호박)', 'cen_flower_spring_blush': '⑤샘(분홍)'}
def mapimg(X0, Z0, X1, Z1, sc_, step, path, title, only=None):
    sub = {k: d[k][Z0:Z1:step, X0:X1:step] for k in ('ground', 'gname', 'above', 'biome')}
    rgb = c12.surf_rgb(d['names'], sub['gname'], sub['above'], d['biomes'], sub['biome'])
    h = sub['ground'].astype(float); sh = np.clip(1 + 0.06 * (np.roll(h, 1, 1) - h) * step, 0.6, 1.3)
    wat = WET[Z0:Z1:step, X0:X1:step]
    rgb = np.clip(rgb * sh[..., None] * (255 if rgb.max() <= 1.5 else 1), 0, 255); rgb[wat] = rgb[wat] * 0.4 + np.array([40, 90, 200]) * 0.6
    im = Image.fromarray(rgb.astype(np.uint8)); im = im.resize((int(im.width * sc_), int(im.height * sc_))); dr = ImageDraw.Draw(im); k_ = sc_ / step
    for p in picks:
        if only and p['key'] not in only: continue
        x, z, r = (p['x'] - X0) * k_, (p['z'] - Z0) * k_, max(5, p['반지름'] * k_)
        dr.ellipse((x - r, z - r, x + r, z + r), outline=(255, 40, 40), width=3)
        lab = NMK[p['key']] + (f" {p['번호']}" if p.get('번호') else '') + f" ({p['x']},{p['z']})"
        tw = dr.textlength(lab, font=fn) if fn else len(lab) * 8
        tx = x + r + 3 if x + r + 3 + tw < im.width - 4 else x - r - 3 - tw
        dr.text((tx, z - 9), lab, fill=(255, 255, 255), font=fn, stroke_width=2, stroke_fill=(0, 0, 0))
    dr.text((8, 8), title, fill=(255, 255, 255), font=fnb, stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(path)
(WS/'Preview/15-0').mkdir(parents=True, exist_ok=True)
mapimg(1300, 850, 3550, 2950, 0.45, 1, WS/'Preview/15-0/가운데들_배치2.png', '15-0 가운데 들 2차 자리 (빨간 원 = 차지 범위, 위 = 북)')
mapimg(0, 0, 6000, 6000, 1.0, 6, WS/'Preview/15-0/가운데들_기계9.png', '15-0 잠든 고대 기계 9곳 + 가운데 들 (맵 전체, 위 = 북)')
print('그림 저장')
