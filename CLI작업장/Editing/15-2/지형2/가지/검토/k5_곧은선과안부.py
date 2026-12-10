"""3판 독립 검토 5: (1) 품질 규칙 B1 잣대(곧은 16칸 ±0.5, 32칸 ±1)로 바뀐 곳 테두리·올림 등고·새 지면 등고의 곧은 선 찾기
(2) 가지 혹(국소 최고)과 테 마루 사이 안부 높이 = 절벽과 만나는 곳의 홈 깊이."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\검토')
s = np.load(OUT/'사본_설계.npz'); BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(int); NEW = s['NEW'].astype(int)
lines = json.load(open(OUT/'사본_디버그_줄.json')); near_sp = np.load(OUT/'k1_표.npz')['near_sp']
SZ, SX = G.shape; D = NEW-G; CHG = D != 0
def trace(b):
    b = np.pad(b, 1); seen = np.zeros_like(b); out = []
    nb = [(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]
    for z0, x0 in zip(*np.nonzero(b)):
        if seen[z0, x0]: continue
        path = [(z0, x0)]; seen[z0, x0] = True; cz, cx = z0, x0
        while True:
            for dz, dx in nb:
                nz, nx = cz+dz, cx+dx
                if b[nz, nx] and not seen[nz, nx]: seen[nz, nx] = True; path.append((nz, nx)); cz, cx = nz, nx; break
            else: break
        if len(path) >= 16: out.append(np.array(path, float)-1)
    return out
def runs(paths, Lc, tol):
    hits = []
    for p in paths:
        for i in range(0, len(p), 3):
            for j in range(i+Lc, min(i+3*Lc, len(p))):     # 길이(곧은 거리) Lc 이상이 되는 첫 끝점
                v = p[j]-p[i]; L = np.hypot(*v)
                if L >= Lc: break
            else: continue
            q = p[i:j+1]-p[i]; dist = np.abs(q[:, 0]*v[1]-q[:, 1]*v[0])/L
            if dist.max() <= tol: hits.append((int(BX0+(p[i][1]+p[j][1])/2), int(BZ0+(p[i][0]+p[j][0])/2), int(L), int(np.degrees(np.arctan2(v[0], v[1])) % 180)))
    return hits
def uniq(h, r=14):
    u = []
    for a in h:
        if all(abs(a[0]-b[0])+abs(a[1]-b[1]) > r for b in u): u.append(a)
    return u
inner = nd.binary_erosion(CHG, iterations=2)
res = {'기준': '곧은 거리 16칸 안에서 벗어남 ≤0.5칸, 또는 32칸 안에서 ≤1칸이면 곧은 선(QUALITY_BAR B1)'}
# (a) 바뀐 곳 테두리(올림 ≥1)
b = (D >= 1) & ~nd.binary_erosion(D >= 1)
P = trace(b); h16, h32 = runs(P, 16, 0.5), runs(P, 32, 1.0)
res['a_바뀐곳테두리'] = dict(곧은16=len(uniq(h16)), 곧은32=len(uniq(h32)), 자리32=uniq(h32)[:15], 자리16=uniq(h16)[:15])
# (b) 새 지면 등고(4칸마다), 바뀐 곳 안쪽만 / 같은 자리 원래 지면 등고
def iso(H, m):
    hits16 = []; hits32 = []
    for L in range(70, 214, 4):
        bb = (H >= L) & ~nd.binary_erosion(H >= L) & m
        P = trace(bb); hits16 += runs(P, 16, 0.5); hits32 += runs(P, 32, 1.0)
    return uniq(hits16), uniq(hits32)
n16, n32 = iso(NEW, inner); o16, o32 = iso(G, inner)
res['b_등고4칸_바뀐곳안'] = dict(새_곧은16=len(n16), 새_곧은32=len(n32), 원래_곧은16=len(o16), 원래_곧은32=len(o32), 새자리32=n32[:20])
gv = {}
for a in [l['a0'] for l in lines]:
    gv[str(a)] = dict(곧은16=int(sum(near_sp[h[1]-BZ0, h[0]-BX0] == a for h in n16)), 곧은32=int(sum(near_sp[h[1]-BZ0, h[0]-BX0] == a for h in n32)))
res['b_가지별'] = gv
# (2) 혹-마루 안부: 가지 안 국소 최고(41칸 창)마다, 마루(등줄기 시작점)와 이어지는 가장 높은 수위
def saddle(H, p, q):
    hi, lo = int(min(H[p], H[q])), int(H.min())
    for L in range(hi, lo-1, -1):
        lb, _ = nd.label(H >= L)
        if lb[p] and lb[p] == lb[q]: return L
    return lo
Dl = nd.gaussian_filter(D.astype(float), 2); mx = (nd.maximum_filter(NEW, 41) == NEW) & CHG & (Dl >= 15)
lb, k = nd.label(mx); cm = nd.center_of_mass(mx, lb, range(1, k+1)); sad = []
for c in cm:
    zi, xi = int(c[0]), int(c[1]); a = int(near_sp[zi, xi]); ln = [l for l in lines if l['a0'] == a][0]; sp = ln['b'][0][0]
    q = (int(round(sp[1]))-BZ0, int(round(sp[0]))-BX0)
    # 창 안에서만 계산
    z0, z1 = max(min(zi, q[0])-120, 0), min(max(zi, q[0])+120, SZ); x0, x1 = max(min(xi, q[1])-120, 0), min(max(xi, q[1])+120, SX)
    Hw = NEW[z0:z1, x0:x1]; L = saddle(Hw, (zi-z0, xi-x0), (q[0]-z0, q[1]-x0))
    sad.append(dict(가지=a, 혹x=int(BX0+xi), 혹z=int(BZ0+zi), 혹Y=int(NEW[zi, xi]), 마루Y=int(NEW[q]), 안부Y=int(L), 혹에서안부까지_내려감=int(NEW[zi, xi]-L)))
res['2_혹과마루사이_안부'] = sorted(sad, key=lambda t: -t['혹에서안부까지_내려감'])
json.dump(res, open(OUT/'k5_곧은선과안부.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
