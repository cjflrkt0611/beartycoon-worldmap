"""12-10 보정 2: 전망 턱 담장·철창 연결 값 다시 계산 + 토막 위 등 2개 빼기. 직전 판은 schem_보정전2/ 에 복사(처음 한 번), 늘 그 판에서 다시 만든다.
python -I -X utf8 fix10b.py → 보정10b.json"""
import sys, os, json, shutil, itertools
from collections import deque
H10 = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(H10), '12-7')
sys.path.insert(0, P7)
from lib7 import *  # noqa
import entrycheck as E
import work2
from schemlib import st, FULL
KEY = 'bt_vol_v11_stack'
CUR = os.path.join(H10, 'schem', KEY + '.schem')
PREV = os.path.join(H10, 'schem_보정전2', KEY + '.schem')
os.makedirs(os.path.dirname(PREV), exist_ok=True)
if not os.path.exists(PREV):
    shutil.copy2(CUR, PREV)
fix_light()
S = Schem(PREV)
A = S.blocks()
THIN = lambda n: n.endswith(('_pane', '_bars', '_wall'))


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


R = work2.nojump_reach(A)
plat = sorted({(x, 21, z) for (x, z, h) in R if h == 42 and abs(x) <= 6 and -15 <= z <= -3})
path = sorted({(x, (h + 1) // 2, z) for (x, z, h) in R if (h < 42 and ((abs(x) <= 2 and -11 <= z <= -7) or (x == 0 and -6 <= z <= -4)))} | set(plat))


def mins(B):
    L = light_map(B)
    f = lambda cs: min(max(L.get(c, 0), L.get((c[0], c[1] + 1, c[2]), 0)) for c in cs)
    return f(plat), f(path)


TOPS = [(0, 24, -4), (4, 23, -6), (-3, 22, -5), (5, 23, -9)]
assert all('lantern' in A.get(p, '') for p in TOPS)
best = None
tried = []
for rm in itertools.combinations(TOPS, 2):
    B = dict(A)
    for p in rm:
        del B[p]
    m = mins(B)
    tried.append((rm, m))
    keep = [p for p in TOPS if p not in rm]
    spread = abs(keep[0][0] - keep[1][0]) + abs(keep[0][2] - keep[1][2])
    if m[0] >= 8 and m[1] >= 8 and (best is None or (m[0], spread) > (best[1][0], best[2])):
        best = (rm, m, spread)
removed = list(best[0]) if best else []
if not best:                                                                  # 2개를 빼면 8 미만 → 1개만
    for p in TOPS:
        B = dict(A); del B[p]
        m = mins(B)
        if m[0] >= 8 and m[1] >= 8:
            removed = [p]; break
for p in removed:
    S.set(*p, None)

# 담장·철창 연결 값(위층부터)
B = S.blocks()
cells = sorted((p for p, v in B.items() if p[1] >= 21 and (E.nm(v).endswith('_wall') or E.nm(v) == 'iron_bars') and abs(p[0]) <= 6 and -11 <= p[2] <= -3 or
                (p[1] >= 21 and E.nm(v).endswith('_wall'))), key=lambda p: -p[1])
cells = [p for p in cells if p[1] >= 21 and (E.nm(B[p]).endswith('_wall') or (E.nm(B[p]) == 'iron_bars' and p[1] >= 22))]


def side_on(p, d):
    x, y, z = p
    dx, dz = E.D4[d]
    q = B.get((x + dx, y, z + dz))
    return bool(q) and (THIN(E.nm(q)) or E._full_face(q, E.OPP[d]))


def covers_side(above, d):
    if above is None:
        return False
    n = E.nm(above)
    if n in FULL:
        return True
    if n.endswith('_wall'):
        return f'{d}=low' in above or f'{d}=tall' in above
    if n.endswith(('_bars', '_pane')):
        return f'{d}=true' in above
    return False


def covers_post(above):
    if above is None:
        return False
    n = E.nm(above)
    return n in FULL or n.endswith(('_bars', '_pane')) or 'lantern' in n or (n.endswith('_wall') and 'up=true' in above)


for p in cells:
    v = B[p]; n = E.nm(v)
    above = B.get((p[0], p[1] + 1, p[2]))
    c = {d: side_on(p, d) for d in E.D4}
    if n == 'iron_bars':
        nv = st(n, waterlogged=False, **c)
    else:
        h = {d: ('tall' if covers_side(above, d) else 'low') if c[d] else 'none' for d in c}
        ns_, ew_ = (c['north'], c['south']), (c['east'], c['west'])
        if above is not None and E.nm(above).endswith('_wall') and 'up=true' in above:
            up = True
        elif not any(c.values()) or ns_[0] != ns_[1] or ew_[0] != ew_[1]:
            up = True
        elif (h['north'] == 'tall' and h['south'] == 'tall') or (h['east'] == 'tall' and h['west'] == 'tall'):
            up = False
        else:
            up = covers_post(above)
        nv = st(n, up=up, waterlogged=False, **h)
    if nv != v:
        S.set(*p, nv)
        B[p] = nv
S.save(CUR)
Bn = Schem(CUR).blocks()
d = diff(A, Bn)
res = {'직전 판과 다른 칸': len(d), '자리': [[list(p), a, c] for p, a, c in d], '뺀 등': removed, '뺀 뒤 블록 빛 최저(전망 턱, 문→턱 경로)': mins(Bn),
       '시도': [[list(map(list, a)), m] for a, m in tried], '다시 계산한 담장·철창 칸': len(cells), '자리·종류 바뀐 칸(등 빼기 말고)': [p for p, a, c in d if (a is None or c is None or E.nm(a) != E.nm(c)) and p not in removed]}
json.dump(res, open(os.path.join(H10, '보정10b.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print({k: v for k, v in res.items() if k not in ('자리', '시도')})
for p, a, c in d:
    print('  ', p, (a or '빈칸').replace('cobbled_deepslate_wall', '담장').replace('waterlogged=false,', ''), '→', (c or '빈칸').replace('cobbled_deepslate_wall', '담장').replace('waterlogged=false,', ''))
