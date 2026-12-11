"""16-0 19-7 가운데 들 서쪽 빈3·빈4 칸 설계(세계 쓰기 0). 15-2 f1_가운데들설계.py(빈1·빈2 정본 쓴 것)를 본보기로 같은 방식·재질 규칙.
빈3 "젖은 들"(x1300–2000 z1550–1930, 체크리스트 13번 ★): 서쪽 반 낮은 땅에 작은 못 무리(둑 높이 −1 물, 바닥 진흙+굽은 점토 무리) + 물가 진흙 무리·갈대(물높이 턱)·수련, 동쪽 반은 열린 들로 남김.
빈4 "전쟁터를 내려다보는 단"(x1560–2000 z2450–2890, 14·16번 ★): 거상~영묘 사이 굽은 낮은 벼랑 단구 1줄(높이 6–14, 북서쪽이 윗단, 곧추선 곳 밑 무너진 비탈), 바위 무더기.
python -I -X utf8 t1_빈설계.py plan|칸 빈3|빈4
 plan: 설계.npz·설계_수치.json(이 폴더 <구역>/)   칸: 정본을 128칸 창으로 읽어 블록을 얹고 바뀐 칸만 → <구역>_칸.json (칸마다 x,y,z,전,후)
판독은 t0_판독.py(판독_<구역>.npz, 12/11 14시)."""
import sys, os, json, shutil, time, subprocess, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent
MODE = sys.argv[1]; REGN = sys.argv[2]; assert MODE in ('plan', '칸') and REGN in ('빈3', '빈4')
OUT = HERE/REGN; OUT.mkdir(exist_ok=True)
dz_ = np.load(HERE/f'판독_{REGN}.npz')
BX0, BZ0 = [int(v) for v in dz_['origin']]
G = dz_['G'].astype(int); ART = dz_['ART']; TREE = dz_['TREE']; WAT = dz_['WAT']; WTOP = dz_['WTOP'].astype(int); PATHW = dz_['PATH']
SZ, SX = G.shape; BX1, BZ1 = BX0+SX, BZ0+SZ
LAVA = np.load(HERE/f'용암_{REGN}.npy') if (HERE/f'용암_{REGN}.npy').exists() else np.zeros(G.shape, bool)     # 겉 용암 열(t0b_용암.py). 둘레 15칸까지 손대지 않음
T = 128
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone',
       'powder_snow', 'packed_ice', 'ice', 'terracotta', 'red_sandstone', 'smooth_basalt', 'basalt', 'blackstone'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad', 'sugar_cane'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])
    nat = np.array([n in NAT or n.endswith('_ore') or n.endswith('terracotta') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab', 'cave_vines', 'cave_vines_plant') for n in nm]))
    return nm, soft, leaf, log, tp, nat, wat, art
def tiles(): return [(x, z) for z in range(BZ0, BZ1, T) for x in range(BX0, BX1, T)]
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
ZZ, XX = np.mgrid[BZ0:BZ1, BX0:BX1]
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(G.shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
def n1(seed, n, sig):
    o = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), sig, mode='nearest'); return o/(o.std()+1e-9)
def at(M, x, z): return M[int(np.clip(round(z)-BZ0, 0, SZ-1)), int(np.clip(round(x)-BX0, 0, SX-1))]
# ---------------------------------------------------------------- 지킬 곳
ROAD = (np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ1, BX0:BX1] > 0) | PATHW
import gzip
_, root_ = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOX = np.zeros(G.shape, bool); nbox = 0
for e in root_['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x1, z1, x2, z2 = min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])
    if x2 < BX0-6 or x1 > BX1+6 or z2 < BZ0-6 or z1 > BZ1+6: continue
    BOX |= (XX >= x1-6) & (XX <= x2+6) & (ZZ >= z1-6) & (ZZ <= z2+6); nbox += 1
SOJ = np.zeros(G.shape, bool); soj = []
for e in json.load(open(WS/'Editing/15-0/가운데들_자리2.json', encoding='utf8')):      # 15-0 소재 18곳(설치 기록 상자에 없는 것도 있어 자리 파일로)
    r_ = (e.get('반지름') or 24)+12
    if np.hypot(np.clip(e['x'], BX0, BX1)-e['x'], np.clip(e['z'], BZ0, BZ1)-e['z']) > r_: continue
    SOJ |= np.hypot(XX-e['x'], ZZ-e['z']) < r_; soj.append((e['key'], e['x'], e['z'], r_))
FA = (1271, 2791, 1350, 2854)
FALLS = (XX >= FA[0]-24) & (XX <= FA[2]+24) & (ZZ >= FA[1]-24) & (ZZ <= FA[3]+24)
FEAT = np.zeros(G.shape, bool)
if REGN == '빈3':          # 이미 있는 작은 둔덕·틈(곧추선 짧은 벽)은 그대로 둠
    rel = nd.maximum_filter(G, 5)-nd.minimum_filter(G, 5); FEAT = nd.binary_dilation(rel >= 6, np.ones((9, 9), bool))
_la, _n = nd.label(nd.binary_dilation(ART, np.ones((5, 5), bool))); _sz = nd.sum(ART, _la, range(1, _n+1)) if _n else np.zeros(0)
DEBRIS = ART & np.isin(_la, 1+np.nonzero(_sz <= 20)[0]) & ~nd.binary_dilation(ROAD | BOX | SOJ, np.ones((31, 31), bool))     # 들에 흩어진 작은 흔적(구리 조각·덫문·깨진 석재 등)
ARTP = ART & ~DEBRIS
PROT_SOFT = (nd.binary_dilation(WAT, np.ones((13, 13), bool)) | nd.binary_dilation(ARTP, np.ones((9, 9), bool)) | nd.binary_dilation(ROAD, np.ones((9, 9), bool))
             | BOX | SOJ | FALLS | FEAT | nd.binary_dilation(LAVA, np.ones((31, 31), bool)))
HOLE = np.zeros(G.shape, bool)
PROT = PROT_SOFT.copy()
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
Gs = nd.median_filter(G, 5).astype(float)
dP = nd.distance_transform_edt(~PROT_SOFT)
KS = 0.75*(1+0.3*fbm(41, (18, 6), (1, .5)))
BED = np.zeros(G.shape, bool); ROCKM = np.zeros(G.shape, bool); WLV = np.full(G.shape, -999, int); INFO = {}
MUDB = np.zeros(G.shape, bool); SUG = np.zeros(G.shape, bool); SUGH = np.zeros(G.shape, int); LILY = np.zeros(G.shape, bool); SHELF = np.zeros(G.shape, bool)
def path(ctrl, seed, amp, sig=30.0, step=2.0):
    P = np.array(ctrl, float); seg = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
    seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
    dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
    m = len(Q); g = np.random.default_rng(seed)
    o = nd.gaussian_filter1d(g.standard_normal(m), sig/step, mode='nearest'); o = o/(o.std()+1e-9)*amp
    o2 = nd.gaussian_filter1d(g.standard_normal(m), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
    i_ = np.arange(m); tp_ = sstep(i_/12)*sstep((m-1-i_)/12)
    return Q+nrm*((o+o2)*tp_)[:, None]
def rocks(NEW, centers, seed):
    """바위 무더기(f1 그대로): 큰 바위 3–6개(타원 덩이, 높이 2.5–6), 돌로 채움."""
    g = np.random.default_rng(seed); out = []
    for (cx, cz) in centers:
        nb = int(g.integers(3, 7)); base = at(NEW, cx, cz)
        for _ in range(nb):
            bx, bz = cx+g.normal(0, 7), cz+g.normal(0, 7); a, b = g.uniform(2.5, 6.5), g.uniform(2, 4.5); hb = min(g.uniform(2.5, 6)*(a/6)**0.5, 0.8*b+0.6); an = g.uniform(0, np.pi)
            x0r, z0r = int(bx-8)-BX0, int(bz-8)-BZ0
            if x0r < 0 or z0r < 0 or x0r+17 > SX or z0r+17 > SZ: continue
            sl = (slice(z0r, z0r+17), slice(x0r, x0r+17)); xx, zz = XX[sl]-bx, ZZ[sl]-bz
            u = (xx*np.cos(an)+zz*np.sin(an))/a; v = (-xx*np.sin(an)+zz*np.cos(an))/b
            h = hb*np.clip(1-u*u-v*v, 0, None)**0.5*(1+0.12*nd.gaussian_filter(g.standard_normal(u.shape), 1.2).clip(-2, 2))
            top = np.where(h >= 0.6, np.maximum(NEW[sl], np.round(np.minimum.reduce([NEW[sl]+h, np.full(h.shape, base+hb)]))), NEW[sl])
            ok = ~PROT[sl] & (WLV[sl] == -999)
            prev = NEW[sl].copy(); NEW[sl] = np.where(ok, top, NEW[sl]); ROCKM[sl] |= ok & (top > prev)
        out.append((int(cx), int(cz), nb))
    return out
PONDS = []
def pond(NEW, cx, cz, a, b, ang, seed, depth=3, search=60, mask=None, gap=22):
    """작은 못(f1 그대로, 못 사이 거리만 gap): 찾는 범위에서 가장 낮은 곳에 비틀린 타원. 물 높이 = 둘레 테 최저 - 1(새지 않음), 바닥 1→depth. 나무 밑·잎 아래는 피함(하늘 트임)."""
    Hs = nd.gaussian_filter(NEW.astype(float), 10)
    cand = (dP > 0.7*a+8) & (EF > 0.99) & ~ROCKM & (WLV == -999) & ~nd.binary_dilation(TREE | DEBRIS, np.ones((2*int(a)+9, 2*int(a)+9), bool))
    if cx is not None: cand &= (np.abs(XX-cx) < search) & (np.abs(ZZ-cz) < search)
    if mask is not None: cand &= mask
    if (WLV > -999).any(): cand &= nd.distance_transform_edt(WLV == -999) > gap+a
    if not cand.any(): return dict(칸=0, 건너뜀='자리 없음', 찾은곳=[cx, cz])
    iz, ix = np.unravel_index(np.argmin(np.where(cand, Hs, 1e4)), Hs.shape); cx, cz = BX0+ix, BZ0+iz
    w1, w2 = 0.42*fbm(seed, (a/2.5, 2.5), (1, .4)), 0.42*fbm(seed+1, (a/2.5, 2.5), (1, .4))
    u = ((XX-cx)*np.cos(ang)+(ZZ-cz)*np.sin(ang))/a+w1; v = (-(XX-cx)*np.sin(ang)+(ZZ-cz)*np.cos(ang))/b+w2
    rr = np.sqrt(u*u+v*v)
    gl = np.random.default_rng(seed+7)
    for _ in range(int(gl.integers(1, 3))):          # 곁 못 덩이 1–2개를 붙여 콩팥·발자국 꼴(둥근 원 안 되게)
        th = gl.uniform(0, 2*np.pi); dd = gl.uniform(0.7, 1.05); la, lb = a*gl.uniform(0.35, 0.6), b*gl.uniform(0.4, 0.7)
        lx, lz = cx+np.cos(th)*dd*a, cz+np.sin(th)*dd*b; an2 = ang+gl.uniform(-1, 1)
        u2 = ((XX-lx)*np.cos(an2)+(ZZ-lz)*np.sin(an2))/la+w2; v2 = (-(XX-lx)*np.sin(an2)+(ZZ-lz)*np.cos(an2))/lb+w1
        rr = np.minimum(rr, np.sqrt(u2*u2+v2*v2))
    PM = nd.binary_opening(rr < 1, np.ones((3, 3), bool)); PM &= ~PROT & ~nd.binary_dilation(DEBRIS, np.ones((9, 9), bool))
    PM0 = PM.copy()
    for _ in range(4):          # 물높이보다 3칸 넘게 높은 땅은 못에서 뺌(비탈을 파서 깊은 구덩이 벽이 생기지 않게)
        lb_, nl_ = nd.label(PM); PM = lb_ == (np.argmax(nd.sum(PM, lb_, range(1, nl_+1)))+1) if nl_ else PM
        if not PM.any(): return dict(칸=0, 건너뜀='낮은 땅 없음', 찾은곳=[int(cx), int(cz)])
        rim = nd.binary_dilation(PM, np.ones((3, 3), bool)) & ~PM
        lvl = int(NEW[rim].min())-1
        PM = PM0 & (NEW <= lvl+3)
    lb_, nl_ = nd.label(PM); PM = lb_ == (np.argmax(nd.sum(PM, lb_, range(1, nl_+1)))+1) if nl_ else PM
    PM = nd.binary_opening(PM, np.ones((3, 3), bool))
    if PM.sum() < 30: return dict(칸=0, 건너뜀='너무 작음', 찾은곳=[int(cx), int(cz)])
    E0 = int((PM[1:] != PM[:-1]).sum()+(PM[:, 1:] != PM[:, :-1]).sum())
    if 4*math.pi*PM.sum()/((E0*math.pi/4)**2+1e-9) > 0.85: return dict(칸=0, 건너뜀='둥글어 뺌(원형도>0.85)', 찾은곳=[int(cx), int(cz)])
    rim = nd.binary_dilation(PM, np.ones((3, 3), bool)) & ~PM
    lvl = int(NEW[rim].min())-1
    bot = np.round(lvl-(1+(depth-1)*sstep(1-rr))).astype(int)
    NEW[PM] = np.minimum(NEW[PM], np.minimum(bot[PM], lvl-1)); WLV[PM] = lvl
    E = int((PM[1:] != PM[:-1]).sum()+(PM[:, 1:] != PM[:, :-1]).sum()); A_ = int(PM.sum())
    PONDS.append(PM)
    return dict(x=int(cx), z=int(cz), 칸=A_, 물높이=lvl, 깊이최대=int(lvl-NEW[PM].min()), 원형도=round(4*math.pi*A_/((E*math.pi/4)**2+1e-9), 3))
def flood(H, seeds):
    S_ = seeds.copy(); S_[0, :] = S_[-1, :] = S_[:, 0] = S_[:, -1] = True
    mk = np.where(S_, H, 1e4)
    for _ in range(8000):
        m2 = np.where(S_, H, np.maximum(H, nd.minimum_filter(mk, 3)))
        if np.array_equal(m2, mk): break
        mk = m2
    return mk
SEED = WAT | HOLE
H2 = Gs.copy()
NEW = None
# ---------------------------------------------------------------- 설계
if REGN == '빈4':
    # 굽은 낮은 벼랑 단구 1줄: 남서(엘프 호수 동쪽 들)→북동(옛 그루터기 남쪽). 북서쪽 = 윗단, 남동쪽(성문·영묘 쪽) = 아랫단.
    CTRL = [(1655, 2850), (1700, 2790), (1772, 2742), (1808, 2668), (1868, 2618), (1905, 2548), (1972, 2492)]
    Q = path(CTRL, 501, 16, sig=26)
    m = len(Q); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; Ltot = arc[-1]
    taper = sstep(arc/55)*sstep((Ltot-arc)/55)
    DRq = np.clip(10.0+2.8*n1(53, m, 14), 6, 14)*taper            # 높이 6–14 들쭉날쭉, 끝은 0으로
    WWq = 2+12*sstep(0.45+0.7*n1(54, m, 8))**1.3                 # 폭 2(곧추섬)~14(무너진 풀 비탈)
    LM = np.zeros(G.shape, bool); IDX = np.full(G.shape, -1, int)
    qi = np.clip(np.round(Q[:, 1]-BZ0).astype(int), 0, SZ-1), np.clip(np.round(Q[:, 0]-BX0).astype(int), 0, SX-1)
    LM[qi] = True; IDX[qi] = np.arange(m)
    dL, (oz, ox) = nd.distance_transform_edt(~LM, return_indices=True)
    J = IDX[oz, ox]; tv = np.gradient(Q, axis=0); tv /= np.linalg.norm(tv, axis=1, keepdims=True)+1e-9
    px, pz = XX-Q[J, 0], ZZ-Q[J, 1]
    side = np.sign(tv[J, 0]*pz-tv[J, 1]*px)          # 진행 방향(남서→북동)의 왼쪽(북서) = 음수가 되게 아래에서 맞춤
    test = side[int(2700-BZ0), int(1700-BX0)]         # 북서쪽 점
    if test > 0: side = -side
    s_ = side*dL+3.0*fbm(504, (7, 2.5), (1, .5))         # 음수 = 북서 윗단. 벼랑 면을 잘게 들쭉날쭉(곧은 턱 줄임)
    endc = sstep(1-np.hypot(px, pz)*(np.minimum(J, m-1-J) < 3)/30)        # 줄 끝 너머로 번지지 않게
    DR, WW = nd.gaussian_filter(DRq[J]*endc, 6), nd.gaussian_filter(WWq[J], 6)
    # 윗단: 줄 위 땅높이 + 벼랑 높이까지 평평하게 채움(둘레가 그보다 높으면 그대로 → 마루가 둑처럼 솟지 않음),
    # 가장자리에서 40–70칸 지나면 1/8 기울기로 원래 땅에 닿음. 아랫단: 발치를 벼랑 높이의 25%만 낮춤(45칸에 걸쳐 0).
    Gq = nd.gaussian_filter1d(np.array([at(Gs, x, z) for x, z in Q]), 6, mode='nearest')
    Hup = nd.gaussian_filter(Gq[J], 6)+DR
    Lflat = 55+15*fbm(58, (25, 8), (1, .5)); Ldn = 45+10*fbm(59, (25, 8), (1, .5))
    tgt = Hup-0.125*np.maximum(-s_-Lflat, 0)
    upv = np.maximum(tgt-Gs, 0)*(s_ < WW)
    stp = 1-2*sstep((s_+WW/2)/WW)
    dn = -0.25*DR*sstep(1-np.maximum(s_, 0)/Ldn)
    D1 = upv*(1+stp)/2+dn*(1-stp)/2
    talus = 0.3*DR*sstep(1-np.maximum(s_, 0)/(10+WW))*(s_ > 0)*np.clip(fbm(55, (5, 2), (1, .5))+0.5, 0, 1.3)*(WW < 5)
    H2 = Gs+D1+talus
    INFO['벼랑'] = dict(길이=int(Ltot), 높이=[round(float(DRq[taper > 0.99].min()), 1), round(float(DRq.max()), 1)], 폭=[round(float(WWq.min()), 1), round(float(WWq.max()), 1)],
                       시작=[int(Q[0, 0]), int(Q[0, 1])], 끝=[int(Q[-1, 0]), int(Q[-1, 1])], 곧추선곳_비율=round(float((WWq < 5).mean()), 2))
    SCARP = dict(Q=Q, s_=s_, J=J)
else:
    # 젖은 들: 서쪽 반(굽은 경계 x≈1720)만. 동쪽 반은 그대로 열린 들.
    WWt = sstep((1720+45*fbm(61, (60, 20), (1, .4))-XX)/90)
    INFO['젖은땅경계'] = '서쪽 반, 굽은 경계 x≈1675–1765'
# ---------------------------------------------------------------- 지킬 곳 둘레 줄임 → 새 지면(f1 그대로)
DPW = np.where(PROT_SOFT, 0, np.maximum(dP+10*fbm(990, (20, 8), (1, .5)), 0.5))
LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs), 6)
FADE = sstep(np.minimum(DPW, dP*1.6)/LF)*EF
DEL = nd.gaussian_filter((H2-Gs)*FADE, 1.0); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
NEW = np.where(PROT, G, G+np.round(DEL)).astype(int)
NEW = np.minimum(NEW, np.maximum(G, 235))
if REGN == '빈4':
    g = np.random.default_rng(601)
    def on_line(frac, off):
        j = int(frac*(len(SCARP['Q'])-1)); t_ = np.gradient(SCARP['Q'], axis=0)[j]; t_ /= np.linalg.norm(t_); nrm = np.array([-t_[1], t_[0]])
        p = SCARP['Q'][j]+nrm*off
        if at(SCARP['s_'], *p)*off < 0: p = SCARP['Q'][j]-nrm*off
        return (float(p[0]), float(p[1]))
    INFO['눈높이자리'] = dict(윗단=[round(v) for v in on_line(0.45, -7)], 아랫단=[round(v) for v in on_line(0.55, 70)])
    rc_ = [on_line(0.33+g.uniform(-.03, .03), -9), on_line(0.62, 10), on_line(0.80, 8), (1735, 2540), (1905, 2835)]   # 윗단 가장자리 1, 벼랑 밑 무너진 돌 2, 들 2
    INFO['바위'] = rocks(NEW, rc_, 602)
else:
    wm = (WWt > 0.6) & (ZZ < 1915+12*fbm(62, (30, 10), (1, .4))) & (XX > 1292)          # 빈3 상자(z1550–1930) 안
    # 못 무리: 크기 섞음(큰 것 5, 중간 8, 작은 웅덩이 10 시도), 자리는 젖은 땅 안 낮은 곳을 찾아감. 서로 12칸 넘게 떨어짐
    gP = np.random.default_rng(705); PL = []
    wz_, wx_ = np.nonzero(wm & (Gs <= 67) & (dP > 10))
    for kind, cnt_, ar, br, dp in (('큰', 5, (20, 30), (11, 16), 3), ('중간', 8, (10, 16), (6, 9), 2), ('작은', 10, (6, 10), (2.5, 3.8), 1)):
        for _ in range(cnt_):
            j = gP.integers(len(wz_)); PL.append((int(wx_[j]+BX0), int(wz_[j]+BZ0), gP.uniform(*ar), gP.uniform(*br), gP.uniform(0, np.pi), dp, 40, kind))
    INFO['못'] = []
    for i, (cx, cz, a, b, an, dp, se, kind) in enumerate(PL):
        r_ = pond(NEW, cx, cz, a, b, an, 700+i, dp, se, mask=wm, gap=12); r_['종류'] = kind; INFO['못'].append(r_)
    PW_ = WLV > -999
    # 갈대 턱: 못 가장자리 칸 일부를 물높이 땅(진흙)으로 → 위에 갈대(물과 같은 높이에서 물에 닿음)
    edge = PW_ & nd.binary_dilation(~PW_, np.ones((3, 3), bool))
    SHELF = edge & (fbm(81, (4, 1.5), (1, .4)) > 0.9)
    NEW[SHELF] = WLV[SHELF]; WLV[SHELF] = -999
    PW_ = WLV > -999
    SUG = SHELF & nd.binary_dilation(PW_, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & (fbm(82, (2, 1), (1, .3)) > -0.3)
    SUGH = np.clip(1+np.round(1.2*(fbm(83, (1.5,), (1,))+1)).astype(int), 1, 3)
    dW = nd.distance_transform_edt(~PW_)
    MUDB = ~PW_ & ~SHELF & (dW <= 1+1.6*np.clip(fbm(84, (6, 2), (1, .4)), 0, 2)) & (fbm(85, (5, 2), (1, .4)) > 0.1) & (WWt > 0.3) & ~PROT & ~nd.binary_dilation(DEBRIS, np.ones((5, 5), bool))
    LILY = PW_ & (nd.distance_transform_edt(PW_) >= 2) & (fbm(86, (3, 1.2), (1, .4)) > 1.0)
    INFO['물가'] = dict(갈대턱=int(SHELF.sum()), 갈대=int(SUG.sum()), 물가진흙=int(MUDB.sum()), 수련=int(LILY.sum()))
NEW = np.where(PROT, G, NEW)
PW = WLV > -999
GF = flood(G.astype(float), SEED)
def newfill(NEW):
    Hp = np.where(PW, WLV, NEW).astype(float); NF = flood(Hp, SEED | PW)
    AREA = nd.binary_dilation(NEW != G, np.ones((15, 15), bool)) & ~PROT & ~PW & ~ROCKM & ~SHELF
    add = np.where(AREA, NF-np.clip(GF-G, 0, None)-NEW, 0).clip(0, None); return np.round(add)
add = newfill(NEW); NEW = (NEW+add).astype(int)
INFO['메운웅덩이'] = dict(칸=int((add > 0).sum()), 최대=int(add.max()), 둘이상=int((add >= 2).sum()))
# 2판: 새로 닫힌 웅덩이 다시 메움(바뀐 열 둘레 5칸 안, 지킬 곳·못·바위 밖). 원래 웅덩이 깊이까지만 남김
_CHd0 = nd.binary_dilation((NEW != G) | PW, np.ones((5, 5), bool)) & ~PROT & ~PW & ~ROCKM
_fill2 = 0
for _ in range(10):
    _CHd0 = nd.binary_dilation((NEW != G) | PW, np.ones((7, 7), bool)) & ~PROT & ~PW & ~ROCKM
    _Hp = np.where(PW, WLV, NEW).astype(float); _pt = flood(_Hp, SEED | PW)-_Hp
    _a = np.where(_CHd0, np.round(_pt-np.clip(GF-G, 0, None)), 0).clip(0, None).astype(int)
    if not _a.any(): break
    NEW = NEW+_a; _fill2 += int((_a > 0).sum())
INFO['새웅덩이다시메움열'] = _fill2
CHG = (NEW != G) | (WLV > -999) | MUDB | SUG | LILY
OUTCROP = np.zeros(G.shape, bool)
BEDN = fbm(81, (9, 3), (1, .3)); BED = BED & (G-NEW >= 2) & (BEDN > 0.5)
PONDN = fbm(82, (7, 2.5), (1, .3))
MATN = fbm(77, (3, 1.2), (1, .5)); CDN = fbm(78, (4, 1.5), (1, .5))
# ---------------------------------------------------------------- 검사(f1 그대로 + 못 원형도·하늘 트임)
st = dict(구역=REGN, 설치상자=nbox, 소재=[s[0] for s in soj], 바뀐열=int(CHG.sum()), 올림열=int((NEW > G).sum()), 깎음열=int((NEW < G).sum()), 올림최대=int((NEW-G).max()), 깎음최대=int((G-NEW).max()),
          새최고Y=int(NEW[CHG].max()) if CHG.any() else None, 옛최고Y=int(G[CHG].max()) if CHG.any() else None)
st['흔적소품열'] = int(DEBRIS.sum()); st['지킬곳_바뀐열'] = dict(물=int((CHG & WAT).sum()), 길=int((CHG & ROAD).sum()), 인공_흔적소품뺌=int((CHG & ARTP).sum()), 건물상자=int((CHG & BOX).sum()), 소재=int((CHG & SOJ).sum()), 엘프폭포=int((CHG & FALLS).sum()), 용암15칸안=int((CHG & nd.binary_dilation(LAVA, np.ones((31, 31), bool))).sum()), 둔덕틈=int((CHG & FEAT).sum()))
leak = 0
for dz_s, dx_s in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_s, 0), dx_s, 1)
    leak += int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum())
    pl = np.roll(np.roll(WLV, dz_s, 0), dx_s, 1)
    leak += int(((WLV == -999) & (pl > -999) & (NEW < pl)).sum())
st['물샘'] = leak
def pits(H):
    Hp = np.where(PW, WLV, H).astype(float); return flood(Hp, SEED | PW)-Hp
pt0, pt1 = GF-G, pits(NEW); CHd = nd.binary_dilation(CHG, np.ones((5, 5), bool))
st['새닫힌웅덩이_2칸이상'] = int(((pt1 >= 2) & (pt0 < 2) & CHd & (WLV == -999)).sum())
_pm = (pt1 >= 2) & (pt0 < 2) & CHd & (WLV == -999); _pl, _pn = nd.label(_pm, np.ones((3, 3), bool))
st['새닫힌웅덩이_자리'] = [dict(x=int(BX0+np.mean(np.nonzero(_pl == i)[1])), z=int(BZ0+np.mean(np.nonzero(_pl == i)[0])), 열=int((_pl == i).sum()), 깊이=int(pt1[_pl == i].max()),
                         지킬곳=int((PROT & (_pl == i)).sum()), 바위=int((ROCKM & (_pl == i)).sum()), 길=int((ROAD & (_pl == i)).sum()), 흔적소품=int((DEBRIS & (_pl == i)).sum())) for i in range(1, _pn+1)]
stp_ = lambda H: np.pad(np.abs(np.diff(H, axis=0)) >= 3, ((0, 1), (0, 0))) | np.pad(np.abs(np.diff(H, axis=1)) >= 3, ((0, 0), (0, 1)))
CH9 = nd.binary_dilation(CHG, np.ones((9, 9), bool))
def straight(M): return sum(int((nd.binary_erosion(M, k) & CH9).sum()) for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]])
SNEW = stp_(NEW) & ~stp_(G) & CH9; _e = np.zeros(G.shape, bool)
for k_ in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]]: _e |= nd.binary_erosion(SNEW, k_)
st['곧은턱_자리'] = [[int(BX0+x), int(BZ0+z)] for z, x in zip(*np.nonzero(_e))][:30]
st['곧은턱16칸'] = dict(전=straight(stp_(G) & CH9), 후=straight(stp_(NEW) & CH9), 새로=straight(stp_(NEW) & ~stp_(G) & CH9))
dzz = np.abs(np.diff(NEW, axis=0)); dxx = np.abs(np.diff(NEW, axis=1)); cz2 = CHG[1:] | CHG[:-1]; cx2 = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dzz[cz2], dxx[cx2]].clip(0, 8).tolist()).items()))
st['나무열_바뀜'] = int((TREE & CHG).sum()); st['바위칸'] = int(ROCKM.sum()); st['못칸'] = int((WLV > -999).sum())
st['못_하늘가림열(판독 나무)'] = int((PW & TREE).sum())
st.update(INFO)
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, PROT=PROT, WLV=WLV, ROCKM=ROCKM, BED=BED & (NEW < G), CDN=CDN, MUDB=MUDB, SUG=SUG, LILY=LILY, SHELF=SHELF, origin=np.array([BX0, BZ0]),
                    WAT=WAT, TREE=TREE, ART=ART, ROAD=ROAD)
json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
# ---------------------------------------------------------------- 블록 얹기(f1 build 그대로 + 옆면 돌 2칸↑ + 물가)
def build(V, X0, Z0, x0, z0, sx, sz):
    V0b = V.copy()
    S = lambda s_, **k: io.REG.get('minecraft:'+s_, **k)        # 2판: 새 블록을 먼저 등록하고 성질표를 만든다(검토 E)
    GR = S('grass_block', snowy='false'); DI = S('dirt'); ST = S('stone'); AN = S('andesite'); CD = S('coarse_dirt'); TU = S('tuff'); SG = S('short_grass'); AIR = io.AIR
    CB = S('cobblestone'); MC = S('mossy_cobblestone'); WA = S('water', level='0'); CL = S('clay'); GV = S('gravel'); MU = S('mud')
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    n = collections.Counter(); H_, Zn, Xn = V.shape
    gyV = 383-np.argmax(nat[V][::-1], 0)
    dlt = np.zeros((Zn, Xn), int)
    zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn); inz = (zs >= BZ0) & (zs < BZ1); inx = (xs >= BX0) & (xs < BX1)
    zi_, xi_ = np.ix_(np.nonzero(inz)[0], np.nonzero(inx)[0])
    dlt[zi_, xi_] = (NEW-G)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    protv = np.ones((Zn, Xn), bool); protv[zi_, xi_] = PROT[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]   # 상자 밖도 지킴
    pondv = np.zeros((Zn, Xn), bool); pondv[zi_, xi_] = (WLV > -999)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    # 나무 옮기기(2판): 나무 부품을 3차원으로 이은 덩어리 단위. 덩어리의 밑동(땅 바로 위 원목)이 모두 같은 만큼 움직이면 통째로,
    # 밑동마다 다르면(수관이 맞닿은 나무들) 칸마다 같은 덩어리 안 가장 가까운 밑동을 따른다. 덩어리는 첫 밑동이 이 타일 안일 때만 맡는다.
    tpV = tp[V]; logV = log[V]
    above = np.arange(384)[:, None, None] > gyV[None]
    lab_t, kt = nd.label(tpV & above, np.ones((3, 3, 3), bool))
    bz_, bx_ = np.nonzero(np.take_along_axis(logV, np.clip(gyV+1, 0, 383)[None], 0)[0])
    by_ = gyV[bz_, bx_]+1; bl = lab_t[by_, bz_, bx_]; keep_ = bl > 0; bz_, bx_, by_, bl = bz_[keep_], bx_[keep_], by_[keep_], bl[keep_]
    bdel = dlt[bz_, bx_]
    core = np.zeros((Zn, Xn), bool); core[z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx] = True
    order = np.lexsort((bx_, bz_, bl)); first = np.ones(len(order), bool); first[1:] = bl[order][1:] != bl[order][:-1]
    owner = np.zeros(kt+1, bool); owner[bl[order][first]] = core[bz_[order][first], bx_[order][first]]
    dmin = np.full(kt+1, 10**6); dmax = np.full(kt+1, -10**6)
    np.minimum.at(dmin, bl, bdel); np.maximum.at(dmax, bl, bdel)
    uni = owner & (dmin == dmax) & (dmin != 0)
    mixc = np.zeros(kt+1, bool); mixc[1:] = (dmin[1:] != dmax[1:]) & (dmin[1:] < 10**6)
    cells = np.nonzero(lab_t > 0); cl = lab_t[cells]
    mv_d = np.zeros(len(cl), int); sel = uni[cl].copy(); mv_d[sel] = dmin[cl[sel]]
    if mixc.any():          # 수관이 맞닿은 숲 덩어리: 칸마다 가장 가까운 밑동을 따르고, 그 밑동이 이 타일 안이면 맡는다
        bmask = np.zeros((Zn, Xn), bool); bmask[bz_[mixc[bl]], bx_[mixc[bl]]] = True
        _, (oz, ox) = nd.distance_transform_edt(~bmask, return_indices=True)
        mm = mixc[cl]; oz_, ox_ = oz[cells[1][mm], cells[2][mm]], ox[cells[1][mm], cells[2][mm]]
        mv_d[mm] = dlt[oz_, ox_]; sel[mm] = core[oz_, ox_]
        n['나무덩어리_밑동여럿다름'] += int(mixc.sum())
    sel &= ~protv[cells[1], cells[2]]          # 2판: 지킬 곳 열의 나무 칸은 옮기지 않음
    mv_cells = tuple(c[sel] for c in cells); mv_d = mv_d[sel]
    nz_ = mv_d != 0; mv_cells = tuple(c[nz_] for c in mv_cells); mv_d = mv_d[nz_]
    mv_ids = V[mv_cells]
    V[mv_cells] = AIR; n['나무칸옮김대상'] += len(mv_ids); n['옮긴나무덩어리_한그루'] += int(uni.sum())
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; X, Z = x0+xi, z0+zi
            g, nw = int(G[gz, gx]), int(NEW[gz, gx])
            if nw == g and WLV[gz, gx] == -999: continue
            col = V[:, Z-Z0, X-X0]
            debris = []
            if DEBRIS[gz, gx]:          # 흔적 소품은 땅과 같은 만큼 옮김(묻히거나 뜨지 않게)
                for y in range(g+1, min(g+12, 319)):
                    if art[col[y+64]]: debris.append((y, col[y+64])); col[y+64] = AIR
            if int(gyV[Z-Z0, X-X0])-64 != g: n['판독과다른열_건너뜀'] += 1; continue
            mt = MATN[gz, gx]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU; cdq = CDN[gz, gx] > 0.6
            steep = max(abs(int(NEW[min(gz+1, SZ-1), gx])-int(NEW[max(gz-1, 0), gx])), abs(int(NEW[gz, min(gx+1, SX-1)])-int(NEW[gz, max(gx-1, 0)])))
            topwas = nm[col[g+64]]
            cover = []          # 원래 땅 위 풀·고사리·꽃·낙엽(검토: 걷히고 격자 풀이 심어짐) → 새 땅 위로 그대로 옮김
            for y in range(g+65, min(g+68, 384)):
                if col[y] != AIR and soft[col[y]] and not wat[col[y]]: cover.append(col[y])
                else: break
            if nw > g:
                for y in range(g+1, nw+1):
                    c_ = col[y+64]
                    if tp[c_] and not log[c_]: n['메움_잎묻음'] += 1          # 옆 나무 잎이 올라온 땅에 묻힘(덮어씀)
                    elif not (soft[c_] or c_ == AIR): n['메움_막힘_'+nm[c_]] += 1; continue
                    d_ = nw-y
                    if ROCKM[gz, gx]: b = MC if mt > 1.1 else CB if mt > 0.5 else AN if mt > -0.2 else ST      # 바위 무더기
                    elif d_ <= 1 and OUTCROP[gz, gx]: b = ROCK
                    elif d_ == 0: b = (GR if topwas in ('grass_block', 'dirt', 'podzol', 'moss_block') else ROCK) if steep <= 2 else ROCK if steep >= 4 else (CD if cdq else GR)
                    elif d_ <= 3: b = DI if steep < 4 else ROCK
                    else: b = ROCK if mt > 1.0 else ST
                    col[y+64] = b
                if nm[col[g+64]] == 'grass_block': col[g+64] = DI
                n['메움칸'] += nw-g
            else:
                for y in range(nw+1, g+3):
                    if col[y+64] != AIR and (soft[col[y+64]] or nat[col[y+64]]): col[y+64] = AIR; n['깎음칸'] += 1
                b = GR if steep <= 2 else (CD if cdq else GR) if steep <= 3 else ROCK
                if ROCKM[gz, gx]: b = MC if mt > 1.1 else CB if mt > 0.5 else AN if mt > -0.2 else ST      # 깎은 땅 위 바위
                elif WLV[gz, gx] > -999: b = CL if PONDN[gz, gx] > 1.1 else MU      # 못 바닥: 진흙 한 재질, 점토는 굽은 무리로만(검토: 85%)
                elif SHELF[gz, gx]: b = MU      # 갈대 턱(물높이 땅)
                elif BED[gz, gx] and steep <= 3: b = GV if BEDN[gz, gx] > 1.15 else CD      # 마른 골 바닥: 거친 흙 무리, 한가운데만 자갈
                col[nw+64] = b
                if b in (GR, CD):
                    for k in (1, 2):
                        if not nat[col[nw-k+64]]: break
                        if nm[col[nw-k+64]] in ('stone', 'andesite', 'tuff', 'deepslate', 'granite', 'diorite', 'calcite'): col[nw-k+64] = DI
            if cover and nm[col[nw+64]] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block') and WLV[gz, gx] == -999 and not ROCKM[gz, gx]:
                for k_, c_ in enumerate(cover):
                    if nw+65+k_ < 384 and col[nw+65+k_] == AIR: col[nw+65+k_] = c_
                    else: break
                n['덮개옮김열'] += 1
            for (y, c_) in debris:
                y2 = y+(nw-g)
                if 0 <= y2+64 < 384 and (col[y2+64] == AIR or soft[col[y2+64]]): col[y2+64] = c_; n['흔적소품옮김'] += 1
                else: col[y+64] = c_; n['흔적소품못옮김'] += 1
            V[:, Z-Z0, X-X0] = col
    # 나무 한 그루 = 가장 가까운 밑동이 같은 칸들. 놓을 자리가 막힌 칸이 8% 넘는 나무는 구멍 난 채 두지 않고 통째로 걷는다.
    ny = mv_cells[0]+mv_d; ok = (ny >= 0) & (ny < 384)
    put = np.zeros(len(ny), bool); put[ok] = soft[V[ny[ok], mv_cells[1][ok], mv_cells[2][ok]]]
    if len(ny):
        bm = np.zeros((Zn, Xn), bool); bm[bz_, bx_] = True
        _, (oz2, ox2) = nd.distance_transform_edt(~bm, return_indices=True)
        gid = oz2[mv_cells[1], mv_cells[2]]*Xn+ox2[mv_cells[1], mv_cells[2]]
        u_, inv = np.unique(gid, return_inverse=True)
        tot_ = np.bincount(inv); bad_ = np.bincount(inv, weights=~put)
        drop = (bad_/tot_ > 0.08)[inv] | pondv[oz2[mv_cells[1], mv_cells[2]], ox2[mv_cells[1], mv_cells[2]]]      # 밑동이 못 자리면 걷음
        n['나무걷음_자리막힘_그루'] += int((bad_/tot_ > 0.08).sum()); n['나무걷음_자리막힘_칸'] += int(drop.sum())
        n['옮긴나무_그루'] += len(u_)
        put &= ~drop
    V[ny[put], mv_cells[1][put], mv_cells[2][put]] = mv_ids[put]
    MOVEDV = np.zeros(V.shape, bool); MOVEDV[ny[put], mv_cells[1][put], mv_cells[2][put]] = True
    n['나무칸놓음'] += int(put.sum()); n['나무칸못놓음_구멍'] += int((~put).sum()-n.get('_d', 0)) if False else 0
    # 드러난 옆면 흙 → 돌(이웃보다 3칸↑)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    dirtish = np.array([q in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol') for q in nm])
    topV = 383-np.argmax(nat[V][::-1], 0)
    Tfin = topV.copy(); Tfin[zi_, xi_] = NEW[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]+64      # 이웃 높이는 설계 높이로(옆 타일은 아직 얹기 전이라 경계 칸이 가파르게 잘못 보였음)
    FZ = CHG      # 바꾼 칸만(검토: 옆 안 바꾼 칸까지 돌로 바뀜)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi
            if not FZ[gz, gx]: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0; t_ = topV[Zv, Xv]
            lowest = min(Tfin[Zv+a, Xv+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if t_-lowest < 2: continue          # B31(12/11): 2칸↑ 옆면은 돌
            mt = MATN[gz, gx]; RK = ST if mt < 0.35 else AN if mt < 1.0 else TU
            for y in range(lowest+1, t_):
                if dirtish[V[y, Zv, Xv]]: V[y, Zv, Xv] = RK; n['옆면돌'] += 1
    # 못 물 채우기(물 높이까지, 그 칸의 풀·나무 줄기는 물로 바뀜 → 줄기 잃은 나무는 아래에서 걷힘)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; lv = WLV[gz, gx]
            if lv == -999: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0
            for y in range(int(NEW[gz, gx])+1, lv+1):
                if not art[V[y+64, Zv, Xv]] or V[y+64, Zv, Xv] == AIR: V[y+64, Zv, Xv] = WA; n['못물칸'] += 1
    # 물가: 진흙 무리, 갈대 턱 위 갈대(1–3칸), 수련
    MU_ = S('mud'); SC = S('sugar_cane', age='0'); LP = S('lily_pad')
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi
            if not (MUDB[gz, gx] or SUG[gz, gx] or LILY[gz, gx]): continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0
            if LILY[gz, gx]:
                y = WLV[gz, gx]+65
                if V[y-1, Zv, Xv] == WA and V[y, Zv, Xv] == AIR: V[y, Zv, Xv] = LP; n['수련'] += 1
                continue
            t_ = 383-int(np.argmax(nat[V[:, Zv, Xv]][::-1]))
            if MUDB[gz, gx] and nm[V[t_, Zv, Xv]] in ('grass_block', 'dirt', 'coarse_dirt'): V[t_, Zv, Xv] = MU_; n['물가진흙'] += 1
            if SUG[gz, gx] and nm[V[t_, Zv, Xv]] in ('grass_block', 'dirt', 'mud', 'coarse_dirt', 'clay'):
                if nm[V[t_, Zv, Xv]] == 'clay': V[t_, Zv, Xv] = MU_
                h_ = int(SUGH[gz, gx]); ok_ = all(V[t_+k, Zv, Xv] == AIR or soft[V[t_+k, Zv, Xv]] for k in range(1, h_+1))
                wn = any(V[t_, Zv+a, Xv+b] == WA for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if ok_ and wn:
                    for k in range(1, h_+1): V[t_+k, Zv, Xv] = SC
                    n['갈대칸'] += h_
                else: n['갈대못놓음'] += 1
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    # 땅에 선 줄기를 잃은 나무 덩어리 걷기
    lf = tp[V] & ~log[V]; lg = log[V]; lf0 = tp[V0b] & ~log[V0b]; lg0 = log[V0b]
    lab_, k = nd.label(lf | lg, np.ones((3, 3, 3), bool)); lab0, k0 = nd.label(lf0 | lg0, np.ones((3, 3, 3), bool))
    if k:
        sup = ~(tp | soft | wat)
        def grounded(L_, K_, LG_, VV):
            gy_, gz_, gx_ = np.nonzero(LG_); okb = gy_ > 0; b_ = sup[VV[gy_[okb]-1, gz_[okb], gx_[okb]]]
            g_ = np.zeros(K_+1, bool); g_[np.unique(L_[gy_[okb][b_], gz_[okb][b_], gx_[okb][b_]])] = True; g_[0] = False; return g_
        anym = np.zeros(k+1, bool); anym[lab_[MOVEDV & (lab_ > 0)]] = True; anym[0] = False   # 2판(검토 A): 옮긴 칸이 든 덩어리도 봄
        S6 = nd.generate_binary_structure(3, 1)
        def leaning(L_, K_, VV, LG_):      # 원목 없는 잎 조각이 땅·벽에 기대 있나(12/10 정본 검토: 밑 땅을 깎으면 공중에 남음)
            t_ = np.zeros(K_+1, bool); t_[np.unique(L_[nd.binary_dilation(sup[VV], S6) & (L_ > 0)])] = True
            hl = np.zeros(K_+1, bool); hl[np.unique(L_[LG_ & (L_ > 0)])] = True; t_[0] = False; return t_ & ~hl
        okn = grounded(lab_, k, lg, V) | leaning(lab_, k, V, lg); ok0 = grounded(lab0, k0, lg0, V0b) | leaning(lab0, k0, V0b, lg0)
        fl_ = (lf | lg) & ~okn[lab_] & (ok0[lab0] | anym[lab_]) & ~protv[None]
        n['뜬나무걷음'] += int(fl_.sum()); V[fl_] = AIR
    return n
def chg_tiles():
    out = []
    for (x0, z0) in tiles():
        sx, sz = min(x0+T, BX1)-x0, min(z0+T, BZ1)-z0
        if CHG[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx].any(): out.append((x0, z0, sx, sz))
    return out
if MODE == 'plan': sys.exit(0)
# ---------------------------------------------------------------- 칸: 창마다 정본 읽기 → 앞 창 칸 얹기 → build → 바뀐 칸(전 = 정본 지금)
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지 않음')
CELLS = {}; tot = collections.Counter(); NT = G.copy(); t0 = time.time()
for (x0, z0, sx, sz) in chg_tiles():
    V0, (X0, Z0) = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23); HY, HZ, HX = V0.shape
    V = V0.copy()
    for (x, y, z), (a, b) in CELLS.items():
        if X0 <= x < X0+HX and Z0 <= z < Z0+HZ: V[y+64, z-Z0, x-X0] = b
    Vp = V.copy()
    tot += build(V, X0, Z0, x0, z0, sx, sz)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]; NT[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = 383-np.argmax(nat[v][::-1], 0)-64
    for yy, zz, xx in zip(*np.nonzero(V != Vp)):
        key = (int(xx+X0), int(yy-64), int(zz+Z0))
        if key in CELLS: CELLS[key][1] = int(V[yy, zz, xx])
        else: CELLS[key] = [int(V0[yy, zz, xx]), int(V[yy, zz, xx])]
    print('얹기', x0, z0, len(CELLS), f'{time.time()-t0:.0f}s', flush=True)
cells = [dict(x=x, y=y, z=z, 전=io.REG.keys[a], 후=io.REG.keys[b]) for (x, y, z), (a, b) in sorted(CELLS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])) if a != b]
json.dump(dict(칸=cells), open(HERE/f'{REGN}_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
st['얹기'] = dict(tot); st['얹은뒤_설계높이와다른열'] = int((NT != NEW).sum()); st['칸'] = len(cells)
st['칸_후블록'] = collections.Counter(c['후'].split('[')[0] for c in cells).most_common(14)
st['칸_자작'] = sum('birch' in c['후'] for c in cells)
np.save(OUT/'얹은뒤_땅높이.npy', NT)
json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: st[k] for k in ('얹기', '얹은뒤_설계높이와다른열', '칸', '칸_후블록', '칸_자작')}, ensure_ascii=False))
