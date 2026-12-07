"""15-1 독립 검토(뼈 5차) 2단계: 항목별 수치. a_읽기.py 의 vol.npz 를 씀."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_뼈')
D = np.load(OUT/'vol.npz'); V, PRE, DM = D['V'], D['PRE'], D['DM']; Y0 = int(D['Y0']); X0, Z0 = D['origin']; RD = D['road']
names = json.load(open(OUT/'names.json', encoding='utf8'))
bn = [n.split('[')[0].split(':')[-1] for n in names]; N = len(names)
def T(f): return np.array([bool(f(i, n)) for i, n in enumerate(bn)])
PLANT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy', 'snow', 'sweet_berry_bush',
         'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'allium',
         'blue_orchid', 'pale_moss_carpet', 'vine', 'glow_lichen', 'sugar_cane', 'lantern', 'torch', 'wall_torch', 'cave_vines', 'cave_vines_plant', 'pale_hanging_moss', 'hanging_roots')
air = T(lambda i, n: n in ('air', 'cave_air', 'void_air'))
plant = T(lambda i, n: n in PLANT or n.endswith(('tulip', '_sapling', '_flower', '_button', 'carpet')))
wet = T(lambda i, n: n in ('water', 'lava', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'))
leaf = T(lambda i, n: n.endswith('_leaves'))
log = T(lambda i, n: (n.endswith(('_log', '_wood', '_stem')) and 'stripped' not in n) or n == 'mangrove_roots')
fall = T(lambda i, n: n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or n.endswith('concrete_powder'))
solid = ~(air | plant | wet)
W = lambda k: int(k) + Y0 - 64                       # 배열 y → 세계 y
xyz = lambda k, i, j: [int(X0 + j), W(k), int(Z0 + i)]
R = {}
dmask = DM >= 0
dsol = dmask & solid[np.where(dmask, DM, 0)]
chg = (V != PRE)
chgcol = chg.any(0)
# ---------------------------------------------------------------- 1. 뜬 덩어리
S = solid[V]
lab6, n6 = nd.label(S)
bottom = np.unique(lab6[0][lab6[0] > 0]); grounded = np.isin(lab6, bottom)
fl = S & ~grounded
labf, nf = nd.label(fl)
S0 = solid[PRE]; l0, _ = nd.label(S0); g0 = np.isin(l0, np.unique(l0[0][l0[0] > 0])); fl0 = S0 & ~g0
pieces = []
gr26 = nd.binary_dilation(grounded, structure=np.ones((3, 3, 3)))
for k, sl in enumerate(nd.find_objects(labf), 1):
    m = labf[sl] == k
    if not (chg[sl] & m).any(): continue                 # 설치로 바뀐 칸이 없는 덩어리는 원래 것
    cnt = int(m.sum()); idx = np.argwhere(m)[0] + [s.start for s in sl]
    nm_ = collections.Counter(bn[v] for v in V[sl][m]).most_common(3)
    diag = bool((gr26[sl] & m).any())
    des = int((dsol[sl] & m).sum())
    pieces.append(dict(칸=cnt, 좌표=xyz(*idx), 재질=nm_, 대각선으로만닿음=diag, 설계도칸=des, 원래도뜸=bool((fl0[sl] & m).all())))
pieces.sort(key=lambda d: -d['칸'])
R['1_뜬덩어리'] = dict(수=len(pieces), 칸합=sum(p['칸'] for p in pieces), 대각선만=sum(p['대각선으로만닿음'] for p in pieces), 목록=pieces[:40])
# 뼈 밑 공기: 설계도 고체 칸 바로 밑이 빈칸(설계도 아님)인 칸 → 밑으로 땅까지 빈 높이
below_air = np.zeros_like(dsol); below_air[1:] = dsol[1:] & ~S[:-1]
gaps = []
Sc = S
ks, is_, js = np.nonzero(below_air)
for k, i, j in zip(ks, is_, js):
    g = 0; kk = k - 1
    while kk >= 0 and not Sc[kk, i, j]: g += 1; kk -= 1
    gaps.append((g, k, i, j))
gaps = np.array(gaps)
hist = collections.Counter(int(min(g, 30)) for g in gaps[:, 0])
# 낮게 떠 보이는 곳: 빈 높이 1–2칸, 2D 덩어리로 묶음
low = np.zeros(V.shape[1:], bool); lowh = np.zeros(V.shape[1:], int)
for g, k, i, j in gaps:
    if 1 <= g <= 2: low[i, j] = True; lowh[i, j] = max(lowh[i, j], W(k))
ll, nl = nd.label(low, structure=np.ones((3, 3)))
lowc = []
for k, sl in enumerate(nd.find_objects(ll), 1):
    m = ll[sl] == k; a = int(m.sum())
    ij = np.argwhere(m)[0] + [s.start for s in sl]
    lowc.append(dict(열=a, 좌표=[int(X0 + ij[1]), int(lowh[ij[0], ij[1]]), int(Z0 + ij[0])]))
lowc.sort(key=lambda d: -d['열'])
R['1b_뼈밑빈칸'] = dict(밑이빈설계도칸=int(len(gaps)), 빈높이분포=dict(sorted(hist.items())), 낮게뜬곳_1to2칸_무리수=len(lowc), 낮게뜬곳_4열이상=[c for c in lowc if c['열'] >= 4][:30])
# ---------------------------------------------------------------- 3. 둘레 땅
nat_ish = solid & ~leaf & ~log
def topg(Vv, excl=None):
    s = nat_ish[Vv].copy()
    if excl is not None: s &= ~excl
    h = (s.shape[0] - 1 - np.argmax(s[::-1], 0)); return h
G1 = topg(V, dmask); G0 = topg(PRE)
pad = D['pad']; ring = chgcol & ~pad
dd = lambda Q: np.maximum.reduce([np.abs(Q - np.roll(Q, s_, a_)) for a_ in (0, 1) for s_ in (1, -1)])
st1, st0 = dd(G1), dd(G0)
new3 = ring & (st1 >= 3) & (st0 < 3)
new4 = chgcol & (st1 >= 4) & (st0 < 4)
def pts(m, lim=30):
    l_, n_ = nd.label(m, structure=np.ones((3, 3))); o = []
    for k, sl in enumerate(nd.find_objects(l_), 1):
        mm = l_[sl] == k; ij = np.argwhere(mm)[0] + [s.start for s in sl]
        o.append(dict(열=int(mm.sum()), 좌표=[int(X0 + ij[1]), W(G1[ij[0], ij[1]]), int(Z0 + ij[0])]))
    o.sort(key=lambda d: -d['열']); return o[:lim]
# 판 위 줄 평평함: 판 안 같은 z 줄에서 땅 높이(설계도 칸 뺌) 표준편차
rowstd = [float(np.std(G1[i][pad[i]])) for i in range(pad.shape[0]) if pad[i].sum() >= 20]
rowstd0 = [float(np.std(G0[i][pad[i]])) for i in range(pad.shape[0]) if pad[i].sum() >= 20]
# 동서 곧은 턱: 판 안에서 z 이웃과 높이가 다른 칸이 x 방향으로 연달아 몇 칸
def runs(Gm, m):
    e = m & np.roll(m, -1, 0) & (Gm != np.roll(Gm, -1, 0)); best = []
    for i in range(e.shape[0] - 1):
        r = 0; s = 0
        for j in range(e.shape[1]):
            if e[i, j]: r += 1
            else:
                if r >= 16: best.append((r, i, j - r))
                r = 0
        if r >= 16: best.append((r, i, e.shape[1] - r))
    return sorted(best, reverse=True)
r1, r0 = runs(G1, pad), runs(G0, pad)
dh = (G1 - G0)[chgcol & ~dmask.any(0)]
R['3_둘레땅'] = dict(바뀐열=int(chgcol.sum()), 판열=int(pad.sum()), 새3칸턱_둘레=int(new3.sum()), 새3칸턱자리=pts(new3, 15), 새4칸턱_전체=int(new4.sum()), 새4칸턱자리=pts(new4, 15),
                   판줄_높이표준편차_지금=dict(평균=round(float(np.mean(rowstd)), 3), 영인줄=int(sum(s == 0 for s in rowstd)), 줄수=len(rowstd)),
                   판줄_높이표준편차_원래=dict(평균=round(float(np.mean(rowstd0)), 3), 영인줄=int(sum(s == 0 for s in rowstd0))),
                   동서곧은턱_16칸이상_지금=dict(수=len(r1), 가장긴=[dict(길이=r, 좌표=[int(X0 + j), W(G1[i, j]), int(Z0 + i)]) for r, i, j in r1[:10]]),
                   동서곧은턱_16칸이상_원래=len(r0), 높이변화=dict(채움최대=int(dh.max()), 깎음최대=int(-dh.min()), 평균절대=round(float(np.abs(dh).mean()), 2)))
# ---------------------------------------------------------------- 4. 숲 가장자리
zone = nd.binary_dilation(chgcol, iterations=16)
def leafdist(Vv):
    lv = leaf[Vv]; lg = log[Vv]; d = np.full(Vv.shape, 99, np.int16); d[lg] = 0; cur = lg.copy()
    st6 = nd.generate_binary_structure(3, 1)
    for s in range(1, 7):
        nx = nd.binary_dilation(cur, structure=st6) & lv & (d == 99); d[nx] = s; cur = nx
    return lv & (d == 99)
far1 = leafdist(V) & zone[None]; far0 = leafdist(PRE) & zone[None]
newfar = far1 & ~far0
lf, nlf = nd.label(newfar, structure=np.ones((3, 3, 3)))
leafc = []
for k, sl in enumerate(nd.find_objects(lf), 1):
    m = lf[sl] == k; idx = np.argwhere(m)[0] + [s.start for s in sl]; leafc.append(dict(칸=int(m.sum()), 좌표=xyz(*idx)))
leafc.sort(key=lambda d: -d['칸'])
# 반쯤 잘린 나무: 원래 줄기 덩어리 중 일부만 남은 것
l0g, n0g = nd.label(log[PRE] & zone[None], structure=np.ones((3, 3, 3)))
half = []
for k, sl in enumerate(nd.find_objects(l0g), 1):
    m = l0g[sl] == k; now = log[V[sl]] & m; a, b_ = int(m.sum()), int(now.sum())
    if 0 < b_ < a:
        idx = np.argwhere(now)[0] + [s.start for s in sl]; half.append(dict(원래=a,남음=b_, 좌표=xyz(*idx)))
# 줄기 남고 잎 없는 나무(그루터기 포함), 뜬 잎(밑이 빈 잎 덩어리 중 땅·줄기 안 닿음)
lfl = leaf[V] & fl
R['4_숲가장자리'] = dict(새로생긴_줄기6칸밖잎=int(newfar.sum()), 무리=len(leafc), 큰무리=leafc[:15], 반쯤잘린나무=len(half), 반쯤목록=half[:15],
                     뜬잎칸_설치로바뀐덩어리=int(sum(1 for p in pieces if any(n.endswith('leaves') for n, _ in p['재질'])))
                     )
# ---------------------------------------------------------------- 5. 물·모래
def spill(Vv):
    w = wet[Vv]; op = ~(solid[Vv] | wet[Vv])
    nb = np.zeros_like(w)
    for a, s_ in ((1, 1), (1, -1), (2, 1), (2, -1)): nb |= np.roll(op, s_, a)
    nb2 = np.zeros_like(w); nb2[1:] = op[:-1]
    return w & (nb | nb2)
z5 = nd.binary_dilation(chgcol, iterations=3)[None]
sp1, sp0 = spill(V) & z5, spill(PRE) & z5
newsp = sp1 & ~sp0
fa = lambda Vv: fall[Vv] & np.vstack([np.zeros((1,) + Vv.shape[1:], bool), ~solid[Vv][:-1]])
fa1 = fa(V) & z5; fa0 = fa(PRE) & z5
R['5_물모래'] = dict(새물샘칸=int(newsp.sum()), 물샘자리=[xyz(*p) for p in np.argwhere(newsp)[:15]], 물칸_바뀐범위=int((wet[V] & z5).sum()), 물칸_원래=int((wet[PRE] & z5).sum()),
                   새걸린모래자갈=int((fa1 & ~fa0).sum()), 걸린자리=[xyz(*p) for p in np.argwhere(fa1 & ~fa0)[:15]])
# ---------------------------------------------------------------- 6. 갈비 우리 통행·광원
chest = [p for p in np.argwhere(np.isin(V, [i for i, n in enumerate(bn) if n == 'chest'])) if dmask[tuple(p)]]
lant = [p for p in np.argwhere(np.isin(V, [i for i, n in enumerate(bn) if n == 'lantern']))]
ch = chest[0] if chest else None
info = dict(상자=[xyz(*p) for p in chest], 상자위칸=(names[V[ch[0] + 1, ch[1], ch[2]]] if ch is not None else None),
            랜턴=[dict(좌표=xyz(*p), 상태=names[V[tuple(p)]], 설계도=bool(dmask[tuple(p)])) for p in lant])
# 걷기 BFS: 서 있는 칸 = 발·머리 빈칸, 밑 고체. 이웃 4방향, 오르기 1칸, 내리기 3칸까지
Sv = solid[V]
fence = T(lambda i, n: n.endswith(('fence', '_wall')))
stand = np.zeros(V.shape, bool); stand[1:-2] = ~Sv[1:-2] & ~Sv[2:-1] & Sv[:-3] & ~fence[V][:-3] & ~wet[V][1:-2]
from collections import deque
K, I, J = V.shape
start = None
ci, cj = 2088 - Z0, 2740 + 75 - X0                                        # 동쪽 바깥(갈비 끝 너머)
for k in range(K - 3, 0, -1):
    if stand[k, ci, cj]: start = (k, ci, cj); break
seen = np.zeros(V.shape, bool); prev = {}
if start:
    q = deque([start]); seen[start] = True
    while q:
        k, i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            i2, j2 = i + di, j + dj
            if not (0 <= i2 < I and 0 <= j2 < J): continue
            for dk in (0, 1, -1, -2, -3):
                k2 = k + dk
                if 0 <= k2 < K - 2 and stand[k2, i2, j2] and not seen[k2, i2, j2]:
                    if dk == 1 and Sv[k + 2, i, j]: continue
                    if dk < 0 and Sv[k2:k + 2, i2, j2].any(): continue
                    seen[k2, i2, j2] = True; prev[(k2, i2, j2)] = (k, i, j); q.append((k2, i2, j2)); break
reach = None
if ch is not None:
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dk in (0, 1, -1):
            p = (ch[0] + dk, ch[1] + di, ch[2] + dj)
            if 0 <= p[0] < K and seen[p]: reach = p
info['출발'] = xyz(*start) if start else None
info['상자옆까지걸어감'] = reach is not None
if reach:
    path = [reach]
    while path[-1] != start: path.append(prev[path[-1]])
    info['걸음수'] = len(path); info['길중간점'] = [xyz(*p) for p in path[::max(1, len(path) // 8)]]
# 우리 안 밝기: 상자 둘레 12칸 안 광원 수
if ch is not None:
    lum = T(lambda i, n: n in ('lantern', 'torch', 'wall_torch', 'glowstone', 'sea_lantern', 'shroomlight', 'glow_lichen', 'soul_lantern', 'campfire', 'ochre_froglight', 'jack_o_lantern'))
    sl = tuple(slice(max(0, c - 12), c + 13) for c in ch)
    info['상자12칸안광원'] = int(lum[V[sl]].sum())
R['6_갈비우리'] = info
# ---------------------------------------------------------------- 7. 북쪽 발끝 옆 흙길
roadc = RD & (np.arange(RD.shape[0])[:, None] + Z0 < 2000)
blocked = []
for i, j in zip(*np.nonzero(roadc)):
    g = G1[i, j]
    if g + 3 < V.shape[0] and (Sv[g + 1, i, j] or Sv[g + 2, i, j]) and not log[V[g + 1, i, j]]: blocked.append([int(X0 + j), W(g + 1), int(Z0 + i), bn[V[g + 1, i, j]], bn[V[g + 2, i, j]]])
roadchg = int((chgcol & roadc).sum())
nearest = None
if roadc.any():
    dist = nd.distance_transform_edt(~roadc); dsm = dsol.any(0)
    nearest = float(dist[dsm].min())
R['7_북쪽흙길'] = dict(길칸_z2000북=int(roadc.sum()), 길칸중바뀐열=roadc.sum() and roadchg, 길위막힌칸=len(blocked), 막힌예=blocked[:10], 뼈와길최소거리=nearest,
                   길윗면재질=dict(collections.Counter(bn[V[G1[i, j], i, j]] for i, j in zip(*np.nonzero(roadc))).most_common(5)))
# ---------------------------------------------------------------- 8. B19 굵기: 설계도 고체 거리변환(반지름)을 남북 구간별로
edt = nd.distance_transform_edt(dsol)
zz = np.arange(I) + Z0
prof = []
for z_ in range(1864, 2300, 16):
    i0, i1 = z_ - Z0, z_ + 16 - Z0
    e = edt[:, i0:i1]; prof.append([z_, round(float(e.max()), 2), int(dsol[:, i0:i1].sum())])
R['8_굵기_구간별최대반지름'] = prof
R['높이'] = dict(설계도최고y=W(np.nonzero(dsol.any((1, 2)))[0].max()), 판아래최저y=W(np.nonzero(dsol.any((1, 2)))[0].min()))
json.dump(R, open(OUT/'b_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
np.savez_compressed(OUT/'masks.npz', fl=fl, newfar=newfar, new3=new3, new4=new4, G1=G1, G0=G0, seen_any=seen.any(0))
print(json.dumps(R, ensure_ascii=False, indent=1, default=int)[:12000])
