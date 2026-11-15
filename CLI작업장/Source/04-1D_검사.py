"""04-1D 검사(저장된 작업장 월드를 다시 읽음): 옆모습 곡선 수치, 평면 직선, 걷기(점프·머리·울타리·구멍), 활 모양 잔재, 걷는 시간, 리전 대조, /tp 칸.
0018(05-0A2) 리전 9개는 읽지 않는다. 출력: QA/04-1D_검사.json. 실행: python -I Source/04-1D_검사.py"""
import sys, json, math, time, hashlib
from pathlib import Path
from collections import deque
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b31_io import payload, parse, chunk_volume
ED = WS/'Editing'; QA = WS/'QA'; BKC = WS/'백업/04-1C'; BKD = WS/'백업/04-1D'
SKIP = {'r.1.4.mca', 'r.2.4.mca', 'r.3.4.mca', 'r.3.5.mca', 'r.7.2.mca', 'r.7.3.mca', 'r.8.3.mca', 'r.9.5.mca', 'r.10.5.mca'}
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
M = json.loads((ED/'04-1D_다리_meta.json').read_text(encoding='utf8'))
D = json.loads((QA/'04-1D_설계.json').read_text(encoding='utf8'))
x0, z0, x1, z1, y0, y1 = D['상자']
V = load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None)
VB = load_box(x0, z0, x1, z1, y0, y1, src=WS/'백업/04-1', fallback=None)      # B3 상태(두 C 다리 없음)
P = props(); nm = REG.names
R = {}
ZC, XA, XB, N, EXT = M['ZC'], M['XA'], M['XB'], M['N'], M['EXT']
cells = {(c[0], c[1]): c for c in M['cells']}
fence = {k for k, c in cells.items() if c[3]}
walk = set(cells)-fence
def blk(x, y, z): return V[y-y0, z-z0, x-x0]
def deck_block(x, z):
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
# ---------------- 구멍·점프·머리·트인 옆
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
# 땅과 이어지는 곳: 서끝 땅(XA-EXT-1) ↔ 첫 상판, 동끝
def ground_top(x, z):
    col = V[:, z-z0, x-x0]
    for y in range(V.shape[0]-1, -1, -1):
        if P['solid'][col[y]] and not P['plant'][col[y]]: return y+y0+1.0 if P['full'][col[y]] else y+y0+0.5
    return None
end_steps = {}
for z in range(ZC-2, ZC+3):
    end_steps[f'서 Z{z}'] = float(SH[(XA-EXT, z)].min()-ground_top(XA-EXT-1, z))
    end_steps[f'동 Z{z}'] = float(ground_top(XB+EXT, z)-SH[(XB+EXT-1, z)].max())
head = []
for (x, z) in walk:
    y = cells[(x, z)][2]
    for yy in (y+1, y+2):
        if not P['passable'][blk(x, yy, z)]: head.append([x, yy, z, nm[blk(x, yy, z)]]); break
open_edge = []
for (x, z) in walk:
    for dx, dz in ((0, 1), (0, -1)):
        nb = (x+dx, z+dz)
        if nb not in cells:
            y = cells[(x, z)][2]
            if P['air'][blk(nb[0], y, nb[1])] and P['air'][blk(nb[0], y+1, nb[1])]: open_edge.append([x, z, nb[0], nb[1]])
# ---------------- 울타리 사슬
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
                    if abs(dyy) == 1:
                        lo, hi = ((x, z), nb) if dyy > 0 else (nb, (x, z))
                        dirn = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(hi[0]-lo[0], hi[1]-lo[1])]
                        if REG.props[blk(lo[0], fy[lo], lo[1])].get(dirn) != 'true': arms_break += 1
                    elif dyy == 0:
                        dirn = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(dx, dz)]
                        if REG.props[blk(x, fy[(x, z)], z)].get(dirn) != 'true': arms_break += 1
                if nb not in seen: seen.add(nb); q.append(nb); comp.append(nb)
    xs_ = [k[0] for k in comp]
    comps.append(dict(칸=len(comp), Z=sorted({k[1] for k in comp}), X범위=(min(xs_), max(xs_))))
R['상판'] = dict(칸=len(cells), 걷는칸=len(walk), 구멍=len(holes), 점프필요경계=len(jumps), 점프예=jumps[:5], 머리막힘=len(head), 머리예=head[:5],
               울타리없이트인옆=len(open_edge), 트인예=open_edge[:5], 땅과이음_턱=end_steps)
R['울타리'] = dict(칸=len(fence), 없는칸=len(missing_f), 사슬=comps, 높이차2이상=big//2, 팔끊김=arms_break)
log(R['상판'], R['울타리'])
# ---------------- 평면 직선: 새로 생긴 가문비 상판·울타리 칸(B3 상태에 없던 것) 이 모두 상판 띠 안인가 + 중심선
isdeck = np.array([n in ('spruce_planks', 'spruce_slab', 'spruce_stairs', 'spruce_fence', 'spruce_log') for n in nm])
newart = isdeck[V] & ~isdeck[VB]
yy, zz, xx = np.nonzero(newart)
band = (zz+z0 >= ZC-3) & (zz+z0 <= ZC+3) & (xx+x0 >= XA-EXT) & (xx+x0 < XB+EXT)
center_cells = [(x, ZC) for x in range(XA-EXT, XB+EXT)]
per_x = {x: sorted(z for (xx_, z) in cells if xx_ == x) for x in range(XA-EXT, XB+EXT)}
R['평면'] = dict(축='동서(방위 0°)', 상판띠=[XA-EXT, ZC-3, XB+EXT-1, ZC+3], 새가문비칸=int(newart.sum()), 띠밖새가문비칸=int((~band).sum()),
               중심선Z=ZC, 중심선에서벗어난칸=sum(1 for x, z in center_cells if (x, z) not in cells or deck_block(x, z)[1] not in ('spruce_planks', 'spruce_slab', 'spruce_stairs')),
               X마다상판Z가같음=all(v == list(range(ZC-3, ZC+4)) for v in per_x.values()), 길이=N, 땅위포함=N+2*EXT)
log(R['평면'])
# ---------------- 활 모양 잔재: 활 고유 블록 칸에 활 값이 남았는데 04-1D 편집이 아닌 칸
e4d, _, _ = load_edits(ED/'04-1D_편집_C다리.npz'); E4D = {(int(x), int(y), int(z)): int(s) for x, y, z, s in e4d}
bow = M['bow_add']
left = [(x, y, z) for x, y, z, s in bow if blk(x, y, z) == s and (x, y, z) not in E4D]
same_new = sum(1 for x, y, z, s in bow if blk(x, y, z) == s and (x, y, z) in E4D)
ec, oc, _ = load_edits(ED/'04-1C_편집_C다리.npz')
# 활 편집 칸 전체(되돌림 칸 포함): 지금 값 = (04-1D 편집 값 또는 B3 값)인가
bad_all = 0
for (x, y, z, s) in ec:
    v = blk(int(x), int(y), int(z))
    want = E4D.get((int(x), int(y), int(z)), int(VB[int(y)-y0, int(z)-z0, int(x)-x0]))
    if v != want: bad_all += 1
R['활모양잔재'] = dict(활편집칸=len(ec), 활고유블록칸=len(bow), 활값남음_새편집아님=len(left), 예=left[:5], 활값과같음_새다리가같은블록=same_new,
                   활편집칸중_새다리도B3도아닌값=bad_all)
log(R['활모양잔재'])
# ---------------- 옆모습 곡선(가운데 줄 ZC, 저장된 블록)
seq = [(x-XA+0.5, (x, ZC), float(SH[(x, ZC)].max()), deck_block(x, ZC)[1]) for x in range(XA, XB)]
tops = np.array([t for _, _, t, _ in seq]); ss = np.array([s for s, _, _, _ in seq])
d = np.diff(tops); kinds = [k for _, _, _, k in seq]
code = ''.join('S' if (v == 1 and kinds[i+1] == 'spruce_stairs') else ('!' if abs(v) >= 1 else ('h' if v == 0.5 else ('d' if v == -0.5 else '-'))) for i, v in enumerate(d))
runs = []; cur = 0
for i, ch in enumerate(code):
    if ch == 'S': cur += 1
    else:
        if cur: runs.append((cur, round(float(ss[i]/N), 2)))
        cur = 0
if cur: runs.append((cur, round(float(ss[-1]/N), 2)))
lo = tops.min(); li = np.nonzero(tops == lo)[0]
cover = np.zeros(int(math.ceil(N))+1, bool)
for a in range(len(ss)):
    b = np.searchsorted(ss, ss[a]+12)
    if b >= len(ss): break
    k, c0 = np.polyfit(ss[a:b+1], tops[a:b+1], 1)
    if abs(k) >= 0.1 and np.abs(tops[a:b+1]-(k*ss[a:b+1]+c0)).max() <= 0.25: cover[int(ss[a]):int(ss[b])+1] = True
flat_runs = max(len(r) for r in code.replace('h', ' ').replace('d', ' ').replace('S', ' ').replace('!', ' ').split())
# 칸당 오름 분포를 길이 5등분으로
q5 = []
for k in range(5):
    seg = code[int(k*len(code)/5):int((k+1)*len(code)/5)]
    q5.append(dict(구간=f'{k*20}–{(k+1)*20}%', 평평=seg.count('-'), 반칸내림=seg.count('d'), 반칸오름=seg.count('h'), 계단=seg.count('S'), 높이변화=float(tops[min(int((k+1)*len(code)/5), len(tops)-1)]-tops[int(k*len(code)/5)])))
# 가장 낮은 칸 둘레 평평 구간(그 높이 연속 칸)
R['옆모습'] = dict(칸수=len(seq), 칸별윗면=[[float(s), c[0], c[1], t] for s, c, t, _ in seq], 단계부호=code, 서끝=float(tops[0]), 동끝=float(tops[-1]),
                 가장낮은점=dict(윗면=float(lo), X범위=(seq[li[0]][1][0], seq[li[-1]][1][0]), s범위=(float(ss[li[0]]), float(ss[li[-1]])),
                            가운데비율=round(float((ss[li[0]]+ss[li[-1]])/2/N), 3), 서끝보다아래=float(tops[0]-lo), 바닥평평칸=int(len(li))),
                 오름분포=dict(평평0=code.count('-'), 반칸05=code.count('h')+code.count('d'), 반칸내림=code.count('d'), 계단1=code.count('S'), 그밖=code.count('!')),
                 다섯구간=q5, 연속계단=runs, 연속계단최대=max([r[0] for r in runs] or [0]), 첫계단위치비율=round(float(ss[code.find('S')+1]/N), 2) if 'S' in code else None,
                 곧은비탈비율=round(float(cover[:int(N)].mean()), 3), 평평최장=flat_runs)
log({k: v for k, v in R['옆모습'].items() if k not in ('칸별윗면', '다섯구간')})
# 옆 줄도 같은지(축 직선이면 다섯 줄 윗면이 같아야)
R['옆모습']['다섯줄윗면같음'] = all(float(SH[(x, z)].max()) == float(SH[(x, ZC)].max()) for x in range(XA, XB) for z in range(ZC-2, ZC+3))
# ---------------- 걷기 시간(3D 걷기 그래프, 점프 없음)
A = (M['west_ground'][0]-x0, int(M['Tw']), ZC-z0); B = (M['east_ground'][0]-x0, int(M['Te']), ZC-z0)
res = {}
path_pts = None
for sp, k in ((4.3, '걷기'), (5.6, '달리기')):
    out, _ = walk_graph(V, y0, [A], [B], speed=sp)
    res[k+'_서→동'] = out[0]['시간'] if out else None
    if out and k == '걷기': path_pts = out[0]['점']
    out, _ = walk_graph(V, y0, [B], [A], speed=sp)
    res[k+'_동→서'] = out[0]['시간'] if out else None
res['시작'] = [A[0]+x0, A[1], A[2]+z0]; res['끝'] = [B[0]+x0, B[1], B[2]+z0]
res['경로_수평길이'] = round(float(sum(math.hypot(path_pts[i+1][0]-path_pts[i][0], path_pts[i+1][2]-path_pts[i][2]) for i in range(len(path_pts)-1))), 1) if path_pts else None
R['걷기시간'] = res
log(res)
# ---------------- 리전 대조: 백업/04-1C(출발) ↔ 저장 = 편집 목록, 백업/04-1D(직전=04-1C 결과) ↔ 저장
def region_diff(rb, rw, E=None):
    nchg = outside = chunks = 0
    for i in range(1024):
        a, b_ = payload(rb, i), payload(rw, i)
        if a == b_: continue
        va = chunk_volume(parse(a)[1]); vb = chunk_volume(parse(b_)[1])
        dd = np.argwhere(va != vb)
        if len(dd): chunks += 1
        cx, cz = 9*32+i % 32, 3*32+i//32
        for (yy_, lz, lx) in dd:
            nchg += 1
            if E is not None and (cx*16+lx, int(yy_)-64, cz*16+lz) not in E: outside += 1
    return chunks, nchg, outside
rw = (REGION/'r.9.3.mca').read_bytes()
c1, n1, o1 = region_diff((BKC/'r.9.3.mca').read_bytes(), rw, E4D)
c2, n2, _ = region_diff((BKD/'r.9.3.mca').read_bytes(), rw)
R['리전대조'] = dict(출발백업04_1C대비=dict(바뀐청크=c1, 바뀐칸=n1, 편집목록=len(E4D), 편집목록밖변경=o1), 직전백업04_1D대비=dict(바뀐청크=c2, 바뀐칸=n2))
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
R['해시목록과다른리전'] = [r for r in sorted(REF) if r not in SKIP and hashlib.sha256((REGION/r).read_bytes()).hexdigest() != REF[r]]
R['해시대조_제외리전(0018)'] = sorted(SKIP)
R['r.9.3_해시'] = hashlib.sha256(rw).hexdigest()
_orig = WS.parent/'통합월드_W07/Minecraft/BearTycoon_W07_6000/dimensions/minecraft/overworld/region/r.9.3.mca'
_oref = {l.split('\t')[0][7:]: l.split('\t')[2] for l in (QA/'리전해시_원본W07.txt').read_text(encoding='utf8').splitlines() if l.startswith('region/')}
_oh = hashlib.sha256(_orig.read_bytes()).hexdigest() if _orig.exists() else None
R['원본_r.9.3'] = dict(해시=_oh, 원본해시목록=_oref.get('r.9.3.mca'), 같음=_oh == _oref.get('r.9.3.mca'))
log(R['리전대조'], R['해시목록과다른리전'], R['원본_r.9.3']['같음'])
# ---------------- /tp 칸
def feet(x, z):
    col = load_box(x, z, x+1, z+1, y0, y1, src=REGION, fallback=None)[:, 0, 0]
    for y in range(y1-3, y0, -1):
        b0 = col[y-1-y0]; b1 = col[y-y0]; b2 = col[y+1-y0]
        if P['passable'][b1] and P['passable'][b2] and not P['passable'][b0] and not P['water'][b1]: return y
    return None
lo_x = seq[(li[0]+li[-1])//2][1][0]
TP = {}
for nm_, (x, z) in (('서끝(고원① 땅, 다리 바로 앞)', (XA-EXT-2, ZC)), ('가장 낮은 점', (lo_x, ZC)), ('동끝(중앙 고원 땅, 다리 바로 뒤)', (XB+EXT+2, ZC)),
                    ('옆에서 곡선 보기', (4728, 1936))):
    TP[nm_] = [x, feet(x, z), z]
R['tp'] = TP
log(TP)
(QA/'04-1D_검사.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
