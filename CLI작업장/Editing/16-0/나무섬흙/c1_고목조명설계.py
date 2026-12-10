"""16-0 나무섬흙 1: 엘프 고목에 조명 나무(t289–t298)와 같은 꼴의 '빛 줄기'를 고목 크기로 키워 덧붙이는 칸 설계(세계 쓰기 0).
조명 꼴(도감 판독): 발광석 줄(1–2칸 굵기)이 원목 겉을 비스듬히 타고 오르고, 둘레를 색유리가 감싼다(원목 칸을 유리로 바꾸고 바깥 공기 1칸에 덧붙임),
줄 끝에서 유리 가는 줄기가 가지·줄기 겉을 따라 2–6칸 흘러내린다. 고목용: 줄 길이 10–34칸·굵기 1–3칸(가운데 굵고 끝 가늘게), 20줄(뿌리 5·줄기 6·갈래 4·가지 밑 5).
바꾸는 칸은 고목 원목(겉)과 바깥 공기뿐. 건물 상자·인공 블록·흙길 4칸 안, 다른 나무·기존 조명 3칸 안은 건드리지 않는다.
python -I -X utf8 c1_고목조명설계.py → 고목조명_칸.json, c1_전후겉.npz, c1_수치.json"""
import sys, json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
rng = np.random.default_rng(1611)
V, (X0, Z0) = L.read_box(700, 2560, 1300, 3100)
d = np.load(HERE/'a3_고목.npz'); assert tuple(d['origin']) == (X0, Z0); M = d['M'].astype(bool); assert M.shape == V.shape
NY, SZ, SX = V.shape
AIRL = L.lut(lambda i, n: n in ('air', 'cave_air'))
OPEN = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine') or n.endswith('_leaves'))
WOOD = L.lut(lambda i, n: n.endswith('_log') or n.endswith('_wood'))
LITE = L.lut(lambda i, n: n == 'glowstone' or n.endswith('stained_glass') or n == 'glass')
PATHL = L.lut(lambda i, n: n == 'dirt_path')
GROUND = L.lut(lambda i, n: n in ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'gravel', 'moss_block', 'mud', 'dirt_path', 'tuff', 'cobblestone', 'mossy_cobblestone'))
A = np.load(HERE/'a5_인공.npz')['A']
air = AIRL[V]
# 바깥 공기: 상자 맨 위층과 이어진 공기(잎·풀은 통과)
op = OPEN[V]
lab, n = nd.label(op)
top_ids = np.unique(lab[-1][lab[-1] > 0]); OUT = np.isin(lab, top_ids) & air; del lab
print('바깥 공기 칸', int(OUT.sum()))
s6 = nd.generate_binary_structure(3, 1)
def nb_any(B):
    R = np.zeros_like(B)
    R[1:] |= B[:-1]; R[:-1] |= B[1:]; R[:, 1:] |= B[:, :-1]; R[:, :-1] |= B[:, 1:]; R[:, :, 1:] |= B[:, :, :-1]; R[:, :, :-1] |= B[:, :, 1:]
    return R
S = M & nb_any(OUT)                      # 고목 겉 원목
# 금지: 건물 상자·인공 블록·흙길 둘레, 다른 나무 원목·기존 조명 둘레
FORB = nd.binary_dilation(A, iterations=4)
bx = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
for e in bx:
    x0, z0, x1, z1, y0, y1 = e['box']
    a0, a1 = max(x0-4-X0, 0), min(x1+5-X0, SX); b0, b1 = max(z0-4-Z0, 0), min(z1+5-Z0, SZ)
    if a0 < a1 and b0 < b1: FORB[max(y0-4+64, 0):min(y1+5+64, NY), b0:b1, a0:a1] = True
PATH = PATHL[V]
PATHZONE = np.zeros_like(FORB)
yy_, zz_, xx_ = np.nonzero(PATH)
for k in range(len(yy_)):
    PATHZONE[yy_[k]:min(yy_[k]+5, NY), max(zz_[k]-3, 0):zz_[k]+4, max(xx_[k]-3, 0):xx_[k]+4] = True
FORB |= PATHZONE
OTHERW = WOOD[V] & ~M
FORB |= nd.binary_dilation(OTHERW | LITE[V], iterations=3)
print('금지 칸', int(FORB.sum()))
# 줄기 축(층마다 원목 무게중심, Y86–165)
axis = {}
for y in range(86+64, 166+64):
    z_, x_ = np.nonzero(M[y])
    if len(z_): axis[y] = (x_.mean(), z_.mean())
AX = np.mean([v for v in axis.values()], axis=0)
print('줄기 축(상자 좌표)', AX, '세계', AX[0]+X0, AX[1]+Z0)
sy, sz_, sx = np.nonzero(S)
SP = set(zip(sy.tolist(), sz_.tolist(), sx.tolist()))
rad = np.hypot(sx-AX[0], sz_-AX[1]); ang = np.degrees(np.arctan2(sz_-AX[1], sx-AX[0])) % 360
ground_below = np.zeros(len(sy), bool)
for k in range(1, 4):
    ok = sy-k >= 0; ground_below[ok] |= GROUND[V[sy[ok]-k, sz_[ok], sx[ok]]]
under = np.zeros(len(sy), bool); ok = sy-1 >= 0; under[ok] = OUT[sy[ok]-1, sz_[ok], sx[ok]]
upfree = np.zeros(len(sy), bool); ok = sy+1 < NY; upfree[ok] = OUT[sy[ok]+1, sz_[ok], sx[ok]]
forb_s = FORB[sy, sz_, sx]
Y = sy-64
CATS = {
    '뿌리': ((Y >= 66) & (Y <= 84) & (rad > 26) & (rad < 80) & ~forb_s, 5, (8, 14), (0.55, 0.85)),
    '줄기': ((Y >= 92) & (Y <= 150) & (rad > 15) & ~forb_s, 6, (22, 34), (0.80, 0.55)),
    '갈래': ((Y >= 160) & (Y <= 192) & (rad > 18) & (rad < 60) & upfree & ~forb_s, 4, (12, 20), (0.60, 0.80)),
    '가지밑': ((Y >= 182) & (Y <= 236) & (rad > 45) & (rad < 160) & under & ~forb_s, 5, (14, 24), (0.25, 0.97)),
}
def outward(p):
    y, z, x = p; v = np.array([0.0, z-AX[1], x-AX[0]]); n = np.linalg.norm(v); return v/n if n else np.array([0, 0, 1.0])
EXPO = {}
def exposed(p):
    """줄기 축에서 바깥으로 수평 광선을 쏴 45칸 안에 고목 원목이 다시 나오면 안쪽(밑동 속 방·틈)으로 본다."""
    if p in EXPO: return EXPO[p]
    u = np.array([p[1]-AX[1], p[2]-AX[0]], float); n_ = np.linalg.norm(u); ok = True
    if n_ > 0:
        u /= n_
        for k in range(2, 46):
            z_, x_ = int(round(p[1]+u[0]*k)), int(round(p[2]+u[1]*k))
            if not (0 <= z_ < SZ and 0 <= x_ < SX): break
            if M[p[0], z_, x_]: ok = False; break
    EXPO[p] = ok; return ok
def walk(seed, dirv, length, used, need_expo=False):
    """겉 원목을 따라 dirv 쪽으로 걷는다(26방 이웃 중 겉 원목, 금지 아님)."""
    path = [seed]; cur = seed; seen = {seed}
    for _ in range(length*3):
        best = None; bs = -9
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if not (dy or dz or dx): continue
                    q = (cur[0]+dy, cur[1]+dz, cur[2]+dx)
                    if q in seen or q not in SP or FORB[q] or q in used: continue
                    if need_expo and not exposed(q): continue
                    st = np.array([dy, dz, dx], float); st /= np.linalg.norm(st)
                    sc = float(st @ dirv)+rng.normal(0, 0.18)
                    if sc > bs: bs = sc; best = q
        if best is None or bs < -0.2: break
        path.append(best); seen.add(best); cur = best
        dirv = dirv*0.9+np.array([0, rng.normal(0, 0.12), rng.normal(0, 0.12)]); dirv /= np.linalg.norm(dirv)
        if len(path) >= length: break
    return path
veins = []; used = set(); chosen_pts = []
for cat, (mask, cnt, (lmin, lmax), (upw, _)) in CATS.items():
    idx = np.nonzero(mask)[0]
    if not len(idx): print(cat, '후보 없음'); continue
    # 각도를 고르게 쓰지 않도록: 무작위 후보에서 서로 40칸↑ 떨어지게 고름(같은 간격 금지)
    picks = []
    for k in rng.permutation(idx):
        p = (int(sy[k]), int(sz_[k]), int(sx[k]))
        if any(abs(p[0]-q[0])+abs(p[1]-q[1])+abs(p[2]-q[2]) < 40 for q in chosen_pts): continue
        ne = cat != '가지밑'
        if ne and not exposed(p): continue
        L_ = int(rng.integers(lmin, lmax+1))
        if cat == '가지밑':
            # 가지 긴 축(바깥쪽)을 따라
            o = outward(p); dv = np.array([-0.15, o[1], o[2]])
        elif cat == '갈래':
            o = outward(p); dv = np.array([0.75, o[1]*0.6, o[2]*0.6])
        else:
            o = outward(p); side = np.array([0, -o[2], o[1]])*rng.choice([-1, 1])
            dv = np.array([upw, 0, 0])+side*(1-upw)*1.4
        dv = dv/np.linalg.norm(dv)
        path = walk(p, dv, L_, used, need_expo=ne)
        if len(path) < lmin*0.7: continue
        picks.append(path); chosen_pts.append(p)
        for q in path: used.add(q)
        if len(picks) >= cnt: break
    for pth in picks: veins.append((cat, pth))
    print(cat, '줄', len(picks), [len(p) for p in picks])
# 칸 만들기
G = io.REG.get('minecraft:glowstone'); GL = io.REG.get('minecraft:cyan_stained_glass')
NEW = {}
def setc(p, b):
    if FORB[p]: return False
    cur = V[p]
    if b == G:
        if not (M[p] or air[p] and OUT[p]): return False
    else:
        if p in NEW and NEW[p] == G: return False
        if not ((M[p] and S[p]) or (air[p] and OUT[p])): return False
        # 공기 칸 유리는 땅 바로 위(밟는 칸)에는 두지 않음
        if air[p] and p[0] > 0 and GROUND[V[p[0]-1, p[1], p[2]]]: return False
    NEW[p] = b; return True
glow_pts = []
for cat, pth in veins:
    n_ = len(pth)
    for i, p in enumerate(pth):
        t = i/(n_-1) if n_ > 1 else 0.5
        w = 1+int(round(2*math.sin(math.pi*t)**1.5 if cat != '뿌리' else 1*math.sin(math.pi*t)))   # 굵기 1–3, 가운데 굵게
        # 발광석: 겉 칸 + 안쪽(원목) 한 칸 → 굵기 w 만큼 옆 겉 칸
        if setc(p, G): glow_pts.append(p)
        o = outward(p)
        inner = (p[0], int(round(p[1]-o[1])), int(round(p[2]-o[2])))
        if w >= 2 and M[inner] and setc(inner, G): glow_pts.append(inner)
        if w >= 3 and i % 2 == 0:            # 가장 굵은 곳만 한 칸 더(위·아래 번갈아)
            dy = 1 if i % 4 == 0 else -1
            q = (p[0]+dy, p[1], p[2])
            if q in SP and setc(q, G): glow_pts.append(q)
# 유리 감싸기: 발광석 6방 이웃(겉 원목·바깥 공기) + 모서리 이웃 일부
gp = list(NEW.keys())
for p in gp:
    if NEW[p] != G: continue
    for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        q = (p[0]+dy, p[1]+dz, p[2]+dx)
        if 0 <= q[0] < NY and 0 <= q[1] < SZ and 0 <= q[2] < SX and q not in NEW: setc(q, GL)
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dy)+abs(dz)+abs(dx) != 2 or rng.random() > 0.35: continue
                q = (p[0]+dy, p[1]+dz, p[2]+dx)
                if not (0 <= q[0] < NY and 0 <= q[1] < SZ and 0 <= q[2] < SX) or q in NEW: continue
                # 면으로 붙는 이웃(원목·유리·발광석)이 있어야 함
                if any((q[0]+a, q[1]+b, q[2]+c) in NEW or M[q[0]+a, q[1]+b, q[2]+c] for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    setc(q, GL)
# 흘러내리는 유리 가는 줄기: 줄마다 1–3개, 겉을 따라 아래·바깥으로 2–6칸
nt = 0
for cat, pth in veins:
    for _ in range(int(rng.integers(1, 4))):
        st = pth[int(rng.integers(0, len(pth)))]
        o = outward(st); dv = np.array([-0.8, o[1]*0.4+rng.normal(0, 0.3), o[2]*0.4+rng.normal(0, 0.3)]); dv /= np.linalg.norm(dv)
        tr = walk(st, dv, int(rng.integers(3, 7)), set())
        for q in tr[1:]:
            if q not in NEW and setc(q, GL): nt += 1
# 떠 보임 검사: 새 유리·발광석이 면으로 고목 원목(남은 것)·다른 새 칸과 이어져 고목에 닿는지
newm = np.zeros(V.shape, bool)
for p in NEW: newm[p] = True
keep_wood = M & ~newm
lab2, n2 = nd.label(newm | keep_wood, structure=s6)
main = np.bincount(lab2[keep_wood]).argmax()
float_ = [p for p in NEW if lab2[p] != main]
for p in float_: NEW.pop(p)
print('떠서 뺀 칸', len(float_))
cnt = collections.Counter(io.REG.names[b] for b in NEW.values())
was = collections.Counter(io.REG.names[V[p]] for p in NEW)
print('바꿀 칸', len(NEW), dict(cnt), '전 블록', dict(was))
cells = []
for p, b in sorted(NEW.items()):
    cells.append(dict(x=int(p[2]+X0), y=int(p[0]-64), z=int(p[1]+Z0), 전=io.REG.keys[V[p]], 후=io.REG.keys[b]))
vinfo = []
for cat, pth in veins:
    P_ = np.array(pth); g = sum(1 for p in pth if NEW.get(p) == G)
    vinfo.append(dict(종류=cat, 길이=len(pth), 시작=[int(P_[0, 2]+X0), int(P_[0, 0]-64), int(P_[0, 1]+Z0)], 끝=[int(P_[-1, 2]+X0), int(P_[-1, 0]-64), int(P_[-1, 1]+Z0)]))
json.dump(dict(설명='엘프 고목 빛 줄기(색유리 cyan, 발광석). 전 = 지금 블록 상태, 후 = 바꿀 블록', 줄=vinfo, 칸=cells), open(HERE/'고목조명_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
# 그림용 전/후 겉(고목 둘레, Y50↑)
V2 = V.copy()
for p, b in NEW.items(): V2[p] = b
keys = np.array(io.REG.keys)
P0 = vox.surface(V, (X0, Z0), y_lo=50); P1 = vox.surface(V2, (X0, Z0), y_lo=50)
gl = np.array([(p[2]+X0, p[0]-64, p[1]+Z0) for p, b in NEW.items() if b == G])
og = np.argwhere(V == G); og_w = np.c_[og[:, 2]+X0, og[:, 0]-64, og[:, 1]+Z0]
np.savez_compressed(HERE/'c1_전후겉.npz', x0=P0[0], y0=P0[1], z0=P0[2], k0=keys[P0[3]], t0=P0[4], x1=P1[0], y1=P1[1], z1=P1[2], k1=keys[P1[3]], t1=P1[4], newglow=gl, oldglow=og_w)
st = dict(줄수=len(veins), 줄=vinfo, 바꿀칸=len(NEW), 후블록=dict(cnt), 전블록=dict(was), 떠서뺀칸=len(float_), 흘림유리=nt, 줄기축=[float(AX[0]+X0), float(AX[1]+Z0)],
          리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in cells}))
json.dump(st, open(HERE/'c1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in st.items() if k != '줄'}, ensure_ascii=False))
