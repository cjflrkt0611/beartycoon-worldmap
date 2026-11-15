"""04-1D 설계: C 다리를 '위에서 보면 곧고(동서 축), 옆에서 보면 처진 곡선'으로 다시 짓는다(월드 쓰기 없음).
출발 = 백업/04-1C/r.9.3.mca (04-1C 직전 = 활 모양 다리 없음). 거기 있는 옛 04-1B 직선 C 다리 칸을 백업/04-1(B3 상태) 값으로 되돌림.
→ 활 모양 다리·옛 직선 다리 둘 다 없는 상태 위에 새 다리.
- 평면: 상판 Z1891–1897(폭 7, 양 끝 줄 울타리, 걷는 폭 5), 다리 칸 X4660–4728(69칸), 땅 위로 양 끝 2칸 더(X4658–4659, X4729–4730)
- 옆모습: b41d_profile.make_profile2 목표 → 동적 계획 윗면 차례(반 칸 오름 기본, 한 칸 계단은 길이 70% 뒤에서만, 연속 4 이하)
- 재료: B3 다리와 같음(가문비 판·반블록·계단, 울타리, 양 끝 밑 가문비 원목), 착지 절벽면에 붙은 바위 받침 1–3칸
출력: Editing/04-1D_편집_C다리.npz, Editing/04-1D_다리_meta.json, Editing/04-1D_평면.json, QA/04-1D_설계.json
실행: python -I Source/04-1D_설계.py"""
import sys, json, time, math
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *
from b41_vol import load_box as _lb
from b41d_profile import make_profile2, dp_tops, reps_from_tops, metrics, jumps

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
BK = WS/'백업/04-1C'
# ---------------------------------------------------------------- 확정 값(04-1D_노선.py + b41d_profile.design3 결과)
ZC = 1894; HWZ = 3                     # 중심 Z, 반폭(정수 칸): Z1891–1897
XA, XB = 4660, 4729                    # 다리 칸 X[XA, XB) — XA-1 = 고원① 마지막 땅 칸, XB = 중앙 고원 첫 땅 칸
EXT = 2
PARAM = dict(F=0.27, 깊이=4.5, 서지수=1.6, x1=9, 기울기1=0.2)
N = XB-XA
BX0, BZ0, BX1, BZ1, BY0, BY1 = 4640, 1870, 4750, 1962, 150, 262
assert BX0 >= 4608 and BX1 <= 5120 and BZ0 >= 1536 and BZ1 <= 2048
bc = Box('C다리', BX0, BZ0, BX1, BZ1, BY0, BY1, src=BK)
P = props()
OUT = dict(상자=[BX0, BZ0, BX1, BZ1, BY0, BY1], 확정=dict(중심Z=ZC, 상판Z=[ZC-HWZ, ZC+HWZ], 다리칸X=[XA, XB-1], 길이=N, 땅위=EXT, 옆모습인자=PARAM))

# ---------------------------------------------------------------- 1) 옛 04-1B C 다리 되돌림(활 모양은 출발 백업에 없음)
eo, oldo, _ = load_edits(ED/'04-1B_편집_C다리.npz')
n_rev = 0
for (x, y, z, s), o in zip(eo, oldo):
    if bc.inside(x, y, z):
        if bc.get(x, y, z) != s: raise SystemExit(f'옛 C 다리 칸 ({x},{y},{z})이 04-1B 결과와 다르다 — 중단')
        bc.put(x, y, z, int(o), tag=9); n_rev += 1
    else: raise SystemExit(f'옛 C 다리 칸 ({x},{y},{z})이 상자 밖 — 중단')
B41 = _lb(BX0, BZ0, BX1, BZ1, BY0, BY1, src=WS/'백업/04-1')
diff_after = int((bc.V != B41).sum())
# 활 모양 다리(04-1C) 칸이 출발 상태에 남아 있는가(출발 = 04-1C 직전이므로 0 이어야 함)
ec, oldc, Zc = load_edits(ED/'04-1C_편집_C다리.npz')
bow = [(int(x), int(y), int(z), int(s)) for (x, y, z, s) in ec]
bow_add = [(x, y, z, s) for (x, y, z, s) in bow if bc.inside(x, y, z) and s != B41[y-BY0, z-BZ0, x-BX0]]
bow_left_start = sum(1 for (x, y, z, s) in bow_add if bc.get(x, y, z) == s)
OUT['철거'] = dict(옛C다리_되돌린칸=n_rev, 되돌린뒤_백업04_1과_다른칸=diff_after, 활모양_편집칸=len(ec), 활모양_고유블록칸=len(bow_add), 출발상태에남은활모양칸=bow_left_start,
                 활모양칸_상자밖=sum(1 for (x, y, z, s) in bow if not bc.inside(x, y, z)))
log('철거', OUT['철거'])
if diff_after: raise SystemExit('되돌린 뒤 상자가 백업/04-1(B3 상태)과 다르다 — 중단')
if OUT['철거']['활모양칸_상자밖']: raise SystemExit('활 모양 칸이 상자 밖 — 중단')
G0 = ground(bc)
def gtop(x, z): return int(G0[z-BZ0, x-BX0])

# ---------------------------------------------------------------- 2) 끝 높이·옆모습
rows = list(range(ZC-HWZ, ZC+HWZ+1))
ends_w = {z: max(gtop(x, z) for x in range(XA-3, XA))+1 for z in rows}; ends_e = {z: max(gtop(x, z) for x in range(XB, XB+3))+1 for z in rows}
Tw = float(max(ends_w.values())); Te = float(max(ends_e.values()))      # 끝 높이 = 착지 절벽 윗면(줄마다 땅 3칸 중 가장 높은 칸)
if len(set(ends_w.values())) > 1 or len(set(ends_e.values())) > 1: log('경고: 줄마다 끝 높이 다름')
log('끝 높이', Tw, Te, '서 줄별', ends_w, '동 줄별', ends_e)
h, sig2 = make_profile2(N, Tw, Te, PARAM['F']*N, PARAM['깊이'], PARAM['x1'], PARAM['기울기1'], PARAM['서지수'])
tg = h(np.arange(N)+0.5)
tops = dp_tops(N, Tw, Te, tg, s_from=int(math.ceil(0.7*N))-1)
if tops is None: raise SystemExit('옆모습 동적 계획 해 없음 — 중단')
reps1 = reps_from_tops(tops)
m1 = metrics(reps1, N)
OUT['옆모습설계'] = dict(서끝윗면=Tw, 동끝윗면=Te, 끝기울기_목표=round(float(sig2), 3), 윗면=tops, **{k: v for k, v in m1.items() if k != 'tops'}, 점프=jumps(reps1))
log('옆모습', {k: v for k, v in m1.items() if k != 'tops'})
(ED/'04-1D_평면.json').write_text(json.dumps(dict(설명='04-1D C 다리: 동서 축 직선, 옆모습만 처진 곡선. 윗면 = 다리 칸 X(XA..XB-1) 차례', 중심Z=ZC, 반폭=HWZ, XA=XA, XB=XB, EXT=EXT,
                                                Tw=Tw, Te=Te, 인자=PARAM, 윗면=tops), ensure_ascii=False, indent=1), encoding='utf8')

# ---------------------------------------------------------------- 3) 상판·울타리
def top_at(x):
    if x < XA: return Tw
    if x >= XB: return Te
    return tops[x-XA]
def rep_at(x):
    if x < XA or x >= XB: return ('u', top_at(x))
    return reps1[x-XA]
def S_(n, **p): return REG.get(n, **p)
def stair_state(f): return S_('spruce_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
SL = S_('spruce_slab', type='bottom', waterlogged='false'); PL = S_('spruce_planks')
for f_ in ('east', 'west'): stair_state(f_)
def fence_state(e, n, s_, w): return S_('spruce_fence', east=str(bool(e)).lower(), north=str(bool(n)).lower(), south=str(bool(s_)).lower(), west=str(bool(w)).lower(), waterlogged='false')
for e in (0, 1):
    for n_ in (0, 1):
        for s_ in (0, 1):
            for w in (0, 1): fence_state(e, n_, s_, w)
P = props()
XS = list(range(XA-EXT, XB+EXT))
cells = [(x, z) for x in XS for z in rows]
fence = {(x, z) for (x, z) in cells if z in (ZC-HWZ, ZC+HWZ)}
walk = set(cells)-fence
dy = {}; fy = {}
def block_y(r):
    if r[0] == 'st': return int(r[1])-1
    L = r[1]; return int(math.floor(L)) if L != int(L) else int(L)-1
for (x, z) in cells:
    r = rep_at(x)
    if (x, z) in fence:
        T = math.ceil(r[1]); y = T-1
        bc.put(x, y, z, PL, tag=10); dy[(x, z)] = y; fy[(x, z)] = y+1
        bc.put(x, y+1, z, fence_state(1, 1, 1, 1), tag=10)
        top_clear = y+2; nclear = 2
    else:
        y = block_y(r); dy[(x, z)] = y
        if r[0] == 'st': bc.put(x, y, z, stair_state('east' if r[2] > 0 else 'west'), tag=10)
        elif r[1] != int(r[1]): bc.put(x, y, z, SL, tag=10)
        else: bc.put(x, y, z, PL, tag=10)
        top_clear = y+1; nclear = 3
    for yy in range(top_clear, top_clear+nclear):
        if not P['air'][bc.get(x, yy, z)]: bc.put(x, yy, z, AIR, tag=10)
isf = np.array([n == 'spruce_fence' for n in REG.names])
P = props()
for (x, z) in fence:
    y = fy[(x, z)]
    def con(dx, dz):
        v = bc.get(x+dx, y, z+dz); return bool(isf[v] or P['full'][v])
    bc.put(x, y, z, fence_state(con(1, 0), con(0, -1), con(0, 1), con(-1, 0)), tag=10)

# ---------------------------------------------------------------- 4) 받침·바위 턱
P = props()
LOGX = S_('spruce_log', axis='x')
ROCK = [S_('stone'), S_('andesite'), S_('cobblestone'), S_('stone'), S_('tuff'), S_('andesite')]
n_log = n_rock = 0
def rock(x, yy, z):
    hsh = (x*73856093 ^ yy*19349663 ^ z*83492791) & 0xffff
    return ROCK[hsh % len(ROCK)]
def solid_terr(v): return P['solid'][v] and not P['art'][v] and not P['plant'][v]
for (x, z) in cells:
    y = dy[(x, z)]; s_ = x-XA+0.5
    if s_ < 0 or s_ > N:      # 땅 위로 놓은 칸: 밑이 허공이면(절벽 가장자리 들쭉날쭉) 바위로 1–3칸, 옆 땅에 붙여
        if P['air'][bc.get(x, y-1, z)]:
            for yy in range(y-1, y-4, -1):
                if not P['air'][bc.get(x, yy, z)]: break
                bc.put(x, yy, z, rock(x, yy, z), tag=9); n_rock += 1
        continue
    edge_s = min(s_, N-s_)
    if edge_s <= 1.5 and P['air'][bc.get(x, y-1, z)]:
        bc.put(x, y-1, z, LOGX, tag=10); n_log += 1
    if edge_s <= 2.5:
        ytop = y-2 if edge_s <= 1.5 else y-1
        depth = 3 if edge_s < 1.2 else (2 if edge_s < 2.2 else 1)
        depth += ((x*73856093 ^ z*83492791) & 0xffff) % 3 == 0
        attached = any(solid_terr(bc.get(x+ddx, ytop, z+ddz)) for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if attached:
            for yy in range(ytop, ytop-depth, -1):
                if not P['air'][bc.get(x, yy, z)]: break
                bc.put(x, yy, z, rock(x, yy, z), tag=9); n_rock += 1
OUT['받침'] = dict(원목=n_log, 바위턱=n_rock)
log('받침', OUT['받침'])

# ---------------------------------------------------------------- 5) 수치(설계 시점)
rep = {c: rep_at(c[0]) for c in cells}
def subh(r):
    if r[0] == 'u': return np.full((2, 2), r[1])
    a = np.full((2, 2), r[1]-0.5)
    if r[2] > 0: a[:, 1] = r[1]
    else: a[:, 0] = r[1]
    return a
bad = []
for (x, z) in walk:
    a = subh(rep[(x, z)])
    for ddx, ddz in ((1, 0), (0, 1)):
        nb = (x+ddx, z+ddz)
        if nb not in walk: continue
        b = subh(rep[nb])
        d = np.abs(b[:, 0]-a[:, 1]).max() if ddx else np.abs(b[0, :]-a[1, :]).max()
        if d > 0.5+1e-9: bad.append([x, z, nb[0], nb[1], float(d)])
OUT['걷기턱_설계'] = dict(점프필요경계=len(bad), 예=bad[:5])
SITES = {'사원': (5039, 1749), '광장': (5039, 1864), '서쪽 주거 부지': (4919, 1784), '동쪽 주거 부지': (5154, 1809), 'W 위성 부지': (4489, 1944), 'SE 위성 부지': (5429, 2129)}
OUT['평면'] = dict(축='동서(방위 0°)', 길이=N, 땅위포함=N+2*EXT, 서착지=[XA, ZC], 동착지=[XB, ZC], 상판칸=len(cells), 걷는칸=len(walk), 울타리칸=len(fence),
                 정상부지까지={k: round(min(math.hypot(c[0]+.5-v[0], c[1]+.5-v[1]) for c in cells), 1) for k, v in SITES.items()})
# 활 모양 잔재(설계 시점): 활 고유 블록 칸 중 지금 값이 활 값과 같고 새 다리 편집도 아닌 칸
e_all, _ = bc.edits(); newset = {(int(x), int(y), int(z)) for x, y, z, s in e_all}
OUT['활모양잔재_설계'] = dict(같은값_새편집아님=sum(1 for (x, y, z, s) in bow_add if bc.get(x, y, z) == s and (x, y, z) not in newset),
                         같은값_새다리가같은블록=sum(1 for (x, y, z, s) in bow_add if bc.get(x, y, z) == s and (x, y, z) in newset))
log('활 모양 잔재', OUT['활모양잔재_설계'])
OUT['바뀐칸'] = save_edits(bc, ED/'04-1D_편집_C다리.npz')
meta = dict(ZC=ZC, HWZ=HWZ, XA=XA, XB=XB, EXT=EXT, N=N, Tw=Tw, Te=Te, tops=tops,
            west_ground=[XA-EXT-3, Tw, ZC], east_ground=[XB+EXT+3, Te, ZC],
            cells=[[c[0], c[1], dy[c], (1 if c in fence else 0), list(rep[c]), c[0]-XA+0.5] for c in cells],
            bow_add=[list(b) for b in bow_add])
(ED/'04-1D_다리_meta.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf8')
(QA/'04-1D_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log({k: v for k, v in OUT.items() if k not in ('옆모습설계',)})
