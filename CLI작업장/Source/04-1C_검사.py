"""04-1C 검사(저장된 작업장 월드를 다시 읽음): C 다리 옆모습 곡선 수치, 평면, 걷기(점프·머리·울타리·구멍), 걷는 시간, 리전 전체 변경 대조, /tp 칸.
출력: QA/04-1C_검사.json. 실행: python -I Source/04-1C_검사.py"""
import sys, json, math, time, hashlib
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, chunk_volume
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/04-1C'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
M = json.loads((ED/'04-1C_다리_meta.json').read_text(encoding='utf8'))
D = json.loads((QA/'04-1C_설계.json').read_text(encoding='utf8'))
bx = D['상자']; x0, z0, x1, z1, y0, y1 = bx
V = load_box(*bx, src=REGION)
P = props(); nm = REG.names
R = {}
cl = np.array(M['cl']); N = M['N']
fence = {(c[0], c[1]) for c in M['cells'] if c[3]}
cells = {(c[0], c[1]): c for c in M['cells']}
walk = set(cells)-fence
def blk(x, y, z): return V[y-y0, z-z0, x-x0]
def deck_block(x, z):
    """칸의 상판 블록 (Y, 이름, 상태 번호) — 메타의 Y"""
    y = cells[(x, z)][2]; s = blk(x, y, z); return y, nm[s], s
def subh(x, z):
    y, n, s = deck_block(x, z)
    if n == 'spruce_planks': return np.full((2, 2), y+1.0)
    if n == 'spruce_slab': return np.full((2, 2), y+0.5)
    if n == 'spruce_stairs':
        f = REG.props[s]['facing']; a = np.full((2, 2), y+0.5)
        if f == 'east': a[:, 1] = y+1
        elif f == 'west': a[:, 0] = y+1
        elif f == 'south': a[1, :] = y+1
        else: a[0, :] = y+1
        return a
    return None
# ---------------- 구멍·점프·머리
holes = [c for c in cells if deck_block(*c)[1] not in ('spruce_planks', 'spruce_slab', 'spruce_stairs')]
SH = {c: subh(*c) for c in walk}
jumps = []
for (x, z) in walk:
    a = SH[(x, z)]
    if a is None: continue
    for dx, dz in ((1, 0), (0, 1)):
        nb = (x+dx, z+dz)
        if nb not in walk or SH[nb] is None: continue
        b = SH[nb]
        d = np.abs(b[:, 0]-a[:, 1]).max() if dx else np.abs(b[0, :]-a[1, :]).max()
        if d > 0.5+1e-9: jumps.append([x, z, nb[0], nb[1], float(d)])
head = []
for (x, z) in walk:
    y = cells[(x, z)][2]
    for yy in (y+1, y+2):
        if not P['passable'][blk(x, yy, z)]: head.append([x, yy, z, nm[blk(x, yy, z)]]); break
# 옆 끝이 울타리 없이 트인 걷는 칸(4-이웃이 상판 밖 공기)
open_edge = []
for (x, z) in walk:
    s_ = cells[(x, z)][5]
    if s_ < -1.5 or s_ > N+1.5: continue
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = (x+dx, z+dz)
        if nb not in cells:
            y = cells[(x, z)][2]
            if P['air'][blk(nb[0], y, nb[1])] and P['air'][blk(nb[0], y+1, nb[1])]: open_edge.append([x, z, nb[0], nb[1]])
# 울타리 사슬
from collections import deque
fy = {}
for c in fence:
    y = cells[c][2]+1
    fy[c] = y if nm[blk(c[0], y, c[1])] == 'spruce_fence' else None
missing_f = [c for c, v in fy.items() if v is None]
seen = set(); comps = []; big = 0; arms_break = 0
for c in fence:
    if c in seen: continue
    q = deque([c]); seen.add(c); comp = [c]
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (x+dx, z+dz)
            if nb in fence:
                if fy[nb] is not None and fy[(x, z)] is not None:
                    dyy = fy[nb]-fy[(x, z)]
                    if abs(dyy) >= 2: big += 1
                    if abs(dyy) == 1:   # 낮은 울타리가 높은 쪽 판(울타리 밑 판)에 팔이 닿는가
                        lo, hi = ((x, z), nb) if dyy > 0 else (nb, (x, z))
                        dirn = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(hi[0]-lo[0], hi[1]-lo[1])]
                        st = blk(lo[0], fy[lo], lo[1])
                        if REG.props[st].get(dirn) != 'true': arms_break += 1
                if nb not in seen: seen.add(nb); q.append(nb); comp.append(nb)
    ss = [cells[k][5] for k in comp]
    comps.append(dict(칸=len(comp), s범위=(round(min(ss), 1), round(max(ss), 1))))
R['상판'] = dict(칸=len(cells), 걷는칸=len(walk), 구멍=len(holes), 점프필요경계=len(jumps), 점프예=jumps[:5], 머리막힘=len(head), 머리예=head[:5],
               울타리없이트인옆=len(open_edge), 트인예=open_edge[:5])
R['울타리'] = dict(칸=len(fence), 없는칸=len(missing_f), 사슬=comps, 높이차2이상=big//2, 한칸턱에서팔끊김=arms_break//2)
log(R['상판'], R['울타리'])
# ---------------- 옆모습 곡선(중심선이 지나는 칸, 저장된 블록)
seq = []
for i in range(len(cl)):
    s, x, z = cl[i]
    if s < 0 or s > N: continue
    c = (int(math.floor(x)), int(math.floor(z)))
    if c not in walk or (seq and seq[-1][1] == c): continue
    sh = SH[c]; seq.append((round(float(s), 2), c, float(sh.max()), deck_block(*c)[1]))
# 세밀하게(0.05 간격 원 중심선)로 다시
sys.path.insert(0, str(WS/'Source'))
from b41c_bridge import centerline
PL = json.loads((ED/'04-1C_평면.json').read_text(encoding='utf8'))
C = centerline(np.array(PL['P0']), PL['a0'], PL['ks'], PL['N'], smooth=PL.get('smooth', True), ext=0)
seq = []
for s, x, z in zip(C['s'], C['x'], C['z']):
    c = (int(math.floor(x)), int(math.floor(z)))
    if c not in walk or (seq and seq[-1][1] == c): continue
    seq.append((round(float(s), 2), c, float(SH[c].max()), deck_block(*c)[1]))
tops = np.array([t for _, _, t, _ in seq]); ss = np.array([s for s, _, _, _ in seq])
d = np.diff(tops)
kinds = [k for _, _, _, k in seq]
code = ''.join('S' if (v == 1 and kinds[i+1] == 'spruce_stairs') else ('!' if abs(v) >= 1 else ('h' if v == 0.5 else ('d' if v == -0.5 else '-'))) for i, v in enumerate(d))
runs = []; cur = 0; pos = []
for i, ch in enumerate(code):
    if ch == 'S': cur += 1
    else:
        if cur: runs.append((cur, round(float(ss[i]/N), 2)))
        cur = 0
if cur: runs.append((cur, round(float(ss[-1]/N), 2)))
lo = tops.min(); li = np.nonzero(tops == lo)[0]
# 곧은 비탈: 길이 12칸 창에서 직선 맞춤 최대 오차 ≤ 0.25칸 이고 |기울기| ≥ 0.1 인 창이 덮는 길이 비율(s 기준)
cover = np.zeros(int(math.ceil(N))+1, bool)
for a in range(len(ss)):
    b = np.searchsorted(ss, ss[a]+12)
    if b >= len(ss): break
    xs_, ys_ = ss[a:b+1], tops[a:b+1]
    k, c0 = np.polyfit(xs_, ys_, 1)
    if abs(k) >= 0.1 and np.abs(ys_-(k*xs_+c0)).max() <= 0.25: cover[int(ss[a]):int(ss[b])+1] = True
# 같은 기준을 옛 C 다리에
D4B = json.loads((QA/'04-1B_설계_다리.json').read_text(encoding='utf8'))['C다리']
ot = np.array(D4B['윗면']); os_ = np.arange(len(ot))+0.5
cov_old = np.zeros(len(ot)+1, bool)
for a in range(len(os_)):
    b = a+12
    if b >= len(os_): break
    k, c0 = np.polyfit(os_[a:b+1], ot[a:b+1], 1)
    if abs(k) >= 0.1 and np.abs(ot[a:b+1]-(k*os_[a:b+1]+c0)).max() <= 0.25: cov_old[a:b+1] = True
flat_runs = max(len(r) for r in code.replace('h', ' ').replace('d', ' ').replace('S', ' ').replace('!', ' ').split())
R['옆모습'] = dict(밟는칸수=len(seq), 칸별윗면=[[s, c[0], c[1], t] for s, c, t, _ in seq], 단계부호=code,
                 서끝=float(tops[0]), 동끝=float(tops[-1]), 가장낮은점=dict(윗면=float(lo), s범위=(float(ss[li[0]]), float(ss[li[-1]])), 가운데비율=round(float((ss[li[0]]+ss[li[-1]])/2/N), 3),
                                                              칸=[seq[li[0]][1], seq[li[-1]][1]], 서끝보다아래=float(tops[0]-lo)),
                 오름분포=dict(평평0=code.count('-'), 반칸05=code.count('h')+code.count('d'), 계단1=code.count('S'), 그밖=code.count('!')),
                 연속계단=runs, 연속계단최대=max([r[0] for r in runs] or [0]), 첫계단위치비율=round(float(ss[code.find('S')+1]/N), 2) if 'S' in code else None,
                 곧은비탈비율=round(float(cover[:int(N)].mean()), 3), 옛C다리_곧은비탈비율=round(float(cov_old[:len(ot)].mean()), 3), 바닥평평최장=flat_runs,
                 바닥평평길이_s=round(float(ss[li[-1]]-ss[li[0]]), 1))
log({k: v for k, v in R['옆모습'].items() if k not in ('칸별윗면',)})
# ---------------- 걷기 시간(3D 걷기 그래프, 점프 없음)
BB = (x0, z0, x1, z1, y0, y1)
xs_w = (C['x'][0]-5*math.cos(PL['a0']), C['z'][0]-5*math.sin(PL['a0']))
phe = C['phi'][-1]; xs_e = (C['x'][-1]+5*math.cos(phe), C['z'][-1]+5*math.sin(phe))
A = (int(math.floor(xs_w[0]))-x0, int(M['Tw']), int(math.floor(xs_w[1]))-z0)
B = (int(math.floor(xs_e[0]))-x0, int(M['Te']), int(math.floor(xs_e[1]))-z0)
res = {}
for sp, k in ((4.3, '걷기'), (5.6, '달리기')):
    out, _ = walk_graph(V, y0, [A], [B], speed=sp)
    res[k+'_서→동'] = out[0]['시간'] if out else None
    if out and k == '걷기': path_pts = out[0]['점']
    out, _ = walk_graph(V, y0, [B], [A], speed=sp)
    res[k+'_동→서'] = out[0]['시간'] if out else None
res['시작'] = [A[0]+x0, A[1], A[2]+z0]; res['끝'] = [B[0]+x0, B[1], B[2]+z0]
res['경로_수평길이'] = round(float(sum(math.hypot(path_pts[i+1][0]-path_pts[i][0], path_pts[i+1][2]-path_pts[i][2]) for i in range(len(path_pts)-1))), 1) if res['걷기_서→동'] else None
R['걷기시간'] = res
log(res)
# ---------------- 리전 전체 대조(백업 ↔ 저장): 바뀐 칸 = 편집 목록
e, old, Z = load_edits(ED/'04-1C_편집_C다리.npz')
E = {(int(x), int(y), int(z)): int(s) for x, y, z, s in e}
rb = (BK/'r.9.3.mca').read_bytes(); rw = (REGION/'r.9.3.mca').read_bytes()
nchg = 0; outside = 0; chunks = 0
for i in range(1024):
    a, b_ = payload(rb, i), payload(rw, i)
    if a is None and b_ is None: continue
    if a == b_: continue
    va = chunk_volume(parse(a)[1]); vb = chunk_volume(parse(b_)[1])
    dd = np.argwhere(va != vb)
    if len(dd): chunks += 1
    cx, cz = 9*32+i % 32, 3*32+i//32
    for (yy, lz, lx) in dd:
        k = (cx*16+lx, int(yy)-64, cz*16+lz); nchg += 1
        if k not in E: outside += 1
R['리전대조'] = dict(바뀐청크=chunks, 바뀐칸=nchg, 편집목록=len(E), 편집목록밖변경=outside)
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
R['해시목록과다른리전'] = [r for r in sorted(REF) if hashlib.sha256((REGION/r).read_bytes()).hexdigest() != REF[r]]
_orig = WS.parent/'통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region/r.9.3.mca'
_oref = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'리전해시_원본W07.txt').read_text(encoding='utf8').splitlines() if l.startswith('region/')}
_oh = hashlib.sha256(_orig.read_bytes()).hexdigest() if _orig.exists() else None
R['원본_r.9.3'] = dict(해시=_oh, 원본해시목록=_oref.get('r.9.3.mca'), 같음=_oh == _oref.get('r.9.3.mca'))
log(R['리전대조'], R['해시목록과다른리전'])
# ---------------- /tp 칸(발 칸·머리 칸 빈칸, 발밑 고체)
lo_c = seq[(li[0]+li[-1])//2][1]
def feet(x, z):
    for y in range(y1-3, y0, -1):
        b0 = blk(x, y-1, z); b1 = blk(x, y, z); b2 = blk(x, y+1, z)
        if P['passable'][b1] and P['passable'][b2] and not P['passable'][b0] and not P['water'][b1]:
            return y
    return None
TP = {}
for nm_, (x, z) in (('서끝(고원① 땅)', (int(math.floor(xs_w[0])), int(math.floor(xs_w[1])))), ('가장 낮은 점', lo_c),
                    ('동끝(중앙 고원 땅)', (int(math.floor(xs_e[0])), int(math.floor(xs_e[1])))), ('옆에서 곡선 보기(중앙 고원 서쪽 가장자리)', (4734, 1898))):
    TP[nm_] = [x, feet(x, z), z]
R['tp'] = TP
log(TP)
(QA/'04-1C_검사.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
