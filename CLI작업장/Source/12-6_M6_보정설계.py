"""12-6 M6 보정 설계: 불규칙한 바위 마루 + 들쭉날쭉한 바위 덩이 난간(뾰족 바위 하나) + 입구 구덩이 없앰 + 새 안산암 안 씀.
정본 백업(읽기만)에서 설계해 Editing\\12-6\\M6_설계_보정.npz 를 만든다(세계에 쓰지 않음). 적용은 12-6_M6_서봉정상.py apply <npz>.
사용: 12-6_M6_보정설계.py [씨앗 시작]"""
import sys, importlib.util, json, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
io = C.io
ED = C.ROOT / 'Editing/12-6'
sys.path.insert(0, str(C.ROOT / 'Editing/12-2'))
import m6lib as M
import c12
X0, Z0, Y0 = M.X0, M.Z0, M.Y0
SUM = (1748, 3792); FL = 247
EX0, EZ0, EX1, EZ1 = 1728, 3776, 1768, 3806
BOX = (1660, 3720, 1830, 3812, 150, 262); SEED = [(1733, 230, 3796)]
H, W = EZ1 - EZ0, EX1 - EX0
zz, xx = np.mgrid[EZ0:EZ1, EX0:EX1]

C.SRC = C.ROOT.parent / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261128_0100/dimensions/minecraft/overworld/region'   # 4차: 새 기준
V = C.Box(M.X0, M.Z0, M.X1, M.Z1, M.Y0, M.Y1, src=True).V
G_ = lambda n, **p: C.R.get(n, **p)
AIR = C.AIR; ST = G_('stone'); TF = G_('tuff'); CB = G_('cobblestone'); MCB = G_('mossy_cobblestone')
STAIR = {(k, d): G_(k, facing=d, half='bottom', shape='straight', waterlogged='false') for k in ('stone_stairs', 'cobblestone_stairs') for d in ('north', 'south', 'east', 'west')}
SLAB = G_('stone_slab', type='bottom', waterlogged='false')
keys = list(io.REG.keys)
nm, solid, climb, water = M.classify(keys)
S0 = solid[V]
g = (V.shape[0] - 1 - np.argmax(S0[::-1], 0)) + Y0
G = g[EZ0 - Z0:EZ1 - Z0, EX0 - X0:EX1 - X0].astype(np.int32)
# 둘레 정상부 원래 지표 재질(설계 상자 안, Y225 이상)
gb = nm[V[G - Y0, zz - Z0, xx - X0]]
cnt0 = collections.Counter(gb[G >= 225].tolist()); print('둘레 정상부 원래 지표(Y225↑)', cnt0.most_common(8))
P_TUFF = cnt0.get('tuff', 0) / max(1, cnt0.get('tuff', 0) + cnt0.get('stone', 0)); print('돌:응회암 중 응회암 비율', round(P_TUFF, 2))
fpts, nfloor = M.floor_points(V, nm)
_gy = (V.shape[0] - 1 - np.argmax(S0[::-1], 0)) + Y0
_zz, _xx = np.mgrid[Z0:M.Z1, X0:M.X1]
_gm = (_xx >= 1760) & (_xx <= 1800) & (_zz < 3804) & (_zz >= 3720) & (_gy == 64) & (_xx % 2 == 0) & (_zz % 2 == 0)
_p = np.stack([_xx[_gm] + .5, np.full(int(_gm.sum()), 65.0), _zz[_gm] + .5], 1)
fpts = np.concatenate([fpts, (_p + [0, 1.5, 0]).astype(np.float32), (_p + [0, 3.0, 0]).astype(np.float32)]); print('북쪽 골 바닥 과녁', int(_gm.sum()) * 2, '점 추가, 과녁 합계', len(fpts))
R0, st0 = M.reach(S0, np.zeros_like(S0), water[V], SEED, BOX)
by0, bz0, bx0 = BOX[4], BOX[1], BOX[0]
bd = np.array([M.C[0] - (SUM[0] + .5), M.C[1] - (SUM[1] + .5)]); bd /= np.linalg.norm(bd)


def circularity(m):
    per = int((m[1:] != m[:-1]).sum() + (m[:, 1:] != m[:, :-1]).sum() + m[0].sum() + m[-1].sum() + m[:, 0].sum() + m[:, -1].sum())
    return 4 * np.pi * m.sum() / max(1, per) ** 2


def plateau(seed):
    rng = np.random.default_rng(seed)
    cx, cz = 1748.2 + rng.uniform(-0.6, 0.6), 3791.6 + rng.uniform(-0.5, 0.5); th = rng.uniform(0, np.pi)
    a, b = rng.uniform(4.1, 4.9), rng.uniform(3.0, 3.6)
    u = (xx + .5 - cx) * np.cos(th) + (zz + .5 - cz) * np.sin(th); v = -(xx + .5 - cx) * np.sin(th) + (zz + .5 - cz) * np.cos(th)
    n1 = C.noise((H, W), 2.6, seed * 7 + 1, 1); n1 /= n1.std(); n2 = C.noise((H, W), 5.5, seed * 7 + 2, 1); n2 /= n2.std()
    PL = (np.hypot(u / a, v / b) + 0.22 * n1 + 0.20 * n2) < 1.0
    PL &= (zz >= 3788) & (zz <= 3798) & (xx >= 1743) & (xx <= 1755)
    for x, z in ((1748, 3788), (1749, 3788), (1748, 3789), (1749, 3789)): PL[z - EZ0, x - EX0] = True
    lab, n = nd.label(PL)
    if n > 1: PL = lab == lab[3789 - EZ0, 1748 - EX0]
    PL = nd.binary_fill_holes(PL)
    return PL


def build(seed, rim_min=2, matfix=None):
    PL = plateau(seed)
    area = int(PL.sum())
    zs, xs = np.nonzero(PL); crop = PL[zs.min():zs.max() + 1, xs.min():xs.max() + 1]
    mir = c12.mirror_iou(crop); circ = circularity(PL)
    if not (45 <= area <= 55) or max(mir) >= 0.6 or circ > 0.66: return None, ('마루 모양', area, mir, round(circ, 2))
    rng = np.random.default_rng(seed + 1000)
    dist = nd.distance_transform_edt(~PL)
    dx, dz = xx + .5 - (SUM[0] + .5), zz + .5 - (SUM[1] + .5); dn = np.hypot(dx, dz) + 1e-6
    cosb = (dx * bd[0] + dz * bd[1]) / dn
    # --- 계단 길(원래 시안에서 맨 아래 단 z3793 을 뺌: 그 자리는 원래 땅 그대로 → 남·서쪽 평지에서 바로 둘째 단으로)
    path = []
    for i, z in enumerate(range(3792, 3785, -1)):
        for x in (1740, 1741): path.append((x, z, 234 + i, 'stairs', 'north'))
    for x in (1740, 1741):
        for z in (3784, 3785): path.append((x, z, 240, 'land', None))
    for i, x in enumerate(range(1742, 1748)):
        for z in (3784, 3785): path.append((x, z, 241 + i, 'stairs', 'east'))
    for x in (1748, 1749):
        for z in (3784, 3785): path.append((x, z, 246, 'land', None))
    for i, z in enumerate((3786, 3787)):
        for x in (1748, 1749): path.append((x, z, 247 + i, 'stairs', 'south'))
    path.append((1750, 3784, 245, 'slab', None)); path.append((1750, 3785, 245, 'slab', None))
    path.append((1748, 3788, 248, 'floor', None)); path.append((1749, 3788, 248, 'floor', None))
    zsel = int(rng.integers(3789, 3792)); i = 3792 - zsel            # 단 폭 2–3칸 섞기(5차: 덧단 3개 = 북행 1칸 + 동행 이어진 2칸)
    path.append((1742, zsel, 234 + i, 'stairs', 'north'))
    x0e = int(rng.integers(1743, 1746))
    for x in (x0e, x0e + 1): path.append((x, 3786, 241 + (x - 1742), 'stairs', 'east'))
    pm = np.zeros((H, W), bool); pfeet = np.zeros((H, W), np.int32)
    for x, z, f, k, d in path: pm[z - EZ0, x - EX0] = True; pfeet[z - EZ0, x - EX0] = f
    # --- 난간: 보스 쪽 가장자리의 바위 덩이(마루 바닥 위 2–4칸, 한 곳은 5칸 뾰족 바위). 1칸은 올라설 수 있어 딜각이 깨지므로 쓰지 않는다
    ring1 = nd.binary_dilation(PL, np.ones((3, 3), bool)) & ~PL & ~pm
    rim = ring1 & (cosb > -0.30) & (zz < 3800)
    nr = C.noise((H, W), 2.2, seed * 7 + 3, 1); nr /= nr.std()
    rh = np.where(nr > 0.55, 4, np.where(nr < -0.35, 2, 3)); rh = np.maximum(rh, rim_min)
    # 같은 높이가 5칸 넘게 이어지지 않게
    for _ in range(20):
        okk = True
        for hv in (2, 3, 4):
            m = rim & (rh == hv); lab, n = nd.label(m, structure=np.ones((3, 3)))
            for i in range(1, n + 1):
                c = np.argwhere(lab == i)
                if len(c) >= 5:
                    z_, x_ = c[len(c) // 2]; rh[z_, x_] = hv + 1 if hv < 4 else 3; okk = False
        if okk: break
    # 뾰족 바위: 남동쪽(보스 쪽) 난간 한 곳
    cand = np.argwhere(rim & (cosb > 0.75))
    spike = None
    if len(cand):
        z_, x_ = cand[rng.integers(len(cand))]; spike = (int(x_ + EX0), int(z_ + EZ0)); rh[z_, x_] = 5
        for dz_, dx_ in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            a, b = z_ + dz_, x_ + dx_
            if 0 <= a < H and 0 <= b < W and rim[a, b] and rng.random() < 0.6: rh[a, b] = max(rh[a, b], 4 if rng.random() < 0.5 else 3)
    for _ in range(30):                                  # 뾰족 바위 둘레를 올린 뒤에도 같은 높이 5칸 연속이 없게
        okk = True
        for hv in (2, 3, 4):
            m = rim & (rh == hv); lab, n = nd.label(m, structure=np.ones((3, 3)))
            for i in range(1, n + 1):
                c = np.argwhere(lab == i)
                if len(c) >= 5:
                    z_, x_ = c[len(c) // 2]; rh[z_, x_] = hv + 1 if hv < 4 else 3; okk = False
        if okk: break
    # 난간 바깥 덧바위(두 번째 고리 일부): 벽면을 깨는 덩이
    ring2 = nd.binary_dilation(rim, np.ones((3, 3), bool)) & ~PL & ~rim & ~pm & (cosb > -0.30) & (zz < 3800)
    lump = ring2 & (C.noise((H, W), 2.0, seed * 7 + 4, 1) > 0.25)
    lh = np.where(C.noise((H, W), 1.8, seed * 7 + 5, 1) > 0, 1, 0)         # 마루 바닥 +1 또는 +0
    # --- 버팀 바위(필요한 만큼만: 가파르게)
    n1 = c12.fbm((H, W), 6, 61 + seed)
    s = 7.0 + 4.0 * n1
    base_boss = FL + 1.0 - (dist - 1) * s
    base_open = FL - 1.0 - (dist - 1) * s
    w = np.clip((cosb + 0.30) / 0.25, 0, 1)
    T = base_open * (1 - w) + base_boss * w
    Hn = np.maximum(G, np.round(T).astype(np.int32))
    Hn = G.copy()   # 바깥 버팀을 쌓지 않는다(사방) #                    # 트인 쪽(서·북)은 바깥 버팀을 쌓지 않는다 → 굵은 탑이 되지 않게
    Hn = np.where((G < 205) | (zz >= 3800), G, Hn)
    Hn[PL] = FL
    Hn[rim] = FL + rh[rim]
    Hn[lump] = np.maximum(Hn[lump], FL + lh[lump])
    Hn[zz < 3784] = G[zz < 3784]
    Hn = np.where(pm, pfeet - 1, Hn)
    dpm, (iz, ix) = nd.distance_transform_edt(~pm, return_indices=True)
    cap = pfeet[iz, ix] - 1 + np.ceil(dpm * 2.0).astype(np.int32) + 1
    near = (dpm > 0) & (dpm <= 2.5) & ~PL & ~rim
    Hn = np.where(near & (Hn > G), np.maximum(G, np.minimum(Hn, cap)), Hn)
    # 입구 둘레는 원래 땅 그대로(구덩이 없앰): 계단 서쪽과 남쪽 평지
    apron = ((xx <= 1739) & (zz >= 3786)) | ((xx <= 1741) & (zz >= 3793))
    Hn = np.where(apron & ~pm, G, Hn)
    # 맨 아래 단 앞 칸(1740,3793)이 단과 같은 높이면 한 칸 낮춰 단으로 걸어 들어가게
    for x in (1740, 1741):
        if G[3793 - EZ0, x - EX0] == 233: Hn[3793 - EZ0, x - EX0] = 232
    # 트인 쪽 마루 밑은 통째로 채우지 않고 안쪽으로 갈수록 두꺼워지는 바위 턱(처마)으로: 두께 = 3 + (2.5–4)×가장자리에서의 거리
    # --- 4차: 낙하 막는 바위 턱. 걷는 칸(마루·계단) 옆 열이 4칸 넘게 낮으면 그 열을 '옆 걷는 칸 중 가장 높은 발 높이 + 2~3'까지 올린다(올라설 수 없게)
    walk = np.full((H, W), -999); walk[PL] = FL + 1; walk[pm] = pfeet[pm]

    def nbmax(a, eight):
        o = np.full(a.shape, -999)
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                if (dz_ == 0 and dx_ == 0) or (not eight and dz_ and dx_): continue
                o = np.maximum(o, np.roll(np.roll(a, dz_, 0), dx_, 1))
        return o
    ngd = C.noise((H, W), 1.7, seed * 7 + 11, 1)
    w4, w8 = nbmax(walk, False), nbmax(walk, True)
    gall = (walk == -999) & (w4 > -999) & ~rim & (zz >= 3784) & (zz < 3800) & ((w4 - (Hn + 1)) > 4)
    stw = np.full((H, W), -999); stw[pm] = pfeet[pm]; stw[PL] = -999
    st4 = nbmax(np.where(pm & (pfeet < 248), pfeet, -999), False)
    gst = gall & (st4 > -999)                             # 계단 구간 옆(걷다 미끄러지지 않게)
    gpl = gall & ~gst                                     # 마루 가장자리만 닿는 자리
    west = gst & (xx <= 1747) & (zz >= 3786)              # 전망을 가리는 서쪽 계단 턱 → 1칸
    tall = gst & ~west
    ncb = C.noise((H, W), 1.4, seed * 7 + 13, 1); ncb /= ncb.std()
    curb = gpl & (ncb > 0.0) & ~EXC                       # 마루 북·서 가장자리: 절반쯤 자리에만 1칸 턱(1–3칸 덩이)
    lb_, n_ = nd.label(curb, structure=np.ones((3, 3)))
    for i_ in range(1, n_ + 1):
        c_ = np.argwhere(lb_ == i_)
        for z_, x_ in c_[3:]: curb[z_, x_] = False
    Hn = np.where(tall, w8 + 1 + (ngd > 0.2), Hn)
    Hn = np.where(west & ~EXC, w8, Hn)                    # 옆 걷는 칸 발 높이와 같은 블록 = 1칸 턱
    Hn = np.where(curb, FL + 1, Hn)
    guard = tall | (west & ~EXC) | curb
    guard_pl = curb
    par = tall                                            # 계단 옆 높은 턱(바닥까지 채움)
    if par.any():                                         # 밑동 넓히기: 계단 옆 턱 바깥 두 줄을 낮은 덩이로(민벽을 끊음)
        dpar, (pz, px) = nd.distance_transform_edt(~par, return_indices=True)
        hp = Hn[pz, px]
        nb1 = C.noise((H, W), 1.6, seed * 7 + 12, 1); nb1 /= nb1.std()
        free = (walk == -999) & ~guard & ~rim & ~PL & ~lump & (zz >= 3786) & (zz < 3800) & ~apron
        r1 = free & (dpar > 0) & (dpar < 1.5); r2 = free & (dpar >= 1.5) & (dpar < 2.6)
        Hn = np.where(r1, np.maximum(Hn, hp - 3 - np.rint(1.5 * np.clip(nb1, -1, 1) + 1.5).astype(int)), Hn)
        if R2: Hn = np.where(r2 & (nb1 > -0.3), np.maximum(Hn, hp - 8 - np.rint(2 * np.clip(nb1, -1, 1) + 2).astype(int)), Hn)
    cap_reg = PL | rim | lump | guard_pl
    e_in = nd.distance_transform_edt(cap_reg)
    md = C.noise((H, W), 4.5, seed * 7 + 8, 1); md /= md.std()
    msl = np.clip(0.30 + 0.20 * md, 0.0, 0.55)                 # 한 층에 안으로 들어가는 칸 수(0 = 수직 갈비, 평균 약 0.3)
    jt = C.noise((H, W), 1.8, seed * 7 + 9, 1); jt /= jt.std()
    depth = 2 + (e_in - 1 + 0.45 * np.clip(jt, -1, 1) + 0.45) / np.maximum(msl, 0.04)
    under = FL - np.round(depth).astype(np.int32)              # 이 Y 부터 위를 채움(원래 땅보다 높을 때만)
    under = np.where(cap_reg, under, 999)
    # 처마는 1칸 돌출까지만: 밑이 비는 칸의 한 층 아래에, 8방향 이웃 기둥 중 채워진 것이 없으면 그 칸을 더 내려 채운다
    bot = np.where(cap_reg, np.maximum(G + 1, under), 999)     # 기둥별 채움 바닥 Y (원래 땅 위)
    solidbot = np.where(cap_reg, np.where(under <= G + 1, -999, under), np.where(True, -999, 0))   # 그 기둥이 Y≥solidbot 에서 고체(원래 땅은 G 까지 고체)
    for _ in range(60):
        chg = False
        nbmin = np.full((H, W), 999)
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                if dz_ == 0 and dx_ == 0: continue
                sh = np.roll(np.roll(np.where(cap_reg, bot, 999), dz_, 0), dx_, 1); gsh = np.roll(np.roll(G, dz_, 0), dx_, 1)
                nbmin = np.minimum(nbmin, np.where(sh <= gsh + 1, -999, sh))       # 이웃 기둥의 '공중 바닥'(땅에 닿았으면 −999)
                nbmin = np.minimum(nbmin, np.where(np.roll(np.roll(cap_reg, dz_, 0), dx_, 1), 999, gsh + 1 - 1000 * 0) if False else nbmin)
        # 이 기둥 바닥 칸(bot) 아래 층(bot−1)에 이웃 고체가 있어야 한다: 이웃이 땅(G≥bot−1) 이거나 이웃 채움 바닥 ≤ bot−1
        ok = np.zeros((H, W), bool)
        for dz_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                if (dz_ == 0) == (dx_ == 0): continue          # 4방향(면)으로만 받침을 인정
                gsh = np.roll(np.roll(G, dz_, 0), dx_, 1); bsh = np.roll(np.roll(np.where(cap_reg, bot, 999), dz_, 0), dx_, 1)
                ok |= (gsh >= bot - 1) | (bsh <= bot - 1)
        need = cap_reg & (bot > G + 1) & ~ok
        if not need.any(): break
        bot = np.where(need, bot - 1, bot)
    under = np.where(cap_reg, bot, 999)
    # --- 재질(기둥 단위 덩어리): 돌·응회암 = 둘레 비율, 조약돌·이끼 조약돌 소량
    mt = C.noise((H, W), 4.0, seed * 7 + 6, 2); mt /= mt.std()
    mat = np.where(mt > np.quantile(mt, 1 - P_TUFF), TF, ST)
    mc = C.noise((H, W), 3.5, seed * 7 + 7, 1); mc /= mc.std()
    mat = np.where(mc > 1.25, CB, mat); mat = np.where(mc < -1.45, MCB, mat)
    if matfix is not None:
        for mid in (CB, MCB):
            m_ = (mat == mid) & matfix; lab_, n_ = nd.label(m_)
            if n_:
                sz_ = nd.sum(m_, lab_, np.arange(1, n_ + 1)); small_ = np.isin(lab_, np.nonzero(sz_ < 12)[0] + 1)
                mat = np.where(small_, np.where(mt > np.quantile(mt, 1 - P_TUFF), TF, ST), mat)
            mat = np.where((mat == mid) & ~matfix, np.where(mt > np.quantile(mt, 1 - P_TUFF), TF, ST), mat)
    V2 = V.copy(); info = {(x, z): (f, k, d) for x, z, f, k, d in path}
    n2 = c12.fbm((H, W), 3, 62 + seed)
    for a in range(H):
        for b in range(W):
            x, z = b + EX0, a + EZ0; g0, h1 = int(G[a, b]), int(Hn[a, b]); col = V2[:, z - Z0, x - X0]
            if (x, z) in info:
                f, k, d = info[(x, z)]; top = f - 1
                if top > g0: col[g0 + 1 - Y0:top - Y0] = mat[a, b]
                col[top - Y0:top + 4 - Y0] = AIR
                if k == 'stairs': col[top - Y0] = STAIR[('cobblestone_stairs' if n2[a, b] > 0.66 else 'stone_stairs', d)]
                elif k == 'slab': col[top - 1 - Y0] = ST; col[top - Y0] = SLAB
                else: col[top - Y0] = mat[a, b] if mat[a, b] != MCB else ST
                below = col[:top - Y0]; hole = ~S0[:top - Y0, z - Z0, x - X0]; hole[:max(0, g0 - Y0)] = False; below[hole] = mat[a, b]
                continue
            if h1 > g0:
                b0 = g0 + 1
                if cap_reg[a, b] and under[a, b] > g0 + 1: b0 = int(under[a, b])
                col[b0 - Y0:h1 + 1 - Y0] = mat[a, b]
            elif h1 < g0:
                col[h1 + 1 - Y0:g0 + 4 - Y0] = AIR
                if PL[a, b]: col[h1 - Y0] = mat[a, b]
                elif nm[col[h1 - Y0]] == 'dirt': col[h1 - Y0] = G_('grass_block', snowy='false')
            if PL[a, b]: col[FL + 1 - Y0:FL + 4 - Y0] = AIR; col[FL - Y0] = mat[a, b]
    return dict(V2=V2, PL=PL, rim=rim, rh=rh, Hn=Hn, path=path, pm=pm, pfeet=pfeet, spike=spike, lump=lump, guard=guard, curb=curb, tall=tall, west=west & ~EXC, mir=mir, circ=circ, area=area, mat=mat), None


def check(D):
    V2 = D['V2']; S1 = solid[V2]
    R1, st1 = M.reach(S1, np.zeros_like(S1), water[V2], SEED, BOX)
    yy, zz_, xx_ = np.nonzero(st1); Xw = xx_ + bx0; Zw = zz_ + bz0; Yf = yy + by0
    near = np.hypot(Xw + .5 - (SUM[0] + .5), Zw + .5 - (SUM[1] + .5)) <= 40
    Xw, Zw, Yf = Xw[near], Zw[near], Yf[near]; rch = R1[yy[near], zz_[near], xx_[near]]
    was = R0[Yf - by0, Zw - bz0, Xw - bx0] & st0[Yf - by0, Zw - bz0, Xw - bx0]
    new = rch & ~was
    pl = np.array([(EX0 <= x < EX1 and EZ0 <= z < EZ1 and bool(D['PL'][z - EZ0, x - EX0]) and y == FL + 1) for x, y, z in zip(Xw, Yf, Zw)])
    chk = new | (pl & rch)
    eyes = np.stack([Xw + .5, Yf + 1.62, Zw + .5], 1).astype(np.float32)[chk]
    vis = np.zeros(len(eyes), np.int32); visj = np.zeros(len(eyes), np.int32)
    for ox_, oz_ in ((0, 0), (.45, .45), (.45, -.45), (-.45, .45), (-.45, -.45)):     # 칸 가운데 + 네 귀
        e2 = eyes + np.array([ox_, 0, oz_], np.float32)
        vis += M.sightcheck(S1, e2, fpts); visj += M.sightcheck(S1, e2 + np.array([0, 1.25, 0], np.float32), fpts)
    bad = [(int(x), int(y), int(z)) for (x, y, z), a, b in zip(zip(Xw[chk], Yf[chk], Zw[chk]), vis, visj) if a > 0 or b > 0]
    return dict(마루=int(D['PL'].sum()), 마루닿음=int((pl & rch).sum()), 새칸=int(new.sum()), 보임=int((vis > 0).sum()), 뛰어보임=int((visj > 0).sum())), bad


def view_open(S1, PL, far=24.0):
    """마루 칸마다 눈높이에서 북서 90° 부채꼴(서→북) 수평선 46개 중 far 칸 안에 막히지 않는 비율."""
    zs_, xs_ = np.nonzero(PL); out = []
    th = np.radians(np.arange(180, 271, 2)); dxs, dzs = np.cos(th), np.sin(th)
    for a_, b_ in zip(zs_, xs_):
        ex, ey, ez = b_ + EX0 + .5, FL + 1 + 1.62, a_ + EZ0 + .5
        open_ = np.ones(len(th), bool)
        for t in np.arange(0.3, far, 0.25):
            ix = np.floor(ex + dxs * t).astype(int) - X0; iz = np.floor(ez + dzs * t).astype(int) - Z0; iy = int(np.floor(ey)) - Y0
            open_ &= ~S1[iy, iz, ix]
        out.append(open_.mean())
    out = np.array(out)
    c = np.argmin(np.hypot(zs_ - zs_.mean(), xs_ - xs_.mean()))
    return float(out.mean()), float(out[c]), float(out.min())


def shape_checks(D):
    sub = (slice(200 - Y0, 262 - Y0), slice(EZ0 - Z0, EZ1 - Z0), slice(EX0 - X0, EX1 - X0))
    A = solid[D['V2'][sub]]; B0 = solid[V[sub]]; new = A & ~B0
    below_air = np.zeros_like(A); below_air[1:] = ~A[:-1]
    ov = new & below_air                                    # 처마(밑이 빈 새 고체)
    # 2칸 이상 내민 처마: 그 칸 아래 층에서 8방향 이웃이 모두 빔
    nb = np.zeros_like(A)
    for dz_ in (-1, 0, 1):
        for dx_ in (-1, 0, 1):
            if dz_ or dx_: nb |= np.roll(np.roll(A, dz_, 1), dx_, 2)
    nbl = np.zeros_like(A); nbl[1:] = nb[:-1]
    ov2 = ov & ~nbl
    # 5×5 넘는 같은 수직면: 네 방향 드러난 면
    faces = 0
    for ax, sh in ((2, 1), (2, -1), (1, 1), (1, -1)):
        ex = A & ~np.roll(A, sh, ax) & (new | np.roll(new, 0, 0))
        ex &= nd.binary_dilation(new, iterations=1)
        for i in range(A.shape[ax]):
            pl_ = ex[:, :, i] if ax == 2 else ex[:, i, :]
            if pl_.sum() >= 25: faces += int(nd.binary_erosion(pl_, structure=np.ones((5, 5), bool)).sum() > 0)
    used = (D['V2'][sub] != V[sub]).any(0)
    faces = 0
    for ax, sh in ((2, 1), (2, -1), (1, 1), (1, -1)):
        ex = A & ~np.roll(A, sh, ax)
        for i in range(1, A.shape[ax] - 1):
            pa = ex[:, :, i] if ax == 2 else ex[:, i, :]
            if pa.sum() < 25: continue
            pn = (new[:, :, i] if ax == 2 else new[:, i, :]) & pa
            full = nd.uniform_filter(pa.astype(np.float32), 5, mode='constant') > 0.999
            cntn = nd.uniform_filter(pn.astype(np.float32), 5, mode='constant') * 25
            faces += int((full & (cntn >= 13)).any())
    walk = np.full((H, W), -999); walk[D['PL']] = FL + 1; walk[D['pm']] = D['pfeet'][D['pm']]
    drops = []
    for a_, b_ in zip(*np.nonzero((walk > -999) & (walk < FL + 1))):
        f = int(walk[a_, b_])
        for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a2, b2 = a_ + dz_, b_ + dx_
            col = A[:, a2, b2]
            if col[f - 200] or col[f + 1 - 200]: continue
            below = np.nonzero(col[:f - 200])[0]
            d = f - (int(below.max()) + 200 + 1) if len(below) else 99
            if d > 4: drops.append((int(b_ + EX0), f, int(a_ + EZ0), dz_, dx_, d))
    D['drops'] = drops
    return int(ov.sum()), int(ov2.sum()), faces, used


EXC = np.zeros((H, W), bool); R2 = False
start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
for seed in range(start, start + 400):
    done = False
    for r2 in (False, True):
        R2 = r2; EXC = np.zeros((H, W), bool)
        for attempt in range(8):
            D, why = build(seed)
            if D is None: break
            ov, ov2, faces, used = shape_checks(D)
            D, _ = build(seed, 2, matfix=used)
            ov, ov2, faces, used = shape_checks(D)
            vw = view_open(solid[D['V2']], D['PL'])
            print('씨앗', seed, '밑동 둘째 줄', r2, '시도', attempt, '넓이', D['area'], '처마', ov, '2칸↑ 처마', ov2, '5×5 수직면', faces, '계단 낙하 변', len(D['drops']), '전망(평균/가운데/최소)', [round(v, 2) for v in vw], flush=True)
            if ov2 or faces or D['drops']: break
            o, bad = check(D)
            print('   ', o, bad[:4], flush=True)
            if o['마루닿음'] != o['마루']: break
            if o['보임'] == 0 and o['뛰어보임'] == 0:
                if vw[1] >= 0.6 and vw[0] >= 0.6: done = True
                break
            # 바닥이 보이는 자리가 1칸 턱 꼭대기면 그 턱을 뺀다
            hit = False
            for x_, y_, z_ in bad:
                a_, b_ = z_ - EZ0, x_ - EX0
                if 0 <= a_ < H and 0 <= b_ < W and (D['curb'][a_, b_] or D['west'][a_, b_]): EXC[a_, b_] = True; hit = True
            if not hit: break
        if done: break
    if not done: continue
    ch2 = (D['V2'] != V)
    sub = (slice(200 - Y0, 262 - Y0), slice(EZ0 - Z0, EZ1 - Z0), slice(EX0 - X0, EX1 - X0))
    out_of = int(ch2.sum()) - int(ch2[sub].sum())
    print('바뀐 블록', int(ch2.sum()), '설계 상자 밖', out_of, '뾰족 바위', D['spike'], '난간 높이', collections.Counter(D['rh'][D['rim']].tolist()), '1칸 턱', int(D['curb'].sum()), '서쪽 계단 1칸 턱', int(D['west'].sum()), '계단 옆 높은 턱', int(D['tall'].sum()), '뺀 턱', int(EXC.sum()))
    assert out_of == 0
    np.savez_compressed(ED / 'M6_설계_보정.npz', vol_origin_xyz=np.array([EX0, 200, EZ0]), vol_before=V[sub], vol_after=D['V2'][sub], vol_keys=np.array(io.REG.keys),
                        plateau=D['PL'], rim=D['rim'], rim_h=D['rh'], guard=D['guard'], curb=D['curb'], tall=D['tall'], west=D['west'], pfeet=D['pfeet'], pm=D['pm'],
                        path=np.array([(x, z, f) for x, z, f, k, d in D['path']]), seed=np.array(seed), spike=np.array(D['spike'] or (0, 0)), view=np.array(vw))
    break
