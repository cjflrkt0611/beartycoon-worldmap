"""04-1C 설계: C 다리를 옆모습·평면 곡선 다리로 다시 짓는다(월드 쓰기 없음). 출발 = 백업/04-1C/r.9.3.mca (04-1B·05-0A 적용 뒤 작업장).
1) 옛 C 다리(04-1B 편집 목록 칸) → 그 칸의 04-1B 전 값(= 백업/04-1, B3 상태)으로 되돌림 + 백업/04-1 과 같아졌는지 확인
2) 새 중심선(곡률 매듭 적분, 반지름 ≥ 45) · 옆모습(서끝 Tw → 최저 Tw-DEPTH(길이 F 지점) → 동끝 Te, 양쪽 포물선 꼴)
3) 폭 7 띠의 칸마다 반 칸 높이 → 판·반블록·계단, 이웃 턱 0.5 넘으면 낮은 쪽을 올림 → 양 옆 끝 줄 울타리(아래 판), 머리 3칸 비움
4) 양 끝 밑 가문비 원목(진행 축), 착지 절벽 가장자리 1–2칸 바위 턱, 땅 위로 놓은 상판 밑 1–2칸 메움
출력: Editing/04-1C_편집_C다리.npz, Editing/04-1C_다리_meta.json, QA/04-1C_설계.json
실행: python -I Source/04-1C_설계.py"""
import sys, json, time, math
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
from b41c_bridge import *
from b41_vol import load_box as _lb

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BK = WS/'백업/04-1C'
# ---------------------------------------------------------------- 확정 값(평면 탐색 결과 → 손으로 확정)
PLAN = json.loads((WS/'Editing/04-1C_평면.json').read_text(encoding='utf8'))
P0 = np.array(PLAN['P0']); A0 = PLAN['a0']; KS = PLAN['ks']; N = PLAN['N']
F = PLAN.get('F', 0.34); DEPTH = PLAN.get('DEPTH', 3.0); PW = PLAN.get('PW', 2.0); PE = PLAN.get('PE', 1.7)
SITES = {'사원': (5039, 1749), '광장': (5039, 1864), '서쪽 주거 부지': (4919, 1784), '동쪽 주거 부지': (5154, 1809), 'W 위성 부지': (4489, 1944), 'SE 위성 부지': (5429, 2129)}

C = centerline(P0, A0, KS, N, smooth=PLAN.get('smooth', True))
# 상자: 중심선 ±12, 옛 다리 둘레
xs, zs = C['x'], C['z']
BX0 = int(min(xs.min(), 4680)-12); BX1 = int(max(xs.max(), 4734)+13); BZ0 = int(min(zs.min(), 1924)-12); BZ1 = int(max(zs.max(), 1948)+13)
assert BX0 >= 4608 and BX1 <= 5120 and BZ0 >= 1536 and BZ1 <= 2048, ('r.9.3 밖', BX0, BX1, BZ0, BZ1)
bc = Box('C다리', BX0, BZ0, BX1, BZ1, 150, 262, src=BK)
P = props()
OUT = dict(상자=[BX0, BZ0, BX1, BZ1, 150, 262])

# ---------------------------------------------------------------- 1) 옛 C 다리 되돌림
eo, oldo, _ = load_edits(ED/'04-1B_편집_C다리.npz')
n_rev = 0
for (x, y, z, s), o in zip(eo, oldo):
    if bc.inside(x, y, z):
        if bc.get(x, y, z) != s: raise SystemExit(f'옛 C 다리 칸 ({x},{y},{z})이 04-1B 결과와 다르다 — 중단')
        bc.put(x, y, z, int(o), tag=9); n_rev += 1
B41 = _lb(BX0, BZ0, BX1, BZ1, 150, 262, src=WS/'백업/04-1')
diff_after = int((bc.V != B41).sum())
OUT['옛C다리_되돌림'] = dict(칸=n_rev, 되돌린뒤_백업04_1과_다른칸=diff_after)
log('옛 C 다리 되돌림', OUT['옛C다리_되돌림'])
if diff_after: raise SystemExit('되돌린 뒤 상자가 백업/04-1(B3 상태)과 다르다 — 중단')
G0 = ground(bc)        # 되돌린 뒤 지면(열 맨 위 지형 칸 Y)

# ---------------------------------------------------------------- 2) 끝 높이·옆모습
def gtop(x, z): return int(G0[int(z)-BZ0, int(x)-BX0])
Tw = float(gtop(P0[0], P0[1])+1)
P1 = (C['x'][C['s'] <= N][-1], C['z'][C['s'] <= N][-1])
Te = float(gtop(P1[0], P1[1])+1)
h, s0, Hm = make_profile(N, Tw, Te, F, DEPTH, PW, PE)
OUT['옆모습설계'] = dict(N=N, 서끝윗면=Tw, 동끝윗면=Te, 최저=Hm, 최저위치s=round(s0, 1), 비율=F, 깊이=DEPTH, 지수=(PW, PE))
log('끝 높이', Tw, Te, '최저', Hm, 's0', round(s0, 1))

# ---------------------------------------------------------------- 3) 상판 칸
gz, gx = np.mgrid[BZ0:BZ1, BX0:BX1]
s_c, d_c, ph_c = project(C, gx+0.5, gz+0.5)
deck = (np.abs(d_c) <= HW) & (s_c >= -EXT) & (s_c <= N+EXT)
cells = [(int(x), int(z)) for z, x in zip(*np.nonzero(deck)) for x, z in [(x+BX0, z+BZ0)]]
cellset = set(cells)
# 옆 끝 줄(울타리): 8-이웃 중 옆으로(|d|>HW) 벗어난 칸이 있으면
def lateral_out(x, z):
    i, j = z-BZ0, x-BX0
    return abs(d_c[i, j]) > HW and -EXT-1.5 <= s_c[i, j] <= N+EXT+1.5
fence = set()
for (x, z) in cells:
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx or dz) and (x+dx, z+dz) not in cellset and lateral_out(x+dx, z+dz): fence.add((x, z))
walk = cellset-fence
rep, sd = build_deck(cells, C, h, N)
# 땅 위 끝(s<0, s>N)은 끝 높이로 평평
for c in cells:
    s_ = sd[c][0]
    if s_ < 0: rep[c] = ('u', Tw)
    elif s_ > N: rep[c] = ('u', Te)
def _stair_bins():
    b = {}
    for c in walk:
        if rep[c][0] == 'st': k = int(sd[c][0]//10)*10; b[k] = b.get(k, 0)+1
    return dict(sorted(b.items()))
log('계단 칸(다듬기 전, s 10칸 묶음)', _stair_bins())
it = smooth_deck(rep, walk)
log('계단 칸(다듬기 후)', _stair_bins())
log('상판 칸', len(cells), '울타리', len(fence), '다듬기 반복', it)
# 블록 놓기
def stair_state(f): return S('spruce_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
SL = S('spruce_slab', type='bottom', waterlogged='false'); PL = S('spruce_planks')
for f_ in ('east', 'west', 'north', 'south'): stair_state(f_)
def fence_state(e, n, s_, w): return S('spruce_fence', east=str(e).lower(), north=str(n).lower(), south=str(s_).lower(), west=str(w).lower(), waterlogged='false')
for e in (0, 1):
    for n_ in (0, 1):
        for s_ in (0, 1):
            for w in (0, 1): fence_state(bool(e), bool(n_), bool(s_), bool(w))
P = props()
dy = {}; fy = {}
for c in cells:
    x, z = c; r = rep[c]
    if c in fence:
        T = math.ceil(top_of(r)); y = T-1
        bc.put(x, y, z, PL, tag=10); dy[c] = y; fy[c] = y+1
        bc.put(x, y+1, z, fence_state(1, 1, 1, 1), tag=10)
        top_clear = y+2
    else:
        y = block_y(r); dy[c] = y
        if r[0] == 'st': bc.put(x, y, z, stair_state(r[2]), tag=10)
        elif r[1] != int(r[1]): bc.put(x, y, z, SL, tag=10)
        else: bc.put(x, y, z, PL, tag=10)
        top_clear = y+1
    # 머리 공간 3칸(울타리 칸은 울타리 위 2칸)
    n_cut = 0
    for yy in range(top_clear, top_clear+(2 if c in fence else 3)):
        v = bc.get(x, yy, z)
        if not P['air'][v]: bc.put(x, yy, z, AIR, tag=10)
# 울타리 연결
isf = np.array([n == 'spruce_fence' for n in REG.names])
P = props()
for c in fence:
    x, z = c; y = fy[c]
    def con(dx, dz):
        v = bc.get(x+dx, y, z+dz)
        return bool(isf[v] or P['full'][v])
    bc.put(x, y, z, fence_state(con(1, 0), con(0, -1), con(0, 1), con(-1, 0)), tag=10)

# ---------------------------------------------------------------- 4) 받침·바위 턱·땅 위 메움
P = props()
LOG = {'x': S('spruce_log', axis='x'), 'z': S('spruce_log', axis='z')}
ROCK = [S('stone'), S('andesite'), S('cobblestone'), S('stone'), S('tuff'), S('andesite')]
n_log = n_rock = n_fill = 0
for c in cells:
    x, z = c; s_, d_, ph = sd[c]; y = dy[c]
    below = bc.get(x, y-1, z)
    if s_ < 0 or s_ > N:      # 땅 위: 밑 1–2칸 빈 곳 메움(흙)
        for k in (1, 2):
            if P['air'][bc.get(x, y-k, z)] or P['plant'][bc.get(x, y-k, z)]:
                if y-k > G0[z-BZ0, x-BX0]: bc.put(x, y-k, z, S('dirt'), tag=9); n_fill += 1
        continue
    edge_s = min(s_, N-s_)
    if edge_s <= 1.5 and P['air'][below]:
        ax = 'x' if abs(math.cos(ph)) >= abs(math.sin(ph)) else 'z'
        bc.put(x, y-1, z, LOG[ax], tag=10); n_log += 1
    # 바위 턱: 끝에서 2.5칸 안, 상판(원목) 밑에 절벽면에 붙은 바위를 2–3칸(끝일수록 깊게) — 옆 열이 그 높이에서 지형이면만
    if edge_s <= 2.5:
        ytop = y-2 if edge_s <= 1.5 else y-1
        depth = 3 if edge_s < 1.2 else (2 if edge_s < 2.2 else 1)
        hsh0 = (x*73856093 ^ z*83492791) & 0xffff
        depth += (hsh0 % 3 == 0)
        attached = any(P['solid'][bc.get(x+dx, ytop, z+dz)] and not P['art'][bc.get(x+dx, ytop, z+dz)] and not P['plant'][bc.get(x+dx, ytop, z+dz)]
                       for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if attached:
            for yy in range(ytop, ytop-depth, -1):
                if not P['air'][bc.get(x, yy, z)]: break
                hsh = (x*73856093 ^ yy*19349663 ^ z*83492791) & 0xffff
                bc.put(x, yy, z, ROCK[hsh % len(ROCK)], tag=9); n_rock += 1
OUT['받침'] = dict(원목=n_log, 바위턱=n_rock, 땅위메움=n_fill)
log('받침', OUT['받침'])

# ---------------------------------------------------------------- 수치(설계 시점)
def walk_top(c):
    r = rep[c]; return r[1]
# 중심선 칸별 윗면: s = 0.5,1.5,... 의 점이 든 칸(울타리면 옆 걷는 칸)
# 중심선이 지나는 칸 차례(같은 칸 겹침 없이) = 가운데로 걷는 사람이 밟는 칸
samples = []
for i in np.nonzero((C['s'] >= 0) & (C['s'] <= N))[0]:
    c = (int(math.floor(C['x'][i])), int(math.floor(C['z'][i])))
    if c not in walk or (samples and samples[-1][1:3] == c): continue
    samples.append((round(float(C['s'][i]), 1), c[0], c[1], float(rep[c][1]), rep[c][0]))
tops = [t for _, _, _, t, _ in samples]
d1 = np.diff(tops)
OUT['칸별'] = samples
kmin = [k for k, _, _, t, _ in samples if t == min(tops)]
OUT['곡선수치_설계'] = dict(최저윗면=min(tops), 최저칸=(kmin[0], kmin[-1]), 최저가운데비율=round((kmin[0]+kmin[-1])/2/N, 3), 서끝보다아래=Tw-min(tops),
                         오름분포={str(v): int((np.abs(d1) == v).sum()) for v in (0, 0.5, 1.0)}, 최대칸턱=float(np.abs(d1).max()))
# 평면
k_ = np.abs(C['k'][(C['s'] >= 0) & (C['s'] <= N)])
OUT['평면'] = dict(길이=round(N, 1), 땅위포함=round(N+2*EXT, 1), 최소반지름_중심선=round(1/max(k_.max(), 1e-9), 1), 최소반지름_안쪽끝=round(1/max(k_.max(), 1e-9)-HW, 1),
                 서착지=[round(float(P0[0]), 1), round(float(P0[1]), 1)], 동착지=[round(float(P1[0]), 1), round(float(P1[1]), 1)],
                 시작방위=round(math.degrees(A0), 1), 끝방위=round(math.degrees(C['phi'][C['s'] <= N][-1]), 1),
                 총회전각=round(math.degrees(float(np.abs(np.diff(C['phi'][(C['s'] >= 0) & (C['s'] <= N)])).sum())), 1),
                 정상부지까지=dict({k: round(min(math.hypot(px-v[0], pz-v[1]) for px, pz in [(c[0], c[1]) for c in cells]), 1) for k, v in SITES.items()}))
jp = jump_pairs(rep, walk)
OUT['걷기턱_설계'] = dict(점프필요경계=len(jp), 예=jp[:10])
fc, fbig = fence_chain(fence, fy)
OUT['울타리_설계'] = dict(칸=len(fence), 덩어리=fc, 높이차2이상=fbig)
OUT['상판'] = dict(칸=len(cells), 걷는칸=len(walk), 계단칸=sum(1 for c in walk if rep[c][0] == 'st'), 반블록칸=sum(1 for c in walk if rep[c][0] == 'u' and rep[c][1] != int(rep[c][1])))
OUT['바뀐칸'] = save_edits(bc, ED/'04-1C_편집_C다리.npz')
meta = dict(P0=list(map(float, P0)), P1=list(map(float, P1)), Tw=Tw, Te=Te, N=N, start=[float(C['x'][0]), Tw, float(C['z'][0])],
            west_ground=[float(P0[0]-4*math.cos(A0)), Tw, float(P0[1]-4*math.sin(A0))],
            east_ground=[float(P1[0]+4*math.cos(C['phi'][-1])), Te, float(P1[1]+4*math.sin(C['phi'][-1]))],
            cl=[[float(a), float(b), float(c_)] for a, b, c_ in zip(C['s'][::20], C['x'][::20], C['z'][::20])],
            cells=[[c[0], c[1], dy[c], (1 if c in fence else 0), list(rep[c]) if rep[c][0] == 'u' else [rep[c][0], rep[c][1], rep[c][2]], round(sd[c][0], 2)] for c in cells])
(ED/'04-1C_다리_meta.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf8')
(QA/'04-1C_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log({k: v for k, v in OUT.items() if k != '칸별'})
