"""12-10 보정: Editing/12-10/schem/bt_vol_v11_stack.schem 을 해당 칸만 고침. 직전 판은 schem_보정전/ 에 복사(처음 한 번), 늘 그 판에서 다시 만든다.
python -I -X utf8 fix10.py [info]  → 보정10.json"""
import sys, os, json, shutil, random
from collections import deque
H10 = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(H10), '12-7')
sys.path.insert(0, P7)
from lib7 import *  # noqa
import entrycheck as E, passcheck as PC
import work2
from schemlib import st, FULL
KEY = 'bt_vol_v11_stack'
CUR = os.path.join(H10, 'schem', KEY + '.schem')
PREV = os.path.join(H10, 'schem_보정전', KEY + '.schem')
os.makedirs(os.path.dirname(PREV), exist_ok=True)
if not os.path.exists(PREV):
    shutil.copy2(CUR, PREV)
fix_light()
S = Schem(PREV)
A = S.blocks()
CZ = -9
ind = lambda x, z, r: x * x + (z - CZ) ** 2 <= r * r
THIN = lambda n: n.endswith(('_pane', '_bars', '_wall'))
notes = []


def light_map(B):
    def opaque(v):
        if v is None:
            return False
        n = E.nm(v)
        return (n in FULL and 'glass' not in n) or n.endswith(('_stairs', '_slab'))
    src = {p: 15 for p, v in B.items() if 'lantern' in E.nm(v) or (E.nm(v) in ('campfire', 'blast_furnace') and 'lit=true' in v)}
    L = dict(src); dq = deque(src)
    while dq:
        p = dq.popleft(); l = L[p]
        if l <= 1:
            continue
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (p[0] + dx, p[1] + dy, p[2] + dz)
            if opaque(B.get(q)) or L.get(q, 0) >= l - 1:
                continue
            L[q] = l - 1; dq.append(q)
    return L


def path_cells(B):
    R = work2.nojump_reach(B)
    return R, sorted({(x, (h + 1) // 2, z) for (x, z, h) in R if (h < 42 and ((abs(x) <= 2 and -11 <= z <= -7) or (x == 0 and -6 <= z <= -4))) or (h == 42 and abs(x) <= 6 and -15 <= z <= -3)})


def open_edges(B):
    """전망 턱(발 높이 21 이상)에서 옆 칸으로 걸어 나가면 3칸 넘게 떨어지는 자리."""
    W = PC.walk_reach(B)
    out = []
    for (x, y, z) in W:
        if y < 21 or y > 24 or abs(x) > 6 or not (-16 <= z <= -3):
            continue
        for dx, dz in E.D4.values():
            q = (x + dx, z + dz)
            if not (E.passable(B.get((q[0], y, q[1]))) and E.passable(B.get((q[0], y + 1, q[1])))):
                continue
            drop = 0
            while drop < 12 and E.passable(B.get((q[0], y - 1 - drop, q[1]))):
                drop += 1
            if drop > 3:
                out.append(((x, y, z), q, drop))
    return out


if 'info' in sys.argv:
    print('유리', sorted((p, v[:14]) for p, v in A.items() if 'glass' in v))
    print('y2 붉은 띠', sorted(p for p, v in A.items() if p[1] == 2 and 'terracotta' in v))
    for p in ((-2, 4, -11), (-2, 7, -7), (2, 10, -7), (2, 13, -11), (-2, 16, -11), (-2, 0, -7), (1, 1, -8), (1, 0, -8)):
        print(p, A.get(p), '위', A.get((p[0], p[1] + 1, p[2])), '아래', A.get((p[0], p[1] - 1, p[2])))
    oe = open_edges(A)
    print('열린 가장자리', len(oe), sorted({(a, q) for a, q, d in oe})[:40])
    print('y21 고리', sorted((x, z, A.get((x, 21, z))) for x in range(-6, 7) for z in range(-15, -2) if ind(x, z, 5.3) and not ind(x, z, 4.3)))
    L = light_map(A); R, cells = path_cells(A)
    vals = [max(L.get(c, 0), L.get((c[0], c[1] + 1, c[2]), 0)) for c in cells]
    print('경로 칸', len(cells), '빛 최저', min(vals), '최고', max(vals))
    sys.exit()

# 1. 광원
H = 'lantern[hanging=true,waterlogged=false]'
lan = []
for p in ((-2, 4, -11), (-2, 7, -7), (2, 10, -7), (2, 13, -11), (-2, 16, -11), (2, 19, -11)):
    up = A.get((p[0], p[1] + 1, p[2]))
    if A.get(p) is None and up and E.nm(up) in FULL:
        S.set(*p, H); lan.append(p)
    else:
        notes.append(f'매단 등 {p} 건너뜀: 칸 {A.get(p)}, 위 {up}')
g = (-2, 0, -7)
assert A.get(g) is None and A.get((g[0], -1, g[2]))
S.set(*g, 'lantern[hanging=false,waterlogged=false]'); lan.append(g)
# 2. 뜬 철창
assert A.get((1, 1, -8)) and 'bars' in A[(1, 1, -8)]
S.set(1, 1, -8, None)
# 3. 전망 턱 가장자리 깨진 벽 토막
rng = random.Random(1210)
before_edges = open_edges(A)
ring = sorted({(a[0], a[2]) for a, q, _ in before_edges})                      # 걸어 나가면 떨어지는 가장자리 칸(검토의 12칸)
stub = []
BR = ['cracked_stone_bricks', 'cracked_stone_bricks', 'cobbled_deepslate', 'stone_bricks', 'blackstone']
for (x, z) in ring:
    v = A.get((x, 21, z))
    if not (v is None or '_slab' in v or 'powder' in v or v == 'gravel'):
        continue                                                              # 이미 벽·그루터기가 선 자리
    if not A.get((x, 20, z)):
        continue
    k = rng.random()
    if k < 0.4:
        col = ['cobbled_deepslate_wall']                                      # 낮은 토막(담장 = 넘지 못하는 1칸 반)
    elif k < 0.7:
        col = [rng.choice(BR), 'cobbled_deepslate_wall']
    elif k < 0.88:
        col = [rng.choice(BR), 'iron_bars']
    else:
        col = [rng.choice(BR), rng.choice(BR)]
    ok = all(A.get((x, 21 + i, z)) is None or i == 0 for i in range(len(col)))
    if not ok:
        col = col[:1] if col[0].endswith('_wall') else [col[0], col[0]][:1] + ['cobbled_deepslate_wall'][:0]
    for i, s in enumerate(col):
        S.set(x, 21 + i, z, s)
    stub.append(((x, z), col))
# 이미 서 있던 1칸짜리 그루터기(꽉 찬 블록 1칸)는 올라설 수 있으므로 위에 담장을 얹음
B1 = S.blocks()
for (x, z) in ring:
    v = B1.get((x, 21, z))
    if v and E.nm(v) in FULL and B1.get((x, 22, z)) is None and (x, z) not in [c for c, _ in stub]:
        nb_open = any(B1.get((x + dx, 21, z + dz)) is None for dx, dz in E.D4.values())
        if nb_open:
            S.set(x, 22, z, 'cobbled_deepslate_wall'); stub.append(((x, z), ['(있던 토막)', 'cobbled_deepslate_wall']))
# 4. 날개 창 맞춤 + 붉은 밑단 띠
B1 = S.blocks()
gl = sorted(p for p, v in B1.items() if 'glass' in v)
for p in gl:                                                                  # 규칙이 낸 창을 걷고(벽으로) 양쪽 같은 자리에 다시
    S.set(*p, 'stone_bricks' if (p[0] + p[2]) % 2 else 'cracked_stone_bricks')
WIN = []
for sx in (-1, 1):
    WIN += [(sx * 12, y, z) for y in (1, 2) for z in (-11, -7)]              # 바깥 벽: 1×2 두 곳(가마 방 가운데 z-9 기준 대칭)
    WIN += [(sx * 9, y, -14) for y in (1, 2)]                                 # 뒤(북) 벽 가운데 1×2
B1 = S.blocks()
placed = []
for p in WIN:
    v = B1.get(p)
    if v and E.nm(v) in FULL:
        S.set(*p, 'glass_pane'); placed.append(p)
    else:
        notes.append(f'창 자리 {p} 가 벽이 아님({v})')
B1 = S.blocks()
red = []
for (x, y, z), v in list(B1.items()):
    if y != 2 or E.nm(v) not in FULL:
        continue
    drum = ind(x, z, 6.3) and not ind(x, z, 5.25)
    wing = 4 <= abs(x) <= 12 and (abs(x) == 12 or z in (-14, -4)) and -14 <= z <= -4 and not ind(x, z, 6.3)
    if not (drum or wing):
        continue
    if E.nm(v) in ('chiseled_tuff',) or 'terracotta' in v:
        continue
    out_air = any(B1.get((x + dx, 2, z + dz)) is None for dx, dz in E.D4.values())
    if out_air:
        S.set(x, 2, z, 'red_terracotta' if (x * 7 + z * 3) % 5 else 'terracotta'); red.append((x, 2, z))
# 유리판·철창·담장 연결 값
B1 = S.blocks()


def con_of(p):
    x, y, z = p
    return {d: bool(B1.get((x + dx, y, z + dz))) and (THIN(E.nm(B1[(x + dx, y, z + dz)])) or E._full_face(B1[(x + dx, y, z + dz)], E.OPP[d])) for d, (dx, dz) in E.D4.items()}


for p, v in list(B1.items()):
    n = E.nm(v)
    if p in placed or (p[1] in (21, 22) and (n == 'iron_bars' or n.endswith('_wall'))):
        c = con_of(p)
        if n.endswith('_wall'):
            above = B1.get((p[0], p[1] + 1, p[2]))
            straight = (c['north'] and c['south'] and not c['east'] and not c['west']) or (c['east'] and c['west'] and not c['north'] and not c['south'])
            S.set(*p, st(n, up=(not straight) or above is not None, waterlogged=False, **{d: 'low' if c[d] else 'none' for d in c}))
        else:
            S.set(*p, st(n, waterlogged=False, **c))
for rnd in range(5):                                                           # 토막 위로 올라설 수 있으면(한 칸 점프) 담장을 한 칸 더
    Bt = S.blocks()
    Wt = PC.walk_reach(Bt)
    up = sorted({(x, y, z) for (x, y, z) in Wt if y >= 22 and (x, z) in ring})
    if not up:
        break
    for (x, y, z) in up:
        S.set(x, y, z, 'cobbled_deepslate_wall[east=none,north=none,south=none,up=true,waterlogged=false,west=none]')
    notes.append(f'{rnd + 1}회: 올라설 수 있던 토막 {len(up)}칸에 담장 한 칸 더')
Bt = S.blocks()
for (x, z) in ((0, -4), (4, -6), (-3, -5), (5, -9)):                                    # 전망 턱 등: 깨진 벽 토막 위에 세운 등
    y = 21
    while Bt.get((x, y, z)) is not None:
        y += 1
    S.set(x, y, z, 'lantern[hanging=false,waterlogged=false]'); lan.append((x, y, z))
assert Bt.get((1, 21, -11)) is None and Bt.get((1, 20, -11)), (Bt.get((1, 21, -11)), Bt.get((1, 20, -11)))
S.set(1, 21, -11, 'lantern[hanging=false,waterlogged=false]'); lan.append((1, 21, -11))   # 연도 속 북쪽 바닥(틈 반대편)
S.save(CUR)
Bn = Schem(CUR).blocks()
d = diff(A, Bn)
L = light_map(Bn); R, cells = path_cells(Bn)
vals = [max(L.get(c, 0), L.get((c[0], c[1] + 1, c[2]), 0)) for c in cells]
after_edges = open_edges(Bn)
W = PC.walk_reach(Bn)
on_stub = [(x, y, z) for (x, y, z) in W if y >= 22 and (x, z) in ring]
blocked = [p for p in lan if any((p[0], p[2], h) in R for h in range(2 * p[1] - 3, 2 * p[1] + 1))]
res = {'직전 판과 다른 칸': len(d), '자리': [[list(p), a, c] for p, a, c in d], '등': lan, '등이 걷는 몸과 겹침': blocked,
       '경로 칸 수': len(cells), '경로 빛 최저': min(vals), '경로 빛 평균': round(sum(vals) / len(vals), 1), '8 미만': [(c, v) for c, v in zip(cells, vals) if v < 8],
       '토막': stub, '열린 가장자리 전→후': [len({(a, q) for a, q, _ in before_edges}), len({(a, q) for a, q, _ in after_edges})],
       '남은 열린 가장자리': sorted({(a, q) for a, q, _ in after_edges}), '토막 위에 올라설 수 있는 칸(한 칸 점프)': on_stub,
       '전망 턱 닿는 칸(점프 없이)': sum(1 for (_, _, h) in R if h == 42), '걷은 창': len(gl), '새 창': placed, '붉은 띠 새 칸': len(red), '메모': notes}
json.dump(res, open(os.path.join(H10, '보정10.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k != '자리'}, ensure_ascii=False, default=str)[:3500])
from collections import Counter
print(Counter(f"{E.nm(a) if a else '빈칸'}→{E.nm(c) if c else '빈칸'}" for _, a, c in d).most_common(30))
