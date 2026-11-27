"""12-7 B5 덧입힘: 게임 설계도 폴더의 .schem 을 읽어(읽기만) 해당 칸만 고쳐 Editing/12-7/schem 에 같은 이름으로 쓴다.
python -I -X utf8 patch7.py  → 덧입힘.json(건물별 바뀐 칸 목록)"""
import sys, os, json
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib7 import *  # noqa
import entrycheck as E
from schemlib import st
os.makedirs(OUT7, exist_ok=True)
LOG = {}


def con_of(B, p):
    x, y, z = p
    return {d: bool(B.get((x + dx, y, z + dz))) and E._full_face(B.get((x + dx, y, z + dz)), E.OPP[d]) for d, (dx, dz) in E.D4.items()}


def pstate(B, p, name):
    return st(name, waterlogged=False, **con_of(B, p))


def fix_glass(S, notes):
    """① 반쪽·외톨이 유리판 → 유리 블록(모서리·문 옆·내민 창 끝을 닫음) ② 저장 상태가 옆 칸과 안 맞는 판 → 옆 칸에 맞는 값."""
    for rnd in range(4):
        B = S.blocks()
        by = defaultdict(set)
        for p, kind, d in E.window_issues(B):
            by[p].add(kind)
        half = [p for p, ks in by.items() if ks & {'반쪽', '외톨이'}]
        for p in half:
            S.set(*p, 'glass')
        B = S.blocks()
        n2 = 0
        for p, kind, d in E.window_issues(B):
            if kind == '상태 틀림':
                S.set(*p, pstate(B, p, E.nm(B[p]))); n2 += 1
        notes.append(f'{rnd + 1}회: 반쪽·외톨이 {len(half)}칸 → 유리 블록, 저장 상태 {n2}칸 맞춤')
        if not half and not n2:
            break


def add_window(S, outer, inner, out_dir, name, notes, tag):
    """outer: 유리판·철창을 넣을 벽 칸들, inner: 비울 안쪽 겹 칸들(두 겹 벽), out_dir: 바깥 방향 (dx,dz). 조건이 안 맞으면 넣지 않고 적는다."""
    B = S.blocks()
    ok = True
    for p in list(outer) + list(inner):
        v = B.get(p)
        if v is None or E.nm(v) not in schemlib.FULL:
            ok = False; notes.append(f'{tag}: {p} 가 꽉 찬 벽이 아님({v}) → 건너뜀')
    for (x, y, z) in outer:
        for t in (1, 2):
            q = (x + out_dir[0] * t, y, z + out_dir[1] * t)
            if B.get(q) is not None:
                ok = False; notes.append(f'{tag}: 창 밖 {q} 에 {B.get(q)} → 건너뜀')
    last = inner[-1] if inner else None
    for (x, y, z) in outer:
        k = len(inner) // max(1, len(outer)) + 1
        q = (x - out_dir[0] * k, y, z - out_dir[1] * k)
        if B.get(q) is not None and not E.passable(B.get(q)) and 'lantern' not in B.get(q):
            ok = False; notes.append(f'{tag}: 창 안쪽 {q} 에 {B.get(q)} → 건너뜀')
    if not ok:
        return 0
    for p in inner:
        S.set(*p, None)
    for p in outer:
        S.set(*p, name)
    return len(outer)


def restate(S, cells):
    """새로 넣은 판·철창과 그 옆 판·철창의 연결 값을 옆 칸에 맞춤."""
    B = S.blocks()
    todo = set()
    for (x, y, z) in cells:
        todo.add((x, y, z))
        for dx, dz in E.D4.values():
            q = (x + dx, y, z + dz)
            v = B.get(q)
            if v and (E.nm(v).endswith('glass_pane') or E.nm(v) == 'iron_bars'):
                todo.add(q)
    for p in todo:
        v = B.get(p)
        if v and (E.nm(v).endswith('glass_pane') or E.nm(v) == 'iron_bars'):
            S.set(*p, pstate(B, p, E.nm(v)))


def run(key, fn):
    S = Schem(src_path(key))
    A = S.blocks()
    notes = []
    fn(S, notes)
    out = os.path.join(OUT7, key + '.schem')
    S.save(out)
    S2 = Schem(out)
    d = diff(A, S2.blocks())
    kinds = Counter(f"{E.nm(a) if a else '빈칸'} → {E.nm(c) if c else '빈칸'}" + ('(연결 값만)' if a and c and E.nm(a) == E.nm(c) else '') for _, a, c in d)
    LOG[key] = {'원본': S.path, '결과': out, '이름 같음': S2.name == Schem(src_path(key)).name, '기준점 같음': S2.off == Schem(src_path(key)).off,
                '바뀐 칸': len(d), '바뀐 종류': dict(kinds), '바뀐 자리': [[list(p), a, c] for p, a, c in d], '메모': notes}
    print(key, '바뀐 칸', len(d), dict(kinds))
    for n in notes:
        print('    ', n)


# ---------------- 유리판 눈에 띄는 5채
for k in ('bt_sp3_p13_alchemy', 'bt_sp3_p5_lighthouse', 'bt_sp3_p4_shop_tea', 'bt_sp3_p2_trade'):
    run(k, fix_glass)


def arcade(S, notes):
    fix_glass(S, notes)
    cells = []
    for sx in (-1, 1):                                                        # 2층 양쪽 긴 방: 1층 창 줄(2칸 폭 6곳) 바로 위에 2×2 창
        for z0 in (-30, -25, -20, -15, -10, -5):
            outer = [(17 * sx, y, z) for y in (5, 6) for z in (z0, z0 + 1)]
            n = add_window(S, outer, [], (sx, 0), 'glass_pane', notes, f'2층 {"서" if sx < 0 else "동"} z={z0}')
            if n:
                cells += outer
    restate(S, cells)
    notes.append(f'창 없는 방: 2층 긴 방 두 곳 바깥벽에 유리판 {len(cells)}칸(2×2 창 {len(cells) // 4}곳)')


run('bt_sp3_p21_arcade', arcade)


# ---------------- 창 없는 방
def d6(S, notes):
    cells = []
    for sx, xo, xi in ((-1, -8, -7), (1, 0, -1)):
        for z in (-13, -9, -5):
            n = add_window(S, [(xo, 16, z)], [(xi, 16, z)], (sx, 0), 'glass_pane', notes, f'맨 위층 {"서" if sx < 0 else "동"} z={z}')
            if n:
                cells.append((xo, 16, z))
    restate(S, cells)
    notes.append(f'맨 위층(두 겹 벽) 동·서 칸 가운데마다 유리판 {len(cells)}칸, 안쪽 겹 {len(cells)}칸 비움')


def dome(y, zc):
    def f(S, notes):
        cells = []
        for tag, outer, inner, od in (('동', (4, y, zc), (3, y, zc), (1, 0)), ('서', (-4, y, zc), (-3, y, zc), (-1, 0)),
                                      ('북', (0, y, zc - 4), (0, y, zc - 3), (0, -1)), ('남', (0, y, zc + 4), (0, y, zc + 3), (0, 1))):
            if add_window(S, [outer], [inner], od, 'iron_bars', notes, f'돔 방 {tag}'):
                cells.append(outer)
        restate(S, cells)
        notes.append(f'돔 방 네 면 가운데에 철창 {len(cells)}칸(두 겹 벽이라 안쪽 겹 {len(cells)}칸 비움)')
    return f


def guild(S, notes):
    cells = [(-15, y, z) for y in (14, 15) for z in (-28, -27)]              # 서쪽 면: 아래층 2×2 창과 같은 줄
    n = add_window(S, cells, [], (-1, 0), 'glass_pane', notes, '탑 다락 서쪽')
    if n:
        restate(S, cells)
    notes.append(f'탑 다락 서쪽 면에 2×2 유리판 {n}칸(아래 2·3층 창과 같은 줄). 북쪽 면은 안쪽에 사다리가 붙어 있어 내지 않음')
    B = S.blocks()
    lad = B.get((-14, 12, -29))
    assert lad and lad.startswith('ladder'), lad
    assert E.nm(B.get((-14, 13, -29))) == 'dark_oak_planks' and E.nm(B.get((-14, 14, -29))) == 'dark_oak_planks'
    assert B.get((-15, 13, -29)) and B.get((-14, 13, -30)) and B.get((-15, 14, -29)) and B.get((-14, 14, -30))    # 바깥 겹은 남음
    S.set(-14, 13, -29, lad)                                                  # 사다리를 다락 바닥 위 한 칸까지 잇고
    S.set(-14, 14, -29, None)                                                 # 머리 위 한 칸 비움
    notes.append('탑 사다리(-14, 0–12, -29) 꼭대기 위 판자 2칸: 아래 칸은 사다리로, 위 칸은 비움 → 다락 바닥(-13,13,-29)으로 올라섬')


def elf(S, notes):
    cells = []
    for tag, x, z, od in (('서', -6, -7, (-1, 0)), ('동', 6, -7, (1, 0)), ('북', 0, -13, (0, -1))):
        c = [(x, 1, z), (x, 2, z)]
        if add_window(S, c, [], od, 'glass_pane', notes, f'1층 {tag}'):
            cells += c
    restate(S, cells)
    notes.append(f'1층 둥근 방 서·동·북 가운데에 1×2 유리판 {len(cells)}칸(2층 창과 같은 줄·같은 모양, 남쪽은 문)')


run('bt_des3_d6_alchemy', d6)
run('bt_des3_d15_shrine', dome(10, -8))
run('bt_des3_d8_house_dome', dome(8, -11))
run('bt_lob10_s4_guild_o', guild)
run('bt_elf_e2_stump_big', elf)


# ---------------- 26.2 에 없는 구리 이름
def copper(old, new):
    def f(S, notes):
        assert new in jar_blocks() and old not in jar_blocks()
        notes.append(f'팔레트 이름 {old} → {new} ({S.rename(old, new)}항목)')
    return f


run('bt_sp3_p1_powerplant', copper('waxed_weathered_copper_block', 'waxed_weathered_copper'))
run('bt_sp_p11_base', copper('waxed_exposed_copper_block', 'waxed_exposed_copper'))
json.dump(LOG, open(os.path.join(HERE, '덧입힘.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
