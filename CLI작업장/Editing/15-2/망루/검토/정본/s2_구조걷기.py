"""독립 검토(읽기만): 지금 정본을 직접 읽어 망루 구조·걷기를 잰다. 백업은 '원래 땅' 비교에만 쓴다.
python -I -X utf8 s2_구조걷기.py   → s2_구조걷기.json"""
import sys, json, math, collections
from pathlib import Path
from collections import deque
import numpy as np
from scipy import ndimage as ndi
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent
BK = WS/'백업/15-2/망루_전/region'
CX, CZ = 1962, 2172
X0, Z0, X1, Z1, Y0, Y1 = 1900, 2110, 2040, 2250, 90, 200   # r.3.4 안(1536–2047, 2048–2559)
B = H.read_crop(X0, Z0, X1, Z1, Y0, Y1).astype(np.int32)          # 정본
A = H.read_crop(X0, Z0, X1, Z1, Y0, Y1, base=BK).astype(np.int32)  # 백업
K = list(H.keys())
def nm(s): return s.split('[')[0].replace('minecraft:', '')
N = [nm(s) for s in K]
PLANTS = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
          'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet',
          'rose_bush', 'peony', 'lilac', 'pale_moss_carpet', 'cactus_flower', 'open_eyeblossom', 'closed_eyeblossom', 'torchflower'}
def isplant(n): return n in PLANTS or 'tulip' in n or 'sapling' in n
PASS = np.array([n.endswith('air') or isplant(n) or n in ('snow', 'ladder', 'vine', 'glow_lichen', 'light') for n in N])
FLUID = np.array([n in ('water', 'lava', 'bubble_column') for n in N])
SOLID = ~PASS & ~FLUID
LAD = np.array([n == 'ladder' for n in N])
R = {}
D = A != B
dif = [(int(x)+X0, int(y)+Y0, int(z)+Z0) for y, z, x in np.argwhere(D)]
R['상자안_바뀐칸'] = len(dif)
def st(x, y, z, V=B): return K[V[y-Y0, z-Z0, x-X0]]
def sol(x, y, z, V=B): return bool(SOLID[V[y-Y0, z-Z0, x-X0]])
def pas(x, y, z): return bool(PASS[B[y-Y0, z-Z0, x-X0]])
def lad(x, y, z): return bool(LAD[B[y-Y0, z-Z0, x-X0]])
placed = [p for p in dif if sol(*p)]
R['놓은_단단칸'] = len(placed)
R['최고Y_정본_바뀐칸'] = max(p[1] for p in dif if not N[B[p[1]-Y0, p[2]-Z0, p[0]-X0]].endswith('air'))
# 둘레 30칸 안 정본 전체 최고 블록(공기 아님, 망루 둘레)
m = ~np.array([n.endswith('air') for n in N])[B[:, CZ-30-Z0:CZ+31-Z0, CX-30-X0:CX+31-X0]]
R['둘레30_정본최고Y'] = int(np.nonzero(m.any((1, 2)))[0].max())+Y0

# ---- 뜬 덩어리(정본 전체 상자, 단단+사다리 등 붙는 것 포함) ----
ATT = SOLID | LAD | np.array([n in ('lantern',) for n in N])
S = ATT[B]
lab, n = ndi.label(S, structure=ndi.generate_binary_structure(3, 1))
ground = set(np.unique(lab[0][lab[0] > 0]).tolist())
fl = [p for p in dif if S[p[1]-Y0, p[2]-Z0, p[0]-X0] and lab[p[1]-Y0, p[2]-Z0, p[0]-X0] not in ground]
R['뜬칸(바뀐칸 중 땅에 6이웃으로 안 이어짐)'] = dict(칸=len(fl), 예=fl[:10])
# 원래 이어졌던 것이 끊겼나
S0 = ATT[A]; lab0, _ = ndi.label(S0, structure=ndi.generate_binary_structure(3, 1)); g0 = set(np.unique(lab0[0][lab0[0] > 0]).tolist())
newly = np.argwhere(S & ~np.isin(lab, list(ground)) & np.isin(lab0, list(g0)))
R['원래칸_새로뜸'] = int(len(newly))
# 상자 전체 뜬 덩어리(망루 둘레 40칸) — 원래부터 있던 것도 참고
fl_all = np.argwhere(S & ~np.isin(lab, list(ground)))
near = [(int(x)+X0, int(y)+Y0, int(z)+Z0) for y, z, x in fl_all if abs(int(x)+X0-CX) <= 40 and abs(int(z)+Z0-CZ) <= 40]
R['둘레40_뜬칸_전체(원래 것 포함)'] = dict(칸=len(near), 예=near[:8])
# ---- 외톨이: 바뀐 단단칸 중 6면 단단 이웃 0 / 1 ----
lone = []; one = []
for (x, y, z) in placed:
    c = sum(1 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)) if sol(x+d[0], y+d[1], z+d[2]))
    if c == 0: lone.append((x, y, z, nm(st(x, y, z))))
    elif c == 1: one.append((x, y, z, nm(st(x, y, z)), '밑' if sol(x, y-1, z) else '옆/위'))
R['외톨이(이웃0)'] = dict(칸=len(lone), 예=lone[:10])
R['이웃1칸만'] = dict(칸=len(one), 밑받침=sum(1 for o in one if o[4] == '밑'), 옆위만=[o for o in one if o[4] != '밑'][:12])
# 놓은 칸끼리 작은 덩어리(1–2칸) — 땅 위 흩어진 돌
ps = set(placed); seen = set(); comps = []
for c in ps:
    if c in seen: continue
    q = [c]; seen.add(c); comp = []
    while q:
        a = q.pop(); comp.append(a)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            b = (a[0]+d[0], a[1]+d[1], a[2]+d[2])
            if b in ps and b not in seen: seen.add(b); q.append(b)
    comps.append(comp)
R['놓은덩어리'] = dict(수=len(comps), 크기1=[c[0] for c in comps if len(c) == 1], 크기2=[sorted(c) for c in comps if len(c) == 2])
# ---- 아래 빈 모래·자갈, 떠 버린 식물·눈 ----
GR = np.array([n in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or 'concrete_powder' in n for n in N])
g = np.argwhere(GR[B[1:]] & ~SOLID[B[:-1]])
gl = [(int(x)+X0, int(y)+1+Y0, int(z)+Z0) for y, z, x in g if abs(int(x)+X0-CX) <= 60 and abs(int(z)+Z0-CZ) <= 60]
R['아래빈_모래자갈(둘레60)'] = len(gl)
PL = np.array([isplant(n) or n == 'snow' for n in N])
# 바뀐 칸 바로 위의 식물: 받침이 잔디/흙/이끼가 아니면 깨짐
SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'farmland', 'mycelium', 'pale_moss_block'}
badplant = []
for (x, y, z) in dif:
    up = st(x, y+1, z); n_ = nm(up)
    if isplant(n_) and nm(st(x, y, z)) not in SOIL: badplant.append((x, y+1, z, n_, '받침', nm(st(x, y, z))))
    if n_ == 'snow' and not sol(x, y, z): badplant.append((x, y+1, z, n_, '받침', nm(st(x, y, z))))
R['바뀐칸 위 식물·눈 받침불량'] = dict(칸=len(badplant), 예=badplant[:10])
# 잔디 블록 위가 막혀 snowy 등 문제(참고): 바뀐 칸 위로 단단 블록이 덮은 grass_block
covered = [(x, y-1, z) for (x, y, z) in placed if nm(st(x, y-1, z)) == 'grass_block' and (x, y-1, z) not in ps]
R['원래잔디_위가_덮임(참고)'] = len(covered)

# ---- 걷기: 남쪽 문 밖 땅에서 ----
HALF = np.array([(n.endswith('_slab') and 'type=bottom' in s) or (n.endswith('_stairs') and 'half=bottom' in s) for n, s in zip(N, K)])
def topY(x, z):
    col = SOLID[B[:, z-Z0, x-X0]]; return int(np.nonzero(col)[0].max())+Y0
def stable(x, y, z): return sol(x, y-1, z) or lad(x, y, z)
def run(start, jump_need_head=True):
    prev = {start: None}; q = deque([start])
    while q:
        x, y, z = q.popleft()
        if abs(x-CX) > 30 or abs(z-CZ) > 30 or y > Y1-3: continue
        nxt = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, c = x+dx, z+dz
            if pas(a, y, c) and pas(a, y+1, c):  # 같은 높이 / 내려감(3칸까지)
                yy = y; k = 0
                while not stable(a, yy, c) and k < 4 and pas(a, yy-1, c): yy -= 1; k += 1
                if stable(a, yy, c) and k <= 3: nxt.append((a, yy, c))
            elif sol(a, y, c) and pas(a, y+1, c) and pas(a, y+2, c):  # 1칸 오름: 목표 머리 2칸, 지금 자리 머리 위(y+2) 빔 = 점프 공간
                if pas(x, y+2, z) or (not jump_need_head and HALF[B[y-Y0, c-Z0, a-X0]]) or lad(x, y, z): nxt.append((a, y+1, c))
        if lad(x, y, z) and pas(x, y+1, z) and pas(x, y+2, z): nxt.append((x, y+1, z))
        if lad(x, y, z) and lad(x, y-1, z): nxt.append((x, y-1, z))
        for t in nxt:
            if t not in prev: prev[t] = (x, y, z); q.append(t)
    return prev
sx, sz = CX, CZ+14; sy = topY(sx, sz)+1
R['시작'] = dict(자리=(sx, sy, sz), 발밑=nm(st(sx, sy-1, sz)), 머리=[nm(st(sx, sy, sz)), nm(st(sx, sy+1, sz))])
walk = {}
for strict in (True, False):
    pv = run((sx, sy, sz), strict)
    lv = {f'{fl}층_Y{fy}': len([k for k in pv if k[1] == fy and abs(k[0]-CX) <= 5 and abs(k[2]-CZ) <= 5]) for fl, fy in ((1, 137), (2, 146), (3, 155), (4, 164))}
    walk['엄격(오름마다 점프 머리공간)' if strict else '느슨(반칸은 점프 없이)'] = lv
    if strict:
        tgt = sorted([k for k in pv if k[1] == 164 and abs(k[0]-CX) <= 5 and abs(k[2]-CZ) <= 5])
        if tgt:
            p = tgt[0]; path = []
            while p: path.append(p); p = pv[p]
            path = path[::-1]
            walk['4층까지_걸음'] = len(path)
            walk['길_높이바뀌는곳'] = [p for i, p in enumerate(path) if i == 0 or p[1] != path[i-1][1]]
            # 길 위 모든 칸 머리 2칸 확인
            walk['길위_머리막힘'] = [p for p in path if not (pas(*p) and pas(p[0], p[1]+1, p[2]))]
R['걷기'] = walk
# 문 칸
R['문_정본'] = {f'{CX+dx},{y},{CZ+dz}': nm(st(CX+dx, y, CZ+dz)) for dx in (-1, 0, 1) for dz in (5, 6, 7) for y in (137, 138, 139)}
# ---- 계단 facing: 탑 안 bottom 계단 줄 ----
stairs = sorted([(x, y, z, st(x, y, z)) for (x, y, z) in dif if nm(st(x, y, z)).endswith('_stairs') and abs(x-CX) <= 5 and abs(z-CZ) <= 5], key=lambda t: t[1])
fd = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}
sres = []
for (x, y, z, s) in stairs:
    f = s.split('facing=')[1].split(',')[0].split(']')[0]; half = 'top' if 'half=top' in s else 'bottom'
    dx, dz = fd[f]
    up_next = (x+dx, y+1, z+dz); down_prev = (x-dx, y-1, z-dz)
    nxt_ok = nm(st(*up_next)).endswith('_stairs') or sol(x+dx, y, z+dz) or (sol(*up_next) is False and sol(x+dx, y, z+dz))
    sres.append(dict(칸=(x, y, z), facing=f, half=half, 오르는쪽다음=nm(st(*up_next)), 오르는쪽발판=nm(st(x+dx, y, z+dz)), 뒤아래=nm(st(*down_prev)),
                     머리=[nm(st(x, y+1, z)), nm(st(x, y+2, z))]))
R['계단_탑안'] = dict(칸=len(stairs), 방향=dict(collections.Counter(r['facing'] for r in sres)), 반=dict(collections.Counter(r['half'] for r in sres)))
# 줄마다 오름 방향 = facing 인지
bad = []
for r in sres:
    if r['half'] != 'bottom': continue
    x, y, z = r['칸']; dx, dz = fd[r['facing']]
    # 다음 단(같은 줄): (x+dx, y+1, z+dz) 가 계단이거나, 마지막 단이면 (x+dx, y, z+dz)가 단단한 층 바닥 높이(y+1에 설 수 있음)
    ok = nm(st(x+dx, y+1, z+dz)).endswith('_stairs') or (sol(x+dx, y, z+dz) and pas(x+dx, y+1, z+dz) and pas(x+dx, y+2, z+dz))
    back = nm(st(x-dx, y-1, z-dz)).endswith('_stairs') or (pas(x-dx, y, z-dz) and sol(x-dx, y-1, z-dz))
    if not (ok and back): bad.append(r)
    if not (r['머리'][0] in ('air', 'cave_air') and r['머리'][1] in ('air', 'cave_air')): bad.append(dict(r, 문제='머리막힘'))
R['계단_방향문제'] = bad
R['계단_목록'] = sres
# ---- 사다리 ----
lads = sorted([(x, y, z, st(x, y, z)) for (x, y, z) in dif if nm(st(x, y, z)) == 'ladder'], key=lambda t: t[1])
lr = []
for (x, y, z, s) in lads:
    f = s.split('facing=')[1].split(',')[0].split(']')[0]
    bx, bz = x-fd[f][0], z-fd[f][1]
    lr.append(dict(칸=(x, y, z), facing=f, 뒤=nm(st(bx, y, bz)), 뒤단단=sol(bx, y, bz)))
R['사다리'] = dict(칸=len(lads), 뒤빈칸=[r for r in lr if not r['뒤단단']], 목록=lr,
                 밑=nm(st(lads[0][0], lads[0][1]-1, lads[0][2])) if lads else None,
                 꼭대기위=[nm(st(lads[-1][0], lads[-1][1]+k, lads[-1][2])) for k in (1, 2)] if lads else None)
# ---- 랜턴 ----
lan = []
for (x, y, z) in dif:
    s = st(x, y, z)
    if nm(s) == 'lantern':
        hang = 'hanging=true' in s
        sup = st(x, y+1, z) if hang else st(x, y-1, z)
        lan.append(dict(칸=(x, y, z), 매달림=hang, 받침=nm(sup), 받침단단=sol(x, y+1, z) if hang else sol(x, y-1, z)))
R['랜턴'] = lan
# ---- 반블록: 면 이웃 0 ----
diag = [(x, y, z, nm(st(x, y, z))) for (x, y, z) in dif if (nm(st(x, y, z)).endswith('_slab') or nm(st(x, y, z)).endswith('_stairs'))
        and sum(1 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)) if sol(x+d[0], y+d[1], z+d[2])) == 0]
R['반블록_면이웃0'] = diag
# ---- 상태 문자열 이상(속성 빠진 계단·통나무 등) ----
R['후_상태종류'] = sorted({st(*p) for p in dif if any(t in nm(st(*p)) for t in ('stairs', 'slab', 'log', 'ladder', 'lantern', 'grass_block'))})
json.dump(R, open(OUT/'s2_구조걷기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in R.items() if k not in ('계단_목록', '후_상태종류', '문_정본')}, ensure_ascii=False, default=str, indent=0))
