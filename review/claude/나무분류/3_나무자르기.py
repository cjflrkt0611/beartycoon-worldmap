"""표지판 번호(t001–t370)마다 나무 블록을 잘라 나무별 npz(블록 이름 배열)로 남긴다. 디자인 월드는 읽기만 한다.
표지판은 나무 칸의 남동쪽 모서리(Y11)에 있다. 2D 덩어리 370개를 남동쪽 가장 가까운 표지판에 붙인다."""
import os, sys, json, re, numpy as np
from scipy import ndimage as nd
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source"); import b31_io as io
W = B + r"\input\나무디자인_worldsave_20261115\dimensions\minecraft\overworld\region"
OUT = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(OUT, '나무'), exist_ok=True)
d = np.load(os.path.join(OUT, '훑기.npz'), allow_pickle=True); LG, LF = d['LG'], d['LF']; X0, Z0 = int(d['X0']), int(d['Z0'])
S = []
for x, y, z, t in json.load(open(os.path.join(OUT, '표지판.json'), encoding='utf-8')):
    if y != 11: continue
    n = int(re.sub(r'\D', '', re.sub(r'.*\["([^"]*)".*', r'\1', t[0])))
    S.append([x, z, n])
# 같은 번호 t339 두 개: 줄 순서(…343, 339, 333…)상 (-974,488)은 t338 오기 → 338로 바꿈
for s in S:
    if s[2] == 339 and (s[0], s[1]) == (-974, 488): s[2] = 338; s.append('표지판에는 t339로 적힘(오기로 보고 338)')
M = (LG > 0) | (LF > 0)
x0s, z0s = min(s[0] for s in S) - 100, min(s[1] for s in S) - 100
plat = np.zeros_like(M); plat[z0s-Z0:max(s[1] for s in S)-Z0+5, x0s-X0:max(s[0] for s in S)-X0+5] = True
lab, n = nd.label(M & plat, structure=np.ones((3, 3))); sz = nd.sum(M, lab, range(1, n+1)); com = nd.center_of_mass(M, lab, range(1, n+1))
big = [i for i in range(n) if sz[i] >= 4]
# 작은 조각은 가장 가까운 큰 덩어리에 붙인다
bc = np.array([com[i] for i in big])
owner = {}
for i in range(n):
    owner[i] = i if sz[i] >= 4 else big[int(np.argmin(((bc - np.array(com[i]))**2).sum(1)))]
from scipy.optimize import linear_sum_assignment
# 밑동(바닥 Y11·12의 줄기, 3칸 안 묶음)으로 붙은 덩어리를 가른다. 밑동 없는 덩어리는 통째로 한 단위
bb = np.load(os.path.join(OUT, '밑동.npz')); base = np.zeros_like(M); bxa, bza = int(bb['xa']), int(bb['za'])
base[bza-Z0:bza-Z0+bb['base'].shape[0], bxa-X0:bxa-X0+bb['base'].shape[1]] = bb['base']
blab, bn = nd.label(nd.binary_dilation(base, iterations=3), structure=np.ones((3, 3))); blab[~base] = 0
units = np.zeros_like(lab); un = 0; ob = nd.find_objects(lab)
dist_idx = nd.distance_transform_edt(blab == 0, return_distances=False, return_indices=True)
nearest_b = blab[dist_idx[0], dist_idx[1]]
for i in range(n):
    sl = ob[i]; mm = lab[sl] == i+1
    bs = np.unique(blab[sl][mm & (blab[sl] > 0)])
    if len(bs) <= 1:
        un += 1; units[sl][mm] = un
    else:
        nb = nearest_b[sl]
        for k in bs:
            un += 1; units[sl][mm & (nb == k)] = un
        rest = mm & ~np.isin(nb, bs)
        if rest.any():   # 이 덩어리 밖 밑동에 더 가까운 칸 → 덩어리 안 가장 큰 단위에 붙임
            ids = list(range(un - len(bs) + 1, un + 1)); big_u = max(ids, key=lambda u: (units[sl] == u).sum())
            units[sl][rest] = big_u
usz = nd.sum(M, units, range(1, un+1)); uc = nd.center_of_mass(np.where(base, 50.0, 0) + np.where(M, LG + 0.01, 0), units, range(1, un+1))
assign = {}; small = []
for i in range(un):
    if usz[i] == 0: continue
    cz, cx = uc[i][0] + Z0, uc[i][1] + X0
    cand = [s_ for s_ in S if s_[0] > cx and s_[1] > cz]
    s_ = min(cand, key=lambda s_: max(s_[0]-cx, s_[1]-cz))
    assign.setdefault(s_[2], []).append(i)
# 한 번호에 여럿 → 가장 큰 단위가 주인, 작은 조각(<12칸)은 함께 붙임, 큰 것이 둘이면 보고
for k, v in list(assign.items()):
    if len(v) > 1:
        v.sort(key=lambda i: -usz[i])
        if any(usz[i] >= 12 for i in v[1:]): print('겹침', k, [(round(uc[i][1]+X0), round(uc[i][0]+Z0), int(usz[i])) for i in v])
miss = [s_[2] for s_ in S if s_[2] not in assign]
print('짝', len(assign), '빠짐', [(m, [s_[:2] for s_ in S if s_[2] == m]) for m in miss])
lab2 = units; owner = {i: i for i in range(un)}
cache = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k not in cache:
        rx, rz = cx >> 5, cz >> 5; f = os.path.join(W, f"r.{rx}.{rz}.mca")
        raw = open(f, 'rb').read(); p = io.payload(raw, (cz & 31)*32 + (cx & 31))
        cache[k] = io.chunk_volume(io.parse(p)[1]) if p else np.full((384, 16, 16), io.AIR, np.int32)
    return cache[k]
meta = []
sinfo = {s[2]: s for s in S}
for num in sorted(assign):
    ids = assign[num]; m = np.isin(lab2, [i+1 for i in ids])
    zz, xx = np.nonzero(m); xa, xb, za, zb = xx.min()+X0-1, xx.max()+X0+2, zz.min()+Z0-1, zz.max()+Z0+2
    vol = np.zeros((384, zb-za, xb-xa), np.int32)
    for z in range(za, zb, 1):
        pass
    for cz in range(za >> 4, ((zb-1) >> 4) + 1):
        for cx in range(xa >> 4, ((xb-1) >> 4) + 1):
            v = chunk(cx, cz)
            gz0, gx0 = cz*16, cx*16
            a, b = max(za, gz0), min(zb, gz0+16); c, e = max(xa, gx0), min(xb, gx0+16)
            vol[:, a-za:b-za, c-xa:e-xa] = v[:, a-gz0:b-gz0, c-gx0:e-gx0]
    # 덩어리 밖 기둥(이웃 나무 조각)은 지운다. 표지판·바닥은 Y≤11 아래라 남김
    cm = np.zeros((zb-za, xb-xa), bool); cm[zz+Z0-za, xx+X0-xa] = True; cm = nd.binary_dilation(cm, iterations=1)
    vol[76:, ~cm] = io.AIR   # Y12 위
    names = np.array(io.REG.keys); u, inv = np.unique(vol, return_inverse=True)
    np.savez_compressed(os.path.join(OUT, '나무', f't{num:03d}.npz'), pal=names[u], v=inv.reshape(vol.shape).astype(np.uint16), x0=xa, z0=za, y0=-64)
    meta.append(dict(번호=f't{num:03d}', 표지판=[sinfo[num][0], 11, sinfo[num][1]], 범위=[int(xa), int(za), int(xb), int(zb)], 메모=sinfo[num][3] if len(sinfo[num]) > 3 else ''))
json.dump(meta, open(os.path.join(OUT, '나무자리.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(meta))
