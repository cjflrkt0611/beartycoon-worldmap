"""16-0 검토2보정 R2·R3·R5·R6·R7 칸 설계(정본 읽기만). 결과: 칸_검토2보정.json, 설계_검토2보정.npz, 수치_검토2보정.json
python -I -X utf8 d1_설계.py
 R2 고원 밑 B 뜬 이끼 돌벽돌 반블록 3개 → 걷음(밑이 6칸 비어 받침이 기둥처럼 됨)
 R3 빈4 흔적 소품: 백업(16-0_빈3빈4_전)의 소품 더미(땅 위 울타리·조약돌·통나무)를 지금 땅 위에 같은 순서로 다시 쌓음
 R5 고원 밑 C 남쪽 테두리: (나)·(다) 웅덩이 테두리 줄을 열 옮김(굽힘), (가) 8칸 벽은 무너진 비탈 단·홈·턱받이로 나눔. 턱 높이·물 높이 그대로
 R6 동해안 만 B 서쪽 물가(x5708)·만 A 남쪽 1칸 단(z1434): 열 옮김(굽힘), 물은 옮겨 온 바다 물(Y62 이하)뿐
 R7 빈4 곧은 벼랑 3곳: 열 옮김(굽힘), 높이 유지
열 옮김 = 선에 수직 방향으로 열(땅·물·풀)을 d칸 옮김. d는 선을 따라 부드러운 잡음(이웃 차 ≤1, 양 끝 0), 띠 가장자리로 갈수록 0.
안전: 옮긴 뒤 새 물 샘(물 옆·위 빈칸) 생긴 선 자리는 d=0으로 되돌려 다시 계산(0이 될 때까지), 받침 없는 풀 걷음, 뜬 블록 셈.
지킬 곳(설치 상자 ±6, 흙길, 나무·인공 블록 열, 고원 밑 C 가운데 마른 구덩이, Y≥175)은 옮기지 않음."""
import sys, json, gzip, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토2보정')
import numpy as np
from scipy import ndimage as nd
import c0
from c0 import io, L, WS, HERE
from c12 import kind_of, is_tree, is_art
BK_B34 = WS/'백업/16-0/16-0_빈3빈4_전/region'
BK_EAST = WS/'백업/16-0/16-0_동해안_전/region'
def log(*a): print(*a, flush=True)
# ---------------------------------------------------------------- 분류표
def T(nm, f): return c0.tab(nm, f)
WATERISH_N = ('water', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant')
def tabs():
    n = io.REG.names
    air = T('air', lambda s: s.endswith('air'))
    wat = T('wat', lambda s: s in WATERISH_N)
    plant = T('plant', lambda s: kind_of(s) == 1 and s not in WATERISH_N)
    tree = T('tree', is_tree)
    art = T('art', lambda s: is_art(s) or s in ('cobblestone', 'mossy_cobblestone', 'coal_block'))
    solid = ~air & ~wat & ~plant & ~T('lava', lambda s: s == 'lava')
    return air, wat, plant, tree, art, solid
def wlogged():
    return np.array([io.REG.props[i].get('waterlogged') == 'true' for i in range(len(io.REG.names))])
# ---------------------------------------------------------------- 설치 상자
_, _root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXES = []
for e in _root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    BOXES.append((min(b[0], b[2])-6, min(b[1], b[3])-6, max(b[0], b[2])+6, max(b[1], b[3])+6))
# ---------------------------------------------------------------- 현장
class Site:
    def __init__(s, nm, x0, z0, x1, z1, base=None):
        V, (X0, Z0) = c0.read(x0, z0, x1, z1, base=base)
        s.nm, s.V0, s.X0, s.Z0 = nm, V, X0, Z0; s.V = V.copy(); s.SZ, s.SX = V.shape[1], V.shape[2]
        air, wat, plant, tree, art, solid = tabs()
        s.H0 = s.ground(s.V0)
        yy = np.arange(384)[:, None, None]-64
        above = yy >= s.H0[None]-2
        s.PROT = ((tree[s.V0] | art[s.V0]) & above).any(0)
        dp = T('dp', lambda n_: n_ == 'dirt_path')
        s.PROT |= (dp[s.V0] & above).any(0)
        for (a, b, c, d) in BOXES:
            i0, j0, i1, j1 = b-Z0, a-X0, d+1-Z0, c+1-X0
            if i1 > 0 and j1 > 0 and i0 < s.SZ and j0 < s.SX: s.PROT[max(0, i0):i1, max(0, j0):j1] = True
        s.PROT |= s.H0 >= 170
        s.tag = np.full((s.SZ, s.SX), '', object)
    def ground(s, V):
        air, wat, plant, tree, art, solid = tabs()
        m = solid[V] & ~tree[V]
        t = 383-np.argmax(m[::-1], 0); t[~m.any(0)] = -1
        return t-64
    def surf(s, V):
        """윗면(지반 또는 물 맨 위)"""
        air, wat, plant, tree, art, solid = tabs()
        m = (solid[V] & ~tree[V]) | wat[V]
        t = 383-np.argmax(m[::-1], 0); t[~m.any(0)] = -1
        return t-64
    def topnz(s, V):
        """맨 위 공기 아닌 칸(나무 빼고)"""
        air, wat, plant, tree, art, solid = tabs()
        m = ~air[V] & ~tree[V]
        t = 383-np.argmax(m[::-1], 0); t[~m.any(0)] = -1
        return t-64
    def ij(s, x, z): return z-s.Z0, x-s.X0
    def mask_box(s, x0, z0, x1, z1):
        M = np.zeros((s.SZ, s.SX), bool); M[z0-s.Z0:z1-s.Z0+1, x0-s.X0:x1-s.X0+1] = True; return M
# ---------------------------------------------------------------- 물 샘·뜬 블록·받침 없는 풀
def leaks(V):
    air, wat, plant, tree, art, solid = tabs(); wl = wlogged()
    src = wat[V] | wl[V]; op = air[V] | plant[V]
    L_ = np.zeros(V.shape, bool)
    L_[:, :, :-1] |= src[:, :, :-1] & op[:, :, 1:]; L_[:, :, 1:] |= src[:, :, 1:] & op[:, :, :-1]
    L_[:, :-1, :] |= src[:, :-1, :] & op[:, 1:, :]; L_[:, 1:, :] |= src[:, 1:, :] & op[:, :-1, :]
    L_[1:] |= src[1:] & op[:-1]
    L_[:, 0, :] = L_[:, -1, :] = False; L_[:, :, 0] = L_[:, :, -1] = False
    return L_
def floating(V):
    air, wat, plant, tree, art, solid = tabs()
    sol = solid[V] & ~tree[V]; nb = np.zeros(V.shape, bool)
    for ax in (0, 1, 2):
        for sh in (1, -1): nb |= np.roll(sol, sh, ax)
    f = sol & ~nb; f[:, 0, :] = f[:, -1, :] = False; f[:, :, 0] = f[:, :, -1] = False; f[0] = f[-1] = False
    return f
def fix_plants(V, cols):
    """바뀐 열에서 밑이 지반 아닌 풀은 공기로(두 번: 큰 풀 윗동)"""
    air, wat, plant, tree, art, solid = tabs(); AIRI = io.AIR; n = 0
    for _ in range(3):
        for (i, j) in cols:
            c = V[:, i, j]; p = plant[c]; below = np.r_[False, (solid[c] & ~tree[c])[:-1]] | np.r_[False, plant[c][:-1]]
            # 큰 풀 윗동은 아랫동 위에 있어야 함, 아랫동 풀은 지반 위
            bad = p & ~below
            up = np.array([io.REG.props[int(b)].get('half') == 'upper' for b in c]) & p
            lowok = np.r_[False, (plant[c] & ~up)[:-1]]
            bad |= up & ~lowok
            bad |= p & ~up & np.r_[False, plant[c][:-1]]       # 풀 위 풀(윗동 아님)도 걷음
            if bad.any(): V[bad, i, j] = AIRI; n += int(bad.sum())
    return n
# ---------------------------------------------------------------- 선 잡음
def dline(n, amp, sig, seed, taper):
    r = np.random.default_rng(seed).standard_normal(n+8*sig)
    g = nd.gaussian_filter1d(r, sig)[4*sig:4*sig+n]; g = g/g.std()*amp
    k = np.arange(n); t = np.clip(np.minimum(k+1, n-k)/taper, 0, 1); t = t*t*(3-2*t)
    return np.clip(g*t, -amp*1.25, amp*1.25)
def limit(d, fixed=None):
    d = d.copy()
    for _ in range(50):
        ch = False
        for k in range(1, len(d)):
            if d[k]-d[k-1] > 1: d[k] = d[k-1]+1; ch = True
            if d[k-1]-d[k] > 1: d[k] = d[k-1]-1; ch = True
        for k in range(len(d)-2, -1, -1):
            if d[k]-d[k+1] > 1: d[k] = d[k+1]+1; ch = True
            if d[k+1]-d[k] > 1: d[k] = d[k+1]-1; ch = True
        if fixed is not None:
            ch2 = (d[fixed] != 0).any(); d[fixed] = 0; ch = ch or ch2
        if not ch: break
    return d
def good_d(d, core):
    """가운데 구간에서 같은 d 가 8칸 넘게 이어지지 않고, 32칸 창마다 d 폭 ≥3"""
    dc = d[core]; run = best = 1
    for k in range(1, len(dc)):
        run = run+1 if dc[k] == dc[k-1] else 1; best = max(best, run)
    w = min(32, len(dc)); span = min(int(dc[k:k+w].max()-dc[k:k+w].min()) for k in range(0, len(dc)-w+1))
    return best, span
# ---------------------------------------------------------------- 열 옮김
def transplant(S, spec):
    """spec: 이름, 축('x'=선이 남북, d 는 x 방향으로 옮김 / 'z'=선이 동서, d 는 z 방향), 선 범위 a0..a1, 띠 b0..b1, 가운데 c0..c1, amp, sig, seed,
    잼='창'(축, x0, x1, z0, z1): 잡음 씨앗을 바꿔 가며 옮겨 보고 높이차 2↑·3↑ 곧은 16 미만·±1 32 미만이 되는 첫 씨앗을 고름(없으면 가장 나은 것)."""
    nm, ax, a0, a1, b0, b1, k0, k1, amp, sig, seed = (spec[k] for k in ('이름', '축', 'a0', 'a1', 'b0', 'b1', 'c0', 'c1', 'amp', 'sig', 'seed'))
    n = a1-a0+1; core = slice(max(0, 8), max(9, n-8))
    bp = np.arange(b0, b1+1); w = np.ones(len(bp))
    if not spec.get('w1'):
        for q, b in enumerate(bp):
            if b < k0: w[q] = (b-b0+1)/(k0-b0+1)
            elif b > k1: w[q] = (b1-b+1)/(b1-k1+1)
    V0 = S.V.copy()            # 이 선 앞 상태(앞 선 결과 포함)
    H0 = S.ground(V0); TOP0 = S.topnz(V0)
    L0 = leaks(V0)
    def run_d(d0):
        fixed = np.zeros(n, bool)
        for it in range(30):
            d = limit(d0, fixed); V = V0.copy(); touched = []
            for a in range(a0, a1+1):
                da = d[a-a0]
                if da == 0: continue
                for q, b in enumerate(bp):
                    de = int(round(da*w[q]))
                    if de == 0: continue
                    if ax == 'x': (ti, tj), (si, sj) = S.ij(b, a), S.ij(b-de, a)
                    else: (ti, tj), (si, sj) = S.ij(a, b), S.ij(a, b-de)
                    if not (0 <= si < S.SZ and 0 <= sj < S.SX): continue
                    if S.PROT[ti, tj] or S.PROT[si, sj]: continue
                    lo = min(H0[ti, tj], H0[si, sj])-3+64; hi = max(TOP0[ti, tj], TOP0[si, sj])+2+64
                    V[lo:hi+1, ti, tj] = V0[lo:hi+1, si, sj]; touched.append((ti, tj, a))
            Ln = leaks(V) & ~L0
            if not Ln.any(): return V, d, fixed, touched, it
            _, li, lj = np.nonzero(Ln)
            bad = set(); tset = {(ti, tj): a for (ti, tj, a) in touched}
            for i_, j_ in zip(li, lj):
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        a = tset.get((i_+di, j_+dj))
                        if a is not None: bad.add(a)
            if not bad: return None
            for a in bad: fixed[a-a0] = True
        return None
    def score(V):
        m = spec.get('잼')
        if not m: return 0, {}
        ax_, xa, xb, za, zb = m; Hs = S.surf(V); i0, i1, j0, j1 = za-S.Z0, zb-S.Z0, xa-S.X0, xb-S.X0
        r = {}
        for thr in (2, 3):
            e, bb, _ = straight(Hs, ax_, thr, i0, i1, j0, j1); r[thr] = (e, bb)
        sc = max(0, r[2][0]-15)+max(0, r[3][0]-15)+max(0, r[2][1]-31)+max(0, r[3][1]-31)
        return sc, r
    best = None; tries = 0
    for sd in range(seed, seed+3000):
        d0 = limit(np.round(dline(n, amp, sig, sd, spec.get('taper', 8))).astype(int))
        run, span = good_d(d0, core)
        ok = (run <= spec.get('maxrun', 7)) and span >= spec.get('minspan', 3) and (d0.max() <= amp+1) and (d0.min() >= -amp-1)
        if not ok: continue
        res = run_d(d0)
        if res is None: continue
        tries += 1
        sc, r = score(res[0])
        if best is None or sc < best[0]: best = (sc, sd, res, r)
        if sc == 0 or tries >= spec.get('tries', 40): break
    assert best, ('잡음 못 찾음', nm)
    sc, sd, (V, d, fixed, touched, it), r = best
    cols = {(ti, tj) for (ti, tj, a) in touched}
    npl = fix_plants(V, cols)
    S.V = V
    for (ti, tj) in cols: S.tag[ti, tj] = spec['항목']
    return dict(이름=nm, seed=sd, 시도=tries, 기준넘음점수=sc, 잰값={f'높이차{k}↑(곧은,±1)': v for k, v in r.items()}, d_범위=[int(d.min()), int(d.max())],
                되돌린선자리=int(fixed.sum()), 옮긴열=len(cols), 걷은풀=npl, 반복=it+1, d=[int(v) for v in d])
# ---------------------------------------------------------------- 곧은 줄 재기
def straight(Hs, ax, thr, i0, i1, j0, j1):
    """Hs 2D 윗면. ax='z': 동서 줄(행 경계 z|z+1), ax='x': 남북 줄. 창 [i0,i1]×[j0,j1](배열 첨자). 반환 (정확히 곧은 최장, ±1 최장, 자리)"""
    A = Hs if ax == 'z' else Hs.T
    if ax == 'x': i0, i1, j0, j1 = j0, j1, i0, i1
    E = np.abs(A[1:]-A[:-1]) >= thr           # E[r] = 행 r|r+1 경계
    E = E[i0:i1, j0:j1+1]
    ex = best_ex = 0; where = None
    for r in range(E.shape[0]):
        run = 0
        for c in range(E.shape[1]):
            run = run+1 if E[r, c] else 0
            if run > best_ex: best_ex = run; where = (r+i0, c+j0-run+1)
    best_b = 0
    for r in range(E.shape[0]):
        B = E[max(0, r-1):r+2].any(0); run = 0
        for c in range(len(B)):
            run = run+1 if B[c] else 0; best_b = max(best_b, run)
    return best_ex, best_b, where
def crest(Hs, ax, i0, i1, j0, j1):
    """줄마다 가장 큰 높이차 자리(벼랑 마루) → 같은 자리 최장, ±1 최장"""
    A = Hs if ax == 'x' else Hs.T                     # ax='x': 남북 줄, 행=z 마다 x 방향 높이차
    if ax == 'z': i0, i1, j0, j1 = j0, j1, i0, i1
    D = np.abs(np.diff(A[i0:i1+1, j0:j1+1], axis=1)); pos = D.argmax(1); mx = D.max(1)
    ex = bb = r1 = r2 = 1
    for k in range(1, len(pos)):
        r1 = r1+1 if pos[k] == pos[k-1] and mx[k] >= 2 else 1; ex = max(ex, r1)
    for k in range(len(pos)):
        lo = hi = pos[k]; run = 0
        for m in range(k, len(pos)):
            lo = min(lo, pos[m]); hi = max(hi, pos[m])
            if hi-lo > 2 or mx[m] < 2: break
            run += 1
        bb = max(bb, run)
    return int(ex), int(bb)
# ================================================================ 실행
OUT = []; NUM = {}
def diff_cells(S, item_default):
    D = S.V != S.V0
    yy, ii, jj = np.nonzero(D); out = []
    for y, i, j in zip(yy, ii, jj):
        out.append(dict(x=int(j+S.X0), y=int(y-64), z=int(i+S.Z0), 전=io.REG.keys[int(S.V0[y, i, j])], 후=io.REG.keys[int(S.V[y, i, j])],
                        항목=S.tag[i, j] or item_default))
    return out
def check(S, nm):
    L0 = leaks(S.V0); L1 = leaks(S.V); F0 = floating(S.V0); F1 = floating(S.V)
    air, wat, plant, tree, art, solid = tabs()
    D = S.V != S.V0
    w_hi = int((wat[S.V] & ~wat[S.V0] & (np.arange(384)[:, None, None]-64 > 62)).sum())
    newwat = int((wat[S.V] & ~wat[S.V0]).sum())
    prot = int((D.any(0) & S.PROT).sum())
    r = dict(바뀐칸=int(D.sum()), 새물샘=int((L1 & ~L0).sum()), 없어진물샘=int((L0 & ~L1).sum()), 새뜬블록=int((F1 & ~F0).sum()),
             새물칸=newwat, 새물칸중_Y62넘음=w_hi, 지킬열바뀜=prot, Y175이상바뀜=int(D[175+64:].sum()),
             자작=int(sum(1 for i in np.unique(S.V[D]) if 'birch' in io.REG.names[int(i)])))
    NUM.setdefault('검사', {})[nm] = r; log(nm, r); return r
# ---------------------------------------------------------------- R2
SB = Site('B', 4750, 2230, 4772, 2252)
for (x, y, z) in [(4763, 76, 2236), (4760, 76, 2244), (4758, 76, 2246)]:
    i, j = SB.ij(x, z); assert 'slab' in io.REG.names[int(SB.V[y+64, i, j])]
    SB.V[y+64, i, j] = io.AIR; SB.tag[i, j] = 'R2'
F0 = floating(SB.V0); F1 = floating(SB.V)
NUM['R2'] = dict(뜬반블록_전=int(sum(F0[y+64, z-SB.Z0, x-SB.X0] for (x, y, z) in [(4763, 76, 2236), (4760, 76, 2244), (4758, 76, 2246)])),
                 상자둘레뜬블록_전=int(F0.sum()), 상자둘레뜬블록_후=int(F1.sum()), 방법='걷음(밑 Y70–75 6칸이 비어 받침을 놓으면 6칸 기둥이 됨)')
check(SB, 'R2'); OUT += diff_cells(SB, 'R2')
# ---------------------------------------------------------------- R3
S3 = Site('B4p', 1600, 2640, 1820, 2750); B3 = Site('B4p_bk', 1600, 2640, 1820, 2750, base=BK_B34)
cols3 = [(1606, 2667), (1608, 2667), (1609, 2668), (1610, 2669), (1606, 2670),
         (1809, 2648), (1810, 2646), (1811, 2647), (1812, 2647), (1812, 2650), (1813, 2646), (1813, 2648), (1750, 2742), (1751, 2744)]
air, wat, plant, tree, art, solid = tabs()
r3 = []
for (x, z) in cols3:
    i, j = S3.ij(x, z)
    cb = B3.V0[:, i, j]; cn = S3.V[:, i, j]
    sol = solid & ~art & ~tree
    gb = int(383-np.argmax(sol[cb][::-1])); gn = int(383-np.argmax(sol[cn][::-1]))
    stack = []
    y = gb+1
    while art[cb[y]] or tree[cb[y]]: stack.append(int(cb[y])); y += 1
    # 지금 땅 위 소품(남아 있던 위쪽 울타리)
    cur = []; y = gn+1
    while art[cn[y]] or tree[cn[y]]: cur.append(int(cn[y])); y += 1
    new = cn.copy()
    for k, b in enumerate(stack): new[gn+1+k] = b
    for k in range(len(stack), len(cur)): new[gn+1+k] = io.AIR
    # 위 공기에 풀이 있으면 그대로 둠(소품 위 풀 없음 확인)
    assert all(air[new[gn+1+len(stack)+q]] or plant[new[gn+1+len(stack)+q]] for q in range(1)), (x, z)
    S3.V[:, i, j] = new; S3.tag[i, j] = 'R3'
    r3.append(dict(x=x, z=z, 원래땅Y=gb-64, 지금땅Y=gn-64, 원래더미=[io.REG.names[b] for b in stack], 놓는Y=[gn-64+1+k for k in range(len(stack))]))
NUM['R3'] = r3
check(S3, 'R3'); OUT += diff_cells(S3, 'R3')
# ---------------------------------------------------------------- R7 빈4 벼랑
SB4 = Site('B4', 1688, 2540, 1918, 2748)
R7 = [dict(이름='R7가_x1782', 항목='R7', 축='x', a0=2626, a1=2714, b0=1766, b1=1804, c0=1775, c1=1797, amp=5, sig=4, seed=701, taper=10, minspan=4, 잼=('x', 1778, 1792, 2630, 2712)),
      dict(이름='R7나_x1893', 항목='R7', 축='x', a0=2548, a1=2604, b0=1878, b1=1912, c0=1886, c1=1904, amp=4, sig=4, seed=702, taper=8, minspan=4, 잼=('x', 1886, 1902, 2552, 2600)),
      dict(이름='R7다_z2725', 항목='R7', 축='z', a0=1696, a1=1754, b0=2710, b1=2740, c0=2717, c1=2733, amp=4, sig=4, seed=703, taper=8, minspan=4, 잼=('z', 1700, 1750, 2718, 2732))]
Hs_b = SB4.surf(SB4.V0)
NUM['R7'] = []
for sp in R7:
    r = transplant(SB4, sp); NUM['R7'].append(r); log(r['이름'], {k: v for k, v in r.items() if k != 'd'})
check(SB4, 'R7'); OUT += diff_cells(SB4, 'R7')
Hs_a = SB4.surf(SB4.V)
win7 = {'R7가_x1782': ('x', 1778, 1792, 2630, 2712), 'R7나_x1893': ('x', 1886, 1902, 2552, 2600), 'R7다_z2725': ('z', 1700, 1750, 2718, 2732)}
NUM['R7_곧음'] = {}
for nm, (ax, xa, xb, za, zb) in win7.items():
    i0, i1, j0, j1 = za-SB4.Z0, zb-SB4.Z0, xa-SB4.X0, xb-SB4.X0
    o = {}
    for thr in (2, 3):
        b_ = straight(Hs_b, ax, thr, i0, i1, j0, j1); a_ = straight(Hs_a, ax, thr, i0, i1, j0, j1)
        o[f'높이차{thr}↑_곧은최장_전후'] = [b_[0], a_[0]]; o[f'높이차{thr}↑_±1최장_전후'] = [b_[1], a_[1]]
    cb = crest(Hs_b, ax, i0, i1, j0, j1); ca = crest(Hs_a, ax, i0, i1, j0, j1)
    o['마루선_같은자리최장_전후'] = [cb[0], ca[0]]; o['마루선_±1최장_전후'] = [cb[1], ca[1]]
    NUM['R7_곧음'][nm] = o; log(nm, o)
# ---------------------------------------------------------------- R5 고원 밑 C
SC = Site('C', 5024, 2384, 5144, 2430)
pit = SC.mask_box(5053, 2393, 5061, 2401); SC.PROT |= pit
Hs_cb = SC.surf(SC.V0)
# (가) 8칸 벽: 무너진 비탈 단(C)·턱받이(L)·홈(N)을 잡음 구간으로 섞음
air, wat, plant, tree, art, solid = tabs()
ga = []
rng = np.random.default_rng(5110)
xs = list(range(5106, 5127))
kinds = []
pat = ['C', 'C', 'C', 'L', 'L', 'N', 'N', 'C', 'C', 'L', 'L', 'L', 'C', 'C', 'C', 'N', 'L', 'L', 'C', 'C', 'C']
assert len(pat) == len(xs)
V = SC.V
for x, kd in zip(xs, pat):
    iw, j = SC.ij(x, 2410); ic = iw+1; ic2 = iw+2; ib = iw-1
    Hw = int(SC.ground(V[:, iw:iw+1, j:j+1])[0, 0]); Hb = int(SC.ground(V[:, ib:ib+1, j:j+1])[0, 0])
    colw = V[:, iw, j].copy(); topm = int(colw[Hw+64])
    wl = int(SC.surf(V[:, ic:ic+1, j:j+1])[0, 0])            # 도랑 물 높이
    if not wat[V[wl+64, ic, j]]: ga.append(dict(x=x, 종류='건너뜀(도랑 물 없음)')); continue
    if Hw <= wl+2: ga.append(dict(x=x, 종류='건너뜀(벽 낮음)', 벽Y=Hw, 물Y=wl)); continue
    Lh = wl+max(2, int(round((Hw-wl)/2)))
    def face(y):
        b = int(colw[y+64]); return b if solid[b] and not art[b] else int(colw[min(Hw, y)+64]) if solid[int(colw[min(Hw, y)+64])] else topm
    if kd in ('C', 'N') and Hw > Lh+1 and Hb >= Hw-1:
        # 벽 앞줄(z2410)을 Lh 까지 깎음(뒤 z2409 는 그대로)
        for y in range(Lh+1, Hw+4):
            if plant[V[y+64, iw, j]] or (solid[V[y+64, iw, j]] and y > Lh): V[y+64, iw, j] = io.AIR
        V[Lh+64, iw, j] = topm
    if kd == 'C':
        # 도랑 첫 줄(z2411)을 Lh-1 까지 채움(무너진 흙·돌), 둘째 줄은 반쯤
        for y in range(wl-1, Lh):
            V[y+64, ic, j] = face(y) if y < Lh-1 else topm
        h2 = wl+(1 if rng.random() < 0.6 else 0)
        if h2 > wl:
            for y in range(wl-1, h2+1): V[y+64, ic2, j] = face(y) if y < h2 else topm
    if kd == 'L':
        for y in range(wl-1, Lh+1):
            V[y+64, ic, j] = face(y) if y < Lh else topm
    for jj_ in (iw, ic, ic2): SC.tag[jj_, j] = 'R5'
    ga.append(dict(x=x, 종류=kd, 벽Y=Hw, 물Y=wl, 단Y=Lh))
fix_plants(SC.V, {(SC.ij(x, z)) for x in xs for z in (2409, 2410, 2411, 2412)})
NUM['R5가'] = ga
R5 = [dict(이름='R5나_z2400', 항목='R5', 축='z', a0=5034, a1=5080, b0=2396, b1=2405, c0=2396, c1=2405, w1=1, amp=2, sig=3, seed=511, taper=5, minspan=3, maxrun=7, tries=80, 잼=('z', 5037, 5078, 2396, 2404)),
      dict(이름='R5다_z2416', 항목='R5', 축='z', a0=5068, a1=5098, b0=2414, b1=2419, c0=2414, c1=2419, w1=1, amp=2, sig=3, seed=521, taper=5, minspan=3, maxrun=6, tries=80, 잼=('z', 5074, 5093, 2413, 2419))]
NUM['R5'] = []
for sp in R5:
    r = transplant(SC, sp); NUM['R5'].append(r); log(r['이름'], {k: v for k, v in r.items() if k != 'd'})
check(SC, 'R5'); OUT += diff_cells(SC, 'R5')
Hs_ca = SC.surf(SC.V)
win5 = {'R5가_z2410': ('z', 5108, 5126, 2406, 2414), 'R5나_z2400': ('z', 5037, 5078, 2396, 2404), 'R5다_z2416': ('z', 5074, 5093, 2413, 2419)}
NUM['R5_곧음'] = {}
for nm, (ax, xa, xb, za, zb) in win5.items():
    i0, i1, j0, j1 = za-SC.Z0, zb-SC.Z0, xa-SC.X0, xb-SC.X0
    o = {}
    for thr in (2, 3):
        b_ = straight(Hs_cb, ax, thr, i0, i1, j0, j1); a_ = straight(Hs_ca, ax, thr, i0, i1, j0, j1)
        o[f'높이차{thr}↑_곧은최장_전후'] = [b_[0], a_[0]]; o[f'높이차{thr}↑_±1최장_전후'] = [b_[1], a_[1]]
    NUM['R5_곧음'][nm] = o; log(nm, o)
# 물 높이 그대로: 물 칸의 물 맨 위 높이 목록 전후
def wl_levels(S, V):
    air, wat, plant, tree, art, solid = tabs(); w = wat[V]
    top = w & ~np.r_[w[1:], np.zeros((1,)+w.shape[1:], bool)]
    return collections.Counter((np.nonzero(top)[0]-64).tolist())
NUM['R5_물맨위높이_전'] = dict(sorted(wl_levels(SC, SC.V0).items())); NUM['R5_물맨위높이_후'] = dict(sorted(wl_levels(SC, SC.V).items()))
# ---------------------------------------------------------------- R6 동해안
SEA = Site('EB', 5684, 1968, 5730, 2030); SEAb = Site('EB_bk', 5684, 1968, 5730, 2030, base=BK_EAST)
SEA_A = Site('EA', 5690, 1418, 5760, 1452); SEA_Ab = Site('EA_bk', 5690, 1418, 5760, 1452, base=BK_EAST)
R6 = [(SEA, dict(이름='R6_만B서쪽물가_x5708', 항목='R6', 축='x', a0=1976, a1=2024, b0=5697, b1=5722, c0=5702, c1=5716, amp=3, sig=4, seed=601, taper=7, minspan=3)),
      (SEA_A, dict(이름='R6_만A남쪽단_z1434', 항목='R6', 축='z', a0=5702, a1=5750, b0=1426, b1=1444, c0=1430, c1=1439, amp=3, sig=4, seed=602, taper=7, minspan=3))]
NUM['R6'] = []
for S_, sp in R6:
    r = transplant(S_, sp); NUM['R6'].append(r); log(r['이름'], {k: v for k, v in r.items() if k != 'd'})
check(SEA, 'R6_B'); check(SEA_A, 'R6_A')
OUT += diff_cells(SEA, 'R6') + diff_cells(SEA_A, 'R6')
# 만 B 서쪽 물가 재질 경계(모래 ↔ 그 밖), 만 A 남쪽 낮춘 곳 경계(백업보다 낮은 열)
def topname(S, V):
    air, wat, plant, tree, art, solid = tabs(); H = S.ground(V)
    return np.vectorize(lambda b: io.REG.names[int(b)])(np.take_along_axis(V, (H+64)[None], 0)[0])
def mask_runs(M, ax, i0, i1, j0, j1):
    return straight(M.astype(int)*10, ax, 5, i0, i1, j0, j1)
o = {}
for lab, V_ in (('전', SEA.V0), ('후', SEA.V)):
    tn = topname(SEA, V_); air, wat, plant, tree, art, solid = tabs()
    M = np.isin(tn, ['sand', 'gravel', 'suspicious_sand']) | wat[V_].any(0) & (SEA.surf(V_) > SEA.ground(V_))
    o[lab] = mask_runs(M, 'x', 1980-SEA.Z0, 2020-SEA.Z0, 5700-SEA.X0, 5716-SEA.X0)
    wM = (SEA.surf(V_) > SEA.ground(V_))
    o[lab+'_물가'] = mask_runs(wM, 'x', 1980-SEA.Z0, 2020-SEA.Z0, 5700-SEA.X0, 5722-SEA.X0)
NUM['R6_만B_곧음'] = dict(모래경계_곧은최장_전후=[o['전'][0], o['후'][0]], 모래경계_pm1최장_전후=[o['전'][1], o['후'][1]],
                         물가_곧은최장_전후=[o['전_물가'][0], o['후_물가'][0]], 물가_pm1최장_전후=[o['전_물가'][1], o['후_물가'][1]])
HbA = SEA_Ab.ground(SEA_Ab.V0)
o = {}
for lab, V_ in (('전', SEA_A.V0), ('후', SEA_A.V)):
    M = SEA_A.ground(V_) < HbA
    o[lab] = mask_runs(M, 'z', 1426-SEA_A.Z0, 1444-SEA_A.Z0, 5705-SEA_A.X0, 5745-SEA_A.X0)
    Hs = SEA_A.surf(V_); o[lab+'_단'] = straight(Hs, 'z', 1, 1430-SEA_A.Z0, 1439-SEA_A.Z0, 5707-SEA_A.X0, 5743-SEA_A.X0)
NUM['R6_만A_곧음'] = dict(낮춘곳경계_곧은최장_전후=[o['전'][0], o['후'][0]], 낮춘곳경계_pm1최장_전후=[o['전'][1], o['후'][1]],
                         높이1단_곧은최장_전후=[o['전_단'][0], o['후_단'][0]])
log('R6 곧음', NUM['R6_만B_곧음'], NUM['R6_만A_곧음'])
# ---------------------------------------------------------------- 저장
seen = set()
for c in OUT:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후']
    assert not (c['후'].startswith('minecraft:water') and c['y'] > 62 and c['항목'] == 'R6'), c
json.dump(dict(칸=OUT), open(HERE/'칸_검토2보정.json', 'w', encoding='utf8'), ensure_ascii=False)
NUM['칸수'] = dict(collections.Counter(c['항목'] for c in OUT)); NUM['칸수']['합'] = len(OUT)
json.dump(NUM, open(HERE/'수치_검토2보정.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
sv = {}
for S_ in (SB4, SC, SEA, SEA_A):
    sv[S_.nm+'_H0'] = S_.surf(S_.V0); sv[S_.nm+'_H1'] = S_.surf(S_.V); sv[S_.nm+'_G0'] = S_.ground(S_.V0); sv[S_.nm+'_G1'] = S_.ground(S_.V)
    sv[S_.nm+'_T0'] = topname(S_, S_.V0); sv[S_.nm+'_T1'] = topname(S_, S_.V); sv[S_.nm+'_o'] = np.array([S_.X0, S_.Z0])
    sv[S_.nm+'_P'] = S_.PROT
np.savez_compressed(HERE/'설계_검토2보정.npz', **sv)
log('칸', NUM['칸수'])
