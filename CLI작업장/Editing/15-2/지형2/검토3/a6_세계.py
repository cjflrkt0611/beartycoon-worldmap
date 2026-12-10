"""독립 검토 a6: 정본 세계를 읽기만 해서 ① 구멍 둘레 계단·난간 자리와 바뀐 칸 거리, ② 빈2 작은 바위·석재 바닥 둘레, ③ 땅 위 덮개(풀·꽃) 비율,
④ 깎는 열·못 바닥 밑 빈칸(동굴), ⑤ 지킬 곳 가까이 바뀐 칸 목록. 쓰기 함수는 부르지 않음."""
import os, sys, json, collections, numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
NATN = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud', 'deepslate', 'coal_ore', 'iron_ore', 'copper_ore',
        'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone'}
out = {}
def names(): return io.REG.names
def load(r):
    s = np.load(os.path.join(UP, r, '설계.npz')); d = np.load(os.path.join(UP, r, '판독.npz'))
    return s, d, [int(v) for v in s['origin']]
# ---------- ① 구멍 둘레
s1, d1, (BX0, BZ0) = load('빈1'); G1 = s1['G'].astype(int); N1 = s1['NEW'].astype(int); C1 = (N1 != G1) | (s1['WLV'] > -999)
V, (X0, Z0) = L.read_box(3180, 2270, 3290, 2380); nm = names()
nat = np.array([n in NATN or n.endswith('_ore') for n in nm])
plantish = np.array([n in ('air', 'cave_air', 'water', 'lava') or n.endswith(('_leaves', '_log', 'grass', '_flower', '_petals', 'fern', 'bush', '_sapling')) for n in nm])
art = ~nat & ~plantish
ys, zs, xs = np.nonzero(art[V]); cnt = collections.Counter(nm[V[y, z, x]] for y, z, x in zip(ys, zs, xs))
out['구멍둘레_인공블록'] = dict(cnt.most_common(15))
wall = np.array(['wall' in n for n in nm])[V]; wy, wz, wx = np.nonzero(wall)
if len(wy):
    WX, WZ = wx+X0, wz+Z0; rr = np.hypot(WX-3230, WZ-2324)
    out['난간담'] = dict(칸=int(len(wy)), Y=sorted(collections.Counter((wy-64).tolist()).items()), 반지름=[round(float(rr.min()), 1), round(float(rr.max()), 1)])
    # 난간 칸 둘레 바뀐 칸까지 거리, 난간 칸 열·이웃 열 높이 바뀜
    CHGd = nd.distance_transform_edt(~C1)
    dmin = min(CHGd[z-BZ0, x-BX0] for x, z in zip(WX, WZ)); out['난간에서_가장가까운바뀐칸'] = round(float(dmin), 1)
    # 난간 밑 땅(판독 G)과 난간 Y 관계: 땅 위 1칸에 서 있나
    rel = collections.Counter(int(y-64-G1[z-BZ0, x-BX0]) for y, x, z in zip(wy, WX, WZ)); out['난간Y-땅높이'] = sorted(rel.items())
st = np.array([('stairs' in n or 'brick' in n) for n in nm])[V]; sy, sz, sx = np.nonzero(st)
if len(sy):
    SXw, SZw = sx+X0, sz+Z0; rr = np.hypot(SXw-3230, SZw-2324)
    out['계단·벽돌'] = dict(칸=int(len(sy)), Y범위=[int(sy.min()-64), int(sy.max()-64)], 반지름=[round(float(rr.min()), 1), round(float(rr.max()), 1)],
                       땅위로나온칸_반지름20밖=int(((rr > 20) & (sy-64 > np.array([G1[z-BZ0, x-BX0] for x, z in zip(SXw, SZw)]))).sum()))
# ⑤ 인공(판독 ART) 6칸 안에서 바뀐 열
ART1 = d1['ART']; dA = nd.distance_transform_edt(~ART1)
zz, xx = np.nonzero(C1 & (dA <= 8)); lst = []
for z, x in zip(zz, xx): lst.append((int(x+BX0), int(z+BZ0), round(float(dA[z, x]), 1), int(N1[z, x]-G1[z, x])))
out['빈1_인공8칸안_바뀐열'] = lst[:40]; out['빈1_인공8칸안_바뀐열_수'] = len(lst)
# 그 인공 칸이 무엇인지(가장 가까운 것 몇 개)
if lst:
    xs_ = [q[0] for q in lst]; zs_ = [q[1] for q in lst]
    V2, (X2, Z2) = L.read_box(min(xs_)-10, min(zs_)-10, max(xs_)+10, max(zs_)+10); nm = names()
    nat = np.array([n in NATN or n.endswith('_ore') for n in nm]); plantish = np.array([n in ('air', 'cave_air', 'water', 'lava') or n.endswith(('_leaves', '_log', 'grass', '_flower', '_petals', 'fern', 'bush', '_sapling')) for n in nm])
    a2 = ~nat & ~plantish; yy, z2, x2 = np.nonzero(a2[V2])
    sel = [(int(x+X2), int(y-64), int(z+Z2), nm[V2[y, z, x]]) for y, z, x in zip(yy, z2, x2) if min(abs(x+X2-q[0])+abs(z+Z2-q[1]) for q in lst) <= 10]
    out['빈1_그인공블록'] = collections.Counter(q[3] for q in sel).most_common(10); out['빈1_그인공블록_예'] = sel[:10]
# ---------- ② 빈2 작은 바위·석재 바닥
s2, d2, (BX2, BZ2) = load('빈2'); G2 = s2['G'].astype(int); N2 = s2['NEW'].astype(int); C2 = N2 != G2
for nm_, (x0, z0, x1, z1) in (('작은바위', (2392, 2291, 2412, 2311)), ('석재바닥', (2262, 2155, 2297, 2204))):
    V3, (X3, Z3) = L.read_box(x0-6, z0-6, x1+6, z1+6); nm = names()
    nat = np.array([n in NATN or n.endswith('_ore') for n in nm]); plantish = np.array([n in ('air', 'cave_air', 'water', 'lava') or n.endswith(('_leaves', '_log', 'grass', '_flower', '_petals', 'fern', 'bush', '_sapling')) for n in nm])
    a3 = ~nat & ~plantish; yy, z3, x3 = np.nonzero(a3[V3])
    o = dict(블록=collections.Counter(nm[V3[y, z, x]] for y, z, x in zip(yy, z3, x3)).most_common(8))
    if len(yy):
        ax0, ax1, az0, az1 = int(x3.min()+X3), int(x3.max()+X3), int(z3.min()+Z3), int(z3.max()+Z3); o['인공상자'] = [ax0, az0, ax1, az1, int(yy.min()-64), int(yy.max()-64)]
        ZZ, XX = np.mgrid[BZ2:BZ2+G2.shape[0], BX2:BX2+G2.shape[1]]
        dx = np.maximum(np.maximum(ax0-XX, XX-ax1), 0); dz = np.maximum(np.maximum(az0-ZZ, ZZ-az1), 0); dd = np.hypot(dx, dz)
        for a, b in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 80)):
            m = (dd > a) & (dd <= b); o[f'둘레{a}-{b}칸_바뀐양(최소,평균,최대)'] = [int((N2-G2)[m].min()), round(float((N2-G2)[m].mean()), 2), int((N2-G2)[m].max())]
        # 인공 바로 옆 땅 높이 vs 인공 밑면
        ring = (dd > 0) & (dd <= 3); o['바로옆땅_전후'] = [int(np.median(G2[ring])), int(np.median(N2[ring]))]
    out['빈2_'+nm_] = o
# ---------- ③ 덮개(풀·꽃) 비율: 잔디 윗면 위 칸
cov = {}
for tag, (x0, z0) in (('빈1_동쪽들', (3560, 2000)), ('빈1_벼랑자리', (3330, 2380)), ('빈2_가운데', (2300, 2220)), ('빈2_구릉자리', (2330, 2380))):
    V4, (X4, Z4) = L.read_box(x0, z0, x0+95, z0+95); nm = names()
    nat = np.array([n in NATN or n.endswith('_ore') for n in nm])
    v = V4[:, z0-Z4:z0-Z4+96, x0-X4:x0-X4+96]; gy = 383-np.argmax(nat[v][::-1], 0)
    top = np.take_along_axis(v, gy[None], 0)[0]; above = np.take_along_axis(v, np.clip(gy+1, 0, 383)[None], 0)[0]
    g = np.array([n == 'grass_block' for n in nm])[top]
    c = collections.Counter(nm[a] for a in above[g]); tot = int(g.sum())
    cov[tag] = dict(잔디칸=tot, 위가공기=round(c.get('air', 0)/max(tot, 1), 3), 덮개종류=c.most_common(8))
out['덮개'] = cov
# ---------- ④ 깎는 열 밑 빈칸·못 바닥 밑
def under(r, s, G, N):
    BX0_, BZ0_ = [int(v) for v in s['origin']]; W = s['WLV']; cut = (N < G); zz, xx = np.nonzero(cut | (W > -999))
    if not len(zz): return {}
    res = collections.Counter(); ex = []
    for tz in range(zz.min()//128*128, zz.max()+1, 128):
        for tx in range(xx.min()//128*128, xx.max()+1, 128):
            m = (zz >= tz) & (zz < tz+128) & (xx >= tx) & (xx < tx+128)
            if not m.any(): continue
            V5, (X5, Z5) = L.read_box(BX0_+tx, BZ0_+tz, BX0_+tx+127, BZ0_+tz+127); nm = names()
            emp = np.array([n in ('air', 'cave_air', 'water', 'lava') for n in nm])
            for z, x in zip(zz[m], xx[m]):
                n_ = int(N[z, x]); col = V5[:, BZ0_+z-Z5, BX0_+x-X5]
                hole = [k for k in (1, 2, 3) if emp[col[n_-k+64]]]
                if hole: res['밑3칸안빈칸열'] += 1; ex.append((int(BX0_+x), n_, int(BZ0_+z), hole[0])) if len(ex) < 10 else None
                if W[z, x] > -999 and emp[col[n_-1+64]]: res['못바닥밑빈칸'] += 1
                res['본열'] += 1
    d = dict(res); d['예'] = ex; return d
out['빈1_깎는열밑'] = under('빈1', s1, G1, N1)
print(json.dumps(out, ensure_ascii=False, default=str))
json.dump(out, open(os.path.join(HERE, 'a6_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
