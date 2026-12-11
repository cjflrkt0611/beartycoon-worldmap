"""15-2 가운데 들 정본 검토 C·D 보정(12/11 사용자 고름). 사용: python -I -X utf8 k4_구릉바위옮김.py 보기|쓰기
C: 빈2 '가운데서' 구릉(설계 중심 2185,2252, 170×60, +9)을 북동쪽 (2230,2190) 둘레로 옮김.
   옛 자리: 빈2 쓰기 전 백업(가운데빈2_전) 블록으로 되돌림(옛 땅 높이·덮개·나무 그대로) → 둘레 들 높이.
   새 자리: f1_가운데들설계.py 의 구릉 식(같은 길이·폭·높이·난수 번호)·줄임(지킬 곳 둘레·가장자리)·얹기(덮개·나무 함께 올림)를 복사해 씀.
D: 빈1 벼랑 위 바위 무더기 4덩이(3327–3344, 2291–2323)를 걷어 둘레 지면으로(둘레 높이로 메운 매끈한 면, 잔디·흙, 둘레 덮개를 닮게),
   벼랑 밑 들 쪽 발치(구멍 반대쪽, 동쪽 낮은 들)에 같은 식(f1 rocks)의 바위 무더기를 세움.
칸 목록(x,y,z,전,후; 전 = 지금 정본 블록)을 만들어 16-0/나무섬흙/_쓰기공용.py 의 apply 로 보기/쓰기. 보기 결과·설계 자료는 구릉바위/ 에.
"""
import sys, json, math, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent; OUTD = HERE/'구릉바위'; OUTD.mkdir(exist_ok=True)
WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('w', WS/'Editing/16-0/나무섬흙/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.HERE = OUTD          # 보기 결과(json)를 16-0 폴더가 아닌 구릉바위/ 에 둠(공용 파일은 고치지 않음)
MODE = sys.argv[1] if len(sys.argv) > 1 else '보기'
assert MODE in ('보기', '쓰기')
TAG = '15-2_가운데구릉바위'
NEWC = (2230, 2190)            # 새 구릉 중심(사용자 고름)
# ------------------------------------------------------------------ 공통(f1 복사)
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad'}
DOUBLE = {'tall_grass', 'large_fern', 'peony', 'rose_bush', 'lilac', 'sunflower', 'tall_dry_grass_x'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'pale_moss_block', 'rooted_dirt'}
ROCKN = {'stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab', 'cave_vines', 'cave_vines_plant') for n in nm]))
    return nm, soft, leaf, log, tp, nat, wat, art
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def fbm(seed, scales, amps, shape):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
S = lambda s_, **k: io.REG.get('minecraft:'+s_, **k)
GR = S('grass_block', snowy='false'); DI = S('dirt'); ST = S('stone'); AN = S('andesite'); CD = S('coarse_dirt'); TU = S('tuff'); CB = S('cobblestone'); MC = S('mossy_cobblestone'); AIR = io.AIR
def ground(V, nat): return 383-np.argmax(nat[V][::-1], 0)          # y 칸 번호(+64)
def flood(H, seeds):
    S_ = seeds.copy(); S_[0, :] = S_[-1, :] = S_[:, 0] = S_[:, -1] = True
    mk = np.where(S_, H, 1e4)
    for _ in range(8000):
        m2 = np.where(S_, H, np.maximum(H, nd.minimum_filter(mk, 3)))
        if np.array_equal(m2, mk): break
        mk = m2
    return mk
def half_of(i): return io.REG.props[i].get('half')
def tidy_plants(V, Vc, rep, key):
    """두 칸 식물 반쪽·뜬 덮개 정리: 지금(Vc)과 달라진 곳 둘레에서 새로 생긴 것만 공기로."""
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    dbl = np.array([n in DOUBLE for n in nm]); hu = np.array([dbl[i] and half_of(i) == 'upper' for i in range(len(nm))]); hl = np.array([dbl[i] and half_of(i) == 'lower' for i in range(len(nm))])
    near = nd.binary_dilation((V != Vc).any(0), np.ones((3, 3), bool))
    nma = np.array(nm, dtype=object)
    def badmap(VV):
        U = hu[VV]; Lw = hl[VV]; same_dn = np.zeros(U.shape, bool); same_dn[1:] = nma[VV[:-1]] == nma[VV[1:]]
        same_up = np.zeros(U.shape, bool); same_up[:-1] = nma[VV[1:]] == nma[VV[:-1]]
        lw_dn = np.zeros(U.shape, bool); lw_dn[1:] = Lw[:-1]; up_up = np.zeros(U.shape, bool); up_up[:-1] = U[1:]
        badU = U & ~(lw_dn & same_dn); badL = Lw & ~(up_up & same_up)
        cov = soft[VV] & (VV != AIR) & ~wat[VV] & ~U
        sup = np.zeros(U.shape, bool); sup[1:] = ~(soft[VV[:-1]] | (VV[:-1] == AIR) | wat[VV[:-1]])
        return badU | badL | (cov & ~sup)
    bad0 = badmap(Vc)
    for it in range(4):
        bad = badmap(V) & near[None] & ~((V == Vc) & bad0)       # 지금 세계에 이미 있던 것(같은 자리 같은 블록)은 그대로 둠
        if not bad.any(): break
        rep[key+'_반쪽덮개정리'] = rep.get(key+'_반쪽덮개정리', 0)+int(bad.sum()); V[bad] = AIR
def tree_move_and_fill(V, gyV, dlt, protv, fill_col, rep, key):
    """f1 build 의 나무 옮기기(덩어리 밑동이 같은 만큼 움직이면 통째로, 다르면 가장 가까운 밑동을 따름) + 땅 채우기(fill_col) + 줄기 잃은 나무 걷기."""
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    V0b = V.copy(); Zn, Xn = gyV.shape
    tpV = tp[V]; logV = log[V]; above = np.arange(384)[:, None, None] > gyV[None]
    lab_t, kt = nd.label(tpV & above, np.ones((3, 3, 3), bool))
    bz_, bx_ = np.nonzero(np.take_along_axis(logV, np.clip(gyV+1, 0, 383)[None], 0)[0])
    by_ = gyV[bz_, bx_]+1; bl = lab_t[by_, bz_, bx_]; k_ = bl > 0; bz_, bx_, by_, bl = bz_[k_], bx_[k_], by_[k_], bl[k_]
    bdel = dlt[bz_, bx_]
    dmin = np.full(kt+1, 10**6); dmax = np.full(kt+1, -10**6); np.minimum.at(dmin, bl, bdel); np.maximum.at(dmax, bl, bdel)
    uni = (dmin == dmax) & (dmin != 0) & (dmin < 10**6)
    mixc = np.zeros(kt+1, bool); mixc[1:] = (dmin[1:] != dmax[1:]) & (dmin[1:] < 10**6)
    cells = np.nonzero(lab_t > 0); cl = lab_t[cells]
    mv_d = np.zeros(len(cl), int); sel = uni[cl].copy(); mv_d[sel] = dmin[cl[sel]]
    if mixc.any():
        bmask = np.zeros((Zn, Xn), bool); bmask[bz_[mixc[bl]], bx_[mixc[bl]]] = True
        _, (oz, ox) = nd.distance_transform_edt(~bmask, return_indices=True)
        mm = mixc[cl]; mv_d[mm] = dlt[oz[cells[1][mm], cells[2][mm]], ox[cells[1][mm], cells[2][mm]]]; sel[mm] = True
    sel &= ~protv[cells[1], cells[2]]
    mv = tuple(c[sel] for c in cells); mv_d = mv_d[sel]; nz_ = mv_d != 0; mv = tuple(c[nz_] for c in mv); mv_d = mv_d[nz_]
    ids = V[mv]; V[mv] = AIR; rep[key+'_나무칸옮김대상'] = int(len(ids)); rep[key+'_옮긴나무덩어리'] = int(len(np.unique(lab_t[cells][sel][nz_]))) if len(ids) else 0
    rep[key+'_벌집옮김'] = int(sum(nm[i] == 'bee_nest' for i in ids))
    fill_col(V)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    ny = mv[0]+mv_d; ok = (ny >= 0) & (ny < 384); put = np.zeros(len(ny), bool); put[ok] = soft[V[ny[ok], mv[1][ok], mv[2][ok]]]
    if len(ny):
        bm = np.zeros((Zn, Xn), bool); bm[bz_, bx_] = True
        _, (oz2, ox2) = nd.distance_transform_edt(~bm, return_indices=True)
        gid = oz2[mv[1], mv[2]]*Xn+ox2[mv[1], mv[2]]; u_, inv = np.unique(gid, return_inverse=True)
        drop = (np.bincount(inv, weights=~put)/np.bincount(inv) > 0.08)[inv]
        rep[key+'_나무걷음_자리막힘칸'] = int(drop.sum()); put &= ~drop
    V[ny[put], mv[1][put], mv[2][put]] = ids[put]
    MOVEDV = np.zeros(V.shape, bool); MOVEDV[ny[put], mv[1][put], mv[2][put]] = True
    # 줄기 잃은 나무 걷기(f1 과 같음)
    lf = tp[V] & ~log[V]; lg = log[V]; lf0 = tp[V0b] & ~log[V0b]; lg0 = log[V0b]
    lab_, k = nd.label(lf | lg, np.ones((3, 3, 3), bool)); lab0, k0 = nd.label(lf0 | lg0, np.ones((3, 3, 3), bool))
    if k:
        sup = ~(tp | soft | wat)
        def grounded(L_, K_, LG_, VV):
            gy_, gz_, gx_ = np.nonzero(LG_); okb = gy_ > 0; b_ = sup[VV[gy_[okb]-1, gz_[okb], gx_[okb]]]
            g_ = np.zeros(K_+1, bool); g_[np.unique(L_[gy_[okb][b_], gz_[okb][b_], gx_[okb][b_]])] = True; g_[0] = False; return g_
        S6 = nd.generate_binary_structure(3, 1)
        def leaning(L_, K_, VV, LG_):
            t_ = np.zeros(K_+1, bool); t_[np.unique(L_[nd.binary_dilation(sup[VV], S6) & (L_ > 0)])] = True
            hl_ = np.zeros(K_+1, bool); hl_[np.unique(L_[LG_ & (L_ > 0)])] = True; t_[0] = False; return t_ & ~hl_
        anym = np.zeros(k+1, bool); anym[lab_[MOVEDV & (lab_ > 0)]] = True; anym[0] = False
        okn = grounded(lab_, k, lg, V) | leaning(lab_, k, V, lg); ok0 = grounded(lab0, k0, lg0, V0b) | leaning(lab0, k0, V0b, lg0)
        fl_ = (lf | lg) & ~okn[lab_] & (ok0[lab0] | anym[lab_]) & ~protv[None]
        rep[key+'_뜬나무걷음'] = int(fl_.sum()); V[fl_] = AIR
def cover_of(col, g, soft, wat):
    c = []
    for y in range(g+1, min(g+4, 384)):
        if col[y] != AIR and soft[col[y]] and not wat[col[y]]: c.append(col[y])
        else: break
    return c
def cells_of(V, Vc, X0, Z0):
    d_ = np.nonzero(V != Vc); K = io.REG.keys
    return [dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=K[Vc[y, z, x]], 후=K[V[y, z, x]]) for y, z, x in zip(*d_)]
def floating_solid(V, nat, art, y0):
    """뜬 땅·돌: y0 위에서 땅(자연·인공) 칸을 26방으로 이어 바닥(y0)에 닿지 않는 덩이 칸 수"""
    sol = (nat[V] | art[V])[y0:]
    lab, n = nd.label(sol, np.ones((3, 3, 3), bool))
    if not n: return 0
    grounded = np.zeros(n+1, bool); grounded[np.unique(lab[0])] = True; grounded[0] = True
    return int((~grounded[lab] & sol).sum())
REP = {}
CELLS = []
SAVE = {}
# ================================================================== C. 빈2 '가운데서' 구릉
d2 = np.load(HERE/'빈2_2판/설계.npz'); G2, N2, PROT2, ROCK2 = d2['G'], d2['NEW'], d2['PROT'], d2['ROCKM']; BX0, BZ0 = [int(v) for v in d2['origin']]; SZ, SX = G2.shape
BX1, BZ1 = BX0+SX, BZ0+SZ
CHG2 = N2 != G2
lab2, _ = nd.label(CHG2, np.ones((3, 3), bool)); OLD = lab2 == lab2[2252-BZ0, 2185-BX0]
KX0, KZ0, KX1, KZ1 = 2040, 2090, 2380, 2330            # 읽는 상자(옛·새 구릉 + 둘레 나무 여유)
V, (X0, Z0) = L.read_box(KX0, KZ0, KX1, KZ1); Vc = V.copy()
B, _ = L.read_box(KX0, KZ0, KX1, KZ1, base=WS/'백업/15-2/가운데빈2_전/region')
Zn, Xn = V.shape[1:]
zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn)
iz, ix = np.ix_(np.clip(zs-BZ0, 0, SZ-1), np.clip(xs-BX0, 0, SX-1))
inb = ((zs >= BZ0) & (zs < BZ1))[:, None] & ((xs >= BX0) & (xs < BX1))[None]
OLDv = OLD[iz, ix] & inb
# C-1 옛 자리 되돌림: 옛 구릉 덩이(+6칸, 옮겨 올린 나무 수관 포함)에서 지금 ≠ 백업 인 칸을 백업 블록으로
rv = nd.binary_dilation(OLDv, np.ones((13, 13), bool))
dif = (V != B) & rv[None]
V[dif] = B[dif]; REP['C_옛자리_되돌린칸'] = int(dif.sum()); REP['C_옛자리_되돌린열'] = int(dif.any(0).sum())
nm, soft, leaf, log, tp, nat, wat, art = luts()
gyB = ground(V, nat)-64                       # 되돌린 뒤 지면
REP['C_되돌린뒤_옛자리지면=옛땅'] = f"{int(((gyB == G2[iz, ix]) & OLDv).sum())}/{int(OLDv.sum())}"
# C-2 새 구릉 설계(빈2 상자 전체 크기 배열에서 f1 식 그대로, 구릉 하나만)
XX, ZZ = np.mgrid[BZ0:BZ1, BX0:BX1][::-1]
Gb = np.where(OLD, G2, N2).astype(int)         # 되돌린 뒤 빈2 지면(옛 자리 = 옛 땅, 나머지 = 지금)
ROADm = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ1, BX0:BX1] > 0
BOXm = np.zeros(G2.shape, bool)
for b in json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')):
    x1_, z1_, x2_, z2_ = b['box'][:4]
    BOXm |= (XX >= min(x1_, x2_)-4) & (XX <= max(x1_, x2_)+4) & (ZZ >= min(z1_, z2_)-4) & (ZZ <= max(z1_, z2_)+4)
# 지금 세계에서 읽은 인공·물(상자 안)도 지킬 곳에 더함
ARTn = np.zeros(G2.shape, bool); WATn = np.zeros(G2.shape, bool)
yy = np.arange(384)[:, None, None]; gV = ground(Vc, nat)
artv = (art[Vc] & (yy > gV[None]-12)).any(0); watv = (wat[Vc] & (yy >= gV[None]-1)).any(0)
ARTn[iz, ix] |= artv & inb; WATn[iz, ix] |= watv & inb
PROT_SOFT = PROT2 | nd.binary_dilation(ARTn, np.ones((9, 9), bool)) | nd.binary_dilation(WATn, np.ones((13, 13), bool)) | nd.binary_dilation(ROADm, np.ones((9, 9), bool)) | BOXm
dP = nd.distance_transform_edt(~PROT_SOFT)
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
Gs = nd.median_filter(Gb, 5).astype(float)
BXc, BZc = 2730, 2120; i = 1; nm_, cx, cz, Lh, Wh, Hh = '가운데서', NEWC[0], NEWC[1], 170, 30, 9
g = np.random.default_rng(80+i); an = np.arctan2(BZc-cz, BXc-cx)+g.normal(0, 0.12)
wx, wz = 0.14*Wh*fbm(90+i, (Wh/2.5, Wh/7), (1, .5), G2.shape), 0.14*Wh*fbm(95+i, (Wh/2.5, Wh/7), (1, .5), G2.shape)
xx_, zz_ = XX-cx+wx, ZZ-cz+wz
u = (xx_*np.cos(an)+zz_*np.sin(an))/(Lh/2); v = (-xx_*np.sin(an)+zz_*np.cos(an))
v = v-g.uniform(-0.25, 0.25)*Wh*u*u; t = -u; pk = g.uniform(0.45, 0.68)
a_ = np.where(t < pk, sstep((t+1)/(1+pk))**1.2, sstep((1-t)/(1-pk))**0.7)
w_ = Wh*(0.55+0.45*sstep(1-np.abs(u)))*(1+0.12*fbm(100+i, (30, 10), (1, .5), G2.shape))
b_ = sstep(1-np.abs(v)/w_)
hh = Hh*a_*b_*(1+0.12*fbm(105+i, (20, 7), (1, .5), G2.shape))
D_h = hh*(np.abs(u) < 1.05)
DPW = np.where(PROT_SOFT, 0, np.maximum(dP+10*fbm(990, (20, 8), (1, .5), G2.shape), 0.5))
LF = 14+1.2*nd.gaussian_filter(np.abs(D_h), 6)
FADE = sstep(np.minimum(DPW, dP*1.6)/LF)*EF
DEL = nd.gaussian_filter(D_h*FADE, 1.0); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
NEWh = np.where(PROT_SOFT, Gb, Gb+np.round(DEL)).astype(int)
# 새로 생긴 닫힌 웅덩이 메움(원래 웅덩이 깊이까지만 남김, f1 newfill 과 같음)
sub = (slice(KZ0-BZ0, KZ1-BZ0), slice(KX0-BX0, KX1-BX0))
seed_ = WATn[sub]
GF = flood(Gb[sub].astype(float), seed_); NF = flood(NEWh[sub].astype(float), seed_)
AREA = nd.binary_dilation(NEWh[sub] != Gb[sub], np.ones((15, 15), bool)) & ~PROT_SOFT[sub]
add = np.round(np.where(AREA, NF-np.clip(GF-Gb[sub], 0, None)-NEWh[sub], 0).clip(0, None)).astype(int)
NEWh[sub] += add; REP['C_새웅덩이메움'] = dict(칸=int((add > 0).sum()), 최대=int(add.max()))
FP4 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool)
for _ in range(2):          # 올린 곳 둘레에 반올림으로 생긴 1칸 꺼진 열·솟은 열은 이웃 높이로(지금 땅에 원래 있던 것은 그대로)
    zone = nd.binary_dilation(NEWh != Gb, np.ones((3, 3), bool)) & ~PROT_SOFT
    mn, mx = nd.minimum_filter(NEWh, footprint=FP4), nd.maximum_filter(NEWh, footprint=FP4)
    mn0, mx0 = nd.minimum_filter(Gb, footprint=FP4), nd.maximum_filter(Gb, footprint=FP4)
    pit = zone & (NEWh < mn) & ~(Gb < mn0); bump = zone & (NEWh > mx) & ~(Gb > mx0) & (NEWh > Gb)
    NEWh = np.where(pit, mn, np.where(bump, np.maximum(mx, Gb), NEWh)); REP['C_1칸턱고름'] = REP.get('C_1칸턱고름', 0)+int(pit.sum()+bump.sum())
RAISE = NEWh > Gb
zz2, xx2 = np.nonzero(RAISE)
REP['C_새구릉'] = dict(중심=list(NEWC), 방향=round(float(np.degrees(an)), 1), 올린열=int(RAISE.sum()), 최대올림=int((NEWh-Gb).max()), x=[int(xx2.min()+BX0), int(xx2.max()+BX0)], z=[int(zz2.min()+BZ0), int(zz2.max()+BZ0)],
                   가운데=[int(round(xx2.mean()+BX0)), int(round(zz2.mean()+BZ0))], 지킬곳까지_최소=round(float(dP[RAISE].min()), 1), 옛설계바뀐곳과겹침열=int((RAISE & CHG2 & ~OLD).sum()))
# C-3 블록 얹기(올림만): 덮개(풀·꽃·두 칸 식물)는 먼저 걷고 새 땅 위에 그대로 다시 놓음, 나무는 함께 올림
NWv = np.where(inb, NEWh[iz, ix], 0); GBv = np.where(inb, Gb[iz, ix], 0)
gyV = ground(V, nat)
ok_col = inb & (NWv > GBv) & (gyV-64 == GBv)
REP['C_판독과다른열_건너뜀'] = int((inb & (NWv > GBv) & (gyV-64 != GBv)).sum())
dltv = np.where(ok_col, NWv-GBv, 0)
MATN = fbm(77, (3, 1.2), (1, .5), G2.shape); CDN = fbm(78, (4, 1.5), (1, .5), G2.shape)
MTv, CDv = MATN[iz, ix], CDN[iz, ix]
protv = ~inb | PROT_SOFT[iz, ix]
def fill_hill(V):
    nm, soft, leaf, log, tp, nat, wat, art = luts(); n = collections.Counter()
    for z_, x_ in zip(*np.nonzero(ok_col)):
        col = V[:, z_, x_]; g_ = int(GBv[z_, x_]); nw = int(NWv[z_, x_]); gzF, gxF = z_+Z0-BZ0, x_+X0-BX0
        mt = MTv[z_, x_]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU; cdq = CDv[z_, x_] > 0.6
        steep = max(abs(int(NEWh[min(gzF+1, SZ-1), gxF])-int(NEWh[max(gzF-1, 0), gxF])), abs(int(NEWh[gzF, min(gxF+1, SX-1)])-int(NEWh[gzF, max(gxF-1, 0)])))
        topwas = col[g_+64]; cover = cover_of(col, g_+64, soft, wat)
        for k_ in range(len(cover)): col[g_+65+k_] = AIR
        for y in range(g_+1, nw+1):
            c_ = col[y+64]
            if tp[c_] and not log[c_]: n['메움_잎묻음'] += 1
            elif not (soft[c_] or c_ == AIR): n['메움_막힘'] += 1; continue
            d_ = nw-y
            if d_ == 0: b = (topwas if nm[topwas] in SOIL else ROCK) if steep <= 2 else ROCK if steep >= 4 else (CD if cdq else GR)
            elif d_ <= 3: b = DI if steep < 4 else ROCK
            else: b = ROCK if mt > 1.0 else ST
            col[y+64] = b
        if nm[col[g_+64]] in ('grass_block', 'podzol', 'moss_block', 'pale_moss_block'): col[g_+64] = DI
        n['메움칸'] += nw-g_
        if cover and nm[col[nw+64]] in SOIL:
            for k_, c_ in enumerate(cover):
                if col[nw+65+k_] == AIR: col[nw+65+k_] = c_
                else: n['덮개_놓을자리막힘'] += 1; break
            n['덮개옮김열'] += 1
        V[:, z_, x_] = col
    REP['C_얹기'] = dict(n)
tree_move_and_fill(V, gyV, dltv, protv, fill_hill, REP, 'C')
# 옆면 흙 → 돌(이웃보다 3칸↑, 바꾼 칸만)
nm, soft, leaf, log, tp, nat, wat, art = luts()
dirtish = np.array([q in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol') for q in nm])
topV = ground(V, nat); nside = 0
for z_, x_ in zip(*np.nonzero(ok_col)):
    if not (0 < z_ < Zn-1 and 0 < x_ < Xn-1): continue
    lo = min(topV[z_+1, x_], topV[z_-1, x_], topV[z_, x_+1], topV[z_, x_-1]); t_ = topV[z_, x_]
    if t_-lo < 3: continue
    mt = MTv[z_, x_]; RK = ST if mt < 0.35 else AN if mt < 1.0 else TU
    for y in range(lo+1, t_):
        if dirtish[V[y, z_, x_]]: V[y, z_, x_] = RK; nside += 1
REP['C_옆면돌'] = nside
tidy_plants(V, Vc, REP, 'C')
# C 검사(되돌림+새 구릉 뒤 상자 안)
nm, soft, leaf, log, tp, nat, wat, art = luts()
chg = (V != Vc); chcol = chg.any(0)
gA = ground(V, nat)-64; gC = ground(Vc, nat)-64
REP['C_검사'] = dict(
    바뀐칸=int(chg.sum()), 바뀐열=int(chcol.sum()), 지면바뀐열=int((gA != gC).sum()), 지면낮춤열=int((gA < gC).sum()), 지면올림열=int((gA > gC).sum()),
    인공칸바뀜=int((chg & (art[V] | art[Vc])).sum()), 물칸바뀜=int((chg & (wat[V] | wat[Vc])).sum()),
    지킬곳열바뀜=int((chcol & protv & inb).sum()), 길열바뀜=int((chcol & ROADm[iz, ix] & inb).sum()), 설치상자열바뀜=int((chcol & BOXm[iz, ix] & inb).sum()),
    물13칸안바뀐열=int((chcol & nd.binary_dilation(watv, np.ones((13, 13), bool))).sum()),
    최고Y_전=int(gC[chcol].max()) if chcol.any() else None, 최고Y_후=int(gA[chcol].max()) if chcol.any() else None,
    새지면_설계와다른열=int(((gA != np.where(inb, NEWh[iz, ix], gA)) & (ok_col | OLDv)).sum()))
ymin = int(min(gA.min(), gC.min()))-8+64
REP['C_검사']['뜬땅칸'] = dict(전=floating_solid(Vc, nat, art, ymin), 후=floating_solid(V, nat, art, ymin))
dbl = np.array([n in DOUBLE for n in nm]); hu = np.array([dbl[k] and half_of(k) == 'upper' for k in range(len(nm))])
def lone_upper(VV):
    U = hu[VV]; below = np.zeros(U.shape, bool); below[1:] = np.array(nm)[VV[:-1]] == np.array(nm)[VV[1:]]; return int((U & ~below).sum())
REP['C_검사']['윗동만'] = dict(전=lone_upper(Vc), 후=lone_upper(V))
leafonly = lambda VV: None
CELLS += cells_of(V, Vc, X0, Z0)
SAVE.update(C_X0=X0, C_Z0=Z0, C_gB=gC.astype(np.int16), C_gA=gA.astype(np.int16), C_topB=np.take_along_axis(Vc, (gC+64)[None], 0)[0], C_topA=np.take_along_axis(V, (gA+64)[None], 0)[0])
# 구릉 배치 재기(구릉 덩이 가운데): 지금 설계의 다른 넷 + 새 가운데서
cent = {}
for nm2, (qx, qz) in (('북서', (2150, 2060)), ('가운데', (2395, 2388)), ('동', (2480, 2180)), ('남서', (2190, 2432))):
    m_ = lab2 == lab2[qz-BZ0, qx-BX0]; a2, b2 = np.nonzero(m_); cent[nm2] = (float(b2.mean()+BX0), float(a2.mean()+BZ0))
cent['가운데서_옛'] = (float(np.nonzero(OLD)[1].mean()+BX0), float(np.nonzero(OLD)[0].mean()+BZ0))
cent['가운데서_새'] = (float(xx2.mean()+BX0), float(zz2.mean()+BZ0))
def nn(names):
    P = np.array([cent[k] for k in names]); D = np.hypot(*(P[:, None]-P[None]).transpose(2, 0, 1)); np.fill_diagonal(D, 1e9); return {k: round(float(D[j].min())) for j, k in enumerate(names)}
REP['C_배치'] = dict(
    가운데=[f'{k} ({v[0]:.0f},{v[1]:.0f})' for k, v in cent.items()],
    서쪽셋_간격_전=[round(math.dist(cent['북서'], cent['가운데서_옛'])), round(math.dist(cent['가운데서_옛'], cent['남서']))],
    서쪽셋_간격_후=[round(math.dist(cent['북서'], cent['가운데서_새'])), round(math.dist(cent['가운데서_새'], cent['남서'])), round(math.dist(cent['북서'], cent['남서']))],
    이웃거리_전=nn(['북서', '가운데서_옛', '가운데', '동', '남서']), 이웃거리_후=nn(['북서', '가운데서_새', '가운데', '동', '남서']))
# 굽음비: 가운데 점이 양끝을 이은 선에서 떨어진 거리 / 양끝 거리(검토 값과 같은 정의)
def bend2(A, Bm, C):
    A, Bm, C = map(np.array, (A, Bm, C)); ch = C-A; return abs(ch[0]*(Bm-A)[1]-ch[1]*(Bm-A)[0])/np.linalg.norm(ch)**2
REP['C_배치']['서쪽셋_굽음비_전'] = round(bend2(cent['북서'], cent['가운데서_옛'], cent['남서']), 3)
REP['C_배치']['서쪽셋_굽음비_후'] = round(bend2(cent['북서'], cent['가운데서_새'], cent['남서']), 3)
del V, Vc, B
# ================================================================== D. 빈1 벼랑 위 바위 → 벼랑 밑
d1 = np.load(HERE/'빈1_2판/설계.npz'); G1, N1, R1, P1, W1 = d1['G'], d1['NEW'], d1['ROCKM'], d1['PROT'], d1['WLV']; AX0, AZ0 = [int(v) for v in d1['origin']]; SZ1, SX1 = G1.shape
lr, _ = nd.label(nd.binary_dilation(R1, np.ones((5, 5), bool))); RM = (lr == lr[2308-AZ0, 3333-AX0]) & R1
KX0, KZ0, KX1, KZ1 = 3290, 2250, 3440, 2370
V, (X0, Z0) = L.read_box(KX0, KZ0, KX1, KZ1); Vc = V.copy(); Zn, Xn = V.shape[1:]
zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn); iz, ix = np.ix_(zs-AZ0, xs-AX0)
RMv = RM[iz, ix]; G1v = G1[iz, ix]; N1v = N1[iz, ix]; P1v = P1[iz, ix]; W1v = W1[iz, ix]
nm, soft, leaf, log, tp, nat, wat, art = luts()
gC = ground(Vc, nat)-64
REP['D_옛바위'] = dict(칸=int(RMv.sum()), 지면=f"설계와같음 {int(((gC == N1v) & RMv).sum())}/{int(RMv.sum())}", 덩이=[int(q) for q in nd.sum(RMv, nd.label(RMv)[0], range(1, nd.label(RMv)[1]+1))],
                   맨위재질=dict(collections.Counter(nm[q] for q in np.take_along_axis(Vc, (gC+64)[None], 0)[0][RMv])))
# D-1 옛 자리 높이: 바위 칸을 둘레 지면에서 고르게 메운 면(라플라스 메움)
H = gC.astype(float); T_ = H.copy(); msk = RMv.copy()
T_[msk] = np.median(H[nd.binary_dilation(msk, np.ones((3, 3), bool)) & ~msk])
for _ in range(3000):
    avg = (np.roll(T_, 1, 0)+np.roll(T_, -1, 0)+np.roll(T_, 1, 1)+np.roll(T_, -1, 1))/4
    T_ = np.where(msk, avg, H)
TGT = np.where(msk, np.minimum(np.round(T_), H), H).astype(int)
FP4 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool)
for _ in range(2):          # 메운 면에 반올림으로 생긴 1칸 꺼진 열은 이웃 높이로
    mn = nd.minimum_filter(TGT, footprint=FP4); pit = msk & (TGT < mn); TGT = np.where(pit, np.minimum(mn, H.astype(int)), TGT)
REP['D_옛자리_새높이'] = dict(전=[int(gC[RMv].min()), int(gC[RMv].max())], 후=[int(TGT[RMv].min()), int(TGT[RMv].max())], 원래땅=[int(G1v[RMv].min()), int(G1v[RMv].max())])
MATN1 = fbm(77, (3, 1.2), (1, .5), G1.shape); MT1 = MATN1[iz, ix]; CDN1 = fbm(78, (4, 1.5), (1, .5), G1.shape); CD1 = CDN1[iz, ix]
rng = np.random.default_rng(4401)
ring = nd.binary_dilation(RMv, np.ones((21, 21), bool)) & ~nd.binary_dilation(RMv, np.ones((5, 5), bool)) & (gC == N1v) & ~P1v
rz, rx = np.nonzero(ring)
n_ = collections.Counter()
for z_, x_ in zip(*np.nonzero(RMv)):
    col = V[:, z_, x_]; top = int(gC[z_, x_]); T = int(TGT[z_, x_]); g0 = int(G1v[z_, x_])
    steep = max(abs(int(TGT[min(z_+1, Zn-1), x_])-int(TGT[max(z_-1, 0), x_])), abs(int(TGT[z_, min(x_+1, Xn-1)])-int(TGT[z_, max(x_-1, 0)])))
    for y in range(T+1, top+4):
        if col[y+64] != AIR and (soft[col[y+64]] or nat[col[y+64]]): col[y+64] = AIR; n_['걷은칸'] += 1
    mt = MT1[z_, x_]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU
    col[T+64] = GR if steep <= 2 else ROCK if steep >= 4 else (CD if CD1[z_, x_] > 0.6 else GR)
    for y in range(T-3, T):
        if y > g0 or nm[col[y+64]] in ('cobblestone', 'mossy_cobblestone'): col[y+64] = DI if steep < 4 else ROCK
    for y in range(g0+1, T-3):
        if nm[col[y+64]] in ('cobblestone', 'mossy_cobblestone'): col[y+64] = ST
    if nm[col[T+64]] == 'grass_block':          # 덮개: 둘레(4–10칸) 안 바뀐 땅 아무 열의 덮개를 그대로(비율이 둘레와 같아짐)
        k = rng.integers(len(rx)); cz_, cx_ = rz[k], rx[k]; cv = cover_of(Vc[:, cz_, cx_], gC[cz_, cx_]+64, soft, wat)
        for k_, c_ in enumerate(cv):
            if col[T+65+k_] == AIR: col[T+65+k_] = c_
            else: break
        n_['덮개' + ('있음' if cv else '없음')] += 1
    V[:, z_, x_] = col
REP['D_옛자리'] = dict(n_)
# D-2 새 자리: 벼랑 밑 들 쪽(동쪽) 발치. 10칸 안에 6칸↑ 높은 땅(벼랑)이 있고, 발밑 둘레 3칸이 고른(±1) 낮은 들, 지킬 곳·물·나무 밖.
gN = ground(V, nat)-64
tree_col = (tp[V] & (np.arange(384)[:, None, None] > (gN+64)[None])).any(0)
hiN = nd.maximum_filter(gN, footprint=np.hypot(*np.mgrid[-10:11, -10:11]) <= 10)
flat = (nd.maximum_filter(gN, 7)-nd.minimum_filter(gN, 7)) <= 2
cand = (hiN-gN >= 7) & flat & ~P1v & (W1v == -999) & ~nd.binary_dilation(tree_col, np.ones((9, 9), bool)) & ~nd.binary_dilation(RMv, np.ones((31, 31), bool))
cand &= (xs[None] > 3345) & (xs[None] < 3420) & (zs[:, None] > 2275) & (zs[:, None] < 2340)
REP['D_새자리후보칸'] = int(cand.sum())
cz0, cx0 = np.unravel_index(np.argmin(np.where(cand, np.hypot(xs[None]-3372, zs[:, None]-2300), 1e9)), cand.shape)
CX, CZ = int(xs[cx0]), int(zs[cz0])
# 바위 무더기(f1 rocks 식): 3–6덩이, 다른 크기·간격. 벼랑에 기대 쌓이도록 중심을 벼랑 쪽(서쪽)으로 조금 당긴 분포
EYE = (3290, 84.62, 2300)
def eye_vis(Hh_, cols):
    """구멍 테두리 눈에서 각 바위 열 꼭대기가 보이나(앞 지형보다 높은 각) / 하늘선이 되나(뒤 지형까지 보다 높음)"""
    vis = sky = 0
    for z_, x_ in cols:
        X, Z = xs[x_]+0.5, zs[z_]+0.5; dx, dz = X-EYE[0], Z-EYE[2]; Dd = math.hypot(dx, dz)
        ang = (Hh_[z_, x_]+1-EYE[1])/Dd
        ts = np.arange(2, Dd-0.7, 0.5); px = ((EYE[0]+dx*ts/Dd)-X0).astype(int); pz = ((EYE[2]+dz*ts/Dd)-Z0).astype(int)
        okk = (px >= 0) & (px < Xn) & (pz >= 0) & (pz < Zn)
        front = ((Hh_[pz[okk], px[okk]]+1-EYE[1])/ts[okk]).max() if okk.any() else -9
        if ang > front:
            vis += 1
            ts2 = np.arange(Dd+1, Dd+120, 0.5); px2 = ((EYE[0]+dx*ts2/Dd)-X0).astype(int); pz2 = ((EYE[2]+dz*ts2/Dd)-Z0).astype(int)
            ok2 = (px2 >= 0) & (px2 < Xn) & (pz2 >= 0) & (pz2 < Zn)
            back = ((Hh_[pz2[ok2], px2[ok2]]+1-EYE[1])/ts2[ok2]).max() if ok2.any() else -9
            if ang > back: sky += 1
    return vis, sky
REP['D_옛바위_눈'] = dict(zip(('보이는열', '하늘선열'), eye_vis(gC, list(zip(*np.nonzero(RMv))))))
best = None
for seed in range(500, 560):
    gg = np.random.default_rng(seed); nb = int(gg.integers(4, 6)); NEWr = gN.copy(); ROCKm = np.zeros(gN.shape, bool); okall = True; blobs = []
    for _ in range(nb):
        bx, bz = CX+gg.normal(-2, 6), CZ+gg.normal(0, 8); a, b = gg.uniform(2.5, 6.5), gg.uniform(2, 4.5); hb = min(gg.uniform(2.5, 6)*(a/6)**0.5, 0.8*b+0.6); an = gg.uniform(0, np.pi)
        x0r, z0r = int(bx-8)-X0, int(bz-8)-Z0
        if x0r < 0 or z0r < 0 or x0r+17 > Xn or z0r+17 > Zn: okall = False; break
        sl = (slice(z0r, z0r+17), slice(x0r, x0r+17)); xq, zq = xs[x0r:x0r+17][None]-bx, zs[z0r:z0r+17][:, None]-bz
        u_ = (xq*np.cos(an)+zq*np.sin(an))/a; v_ = (-xq*np.sin(an)+zq*np.cos(an))/b
        h = hb*np.clip(1-u_*u_-v_*v_, 0, None)**0.5*(1+0.12*nd.gaussian_filter(gg.standard_normal(u_.shape), 1.2).clip(-2, 2))
        base = gN[int(round(bz))-Z0, int(round(bx))-X0]
        top = np.where(h >= 0.6, np.maximum(NEWr[sl], np.round(np.minimum(NEWr[sl]+h, base+hb))), NEWr[sl])
        okm = ~P1v[sl] & (W1v[sl] == -999) & ~tree_col[sl]
        prev = NEWr[sl].copy(); NEWr[sl] = np.where(okm, top, NEWr[sl]); ROCKm[sl] |= okm & (top > prev); blobs.append((round(bx), round(bz), round(a, 1), round(b, 1), round(hb, 1)))
    if not okall: continue
    labr, nbl = nd.label(ROCKm); sizes = sorted([int(q) for q in nd.sum(ROCKm, labr, range(1, nbl+1))], reverse=True)
    tot = int(ROCKm.sum()); hmax = int((NEWr-gN)[ROCKm].max()) if tot else 0
    # 지느러미: 덩이 높이 ≥ 짧은 폭
    fin = 0
    for j in range(1, nbl+1):
        m_ = labr == j; hgt = int((NEWr-gN)[m_].max()); zz_, xx_ = np.nonzero(m_)
        P_ = np.c_[xx_, zz_].astype(float); P_ -= P_.mean(0); ev = np.linalg.eigvalsh(np.cov(P_.T)) if len(P_) > 2 else np.array([0, 0])
        short = 4*math.sqrt(max(ev[0], 0)) if len(P_) > 2 else 1
        if hgt >= short: fin += 1
    vis, sky = eye_vis(NEWr, list(zip(*np.nonzero(ROCKm))))
    sc = abs(tot-218)/218 + (0 if 3 <= nbl <= 5 else 1) + fin*2 + sky*0.5 + (0 if hmax <= 6 else 1)
    if best is None or sc < best[0]: best = (sc, seed, NEWr, ROCKm, dict(씨앗=seed, 덩이수=nbl, 덩이칸=sizes, 칸=tot, 최고높이=hmax, 지느러미=fin, 보이는열=vis, 하늘선열=sky, 덩이식=blobs))
_, seed, NEWr, ROCKm, info = best
REP['D_새바위'] = dict(가운데=[CX, CZ], 발밑Y=int(gN[cz0, cx0]), 벼랑마루까지높이=int(hiN[cz0, cx0]-gN[cz0, cx0]), **info)
n_ = collections.Counter()
for z_, x_ in zip(*np.nonzero(ROCKm)):
    col = V[:, z_, x_]; g_ = int(gN[z_, x_]); nw = int(NEWr[z_, x_]); mt = MT1[z_, x_]
    for y in range(g_+1, min(g_+4, 384-64)):
        if col[y+64] != AIR and soft[col[y+64]] and not wat[col[y+64]]: col[y+64] = AIR; n_['덮개걷음'] += 1
    for y in range(g_+1, nw+1):
        if not (soft[col[y+64]] or col[y+64] == AIR): n_['막힘'] += 1; continue
        col[y+64] = MC if mt > 1.1 else CB if mt > 0.5 else AN if mt > -0.2 else ST; n_['바위칸'] += 1
    if nm[col[g_+64]] in ('grass_block', 'podzol', 'moss_block'): col[g_+64] = DI
    V[:, z_, x_] = col
REP['D_새자리'] = dict(n_)
tidy_plants(V, Vc, REP, 'D')
nm, soft, leaf, log, tp, nat, wat, art = luts()
chg = (V != Vc); chcol = chg.any(0); gA = ground(V, nat)-64
REP['D_검사'] = dict(바뀐칸=int(chg.sum()), 바뀐열=int(chcol.sum()), 인공칸바뀜=int((chg & (art[V] | art[Vc])).sum()), 물칸바뀜=int((chg & (wat[V] | wat[Vc])).sum()),
                   지킬곳열바뀜=int((chcol & P1v).sum()), 못열바뀜=int((chcol & (W1v > -999)).sum()), 나무칸바뀜=int((chg & (tp[V] | tp[Vc])).sum()),
                   물13칸안바뀐열=int((chcol & nd.binary_dilation((wat[Vc] & (np.arange(384)[:, None, None] >= (gC+63)[None])).any(0), np.ones((13, 13), bool))).sum()),
                   최고Y_전=int(gC[chcol].max()), 최고Y_후=int(gA[chcol].max()))
ymin = int(min(gA.min(), gC.min()))-8+64
REP['D_검사']['뜬땅칸'] = dict(전=floating_solid(Vc, nat, art, ymin), 후=floating_solid(V, nat, art, ymin))
dbl = np.array([n in DOUBLE for n in nm]); hu = np.array([dbl[k] and half_of(k) == 'upper' for k in range(len(nm))])
REP['D_검사']['윗동만'] = dict(전=lone_upper(Vc), 후=lone_upper(V))
REP['D_검사']['눈_바위'] = dict(전=REP['D_옛바위_눈'], 후=dict(보이는열=info['보이는열'], 하늘선열=info['하늘선열']))
CELLS += cells_of(V, Vc, X0, Z0)
SAVE.update(D_X0=X0, D_Z0=Z0, D_gB=gC.astype(np.int16), D_gA=gA.astype(np.int16), D_topB=np.take_along_axis(Vc, (gC+64)[None], 0)[0], D_topA=np.take_along_axis(V, (gA+64)[None], 0)[0])
np.savez_compressed(OUTD/'k4_설계.npz', keys=np.array(io.REG.keys), **SAVE)
json.dump(REP, open(OUTD/'k4_설계수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
json.dump(CELLS, open(OUTD/'k4_칸목록.json', 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(REP, ensure_ascii=False))
print('칸', len(CELLS))
w.apply(CELLS, TAG, MODE)
