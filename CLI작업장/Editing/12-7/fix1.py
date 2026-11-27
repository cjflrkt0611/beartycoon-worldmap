"""12-7 보정 1차: Editing/12-7/schem 의 설계도를 해당 칸만 고침. 고치기 전 판은 schem_보정전/ 에 복사해 둠(처음 한 번).
python -I -X utf8 fix1.py  → 보정1.json"""
import sys, os, json, shutil
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib7 import *  # noqa
import entrycheck as E, passcheck as PC
import work2
from schemlib import st, FULL, name_of
PREV = os.path.join(HERE, 'schem_보정전')
os.makedirs(PREV, exist_ok=True)
LOG = {}
THIN = lambda n: n.endswith(('_pane', '_bars', '_wall'))


def con_of(B, p):
    x, y, z = p
    out = {}
    for d, (dx, dz) in E.D4.items():
        q = B.get((x + dx, y, z + dz))
        out[d] = bool(q) and (THIN(E.nm(q)) or E._full_face(q, E.OPP[d]))
    return out


def pstate(B, p):
    return st(E.nm(B[p]), waterlogged=False, **con_of(B, p))


def restate(S, cells, notes, tag):
    B = S.blocks()
    n = 0
    for p in cells:
        v = B.get(p)
        if v and THIN(E.nm(v)) and not E.nm(v).endswith('_wall'):
            nv = pstate(B, p)
            if nv != v:
                S.set(*p, nv); n += 1
    notes.append(f'{tag}: 연결 값 {n}칸 맞춤')
    return n


def light_map(B):
    """블록 빛(등·모닥불·마그마 15에서 한 칸에 1씩 줄어듦). 꽉 찬 블록·계단·반블록은 빛을 막는 것으로 침(보수적으로)."""
    def opaque(v):
        if v is None:
            return False
        n = E.nm(v)
        return n in FULL and 'glass' not in n or n.endswith(('_stairs', '_slab'))
    src = {}
    for p, v in B.items():
        n = E.nm(v)
        if ('lantern' in n or n == 'magma_block' or n == 'campfire' and 'lit=true' in v):
            src[p] = 15 if n != 'magma_block' else 3
    L = dict(src)
    dq = deque(src)
    while dq:
        p = dq.popleft()
        l = L[p]
        if l <= 1:
            continue
        x, y, z = p
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + dx, y + dy, z + dz)
            if opaque(B.get(q)) or L.get(q, 0) >= l - 1:
                continue
            L[q] = l - 1
            dq.append(q)
    return L


def run(key, fn):
    cur = os.path.join(OUT7, key + '.schem')
    prev = os.path.join(PREV, key + '.schem')
    if not os.path.exists(prev):
        shutil.copy2(cur, prev)
    S = Schem(prev)                                                            # 늘 보정 전 판에서 다시 만든다(다시 돌려도 같은 결과)
    A = S.blocks()
    notes = []
    fn(S, notes)
    S.save(cur)
    Bn = Schem(cur).blocks()
    d = diff(A, Bn)
    O = Schem(src_path(key)).blocks() if os.path.exists(os.path.join(SCH, key + '.schem')) and key != 'bt_az_alchemy' else None
    LOG[key] = {'직전 판과 다른 칸': len(d), '자리': [[list(p), a, c] for p, a, c in d], '원본과 다른 칸(누적)': len(diff(O, Bn)) if O is not None else None, '메모': notes}
    print(key, '직전 대비', len(d), '원본 대비 누적', LOG[key]['원본과 다른 칸(누적)'])
    for n in notes:
        print('    ', n)
    for p, a, c in d[:40]:
        print('       ', p, a, '→', c)


def guild(S, notes):
    B = S.blocks()
    lad = B[(-11, 17, -30)]
    assert lad.startswith('ladder') and B.get((-11, 18, -30)) is None and B.get((-11, 18, -31)) and B.get((-11, 19, -30)) is None
    S.set(-11, 18, -30, lad)
    restate(S, [(-15, 1, -27)], notes, '문 옆 유리판 (-15,1,-27)')
    B = S.blocks()
    W = PC.walk_reach(B)
    top = [(x, y, z) for (x, y, z) in W if y == 19 and -15 <= x <= -7 and -31 <= z <= -23]
    notes.append(f'둘째 사다리 한 칸 이음({lad}). 걷기+사다리 탐색으로 탑 맨 위층(발 높이 19) 닿는 칸 {len(top)}개, 예 {top[:2]}')
    assert top


def aka(S, notes):
    B = S.blocks()
    assert 'fence' in B[(1, 4, -10)]
    S.set(1, 4, -10, None)
    notes.append('뜬 울타리 (1,4,-10) 지움(옆 계단 칸 난간은 이웃 울타리가 맡음)')
    H = 'lantern[hanging=true,waterlogged=false]'
    for p in ((-2, 7, -13), (-2, 10, -9), (2, 13, -9), (2, 16, -13)):
        assert B.get(p) is None, (p, B.get(p))
        up = B.get((p[0], p[1] + 1, p[2]))
        assert up and E.nm(up) in FULL, (p, up)
        S.set(*p, H)
    g = (-2, 3, -13)
    assert B.get(g) is None and B.get((g[0], 2, g[2])) and B.get((g[0], 4, g[2])) is None
    S.set(*g, 'lantern[hanging=false,waterlogged=false]')
    g2 = (1, 3, -10)                                                          # 문 안 남동쪽이 7이라 가운데 기둥 옆 바닥에 하나 더
    assert B.get(g2) is None or g2 == (1, 3, -10) and B.get(g2) is None, B.get(g2)
    assert B.get((1, 2, -10))
    S.set(*g2, 'lantern[hanging=false,waterlogged=false]')
    notes.append('탑 안 등 6개: 계단참 밑 매단 등 (-2,7,-13)·(-2,10,-9)·(2,13,-9)·(2,16,-13), 1층 세운 등 (-2,3,-13)·(1,3,-10)')
    B = S.blocks()
    L = light_map(B)
    R = work2.nojump_reach(B)
    cells = sorted({(x, (h + 1) // 2, z) for (x, z, h) in R if -2 <= x <= 2 and -13 <= z <= -9 and 6 <= h <= 42})
    vals = [max(L.get(c, 0), L.get((c[0], c[1] + 1, c[2]), 0)) for c in cells]
    lo = [(c, v) for c, v in zip(cells, vals) if v < 8]
    notes.append(f'탑 안 걸을 수 있는 칸 {len(cells)}개 블록 빛: 최저 {min(vals)}, 평균 {sum(vals) / len(vals):.1f}, 8 미만 {len(lo)}칸 {lo[:6]}')
    blocked = [p for p in ((-2, 7, -13), (-2, 10, -9), (2, 13, -9), (2, 16, -13), g, g2) if any((p[0], p[2], h) in R for h in (2 * p[1], 2 * p[1] - 1, 2 * p[1] - 2, 2 * p[1] - 3))]
    notes.append(f'등이 걷는 몸(발·머리 칸)과 겹치는 곳: {blocked}')


def alch(S, notes):
    B = S.blocks()
    H = 'lantern[hanging=true,waterlogged=false]'
    for p in ((-4, 7, -11), (-4, 7, -6)):                                     # 용마루 밑에서 사슬 4칸 내려 y3 에 등(바닥까지 빛이 닿게)
        assert 'hay' in B.get((p[0], 8, p[2]), ''), (p, B.get((p[0], 8, p[2])))
        for y in range(3, 8):
            assert B.get((p[0], y, p[2])) is None, (p, y, B.get((p[0], y, p[2])))
            S.set(p[0], y, p[2], H if y == 3 else 'iron_chain[axis=y,waterlogged=false]')
    # 동쪽 날개 동벽: 벽 가운데(z=-11)에 기존 창과 같은 1×2(y1..2)
    xs = [x for (x, y, z), v in B.items() if y == 1 and z == -11 and E.nm(v) in FULL]
    xe = max(xs)
    cells = [(xe, 1, -11), (xe, 2, -11)]
    for (x, y, z) in cells:
        assert E.nm(B[(x, y, z)]) in FULL and B.get((x + 1, y, z)) is None and B.get((x + 2, y, z)) is None and B.get((x - 1, y, z)) is None, (x, y, z, B.get((x - 1, y, z)))
    zs = sorted(z for (x, y, z), v in B.items() if x == xe and y == 1)
    for p in cells:
        S.set(*p, 'glass_pane')
    restate(S, cells, notes, f'동쪽 날개 동벽 창 {cells}')
    notes.append(f'동벽(x={xe}, z {zs[0]}..{zs[-1]}) 가운데 z=-11 에 1×2 창. 기존 창: ' + str(sorted(p for p, v in B.items() if 'glass' in v)))
    B = S.blocks()
    L = light_map(B)
    room = [(x, 0, z) for x in range(-6, -1) for z in range(-13, -3) if B.get((x, 0, z)) is None or E.passable(B.get((x, 0, z)))]
    vals = [L.get(c, 0) for c in room]
    notes.append(f'용마루 밑 사슬(y4..7) 끝 매단 등 2개 (-4,3,-11)·(-4,3,-6). 큰방 바닥 칸 {len(room)}개 블록 빛: 최저 {min(vals)}, 평균 {sum(vals) / len(vals):.1f}')


def arcade(S, notes):
    restate(S, [(9, 11, -23), (9, 11, -18), (-9, 11, -22), (-9, 11, -18)], notes, '구리 창살 옆 유리판 4칸')


def lighthouse(S, notes):
    B = S.blocks()
    cells = [(13, 2, 0)] + [(x, y, z) for y in range(37, 41) for (x, z) in ((0, -12), (0, -6), (-3, -9), (3, -9))]
    n = 0
    for p in cells:
        if B.get(p) and E.nm(B[p]).endswith('glass_pane'):
            S.set(*p, 'glass'); n += 1
    notes.append(f'문 옆 창 위 칸과 등실 4면 가운데 칸 {n}칸을 유리 블록으로(한 창 안 같은 종류)')


def trade(S, notes):
    B = S.blocks()
    row = {x: B.get((x, 0, -7)) for x in range(-9, 9)}
    notes.append('정면 1층 줄(y0, z-7): ' + ' '.join(f"{x}:{'블록' if v == 'glass' else '판' if v and 'pane' in v else '문' if v and 'door' in v else '벽' if v else '빈'}" for x, v in row.items()))
    cells = [(x, y, -7) for x in (-7, -6, -5, 6, 7) for y in (0, 1) if B.get((x, y, -7)) and 'glass_pane' in B[(x, y, -7)]]
    for p in cells:
        S.set(*p, 'glass')
    notes.append(f'문 양옆 진열창 묶음(왼쪽 x-7..-5, 오른쪽 x5..7, y0..1)을 모두 유리 블록으로 맞춤: {len(cells)}칸 더 바꿈')
    B = S.blocks()
    bars = [p for p, v in B.items() if E.nm(v) == 'waxed_copper_bars' and p[1] == 24]
    restate(S, bars, notes, '구리 창살(y24)')


def power(S, notes):
    B = S.blocks()
    restate(S, [p for p, v in B.items() if E.nm(v) == 'waxed_copper_bars' and p[1] == 27 and p[2] == -17], notes, '구리 창살(y27, z-17)')


def base(S, notes):
    B = S.blocks()
    restate(S, [p for p, v in B.items() if E.nm(v).endswith('glass_pane') and p[1] == 47], notes, 'y47 고리 유리판')


for k, f in (('bt_lob10_s4_guild_o', guild), ('bt_aka_h5_beacon', aka), ('bt_az_alchemy', alch), ('bt_sp3_p21_arcade', arcade),
             ('bt_sp3_p5_lighthouse', lighthouse), ('bt_sp3_p2_trade', trade), ('bt_sp3_p1_powerplant', power), ('bt_sp_p11_base', base)):
    run(k, f)
json.dump(LOG, open(os.path.join(HERE, '보정1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
