# 정본 뒤 걷기 재검사(읽기만): 길 둘레 띠 안에서 '설 수 있는 면'을 마디로, 이웃(4방) 면 높이 차 1칸 이하를 이음으로 보고
# 노선마다 시작·끝이 한 덩이인지, 끊기면 어디서 끊기는지 잰다.
# 면 높이: 온블록 y+1, 아래 반블록 y+0.5, 아래 계단 [y+0.5, y+1](어느 쪽에서도 오를 수 있다고 너그럽게), 울타리·담 y+1.5.
# 머리 공간: 면 위 2칸이 지나갈 수 있어야 함(공기·풀·물·횃불 등). 용암은 면도 통로도 아님.
# 인자: [설계이름...] → 그 설계를 메모리에서 얹은 뒤 잼(보정 설계 확인용). 없으면 지금 정본 그대로.
import sys, json, math, collections
from pathlib import Path
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, ap
from hc import io, L, CAT
STRICT = '엄격' in sys.argv[1:]
PLANS = [a for a in sys.argv[1:] if a != '엄격']
OUT = sys.argv[0]
c = np.load(hc.HERE/'길칸_B.npz'); ROAD0 = c['ROAD']; ROAD = c['ROAD'] | c['DPCONV'] | c['DPKEEP']; RH = c['RH']; AX0, AZ0 = [int(v) for v in c['origin']]; SZ, SX = ROAD.shape
J = json.load(open(hc.HERE/'길노선.json', encoding='utf8'))
# 띠 = 길 칸 2칸 넓힘 ∪ 노선 선 2칸 넓힘 ∪ 노선 끝 둘레 6칸
LINE = np.zeros_like(ROAD)
def raster(p):
    out = []
    for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]):
        n = max(abs(x1-x0), abs(z1-z0), 1)
        for t in range(n+1): out.append((round(x0+(x1-x0)*t/n), round(z0+(z1-z0)*t/n)))
    o2 = []
    for q in out:
        if not o2 or o2[-1] != q: o2.append(q)
    return o2
RL = {}
for r in J['노선']:
    RL[r['이름']] = raster(r['점'])
    for x, z in RL[r['이름']]: LINE[z-AZ0, x-AX0] = True
END = np.zeros_like(ROAD)
for r in J['노선']:
    for x, z in (r['점'][0], r['점'][-1]): END[max(z-AZ0-6, 0):z-AZ0+7, max(x-AX0-6, 0):x-AX0+7] = True
COR = (ROAD | (LINE & ~ndimage.binary_dilation(ROAD, iterations=3)) | END) if STRICT else (ndimage.binary_dilation(ROAD, iterations=2) | ndimage.binary_dilation(LINE, iterations=2) | END)
_, idx = ndimage.distance_transform_edt(~ROAD0, return_indices=True)
REFH = RH[idx[0], idx[1]]
# 설계 얹기
over = collections.defaultdict(dict)
if PLANS:
    cells = ap.load(PLANS)
    for (x, y, z), (b, a) in cells.items(): over[(x//128, z//128)][(x, y, z)] = a
# 분류 표
NOCOL = ('torch', 'carpet', 'rail', 'button', 'pressure_plate', 'sign', 'banner', 'vine', 'lichen', 'ladder', 'tripwire', 'redstone_wire', 'flower', 'sapling',
         'grass', 'fern', 'bush', 'snow', 'petals', 'litter', 'roots', 'mushroom', 'dripleaf', 'door', 'fence_gate', 'lever', 'cobweb', 'scaffolding', 'string', 'candle')
def classes():
    n = len(io.REG.names); CAT.refresh()
    nm = io.REG.names; pr = io.REG.props
    passable = np.zeros(n, bool); support = np.zeros(n, bool); top = np.ones(n, np.float32); lo = np.ones(n, np.float32); fac = np.zeros((n, 2), np.int8)
    for i in range(n):
        a = nm[i]; p = pr[i]
        if a in ('air', 'cave_air', 'void_air', 'water', 'bubble_column', 'light') or CAT.plant[i] and a not in ('fire', 'soul_fire', 'sweet_berry_bush', 'cactus', 'powder_snow') \
                or any(k in a for k in NOCOL) and not a.endswith('_block') and a not in ('snow_block', 'grass_block', 'mushroom_stem') and 'trapdoor' not in a:
            if a == 'snow' and int(p.get('layers', '1')) > 3: pass
            else: passable[i] = True; continue
        if a in ('lava', 'fire', 'soul_fire', 'magma_cream', 'cactus', 'sweet_berry_bush', 'powder_snow'): continue
        support[i] = True
        if a.endswith('_slab') and p.get('type') == 'bottom': top[i] = 0.5; lo[i] = 0.5
        elif a.endswith('_stairs') and p.get('half') == 'bottom': top[i] = 1.0; lo[i] = 0.5; fac[i] = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[p.get('facing', 'north')]
        elif a.endswith('_fence') or a.endswith('_wall') or a == 'iron_bars' or a.endswith('_pane'): top[i] = 1.5; lo[i] = 1.5
    return passable, support, top, lo, fac
# 마디 모으기
NX, NZ, NLO, NHI, NF = [], [], [], [], []
tiles = sorted({(int(x+AX0)//128, int(z+AZ0)//128) for z, x in zip(*np.nonzero(COR))})
for k, (tx, tz) in enumerate(tiles):
    x0, z0 = tx*128, tz*128
    V, (RX, RZ) = L.read_box(x0, z0, x0+127, z0+127)
    for (x, y, z), a in over.get((tx, tz), {}).items(): V[y+64, z-RZ, x-RX] = ap.parse_key(a)
    PASS, SUP, TOP, LO, FAC = classes()
    sub = COR[max(z0-AZ0, 0):z0-AZ0+128, max(x0-AX0, 0):x0-AX0+128] if True else None
    zz, xx = np.nonzero(COR)
    m = (zz+AZ0 >= z0) & (zz+AZ0 < z0+128) & (xx+AX0 >= x0) & (xx+AX0 < x0+128)
    for z_, x_ in zip(zz[m], xx[m]):
        X, Z = int(x_+AX0), int(z_+AZ0)
        col = V[:, Z-RZ, X-RX]; ref = int(REFH[z_, x_])
        ys = np.arange(max(ref-14, -60)+64, min(ref+14, 315)+64)
        s = SUP[col[ys]]; p1 = PASS[col[ys+1]]; p2 = PASS[col[ys+2]]
        f = (TOP[col[ys]] > 1.2)
        p3 = PASS[col[np.minimum(ys+3, 383)]]
        ok = s & p1 & p2 & (~f | p3)
        for yi in ys[ok]:
            b = col[yi]; y = yi-64
            NX.append(X); NZ.append(Z); NLO.append(y+LO[b]); NHI.append(y+TOP[b]); NF.append(tuple(FAC[b]))
    print(f'타일 {k+1}/{len(tiles)} 마디 {len(NX)}', flush=True) if k % 10 == 0 else None
NX = np.array(NX); NZ = np.array(NZ); NLO = np.array(NLO); NHI = np.array(NHI); NF = np.array(NF).reshape(-1, 2); N = len(NX)
def contact(i, dx, dz):
    # 마디 i 의 (dx,dz) 쪽 가장자리 높이 구간: 계단은 등(facing 쪽) = 온칸, 앞 = 반칸, 옆 = 둘 다
    if NLO[i] < NHI[i]:
        f = NF[i]
        if f[0] == dx and f[1] == dz: return NHI[i], NHI[i]
        if f[0] == -dx and f[1] == -dz: return NLO[i], NLO[i]
    return NLO[i], NHI[i]
def gapf(i, j, dx, dz):
    a0, a1 = contact(i, dx, dz); b0, b1 = contact(j, -dx, -dz)
    return max(b0-a1, a0-b1, 0.0)
bycol = collections.defaultdict(list)
for i in range(N): bycol[(int(NX[i]), int(NZ[i]))].append(i)
ei, ej, ew = [], [], []
for (x, z), li in bycol.items():
    for dx, dz in ((1, 0), (0, 1)):
        lj = bycol.get((x+dx, z+dz))
        if not lj: continue
        for i in li:
            for j in lj:
                gap = gapf(i, j, dx, dz)
                if gap <= 1.0: ei.append(i); ej.append(j); ew.append(1.0 + (20.0 if gap > 0.5 else 0.0) + 10.0*((not ROAD[z-AZ0, x-AX0]) + (not ROAD[z+dz-AZ0, x+dx-AX0])))
G = coo_matrix((ew+ew, (ei+ej, ej+ei)), shape=(N, N)).tocsr()
nc, lab = connected_components(G, directed=False)
size = np.bincount(lab)
def node_at(x, z, h=None, rad=0):
    best = None
    for dz in range(-rad, rad+1):
        for dx in range(-rad, rad+1):
            for i in bycol.get((x+dx, z+dz), []):
                hh = h if h is not None else (REFH[z+dz-AZ0, x+dx-AX0] if 0 <= z+dz-AZ0 < SZ and 0 <= x+dx-AX0 < SX else NHI[i])
                sc = abs(NHI[i]-hh) + 0.5*(abs(dx)+abs(dz)) - 0.0001*size[lab[i]]
                if best is None or sc < best[0]: best = (sc, i)
    return None if best is None else best[1]
res = dict(설계=PLANS, 마디=int(N), 덩이=int(nc), 노선=[])
for r in J['노선']:
    p = r['점']; a = node_at(*p[0], rad=2); b = node_at(*p[-1], rad=2)
    ent = dict(이름=r['이름'], 시작=p[0], 끝=p[-1])
    if a is None or b is None: ent['결과'] = '끝 자리에 설 면 없음'; res['노선'].append(ent); continue
    ent['이어짐'] = bool(lab[a] == lab[b])
    if ent['이어짐']:
        d, pred = dijkstra(G, indices=a, return_predecessors=True)
        k = b; steps = []; jumps = []
        while k != a and k >= 0:
            q = pred[k]
            if q < 0: break
            gap = gapf(q, k, int(NX[k]-NX[q]), int(NZ[k]-NZ[q]))
            if gap > 0.5: jumps.append(dict(앞=(int(NX[q]), int(NZ[q]), float(NLO[q]), float(NHI[q])), 뒤=(int(NX[k]), int(NZ[k]), float(NLO[k]), float(NHI[k])), 차=float(gap)))
            steps.append(k); k = q
        ent['길밖_걸음'] = int(sum(1 for k_ in steps if not ROAD[NZ[k_]-AZ0, NX[k_]-AX0]))
        runs = []; cur = []
        for k_ in steps[::-1]:
            if not ROAD[NZ[k_]-AZ0, NX[k_]-AX0]: cur.append((int(NX[k_]), int(NZ[k_]), float(NHI[k_])))
            elif cur: runs.append(cur); cur = []
        if cur: runs.append(cur)
        ent['길밖_구간'] = [dict(처음=r_[0],끝=r_[-1], 길이=len(r_)) for r_ in runs if len(r_) >= 3]
        ent['걸음'] = len(steps); ent['온칸_뛰기'] = len(jumps); ent['뛰기_자리'] = jumps[:30]
    else:
        # 노선 선을 따라 덩이가 바뀌는 곳
        seq = []
        for x, z in RL[r['이름']]:
            i = node_at(x, z, rad=1)
            seq.append((x, z, None if i is None else int(lab[i]), None if i is None else float(NHI[i])))
        A_, B_ = int(lab[a]), int(lab[b]); br = []
        for (x0, z0, l0, h0), (x1, z1, l1, h1) in zip(seq[:-1], seq[1:]):
            if l0 != l1: br.append((x0, z0, h0, l0, x1, z1, h1, l1))
        ent['끊김'] = br[:40]; ent['시작덩이'] = A_; ent['끝덩이'] = B_
    res['노선'].append(ent)
# 큰 길 덩이와 끝점 모음
keys = {'마을(1163,1564)': (1163, 1564), '마을 큰길 시작(1087,1589)': (1087, 1589), '성문(1210,1252)': (1210, 1252), '정상(1049,1207)': (1049, 1207),
        '둑길 북쪽(1319,1013)': (1319, 1013), '온천3(925,1471)': (925, 1471), '온천2(1301,1411)': (1301, 1411), '온천1(1069,701)': (1069, 701),
        '미니화산 북(1123,431)': (1123, 431), '미니화산 북동(1691,575)': (1691, 575)}
res['자리별_덩이'] = {k: (None if (i := node_at(*v, rad=2)) is None else [int(lab[i]), int(size[lab[i]]), float(NHI[i])]) for k, v in keys.items()}
tag = ('_'.join(PLANS) if PLANS else '정본')+('_엄격' if STRICT else '')
json.dump(res, open(hc.HERE/f'걷기_{tag}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=float)
print('마디', N, '덩이', nc)
for e in res['노선']:
    print(e['이름'], '이어짐' if e.get('이어짐') else '끊김', e.get('걸음', ''), '길밖', e.get('길밖_걸음', ''), '뛰기', e.get('온칸_뛰기', ''), (e.get('끊김') or [])[:6])
for k, v in res['자리별_덩이'].items(): print(k, v)
