"""06-12 투어 9 손질 (검토 세션 직접, 실행기 없음). 늘 백업/06-12/ 에서 다시 만든다.
 1) 화산 온천 3곳: 바닥·둑·단 벽면 재질을 유황(sulfur) 하나로. 단과 단 사이를 폭 5–6칸 계단 물길로 이어 물이 단을 타고 흘러내리게.
    온천3: 물길 가운데에 유황 아치(자연 다리)를 남겨 땅 밑으로 흐르는 모습이 보이게.
 2) 본류 발원 호수: 바닥·물가 재질을 모래 하나로(물가 띠 폭 1–6칸, 노이즈·경사로 달라짐).
 3) 호수 출구: 06-11 계단 웅덩이 4개를 메우고, 호수(Y76) → 본류(Y62)를 잇는 폭 5–10칸 시냇물 하나(1칸씩 13단, 위가 하늘로 트임).
 흐르는 물: 게임 물 규칙(옆 칸 최대 양 − 1, 위에 물이면 떨어지는 물, 양옆 원천 2개 + 아래 단단 → 원천)으로 고정점까지 계산해 그대로 쓴다.
   물이 정한 구역 밖으로 새면 그 칸을 막고(유황/흙) 다시 계산.
실행: python -I Source/06-12_투어9손질.py 백업 | 시험 | write"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS_ = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS_/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
ED = WS_/'Editing'; QA = WS_/'QA'; PV = WS_/'Preview'; BK = WS_/'백업/06-12'
REGION = WS_/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
MODE = sys.argv[1] if len(sys.argv) > 1 else '시험'
WRITE = MODE == 'write'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SPR = dict(온천1=(880, 520, 1100, 800), 온천2=(1240, 1240, 1500, 1560), 온천3=(760, 1350, 960, 1610))   # (x0, z0, x1, z1)
LAKE = (3460, 1230, 4020, 1830); OUT = (3680, 1660, 3860, 1790)
BOXES = list(SPR.values())+[LAKE, OUT]
REGS = sorted({f'r.{x//512}.{z//512}.mca' for (x0, z0, x1, z1) in BOXES for x in list(range(x0, x1, 128))+[x1-1] for z in list(range(z0, z1, 128))+[z1-1]})
if MODE == '백업':
    HL = {}
    for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf-8-sig').splitlines():
        p = l.split('\t')
        if len(p) == 3: HL[p[0].split('/')[-1]] = p[2]
    BK.mkdir(parents=True, exist_ok=True); rec = {}
    for rn in REGS:
        h = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
        if HL.get(rn) != h: raise SystemExit(f'{rn} 해시 목록과 다름 — 중단')
        shutil.copy2(REGION/rn, BK/rn); rec[rn] = h
    (QA/'06-12_백업.json').write_text(json.dumps(dict(시각=time.strftime('%Y-%m-%d %H:%M'), 리전=rec), ensure_ascii=False, indent=1), encoding='utf8')
    log('백업', len(rec), REGS); raise SystemExit
BJ = json.loads((QA/'06-12_백업.json').read_text(encoding='utf8'))['리전']
for rn in REGS:
    if rn not in BJ or hashlib.sha256((BK/rn).read_bytes()).hexdigest() != BJ[rn]: raise SystemExit(f'백업 {rn} 확인 실패')
S = REG.get
STONE = S('stone'); DIRT = S('dirt'); SAND = S('sand'); GRASS = S('grass_block', snowy='false'); SULF = S('sulfur')
W0 = S('water', level='0'); W8 = S('water', level='8'); WL = {a: S('water', level=str(8-a)) for a in range(1, 8)}
RIVER = BIO.get('minecraft:river')
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen', 'coral')
T = {}
def tables():
    n = len(REG.names)
    if T.get('n') == n: return T
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    lg = np.array([(a.endswith('_log') or a.endswith('_wood') or a.endswith('_stem')) and a != 'mushroom_stem' for a in nm])
    leaf = np.array([('leaves' in a) or a in ('vine', 'cocoa', 'bee_nest') for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'snow_block') and not a.endswith('coral_block'))
                      for a, l, f, ar, w, ai in zip(nm, lg, leaf, art, wat, air)])
    lava = np.array([a == 'lava' for a in nm])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | lg | leaf | art | plant | lava | mush)
    wlog = np.array(['waterlogged=true' in k for k in ks])
    lvl = np.array([int(p.get('level', '0')) if a == 'water' else -1 for a, p in zip(nm, REG.props)])
    amt = np.where(lvl == 0, 8, np.where(lvl >= 8, 8, np.where(lvl > 0, 8-lvl, 0))).astype(np.int8)
    T.update(n=n, air=air, wat=wat, log=lg, leaf=leaf, art=art, plant=plant, terr=terr, wlog=wlog, lava=lava, src=lvl == 0, fall=lvl >= 8, amt=amt,
             opn=air | plant | wat)
    return T
CH = {}; RAW = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k in CH: return CH[k]
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in BJ: raise SystemExit(f'백업 밖 리전 {rn}')
    if rn not in RAW: RAW[rn] = (BK/rn).read_bytes()
    pl = payload(RAW[rn], 32*(cz % 32)+cx % 32)
    if pl is None: CH[k] = None; return None
    name, root = parse(pl); v = chunk_volume(root)
    CH[k] = dict(name=name, root=root, v=v, nv=v.copy(), bio=chunk_biomes(root), nbio=None); return CH[k]
def vol(box, y0, y1):
    x0, z0, x1, z1 = box; V = np.zeros((y1-y0, z1-z0, x1-x0), np.int32)
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            c = chunk(cx, cz)
            if c is None: continue
            zs, ze, xs, xe = max(z0, cz*16), min(z1, cz*16+16), max(x0, cx*16), min(x1, cx*16+16)
            V[:, zs-z0:ze-z0, xs-x0:xe-x0] = c['nv'][y0+64:y1+64, zs-cz*16:ze-cz*16, xs-cx*16:xe-cx*16]
    return V
def put(box, y0, y1, V):
    x0, z0, x1, z1 = box
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            c = chunk(cx, cz)
            if c is None: continue
            zs, ze, xs, xe = max(z0, cz*16), min(z1, cz*16+16), max(x0, cx*16), min(x1, cx*16+16)
            c['nv'][y0+64:y1+64, zs-cz*16:ze-cz*16, xs-cx*16:xe-cx*16] = V[:, zs-z0:ze-z0, xs-x0:xe-x0]
def topidx(m):
    a = m.any(0); i = m.shape[0]-1-np.argmax(m[::-1], axis=0); i[~a] = -1; return i
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def noise01(shape, scale, seed):
    rng = np.random.default_rng(seed); n = rng.standard_normal((shape[0]//scale+3, shape[1]//scale+3)).astype(np.float32)
    up = nd.zoom(n, scale, order=3)[:shape[0], :shape[1]]; up = (up-up.mean())/(up.std()+1e-6)
    return np.clip(0.5+up/4, 0, 1)
REP = dict(온천=[], 호수={}, 출구={}); UF = []
def unfloat(V, V0):
    """바뀐 기둥 둘레에서 받침이 빈 식물(키 큰 풀 윗부분 등)을 걷는다."""
    tb = tables(); ch2 = nd.binary_dilation((V != V0).any(0), iterations=1); n = 0
    for _ in range(3):
        pl = tb['plant'][V]; ab = np.zeros_like(pl); ab[1:] = tb['air'][V[:-1]] | tb['wat'][V[:-1]] & ~tb['plant'][V[1:]]
        m = pl & ab & ch2[None] & ~tb['wat'][V]
        m[0] = False
        if not m.any(): break
        V[m] = AIR; n += int(m.sum())
    return n
# ---------------------------------------------------------------- 물 흐름 계산
def hmax(a):
    m = np.zeros_like(a)
    np.maximum(m[:, 1:, :], a[:, :-1, :], out=m[:, 1:, :]); np.maximum(m[:, :-1, :], a[:, 1:, :], out=m[:, :-1, :])
    np.maximum(m[:, :, 1:], a[:, :, :-1], out=m[:, :, 1:]); np.maximum(m[:, :, :-1], a[:, :, 1:], out=m[:, :, :-1])
    return m
def hsum(a):
    s = np.zeros(a.shape, np.int8)
    s[:, 1:, :] += a[:, :-1, :]; s[:, :-1, :] += a[:, 1:, :]; s[:, :, 1:] += a[:, :, :-1]; s[:, :, :-1] += a[:, :, 1:]
    return s
def simulate(V, free, near):
    tb = tables()
    opn = tb['opn'][V]; solid = ~opn
    A0 = tb['amt'][V]; S0 = tb['src'][V]; F0 = tb['fall'][V]
    fr = free & opn
    Sx = S0.copy(); A = np.where(Sx | ~fr, A0, 0).astype(np.int8); Fx = F0 & ~fr
    for it in range(2000):
        bs = np.ones_like(Sx); bs[1:] = solid[:-1] | Sx[:-1]
        has = A > 0
        Asp = np.where(has & (Sx | bs), A, 0).astype(np.int8)
        msp = hmax(Asp); mall = hmax(A); sc = hsum(Sx.astype(np.int8))
        above = np.zeros_like(Sx); above[:-1] = has[1:]
        nS = Sx | (fr & (sc >= 2) & bs)
        nA = np.where(nS, 8, np.where(above, 8, np.where(msp-1 >= 1, np.maximum(msp, mall)-1, 0))).astype(np.int8)
        nA = np.where(fr, nA, A); nF = np.where(fr, above & ~nS, Fx)
        if (nA == A).all() and (nS == Sx).all(): break
        A, Sx, Fx = nA, nS, nF
    bs = np.ones_like(Sx); bs[1:] = solid[:-1] | Sx[:-1]
    has = A > 0
    msp = hmax(np.where(has & (Sx | bs), A, 0).astype(np.int8)); above = np.zeros_like(Sx); above[:-1] = has[1:]
    leak = ~free & near & opn & ~has & ((msp-1 >= 1) | above)
    return Sx, A, Fx, leak, it
def flow(Vs, zone2d, seal):
    """Vs: 부피(y,z,x) 일부(보기). zone2d 안 칸의 물을 다시 계산해 쓴다."""
    free = np.broadcast_to(zone2d[None], Vs.shape).copy()
    near = np.broadcast_to(nd.binary_dilation(zone2d, iterations=2)[None], Vs.shape)
    sealed = 0
    for rnd in range(10):
        Sx, A, F, leak, it = simulate(Vs, free, near)
        if not leak.any(): break
        tb = tables()
        for y, z, x in zip(*np.nonzero(leak)):
            Vs[y, z, x] = seal; sealed += 1
            yy = y-1
            while yy >= 0 and tb['opn'][Vs[yy, z, x]] and not tb['wat'][Vs[yy, z, x]] and y-yy < 16:
                Vs[yy, z, x] = seal; sealed += 1; yy -= 1
    tb = tables(); opn = tb['opn'][Vs]; fr = free & opn
    new = np.where(Sx, W0, np.where(F & (A > 0), W8, AIR)).astype(np.int32)
    for a in range(1, 8):
        new = np.where(~Sx & ~F & (A == a), WL[a], new)
    was_w = tb['wat'][Vs]
    put_m = fr & ((A > 0) | was_w)
    Vs[put_m] = new[put_m]
    return dict(반복=int(it), 원천=int((Sx & fr).sum()), 흐르는물=int(((A > 0) & ~Sx & fr).sum()), 막은칸=sealed, 남은샘=int(leak.sum()))
# ---------------------------------------------------------------- ① 온천
K11 = np.load(ED/'06-11_설계.npz')['KIND']
def seg_param(h, w, a, b):
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dz, dx = b[0]-a[0], b[1]-a[1]; L2 = dz*dz+dx*dx+1e-6
    t = np.clip(((zz-a[0])*dz+(xx-a[1])*dx)/L2, 0, 1)
    d = np.hypot(zz-(a[0]+t*dz), xx-(a[1]+t*dx))
    return t, d, float(np.sqrt(L2))
def spring(name, box, arch):
    x0, z0, x1, z1 = box; y0, y1 = 30, 160
    V = vol(box, y0, y1); V0 = V.copy(); tb = tables()
    h, w = z1-z0, x1-x0
    src = tb['src'][V]; si = topidx(src); ws = np.where(si >= 0, si+y0, -999)
    terr = tb['terr'][V]; gi = topidx(terr); G = np.where(gi >= 0, gi+y0, -999)
    wm = ws >= 62
    lab, n = nd.label(wm, structure=np.ones((3, 3)))
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist())
    sz = np.bincount(lab.ravel())
    clus = np.isin(lab, [i for i in range(1, n+1) if sz[i] >= 200 and i not in edge and (ws[lab == i] > 63).any()])
    comps = []
    for L in sorted(set(ws[clus].tolist()), reverse=True):
        lb, k = nd.label(clus & (ws == L), structure=np.ones((3, 3)))
        for i in range(1, k+1):
            m = lb == i
            if m.sum() >= 20: comps.append((L, m))
    POOL = np.zeros((h, w), bool)
    for L, m in comps: POOL |= m
    # 이을 짝: 각 웅덩이 → 가장 가까운 낮은 웅덩이(40칸 안), 같은 높이면 서로 한 번
    pairs = []; seen = set(); touch = []
    for i, (Li, Mi) in enumerate(comps):
        du = nd.distance_transform_edt(~Mi)
        best = None
        for j, (Lj, Mj) in enumerate(comps):
            if j == i or Lj > Li: continue
            dmin = float(du[Mj].min())
            if dmin > 40: continue
            key = (min(i, j), max(i, j))
            if Lj == Li and key in seen: continue
            if best is None or (Lj < Li, -dmin) > (best[2] < Li, -best[1]): best = (j, dmin, Lj)
        if best is None: continue
        j = best[0]; seen.add((min(i, j), max(i, j)))
        if best[1] <= 1.5 and comps[j][0] < Li: touch.append((i, j)); continue      # 맞닿음 → 아랫단 안쪽에 계단 앞자락
        pairs.append((i, j))
    CH_ = np.zeros((h, w), bool); FLOOR = np.full((h, w), -999, np.int32); WTOP = np.full((h, w), -999, np.int32)
    ARCH = np.zeros((h, w), bool); ROOF = np.full((h, w), -999, np.int32); ABUT = np.zeros((h, w), bool)
    info = []
    for i, j in pairs:
        Si, Mi = comps[i]; Sj, Mj = comps[j]
        du, iu = nd.distance_transform_edt(~Mi, return_indices=True)
        dd = np.where(Mj, du, 1e9); k = np.unravel_index(np.argmin(dd), dd.shape)
        b = (float(k[0]), float(k[1])); a = (float(iu[0][k]), float(iu[1][k]))
        t, d, L = seg_param(h, w, a, b)
        hw = 2.6
        cm = (d <= hw) & ~POOL & ~CH_
        s = t*L
        if Si == Sj:
            fl = np.full((h, w), Si-2); wt = np.full((h, w), Si)
        else:
            fl = np.where(s <= 1.8, Si-1, np.maximum(Sj-1, Si-2-np.floor((Si-Sj-1)*(s-1.8)/max(0.5, L-2.8)))).astype(np.int32)
            fl = np.where(s >= L-1.0, Sj-1, fl)
            wt = np.where(fl == Si-1, Si, np.where(fl <= Sj-1, Sj, -999))
        CH_[cm] = True; FLOOR[cm] = fl[cm]; WTOP[cm] = wt[cm]
        na = 0
        if arch:      # 언덕이 높은 구간(지면 ≥ 바닥+8)은 위를 덮은 굴: 바닥+1~+4만 비우고 천장 유황
            am = cm & (G >= fl+8)
            ARCH |= am; ROOF[am] = (fl+5)[am]; na = int(am.sum())
        info.append(dict(위=int(Si), 아래=int(Sj), 길이=round(L, 1), 칸=int(cm.sum()), 굴칸=na))
    # 계단 앞자락: 맞닿은 두 단에서 아랫단 안쪽으로 1칸에 1층씩 내려가는 유황 계단(물이 타고 흘러내림)
    APR = np.zeros((h, w), bool); AFL = np.full((h, w), -999, np.int32)
    dl = nd.distance_transform_edt(POOL)
    ainfo = []
    for i, j in touch:
        Si, Mi = comps[i]; Sj, Mj = comps[j]
        du = nd.distance_transform_edt(~Mi)
        f = (Si-1-np.ceil(du)).astype(np.int32)
        am = Mj & (du > 0) & (f >= Sj) & (dl >= 2) & ~APR
        APR |= am; AFL[am] = f[am]
        ainfo.append(dict(위=int(Si), 아래=int(Sj), 계단칸=int(am.sum())))
    for z, x in zip(*np.nonzero(APR)):
        f = int(AFL[z, x]); c = V[:, z, x]
        for y in range(f+1, y1):
            if tb['wat'][c[y-y0]] or tb['plant'][c[y-y0]]: c[y-y0] = AIR
        for y in range(min(int(G[z, x]), f)-1, f+1):
            b = c[y-y0]
            if tb['opn'][b] or tb['terr'][b]: c[y-y0] = SULF
    # 벽: 물길·앞자락 둘레 1.5칸, 가까운 바닥+2까지
    FL2 = np.where(CH_, FLOOR, AFL)
    dch, ich = nd.distance_transform_edt(~(CH_ | APR), return_indices=True)
    WALL = (dch > 0) & (dch <= 1.6) & ~POOL & ~CH_ & ~ABUT
    wall_t = FL2[ich[0], ich[1]]+2
    # 기둥: 물길 칸 3D 편집
    for z, x in zip(*np.nonzero(CH_)):
        f = int(FLOOR[z, x]); c = V[:, z, x]
        topc = f+1 if not ARCH[z, x] else int(ROOF[z, x])
        for y in range(max(f+1, y0), y1):
            if ARCH[z, x] and y >= topc: break
            b = c[y-y0]
            if tb['art'][b] or tb['log'][b]: continue
            c[y-y0] = AIR
        for y in range(f-2, f+1):
            if tb['opn'][c[y-y0]] or tb['terr'][c[y-y0]]: c[y-y0] = SULF
        if ARCH[z, x]:
            for y in (topc, topc+1):
                if tb['opn'][c[y-y0]]: c[y-y0] = SULF
        wt = int(WTOP[z, x])
        if wt > -999:
            for y in range(f+1, wt+1): c[y-y0] = W0
    for z, x in zip(*np.nonzero(ABUT)):
        c = V[:, z, x]; ry = int(ROOF[z, x])
        for y in range(max(int(G[z, x]), ry-12), ry+2):
            if tb['opn'][c[y-y0]] and not tb['wat'][c[y-y0]]: c[y-y0] = SULF
    for z, x in zip(*np.nonzero(WALL)):
        c = V[:, z, x]; tg = int(wall_t[z, x])
        if G[z, x] < tg:
            for y in range(int(G[z, x])+1, tg+1):
                if tb['opn'][c[y-y0]] and not tb['wat'][c[y-y0]]: c[y-y0] = SULF
    # 재질: 물·물길 둘레 3–5칸 + 06-11 온천 칸(웅덩이·둑·비탈)
    tb = tables()
    W2 = POOL | CH_
    W2s = POOL | (CH_ & ~ARCH)      # 재질 칠하기는 하늘로 트인 물 기준(굴 위 언덕은 그대로)
    k11 = K11[z0:z1, x0:x1]
    nz = noise01((h, w), 7, 61700+list(SPR).index(name))
    terr = tb['terr'][V]; gi = topidx(terr); G2 = np.where(gi >= 0, gi+y0, -999)
    MZ = ((nd.distance_transform_edt(~W2s) <= 3+2*nz) | np.isin(k11, [1, 2])) & (G2 > -999)
    nsulf = 0
    for z, x in zip(*np.nonzero(MZ)):
        c = V[:, z, x]; g_ = int(G2[z, x])
        for y in range(g_-3, g_+1):
            b = c[y-y0]
            if tb['terr'][b] and b != SULF: c[y-y0] = SULF; nsulf += 1
        if g_+1 < y1 and tb['plant'][c[g_+1-y0]]: c[g_+1-y0] = AIR
    # 단 벽면(옆 칸보다 2칸↑ 높은 면)도 유황
    gmin = G2.copy()
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        gmin = np.minimum(gmin, np.roll(np.roll(G2, dz, 0), dx, 1))
    FACE = nd.binary_dilation(MZ, iterations=2) & (G2-gmin >= 2) & (gmin > -999)
    for z, x in zip(*np.nonzero(FACE)):
        c = V[:, z, x]
        for y in range(int(gmin[z, x])+1, int(G2[z, x])+1):
            b = c[y-y0]
            if tb['terr'][b] and b != SULF: c[y-y0] = SULF; nsulf += 1
    # 물 계산
    zone = nd.binary_dilation(W2, iterations=3)
    fs = flow(V[55-y0:110-y0], zone, SULF)
    UF.append(unfloat(V, V0))
    put(box, y0, y1, V)
    # 확인: 둘레 3칸 윗면 유황 비율
    tb = tables(); terr = tb['terr'][V]; gi = topidx(terr)
    topb = V[np.clip(gi, 0, None), np.arange(h)[:, None], np.arange(w)[None, :]]
    rim = (nd.distance_transform_edt(~W2) <= 3) & ~W2 & (gi >= 0)
    flo = W2 & (gi >= 0)
    r = dict(이름=name, 웅덩이=len(comps), 물길=info, 계단앞자락=ainfo, 유황칸=nsulf, 물=fs,
             둑윗면_유황비율=round(float((topb[rim] == SULF).mean()), 3), 바닥_유황비율=round(float((topb[flo] == SULF).mean()), 3),
             바뀐칸=int((V != V0).sum()))
    REP['온천'].append(r); log(name, r)
    return V0, V
# ---------------------------------------------------------------- ② 호수 바닥·물가 모래
def lake():
    box = LAKE; x0, z0, x1, z1 = box; y0, y1 = 50, 125
    V = vol(box, y0, y1); V0 = V.copy(); tb = tables(); h, w = z1-z0, x1-x0
    src = tb['src'][V]; si = topidx(src); ws = np.where(si >= 0, si+y0, -999)
    lab, n = nd.label(ws == 76); sz = np.bincount(lab.ravel()); sz[0] = 0
    LK = lab == int(np.argmax(sz))
    terr = tb['terr'][V]; gi = topidx(terr); G = np.where(gi >= 0, gi+y0, -999)
    nfloor = 0
    for z, x in zip(*np.nonzero(LK & (gi >= 1))):
        c = V[:, z, x]; y = int(gi[z, x])
        if c[y] != SAND and not tb['art'][c[y]]: c[y] = SAND; nfloor += 1
        if tb['opn'][c[y-1]]: c[y-1] = DIRT
    sm = nd.gaussian_filter(np.where(G > -999, G, 76).astype(np.float32), 1.5)
    slope = np.hypot(*np.gradient(sm))
    band = 1+3*noise01((h, w), 9, 61801)+2*(slope < 0.35)
    d = nd.distance_transform_edt(~LK)
    SH = (d > 0) & (d <= band) & (ws == -999) & (gi >= 1) & (G <= 84)
    nsh = 0
    for z, x in zip(*np.nonzero(SH)):
        c = V[:, z, x]; y = int(gi[z, x])
        if tb['art'][c[y]] or not tb['terr'][c[y]] or tb['opn'][c[y-1]]: continue
        c[y] = SAND; nsh += 1
        if tb['plant'][c[y+1]]: c[y+1] = AIR
    UF.append(unfloat(V, V0))
    put(box, y0, y1, V)
    topb = V[np.clip(gi, 0, None), np.arange(h)[:, None], np.arange(w)[None, :]]
    f = LK & (gi >= 1); s_ = (d > 0) & (d <= 2) & (ws == -999) & (gi >= 1)
    r = dict(호수칸=int(LK.sum()), 바닥모래로=nfloor, 물가모래로=nsh, 바닥_모래비율=round(float((topb[f] == SAND).mean()), 3),
             물가2칸_모래비율=round(float((topb[s_] == SAND).mean()), 3))
    REP['호수'] = r; log('호수', r)
    return V0, V
# ---------------------------------------------------------------- ③ 출구 시냇물
G10 = np.load(ED/'06-10_후판독.npz')['g']
def outlet():
    box = OUT; x0, z0, x1, z1 = box; y0, y1 = 40, 170
    V = vol(box, y0, y1); V0 = V.copy(); tb = tables(); h, w = z1-z0, x1-x0
    src = tb['src'][V]; si = topidx(src); ws = np.where(si >= 0, si+y0, -999)
    def big(m, mn):
        lb, k = nd.label(m); sz = np.bincount(lb.ravel()); sz[0] = 0
        return np.isin(lb, [i for i in range(1, k+1) if sz[i] >= mn])
    LKm = big(ws == 76, 500); RVm = big(ws == 62, 500)
    OLD = np.isin(ws, [73, 70, 67, 64, 63]) & ~LKm & ~RVm
    terr = tb['terr'][V]; gi = topidx(terr); G = np.where(gi >= 0, gi+y0, -999)
    # 중심선(세계 좌표) → 촘촘히
    P = np.array([(3719, 1704), (3720, 1710), (3720, 1716), (3719, 1722), (3717, 1728), (3715, 1734), (3714, 1740)], np.float32)
    pts = []
    for i in range(len(P)-1):
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for u in np.linspace(0, 1, 40, endpoint=False):
            pts.append(0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u**3))
    pts = np.array(pts+[P[-1]])
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    # 굽이(가운데만): 수직 방향으로 ±2.2
    tg = np.gradient(pts, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)+1e-6
    nrm = np.c_[-tg[:, 1], tg[:, 0]]
    taper = ss(seg/15)*ss((seg[-1]-seg)/15)
    pts = pts+nrm*(2.2*np.sin(seg/11+0.6)*taper)[:, None]
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    px, pz = pts[:, 0]-x0, pts[:, 1]-z0
    zz, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    D = np.full((h, w), 1e9, np.float32); SS = np.zeros((h, w), np.float32)
    for k in range(len(pts)):
        dk = np.hypot(zz-pz[k], xx-px[k]); u = dk < D; D[u] = dk[u]; SS[u] = seg[k]
    inl = np.array([LKm[int(round(pz[k])), int(round(px[k]))] for k in range(len(pts))])
    inr = np.array([RVm[int(round(pz[k])), int(round(px[k]))] for k in range(len(pts))])
    k0 = int(np.argmax(~inl)); s0 = float(seg[k0])
    k1 = k0+int(np.argmax(inr[k0:])); s1 = float(seg[k1])
    hw = 4.0+0.9*np.sin(SS/4.0+1.3)
    inrng = (SS >= s0-2) & (SS <= s1+2)
    COR = (D <= hw) & inrng & ~LKm & ~RVm
    kk = np.clip(np.floor((SS-s0)/max(1.0, s1-s0)*13), 0, 12).astype(np.int32)
    WLv = 75-kk
    FL = np.where(D < 1.4, WLv-2, WLv-1)
    BANK = (D > hw) & (D <= hw+10) & inrng & ~LKm & ~RVm & ~COR
    # 옛 계단 웅덩이 메우기(물길·둑 밖) → 06-10 지면 높이
    g10 = G10[z0:z1, x0:x1].astype(np.int32)
    NG = G.copy()
    fillm = OLD & ~COR
    dLK = nd.distance_transform_edt(~LKm); dRV = nd.distance_transform_edt(~RVm)
    prof = np.round(77-13*dLK/(dLK+dRV+1e-6)).astype(np.int32)     # 호수 둑 77 → 본류 둑 64로 내려가는 등성이
    NG[fillm] = np.maximum(np.maximum(G[fillm], g10[fillm]), prof[fillm])
    # 둑: 물가 2칸은 수면+1 이상(둑), 그 바깥은 1:1.25로 지면까지(높으면 깎음)
    tgt = (WLv+1+np.maximum(0, D-hw-1)*0.8).round().astype(np.int32)
    cut = BANK & (NG > tgt)
    NG[cut] = tgt[cut]
    lev = BANK & (D <= hw+3) & (NG < WLv+1)
    NG[lev] = (WLv+1)[lev]
    NG[COR] = FL[COR]
    MODC = COR | (NG != G)
    # 나무 걷기: 물길·둑 기둥에 걸린 통나무 덩어리 + 6.5칸 안 잎
    lg = tb['log'][V]
    lab, n = nd.label(lg, structure=np.ones((3, 3, 3), bool))
    hit = set(np.unique(lab[:, COR | BANK]).tolist())-{0}
    keep_ = set()
    objs = nd.find_objects(lab)
    for cid in hit:
        sl = objs[cid-1]
        sl2 = tuple(slice(max(0, s_.start-1), s_.stop+1) for s_ in sl)
        if tb['art'][V[sl2]].any(): keep_.add(cid)
    rm = sorted(hit-keep_)
    ntree = 0; nleaf = 0
    if rm:
        comp = np.isin(lab, rm)
        dist_, ind = nd.distance_transform_edt(~lg, return_indices=True)
        near = np.isin(lab[ind[0], ind[1], ind[2]], rm)
        lf = tb['leaf'][V] & near & (dist_ <= 6.5)
        V[comp] = AIR; V[lf] = AIR; ntree = len(rm); nleaf = int(lf.sum())
    # 기둥 다시 만들기
    nz = noise01((h, w), 5, 61901)
    for z, x in zip(*np.nonzero(MODC)):
        c = V[:, z, x]; g_ = int(G[z, x]); ng_ = int(NG[z, x])
        if g_ == -999: continue
        clear_from = ng_+1 if (COR[z, x] or ng_ < g_ or fillm[z, x]) else None
        if clear_from is not None:
            for y in range(clear_from, y1):
                b = c[y-y0]
                if tb['art'][b] or tb['log'][b]: continue
                c[y-y0] = AIR
        for y in range(g_+1, ng_+1):
            if tb['opn'][c[y-y0]] or tb['wat'][c[y-y0]]: c[y-y0] = DIRT
        if COR[z, x]:
            c[ng_-y0] = SAND
            if tb['opn'][c[ng_-1-y0]]: c[ng_-1-y0] = DIRT
            for y in range(ng_+1, int(WLv[z, x])+1): c[y-y0] = W0
        elif D[z, x] <= hw[z, x]+1+2*nz[z, x]:
            c[ng_-y0] = SAND
            if tb['opn'][c[ng_-1-y0]]: c[ng_-1-y0] = DIRT
        else:
            c[ng_-y0] = GRASS
            for y in (ng_-1, ng_-2):
                if tb['terr'][c[y-y0]] or tb['opn'][c[y-y0]]: c[y-y0] = DIRT
    # 물가 위 잎(물길 위 하늘 트기)
    for z, x in zip(*np.nonzero(COR)):
        c = V[:, z, x]
        for y in range(int(NG[z, x])+1, y1):
            if tb['leaf'][c[y-y0]] or tb['plant'][c[y-y0]] and not tb['wat'][c[y-y0]]: c[y-y0] = AIR
    zone = nd.binary_dilation(COR | fillm, iterations=3) | ((LKm | RVm) & nd.binary_dilation(COR, iterations=14))
    fs = flow(V[55-y0:95-y0], zone, DIRT)
    UF.append(unfloat(V, V0))
    put(box, y0, y1, V)
    # 바이옴 river: 물길
    for z, x in zip(*np.nonzero(COR)):
        X, Z = x+x0, z+z0
        c = chunk(X//16, Z//16)
        if c is None: continue
        if c['nbio'] is None: c['nbio'] = c['bio'].copy()
        lo = (int(NG[z, x])-4+64)//16; k = ((Z % 16)//4)*4+(X % 16)//4
        for nn in range(max(0, lo), 24):
            for q in range(4): c['nbio'][nn, q*16+k] = RIVER
    # 확인: 물길 칸 위가 하늘로 트였고 맨 위가 물인지, 위에서 본 물이 호수~본류 한 덩어리인지
    tb = tables()
    nonair = ~tb['air'][V]; ti = topidx(nonair)
    topb = V[np.clip(ti, 0, None), np.arange(h)[:, None], np.arange(w)[None, :]]
    vis = tb['wat'][topb]
    cor_vis = float(vis[COR].mean())
    lb, _ = nd.label(vis)
    lk_id = np.bincount(lb[LKm & vis]).argmax() if (LKm & vis).any() else -1
    rv_id = np.bincount(lb[RVm & vis]).argmax() if (RVm & vis).any() else -2
    w_ = [int((hw[COR] * 2).min()), int((hw[COR]*2).max())]
    r = dict(물길칸=int(COR.sum()), 길이=round(s1-s0, 1), 폭=w_, 단=13, 메운웅덩이칸=int(fillm.sum()), 깎은둑칸=int(cut.sum()), 쌓은둑칸=int(lev.sum()),
             나무걷음=ntree, 잎걷음=nleaf, 물=fs, 물길_위에서물보임=round(cor_vis, 3), 위에서_호수본류_한덩어리=bool(lk_id == rv_id and lk_id > 0),
             바뀐칸=int((V != V0).sum()))
    REP['출구'] = r; log('출구', r)
    return V0, V
# ---------------------------------------------------------------- 실행
PICS = {}
for nm_, bx in SPR.items():
    PICS[nm_] = (bx, 30, 160)+spring(nm_, bx, arch=(nm_ == '온천3'))
PICS['호수'] = (LAKE, 50, 125)+lake()
PICS['출구'] = (OUT, 40, 170)+outlet()
# 그림: 위에서 본 맨 위 블록(전/후)
from PIL import Image
def topimg(V, y0):
    tb = tables(); nonair = ~tb['air'][V] & ~tb['leaf'][V]; ti = topidx(nonair)
    h, w = ti.shape
    tb_ = V[np.clip(ti, 0, None), np.arange(h)[:, None], np.arange(w)[None, :]]
    y = ti+y0
    gy, gx = np.gradient(y.astype(np.float32)); sh = np.clip(0.75+(-gx-gy)*0.08, 0.35, 1.1)
    nm = np.array(REG.names)[tb_]
    col = np.full((h, w, 3), 0.55, np.float32)
    for k, cc in (('grass_block', (0.45, 0.62, 0.32)), ('sand', (0.86, 0.80, 0.58)), ('sulfur', (0.86, 0.80, 0.25)), ('dirt', (0.5, 0.38, 0.25)),
                  ('stone', (0.5, 0.5, 0.5)), ('calcite', (0.92, 0.92, 0.9)), ('clay', (0.62, 0.64, 0.7)), ('gravel', (0.55, 0.52, 0.5)),
                  ('orange_terracotta', (0.65, 0.35, 0.15)), ('yellow_terracotta', (0.75, 0.55, 0.2)), ('smooth_basalt', (0.25, 0.25, 0.27)), ('basalt', (0.32, 0.32, 0.34))):
        col[nm == k] = cc
    wt = tb['wat'][tb_]
    lvl = np.clip((y-60)/30, 0, 1)
    col[wt] = np.stack([0.15+0*lvl, 0.35+0.4*lvl, 0.85-0.3*lvl], -1)[wt]
    fl = wt & ~tb['src'][tb_]
    col[fl] = [0.75, 0.9, 1.0]
    return (np.clip(col*sh[..., None], 0, 1)*255).astype(np.uint8)
if MODE == '시험':
    np.savez_compressed(Path(sys.argv[2]) if len(sys.argv) > 2 else ED/'06-12_시험부피.npz', names=np.array(REG.names), **{f'{k}_{i}': v for k, (bx, y0, y1, V0, V1) in PICS.items() if k in ('온천3', '출구') for i, v in ((0, V0), (1, V1))})
for nm_, (bx, y0, y1, V0, V1) in PICS.items():
    a, b = topimg(V0, y0), topimg(V1, y0)
    im = np.concatenate([a, np.full((a.shape[0], 6, 3), 255, np.uint8), b], 1)
    sc = 3 if im.shape[1] < 500 else (2 if im.shape[1] < 800 else 1)
    Image.fromarray(im).resize((im.shape[1]*sc, im.shape[0]*sc), Image.NEAREST).save(PV/f'06-12_{nm_}.png')
# ---------------------------------------------------------------- 쓰기
byreg = {}
for (cx, cz), c in CH.items():
    if c is None: continue
    byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
RST = {}
for rn, keys in sorted(byreg.items()):
    patches = {}; nb = 0
    for (cx, cz) in keys:
        c = CH[(cx, cz)]
        d = c['nv'] != c['v']; bchg = c['nbio'] is not None and (c['nbio'] != c['bio']).any()
        if not d.any() and not bchg: continue
        root = c['root']
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e_ for e_ in arr if not d[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e_ for e_ in arr if not d[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]))
        store_volume(root, c['nv'], c['v'])
        if bchg: store_biomes(root, c['nbio'], c['bio'])
        Tb = tables(); nonair = ~Tb['air'][c['nv']]
        t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        patches[32*(cz % 32)+cx % 32] = serialize(c['name'], root); nb += int(d.sum())
    raw = RAW[rn]
    if WRITE:
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        RST[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 저장해시=hashlib.sha256((REGION/rn).read_bytes()).hexdigest())
    else:
        RST[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 시험바이트=len(build_region(raw, patches)) if patches else 0)
    log(rn, RST[rn])
(QA/('06-12_적용_기록.json' if WRITE else '06-12_적용_시험.json')).write_text(json.dumps(dict(결과=REP, 뜬식물걷음=UF, 리전=RST), ensure_ascii=False, indent=1, default=int), encoding='utf8')
if WRITE:
    (QA/'06-12_저장해시.txt').write_text('\n'.join(f"region/{rn}\t{(REGION/rn).stat().st_size}\t{v['저장해시']}" for rn, v in sorted(RST.items()))+'\n', encoding='utf8')
log('끝', '쓰기' if WRITE else '시험')
