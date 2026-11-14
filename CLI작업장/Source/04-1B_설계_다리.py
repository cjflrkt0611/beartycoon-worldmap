"""04-1B 설계: 다리 보수·쉼터·C 다리(월드 쓰기 없음). B3 다리와 같은 재료(가문비 판·반블록, 양 끝 열 가문비 울타리, 끝 밑 가문비 원목 axis=x).
- 다리 5(NW–W, X4633–4639): 최저점 쉼터(Z1815–1825, 상판 Y210) + 남쪽 토막을 서쪽으로 5칸 옮김(X4628–4634) → 남끝 상판 끊김은 새 토막이 고원①에 닿게 다시 만듦
  쉼터는 두 토막 폭을 다 담으려고 동서 12 × 남북 11 (5칸 꺾임 + 폭 7 = 12)
- 다리 3(중앙–SE, X5275–5281): 최저점 Z2053–2063 쉼터 11×11(상판 Y219)
- 다리 6(SE–S): 서끝 X5201–5206 Z2173–2179 상판 끊김을 B3 원본 블록으로 보수
- C 다리(고원① 동끝 → 중앙 서끝, Z1932–1938, X4687–4725): 처짐 1칸 뒤 오름 24칸을 길이 전체에 고르게(가문비 계단 12 + 반블록·판 24칸)
출력: Editing/04-1B_편집_다리5.npz, _다리3.npz, _다리6.npz, _C다리.npz, Editing/04-1B_다리_meta.json, QA/04-1B_설계_다리.json
실행: python -I Source/04-1B_설계_다리.py"""
import sys, json, time, math
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41_restore import *

t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
OUT = {}; META = {}
PL = S('spruce_planks'); SL = S('spruce_slab', type='bottom', waterlogged='false'); LOGX = S('spruce_log', axis='x'); LOGY = S('spruce_log', axis='y')
LOGZ = S('spruce_log', axis='z')
def stair(f): return S('spruce_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
for f in ('east', 'west', 'north', 'south'): stair(f)
def fence(e, n, s_, w): return S('spruce_fence', east=str(e).lower(), north=str(n).lower(), south=str(s_).lower(), west=str(w).lower(), waterlogged='false')
for e in (0, 1):
    for n in (0, 1):
        for s_ in (0, 1):
            for w in (0, 1): fence(bool(e), bool(n), bool(s_), bool(w))
P = props()
def spr(): return np.array([n in ('spruce_planks', 'spruce_slab', 'spruce_fence', 'spruce_stairs', 'spruce_log') for n in REG.names])

def fix_fences(b, m3=None):
    """울타리 연결 상태를 이웃(울타리·꽉 찬 고체)에 맞춤"""
    P = props()
    isf = np.array([n == 'spruce_fence' for n in REG.names])
    fz = np.argwhere(isf[b.V] & (m3 if m3 is not None else True))
    for (y, z, x) in fz:
        def con(dx, dz):
            if not (0 <= x+dx < b.nx and 0 <= z+dz < b.nz): return False
            c = b.V[y, z+dz, x+dx]
            return bool(isf[c] or P['full'][c])
        b.V[y, z, x] = fence(con(1, 0), con(0, -1), con(0, 1), con(-1, 0))

def deck_profile(b, xc, z0, z1):
    """가운데 열 상판(가문비 판·반블록) 윗면 높이(0.5 단위)"""
    out = {}
    for z in range(z0, z1+1):
        col = b.V[:, z-b.z0, xc-b.x0]
        ys = [y for y in range(b.ny) if REG.names[col[y]] in ('spruce_planks', 'spruce_slab')]
        if ys:
            y = max(ys); out[z] = y+b.y0+(0.5 if REG.names[col[y]] == 'spruce_slab' else 1.0)
    return out

def put_deck(b, x, z, top, kind=None, facing='east'):
    """윗면 top 이 되게 판/반블록/계단을 놓고 위 3칸 비움. 반환: 블록 Y"""
    P = props()
    n = int(math.floor(top))
    if kind == 'stair': y = int(top)-1; st = stair(facing)
    elif top-n > 0.25: y = n; st = SL
    else: y = int(top)-1; st = PL
    b.put(x, y, z, st, tag=10)
    for yy in range(y+1, y+4):
        c = b.get(x, yy, z)
        if not P['air'][c]: b.put(x, yy, z, AIR, tag=10)
    return y

# ================================================================ 다리 5
b5 = Box('다리5', 4618, 1598, 4652, 1890, 190, 252)
prof5 = deck_profile(b5, 4636, 1600, 1889)
zs = sorted(prof5)
OUT['다리5_원래상판'] = dict(Z범위=(zs[0], zs[-1]), 최저=min(prof5.values()), 최저Z=[z for z in zs if prof5[z] == min(prof5.values())])
# 쉼터 자리: 상판 최저(Y210 판 → 윗면 211) 구간 가운데
SH_Z0, SH_Z1 = 1815, 1825
SH_X0, SH_X1 = 4628, 4639
NP_X0, NP_X1 = 4633, 4639      # 북쪽 토막(그대로)
SP_X0, SP_X1 = 4628, 4634      # 남쪽 토막(서쪽으로 5칸)
top_sh = 211.0
# 1) 쉼터·남쪽 옛 토막 지우기(가문비 블록만)
Y_ = b5.Y[:, None, None]
clr = np.zeros(b5.V.shape, bool)
clr[:, SH_Z0-b5.z0:, SH_X0-b5.x0:SH_X1+2-b5.x0] = True
rm = clr & spr()[b5.V]
b5.V[rm] = AIR; b5.tag[rm] = 10
# 2) 쉼터 상판 + 둘레 울타리 + 네 모서리 기둥
for x in range(SH_X0, SH_X1+1):
    for z in range(SH_Z0, SH_Z1+1):
        put_deck(b5, x, z, top_sh)
for x in range(SH_X0, SH_X1+1):
    for z in range(SH_Z0, SH_Z1+1):
        edge = x in (SH_X0, SH_X1) or z in (SH_Z0, SH_Z1)
        if not edge: continue
        if z == SH_Z0 and NP_X0 < x < NP_X1: continue        # 북쪽 토막 들어오는 곳
        if z == SH_Z1 and SP_X0 < x < SP_X1: continue        # 남쪽 토막 나가는 곳
        if (x, z) in ((SH_X0, SH_Z0), (SH_X1, SH_Z0), (SH_X0, SH_Z1), (SH_X1, SH_Z1)):
            b5.put(x, int(top_sh), z, LOGY, tag=10); b5.put(x, int(top_sh)+1, z, LOGY, tag=10)
        else:
            b5.put(x, int(top_sh), z, fence(True, True, True, True), tag=10)
# 3) 남쪽 토막: 쉼터(윗면 211)에서 고원① 지면까지 반 칸씩 오름(점프 없음)
g5 = ground(b5)
zend = None
for z in range(SH_Z1+1, 1889):
    gt = max(int(g5[z-b5.z0, x-b5.x0]) for x in range(SP_X0+1, SP_X1))+1   # 안쪽 열 지면 윗면
    if gt >= 214 and all(g5[z-b5.z0, x-b5.x0] >= 213 for x in range(SP_X0+1, SP_X1)):
        zend = z; T_end = float(max(int(g5[z-b5.z0, x-b5.x0]) for x in range(SP_X0+1, SP_X1))+1); break
n_cells = zend-(SH_Z1+1)
rise2 = int(round((T_end-top_sh)*2))
assert rise2 <= n_cells, ('남쪽 토막이 너무 가파름', rise2, n_cells)
tops = {}
for i in range(n_cells):
    z = SH_Z1+1+i
    # 원래 다리처럼 낮은 곳에서 머물다 끝에서 오르는 바람 곡선(누적 반 칸 단계 = 앞쪽 완만)
    f = ((i+1)/n_cells)**1.6
    tops[z] = top_sh+math.floor(f*rise2+1e-6)/2
for i in range(1, n_cells):   # 칸마다 0.5 이하
    z = SH_Z1+1+i
    tops[z] = min(tops[z], tops[z-1]+0.5)
for z, t in tops.items():
    for x in range(SP_X0, SP_X1+1):
        y = put_deck(b5, x, z, t)
        if x in (SP_X0, SP_X1): b5.put(x, y+1, z, fence(True, True, True, True), tag=10)
# 끝 밑 원목
zl = SH_Z1+n_cells
for x in range(SP_X0, SP_X1+1):
    yb = int(math.floor(tops[zl]))-(1 if tops[zl] % 1 == 0 else 0)-1
    if P['air'][b5.get(x, yb, zl)]: b5.put(x, yb, zl, LOGX, tag=10)
fix_fences(b5)
OUT['다리5'] = dict(쉼터=dict(X=(SH_X0, SH_X1), Z=(SH_Z0, SH_Z1), 윗면=top_sh, 크기=f'{SH_X1-SH_X0+1}×{SH_Z1-SH_Z0+1}'), 남쪽토막=dict(X=(SP_X0, SP_X1), Z=(SH_Z1+1, zend-1), 끝윗면=tops[zl], 지면윗면=T_end, 칸=n_cells),
                    바뀐칸=save_edits(b5, ED/'04-1B_편집_다리5.npz'))
META['다리5'] = dict(start=[4636, int(prof5[1617]), 1612], end=[4631, int(T_end), zend+3])
log('다리5', OUT['다리5'])

# ================================================================ 다리 3 쉼터
b3_ = Box('다리3', 5266, 2040, 5292, 2076, 205, 240)
prof3 = deck_profile(b3_, 5278, 2040, 2075)
mn = min(prof3.values()); zmin = [z for z in sorted(prof3) if prof3[z] == mn]
zc3 = int(round((zmin[0]+zmin[-1])/2))
Z0, Z1 = zc3-5, zc3+5; X0, X1 = 5273, 5283
for x in range(X0, X1+1):
    for z in range(Z0, Z1+1):
        col = b3_.V[:, z-b3_.z0, x-b3_.x0]
        for y in range(b3_.ny):
            if spr()[col[y]]: b3_.V[y, z-b3_.z0, x-b3_.x0] = AIR
        put_deck(b3_, x, z, mn)
for x in range(X0, X1+1):
    for z in range(Z0, Z1+1):
        if not (x in (X0, X1) or z in (Z0, Z1)): continue
        if z in (Z0, Z1) and 5275 < x < 5281: continue
        if (x, z) in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
            b3_.put(x, int(mn), z, LOGY, tag=10); b3_.put(x, int(mn)+1, z, LOGY, tag=10)
        else: b3_.put(x, int(mn), z, fence(True, True, True, True), tag=10)
# 쉼터 남북 끝과 이어지는 상판 높이 차(0.5 이하) 확인
edge_ok = [abs(prof3.get(Z0-1, mn)-mn) <= 0.5, abs(prof3.get(Z1+1, mn)-mn) <= 0.5]
fix_fences(b3_)
OUT['다리3'] = dict(쉼터=dict(X=(X0, X1), Z=(Z0, Z1), 윗면=mn, 크기='11×11'), 이음높이차_0_5이하=edge_ok, 바뀐칸=save_edits(b3_, ED/'04-1B_편집_다리3.npz'))
log('다리3', OUT['다리3'])

# ================================================================ 다리 6 서끝 보수(B3 원본 블록)
b6 = Box('다리6', 5188, 2166, 5262, 2188, 195, 235)
B3 = load_box(b6.x0, b6.z0, b6.x1, b6.z1, b6.y0, b6.y1, src=B3REG, fallback=None, off=B3OFF)
nB = np.array(REG.names, dtype=object)
isspr = np.array([n in ('spruce_planks', 'spruce_slab', 'spruce_fence', 'spruce_stairs', 'spruce_log') for n in REG.names])
P = props()
gapm = isspr[B3] & (b6.V != B3)                  # B3 상판 자리에 지금 공기·안산암 등 다른 블록(끊김·턱)
gapm[:, :, 5196-b6.x0+30:] = False      # 서끝 쪽만(X ≤ 5226)
b6.V[gapm] = B3[gapm]; b6.tag[gapm] = 10
# 상판 위 머리 공간(3칸)에 남은 지형 블록 걷기(B3 에서는 공기)
foot = isspr[B3].any(0); foot[:, 5196-b6.x0+30:] = False
topy = np.where(foot, b6.ny-1-np.argmax(isspr[B3][::-1], axis=0), -1)
nclr = 0
for z, x in zip(*np.nonzero(foot)):
    for y in range(topy[z, x]+1, min(topy[z, x]+4, b6.ny)):
        if not P['air'][b6.V[y, z, x]] and P['air'][B3[y, z, x]] and not isspr[b6.V[y, z, x]]:
            b6.V[y, z, x] = AIR; b6.tag[y, z, x] = 10; nclr += 1
fix_fences(b6)
zz, xx = np.nonzero(gapm.any(0))
OUT['다리6'] = dict(보수칸=int(gapm.sum()), 머리공간정리=nclr, 범위=(int(xx.min()+b6.x0), int(zz.min()+b6.z0), int(xx.max()+b6.x0), int(zz.max()+b6.z0)) if len(zz) else None,
                    바뀐칸=save_edits(b6, ED/'04-1B_편집_다리6.npz'))
prof6 = deck_profile(b6, 5230, 2166, 2187)
META['다리6'] = dict(start=[5195, None, 2176], end=[5255, None, 2176])
log('다리6', OUT['다리6'])

# ================================================================ C 다리
bc = Box('C다리', 4680, 1924, 4734, 1948, 200, 252)
P = props()
gc = ground(bc)
XW, XE = 4687, 4725
ZR0, ZR1 = 1932, 1938
T_w = float(gc[1935-bc.z0, 4686-bc.x0]+1)            # 서끝 지면 윗면 220
T_e = float(max(gc[z-bc.z0, 4726-bc.x0] for z in range(ZR0+1, ZR1))+1)   # 동끝 안쪽 줄 지면 윗면 243
# 윗면 순서: 처짐 1칸(반·판·판) → 오름(+1 단위 24개: 계단 1칸 또는 반블록+판 2칸, 계단을 고르게 섞음)
cells = list(range(XW, XE+1))
tops = []; kinds = []
t = T_w
for k in (-0.5, -0.5, 0.0):
    t += k; tops.append(t); kinds.append(None)
remain = len(cells)-len(tops)
units = int(round(T_e-t))
n_st = 2*units-remain
assert 0 <= n_st <= units, ('C 다리 오름 배분 불가', units, remain)
acc = 0.0; plan = []
for u in range(units):
    acc += n_st/units
    if acc >= 1-1e-9: plan.append('st'); acc -= 1
    else: plan.append('pair')
for p in plan:
    if p == 'st':
        t += 1; tops.append(t); kinds.append('stair')
    else:
        t += 0.5; tops.append(t); kinds.append(None)
        t += 0.5; tops.append(t); kinds.append(None)
assert len(tops) == len(cells), (len(tops), len(cells))
# 지형 정리(상판 위 머리 공간·상판 칸 안 흙·풀) + 상판 + 울타리 + 끝 밑 원목
for i, x in enumerate(cells):
    for z in range(ZR0, ZR1+1):
        y = put_deck(bc, x, z, tops[i], kinds[i], 'east')
        if z in (ZR0, ZR1): bc.put(x, y+1, z, fence(True, True, True, True), tag=10)
for x, i in ((XW, 0), (XE, len(cells)-1)):
    for z in range(ZR0, ZR1+1):
        n = int(math.floor(tops[i])); y = n if tops[i]-n > 0.25 and kinds[i] is None else int(tops[i])-1
        if P['air'][bc.get(x, y-1, z)]: bc.put(x, y-1, z, LOGX, tag=10)
fix_fences(bc)
steps = [round(tops[i]-(tops[i-1] if i else T_w), 1) for i in range(len(tops))]
stair_pos = [cells[i] for i, k in enumerate(kinds) if k == 'stair']
gaps = np.diff(stair_pos).tolist() if len(stair_pos) > 1 else []
OUT['C다리'] = dict(X=(XW, XE), Z=(ZR0, ZR1), 길이=len(cells), 서끝지면윗면=T_w, 동끝지면윗면=T_e, 최저윗면=min(tops), 처짐=T_w-min(tops), 끝윗면=tops[-1],
                    계단수=len(stair_pos), 계단X=stair_pos, 계단간격=gaps, 최대연속계단=max([len(s) for s in ''.join('s' if k == 'stair' else '.' for k in kinds).split('.')] or [0]),
                    칸마다오름=steps, 윗면=tops, 정상부지까지최소거리=173.0, 바뀐칸=save_edits(bc, ED/'04-1B_편집_C다리.npz'))
META['C다리'] = dict(start=[4683, int(T_w), 1935], end=[4729, int(T_e), 1935])
log('C다리', {k: v for k, v in OUT['C다리'].items() if k not in ('윗면', '칸마다오름')})
(ED/'04-1B_다리_meta.json').write_text(json.dumps(META, ensure_ascii=False), encoding='utf8')
(QA/'04-1B_설계_다리.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
