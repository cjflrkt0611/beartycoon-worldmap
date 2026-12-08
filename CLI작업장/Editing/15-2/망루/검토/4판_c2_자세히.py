"""검토 2: c1 에서 걸린 항목 자세히(세계 쓰기 0). c1 이 남긴 후세계.npz 를 쓴다.
python -I -X utf8 c2_자세히.py"""
import sys, json, math, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent/'4판'; SRC = OUT.parent.parent
CX, CZ = 1962, 2172
d = np.load(OUT/'후세계.npz'); B = d['B']; X0, Y0, Z0 = d['origin'].tolist()
ALL = json.load(open(OUT/'후세계_키.json', encoding='utf8'))
def nm(s): return s.split('[')[0].replace('minecraft:', '')
N = [nm(s) for s in ALL]
PL = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet', 'snow', 'ladder', 'lantern'}
SOL = np.array([not (n.endswith('air') or n in PL or 'tulip' in n) for n in N])
def st(x, y, z): return ALL[B[y-Y0, z-Z0, x-X0]]
def topY(x, z):
    col = SOL[B[:, z-Z0, x-X0]]; return int(np.nonzero(col)[0].max())+Y0
D = np.load(SRC/'설계.npz'); P = {tuple(p): s for p, s in zip(D['pos'].tolist(), D['st'].tolist())}
A0 = H.read_crop(X0, Z0, X0+B.shape[2]-1, Z0+B.shape[1]-1, Y0, Y0+B.shape[0]-1); K0 = list(H.keys())
SOL0 = np.array([not (nm(k).endswith('air') or nm(k) in PL or 'tulip' in k) for k in K0])
def top0(x, z):
    col = SOL0[A0[:, z-Z0, x-X0]]; return int(np.nonzero(col)[0].max())+Y0
R = {}
# 1) 벽 속 공기(반지름 7.9 이하 벽 열만, 꼭대기 아래)
def interior(dx, dz): return abs(dx) <= 5 and abs(dz) <= 5 and not (abs(dx) == 5 and abs(dz) == 5)
holes = []
for dx in range(-8, 9):
    for dz in range(-8, 9):
        r = math.hypot(dx, dz)
        if interior(dx, dz) or r > 7.9: continue
        x, z = CX+dx, CZ+dz
        ys = [y for y in range(136, 181) if SOL[B[y-Y0, z-Z0, x-X0]]]
        top = max(ys)
        for y in range(137, top):
            if not SOL[B[y-Y0, z-Z0, x-X0]]: holes.append((x, y, z, dx, dz))
door = [h for h in holes if abs(h[3]) <= 1 and h[4] >= 6 and h[1] <= 139]
rest = [h for h in holes if h not in door]
# 틈(설계 SLITS: 축 방향 k=6..8, FL+2,+3)
FL = {1: 136, 2: 145, 3: 154, 4: 163}
slit_y = {FL[n]+2 for n in FL} | {FL[n]+3 for n in FL}
slit = [h for h in rest if (h[3] == 0 or h[4] == 0) and h[1] in slit_y]
other = [h for h in rest if h not in slit]
R['벽속공기_r7.9이하'] = dict(전체=len(holes), 문=len(door), 틈=len(slit), 그밖=len(other), 그밖_예=[h[:3] for h in other[:15]])
# 2) 탑 둘레 새 단차(반지름 9.5–20)
pairs = []
for dx in range(-21, 22):
    for dz in range(-21, 22):
        r = math.hypot(dx, dz)
        if not (9.5 <= r <= 20): continue
        x, z = CX+dx, CZ+dz; t = topY(x, z); t0 = top0(x, z)
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            u = topY(x+a, z+b); u0 = top0(x+a, z+b)
            if t-u >= 2 and (t-u) > (t0-u0): pairs.append((x, z, x+a, z+b, t, u, t0-u0, round(r, 1), round((math.degrees(math.atan2(dz, dx))+360) % 360)))
R['새단차'] = dict(쌍=len(pairs), 높이차=dict(collections.Counter(p[4]-p[5] for p in pairs)),
                 반지름=dict(collections.Counter(int(p[7]) for p in pairs)), 각도범위=[min(p[8] for p in pairs), max(p[8] for p in pairs)] if pairs else None,
                 각도30도묶음=dict(collections.Counter(p[8]//30*30 for p in pairs)),
                 윗칸블록=dict(collections.Counter(nm(st(p[0], p[4], p[1])) for p in pairs)),
                 예=[(p[0], p[4]+1, p[1], f'{p[4]}→{p[5]} r{p[7]} {p[8]}도') for p in sorted(pairs, key=lambda q: -(q[4]-q[5]))[:12]])
# 비탈(skirt) 가장자리 높이차 그림용 저장
json.dump(pairs, open(OUT/'새단차.json', 'w'), default=int)
# 3) 1칸 돌출 열(탑 밖)
bumps = []
cols = {(x, z) for (x, y, z), s in P.items() if not nm(s).endswith('air')}
for (x, z) in cols:
    if math.hypot(x-CX, z-CZ) <= 9.3: continue
    t = topY(x, z); nb = [topY(x+a, z+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if all(t-v >= 1 for v in nb): bumps.append((x, t, z, nm(st(x, t, z)), nm(st(x, t-1, z)), round(math.hypot(x-CX, z-CZ))))
R['1칸돌출'] = bumps
# 4) 벽 재질 덩어리 크기(같은 재질 6이웃 덩어리, 벽 칸만)
wall = {}
for dx in range(-9, 10):
    for dz in range(-9, 10):
        if interior(dx, dz) or math.hypot(dx, dz) > 8.7: continue
        for y in range(136, 181):
            n = nm(st(CX+dx, y, CZ+dz))
            if n in ('stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone', 'tuff_bricks', 'mossy_cobblestone'):
                wall[(CX+dx, y, CZ+dz)] = n
def comps(cells):
    seen = set(); out = []
    for c in cells:
        if c in seen: continue
        q = [c]; seen.add(c); k = 0
        while q:
            a = q.pop(); k += 1
            for dd in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                b = (a[0]+dd[0], a[1]+dd[1], a[2]+dd[2])
                if b in cells and b not in seen: seen.add(b); q.append(b)
        out.append(k)
    return out
mat = {}
for m in set(wall.values()):
    cs = comps({k for k, v in wall.items() if v == m})
    mat[m] = dict(칸=sum(cs), 덩어리=len(cs), 한칸짜리=sum(1 for c in cs if c == 1), 두칸이하_칸비율=round(sum(c for c in cs if c <= 2)/sum(cs), 2), 가장큰=max(cs))
R['벽재질_덩어리'] = mat
# 겉면만(바깥 공기와 닿는 벽 칸)에서 재질별 한칸짜리
surf = {k: v for k, v in wall.items() if any(not SOL[B[k[1]-Y0, k[2]+b-Z0, k[0]+a-X0]] and math.hypot(k[0]+a-CX, k[2]+b-CZ) > math.hypot(k[0]-CX, k[2]-CZ) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
smat = {}
for m in set(surf.values()):
    cs = comps({k for k, v in surf.items() if v == m}); smat[m] = dict(칸=sum(cs), 한칸짜리=sum(1 for c in cs if c == 1), 두칸이하_칸비율=round(sum(c for c in cs if c <= 2)/sum(cs), 2))
R['겉면재질_덩어리'] = smat
# 5) 비탈 윗면 재질(잔디 vs 이끼 조약돌) 반점
sk = {}
for (x, y, z), s in P.items():
    r = math.hypot(x-CX, z-CZ)
    if 9.2 < r <= 15 and topY(x, z) == y: sk[(x, z)] = nm(s)
mc = {(x, 0, z) for (x, z), v in sk.items() if v == 'mossy_cobblestone'}
cs = comps(mc)
R['비탈윗면'] = dict(열=len(sk), 종류=dict(collections.Counter(sk.values())), 이끼조약돌_덩어리=len(cs), 한칸짜리=sum(1 for c in cs if c == 1), 크기=sorted(cs, reverse=True)[:10])
# 6) 로비 광장 분수 최고 Y(정본)
FA = H.read_crop(3083, 3185, 3151, 3253, 150, 260); FK = list(H.keys())
fs = np.array([not nm(k).endswith('air') for k in FK])[FA]
ys = np.nonzero(fs.any((1, 2)))[0]
R['로비분수_최고Y'] = int(ys.max())+150
gy = []
for (x, z) in ((3083, 3185), (3151, 3253), (3083, 3253), (3151, 3185)):
    col = fs[:, z-3185, x-3083]; gy.append(int(np.nonzero(col)[0].max())+150 if col.any() else None)
R['로비분수_상자모서리땅'] = gy
# 7) 망루 자리 땅·높이(언덕 둘레 땅 대비)
ring = [top0(int(CX+40*math.cos(math.radians(a))), int(CZ+40*math.sin(math.radians(a)))) for a in range(0, 360, 15)]
R['둘레40칸_땅Y'] = dict(최소=min(ring), 최대=max(ring), 평균=round(sum(ring)/len(ring), 1))
json.dump(R, open(OUT/'검사_검토2.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(R, ensure_ascii=False, default=str))
