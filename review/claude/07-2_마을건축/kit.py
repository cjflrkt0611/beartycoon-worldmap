"""마을 건축물 공통 도구: 기초·벽·창·문·지붕·기둥·원기둥·관·폭발 붕괴·화산재.

좌표 규칙은 `../07-1_경유구조물/schemlib.py`와 같다. +X 동, +Z 남(앞), y=-1 땅 윗면, 원점 = 붙일 때 발 칸.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from schemlib import (Build, st, stairs, slab, log, ladder, lantern, chain, candle, trapdoor, lever,  # noqa: E402,F401
                      name_of, props_of, FULL, read_schem, validate, render)

OPPF = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


# ---------------- 재질 고르기 ----------------
class Mat:
    """가중치 재질 묶음. Mat(b, {'stone_bricks':5,'cracked_stone_bricks':4})()"""
    def __init__(self, b, w):
        self.b, self.w = b, w

    def __call__(self):
        return self.b.pick(self.w)


def M(b, x):
    """문자열·dict·Mat → 호출 가능한 재질"""
    if callable(x):
        return x
    if isinstance(x, dict):
        return Mat(b, x)
    return lambda: x


# ---------------- 기초·바닥·벽 ----------------
def foundation(b, x0, z0, x1, z1, depth=2, mat='cobblestone', top=None):
    """땅속 기초(y=-depth..-2) + 땅 높이 바닥(y=-1, top 재질)."""
    m = M(b, mat)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(-depth, -1):
                b.set(x, y, z, m())
            if top is not None:
                b.set(x, -1, z, M(b, top)())


def fill(b, x0, y0, z0, x1, y1, z1, mat):
    m = M(b, mat)
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                b.set(x, y, z, m() if mat is not None else None)


def clear(b, x0, y0, z0, x1, y1, z1):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                b.set(x, y, z, None)


def walls(b, x0, z0, x1, z1, y0, y1, mat, corner=None):
    """네모 둘레 벽. corner: 모서리 기둥 재질(없으면 벽 재질)."""
    m = M(b, mat)
    c = M(b, corner) if corner else m
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    b.set(x, y, z, c() if (x in (x0, x1) and z in (z0, z1)) else m())


def band(b, x0, z0, x1, z1, y, mat):
    """둘레 한 줄 띠(벽 아래 칠·처마 돌림띠)."""
    m = M(b, mat)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) or z in (z0, z1)) and (x, y, z) in b.b:
                b.set(x, y, z, m())


def door(b, x, y, z, facing, wood='spruce', hinge='left', open_=False):
    for half, dy in (('lower', 0), ('upper', 1)):
        b.set(x, y + dy, z, st(f'{wood}_door', facing=facing, half=half, hinge=hinge, open=open_, powered=False))


def opening(b, x0, y0, z0, x1, y1, z1, arch=None, facing_axis='x'):
    """벽에 구멍. arch=계단 재질이면 위 모서리를 둥글게(거꾸로 계단)."""
    clear(b, x0, y0, z0, x1, y1, z1)
    if arch and (x1 - x0 >= 2 or z1 - z0 >= 2):
        if facing_axis == 'x':  # 구멍이 X로 길다
            for z in range(z0, z1 + 1):
                b.set(x0, y1, z, stairs(arch, 'west', 'top')); b.set(x1, y1, z, stairs(arch, 'east', 'top'))
        else:
            for x in range(x0, x1 + 1):
                b.set(x, y1, z0, stairs(arch, 'north', 'top')); b.set(x, y1, z1, stairs(arch, 'south', 'top'))


def windows(b, x0, z0, x1, z1, y, every, pane='glass_pane', h=1, skip=(), sill=None):
    """둘레 벽에 every 칸마다 창. skip: 건너뛸 (x,z)."""
    i = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)) or (x in (x0, x1) and z in (z0, z1)):
                continue
            if (x, z) in skip:
                continue
            i += 1
            if i % every:
                continue
            for dy in range(h):
                b.set(x, y + dy, z, pane)
            if sill:
                out = (0, 1) if z == z1 else (0, -1) if z == z0 else (1, 0) if x == x1 else (-1, 0)
                fac = {(0, 1): 'north', (0, -1): 'south', (1, 0): 'west', (-1, 0): 'east'}[out]
                q = (x + out[0], y - 1, z + out[1])
                if q not in b.b:
                    b.set(*q, stairs(sill, fac, 'top'))


# ---------------- 지붕 ----------------
def gable(b, x0, z0, x1, z1, y, mat, axis='x', over=1, gable_mat=None, ridge=None, keep=None):
    """박공지붕. axis='x' 이면 용마루가 동서로 길다. keep(x,y,z)->bool 로 무너진 자리 빼기.
    반환: 용마루 높이."""
    ok = keep or (lambda *a: True)
    if axis == 'x':
        a0, a1, c0, c1 = x0 - over, x1 + over, z0 - over, z1 + over
    else:
        a0, a1, c0, c1 = z0 - over, z1 + over, x0 - over, x1 + over
    n = c1 - c0 + 1
    k = 0
    while True:
        lo, hi = c0 + k, c1 - k
        if lo > hi:
            break
        yy = y + k
        for a in range(a0, a1 + 1):
            pts = []
            if lo == hi:
                pts = [(lo, ridge or slab(mat, 'bottom') if mat else 'air')]
                pts = [(lo, ridge if ridge else slab(mat))]
            elif hi - lo == 1 and False:
                pass
            else:
                f_lo = 'south' if axis == 'x' else 'east'
                f_hi = 'north' if axis == 'x' else 'west'
                pts = [(lo, stairs(mat, f_lo)), (hi, stairs(mat, f_hi))]
            for c, s_ in pts:
                p = (a, yy, c) if axis == 'x' else (c, yy, a)
                if ok(*p):
                    b.set(*p, s_)
        # 박공 벽 삼각형
        if gable_mat and lo + 1 <= hi - 1:
            gm = M(b, gable_mat)
            for c in range(max(lo + 1, (z0 if axis == 'x' else x0)), min(hi - 1, (z1 if axis == 'x' else x1)) + 1):
                for a in ((x0, x1) if axis == 'x' else (z0, z1)):
                    p = (a, yy, c) if axis == 'x' else (c, yy, a)
                    if ok(*p):
                        b.set(*p, gm())
        k += 1
    return y + k - 1


def hip(b, x0, z0, x1, z1, y, mat, corner, over=1, top=None, keep=None):
    """모임지붕(사방 경사). 모서리는 corner(꽉 찬 블록)."""
    ok = keep or (lambda *a: True)
    lo_x, hi_x, lo_z, hi_z = x0 - over, x1 + over, z0 - over, z1 + over
    yy = y
    while lo_x <= hi_x and lo_z <= hi_z:
        if lo_x == hi_x or lo_z == hi_z:
            for x in range(lo_x, hi_x + 1):
                for z in range(lo_z, hi_z + 1):
                    if ok(x, yy, z):
                        b.set(x, yy, z, top or slab(mat))
            break
        for x in range(lo_x, hi_x + 1):
            for z in range(lo_z, hi_z + 1):
                if not (x in (lo_x, hi_x) or z in (lo_z, hi_z)) or not ok(x, yy, z):
                    continue
                if x in (lo_x, hi_x) and z in (lo_z, hi_z):
                    b.set(x, yy, z, corner)
                elif z == lo_z:
                    b.set(x, yy, z, stairs(mat, 'south'))
                elif z == hi_z:
                    b.set(x, yy, z, stairs(mat, 'north'))
                elif x == lo_x:
                    b.set(x, yy, z, stairs(mat, 'east'))
                else:
                    b.set(x, yy, z, stairs(mat, 'west'))
        # 안쪽 받침(속이 비어 보이지 않게)
        for x in range(lo_x + 1, hi_x):
            for z in range(lo_z + 1, hi_z):
                if (x in (lo_x + 1, hi_x - 1) or z in (lo_z + 1, hi_z - 1)) and ok(x, yy, z) and (x, yy, z) not in b.b:
                    b.set(x, yy, z, corner)
        lo_x += 1; hi_x -= 1; lo_z += 1; hi_z -= 1; yy += 1
    return yy


def flat_roof(b, x0, z0, x1, z1, y, mat, parapet=None):
    fill(b, x0, y, z0, x1, y, z1, mat)
    if parapet:
        p = M(b, parapet)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    b.set(x, y + 1, z, p())


# ---------------- 기둥·원형 ----------------
def column(b, x, z, y0, h, shaft, base=None, cap=None):
    s = M(b, shaft)
    if base:
        b.set(x, y0, z, base)
    for y in range(y0 + (1 if base else 0), y0 + h - (1 if cap else 0)):
        b.set(x, y, z, s())
    if cap:
        b.set(x, y0 + h - 1, z, cap)


def disk(cx, cz, r):
    R = r + 0.5
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            if (x - cx) ** 2 + (z - cz) ** 2 <= R * R - 0.25:
                yield x, z


def ring(cx, cz, r):
    inner = set(disk(cx, cz, r - 1)) if r > 1 else set()
    return [p for p in disk(cx, cz, r) if p not in inner]


def cylinder(b, cx, cz, r, y0, y1, mat, hollow=True):
    m = M(b, mat)
    pts = ring(cx, cz, r) if hollow else list(disk(cx, cz, r))
    for y in range(y0, y1 + 1):
        for (x, z) in pts:
            b.set(x, y, z, m())


def dome(b, cx, cy, cz, r, mat):
    m = M(b, mat)
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            for y in range(cy, cy + r + 1):
                d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + (y - cy) ** 2)
                if r - 0.5 <= d <= r + 0.5:
                    b.set(x, y, z, m())


# ---------------- 관(스팀펑크) ----------------
def pipe(b, pts, thin='waxed_lightning_rod', thick=None):
    """점 목록을 X·Y·Z 축 직선으로 잇는 관. thick 이면 꽉 찬 블록 관."""
    for (a, c) in zip(pts, pts[1:]):
        (x0, y0, z0), (x1, y1, z1) = a, c
        if x0 != x1:
            ax, fac = 'x', 'east'
        elif z0 != z1:
            ax, fac = 'z', 'south'
        else:
            ax, fac = 'y', 'up'
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    if (x, y, z) in b.b and name_of(b.b[(x, y, z)]) in FULL:
                        continue
                    b.set(x, y, z, thick or st(thin, facing=fac, powered=False, waterlogged=False))
    if not thick:
        for p in (pts[0], pts[-1]):
            pass


# ---------------- 폭발·붕괴·화산재 ----------------
SCORCH = {'blackstone': 3, 'cracked_polished_blackstone_bricks': 2, 'basalt': 2, 'tuff': 1}


def explode(b, cx, cy, cz, r, debris=10, scorch=None, debris_mats=None, magma=0):
    """(cx,cy,cz) 둘레 들쭉날쭉한 공 모양을 날리고, 가장자리는 그을림, 잔해는 바깥 땅에 흩뿌린다."""
    rng = b.rng
    sc = M(b, scorch or SCORCH)
    removed = []
    for (x, y, z) in list(b.b):
        d = math.sqrt((x - cx) ** 2 + ((y - cy) * 1.2) ** 2 + (z - cz) ** 2)
        rr = r * (0.75 + 0.5 * rng.random())
        if d <= rr and y >= 0:
            removed.append(b.b.pop((x, y, z)))
        elif d <= rr + 1.6 and y >= -1 and name_of(b.b[(x, y, z)]) in FULL and rng.random() < 0.6:
            b.b[(x, y, z)] = sc()
    # 잔해: 무너진 블록 일부를 바깥 땅 위로
    dm = debris_mats or ['cracked_stone_bricks', slab('stone_brick'), stairs('stone_brick', 'north'), 'blackstone',
                         slab('cobblestone'), 'cobblestone']
    placed = 0
    for _ in range(debris * 8):
        if placed >= debris:
            break
        ang = rng.random() * 6.283
        dist = r + rng.uniform(0.5, 3.5)
        x = int(round(cx + math.cos(ang) * dist)); z = int(round(cz + math.sin(ang) * dist))
        y = 0
        while (x, y, z) in b.b and y < 30:
            y += 1
        if y > 2 or (y > 0 and name_of(b.b.get((x, y - 1, z))) not in FULL):
            continue
        if y == 0 and (x, -1, z) in b.b and name_of(b.b[(x, -1, z)]) not in FULL:
            continue
        b.set(x, y, z, rng.choice(dm))
        placed += 1
    for _ in range(magma):
        x = cx + rng.randint(-1, 1); z = cz + rng.randint(-1, 1)
        b.set(x, -1, z, 'magma_block')
    return len(removed)


def collapse_above(b, keep_supported=True):
    """아래·옆으로 땅까지 이어지지 않는 덩어리를 지운다(폭발 뒤 뜬 조각 정리)."""
    from collections import deque
    solid = set(b.b)
    seen = set(p for p in solid if p[1] <= 0)
    dq = deque(seen)
    while dq:
        x, y, z = dq.popleft()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + d[0], y + d[1], z + d[2])
            if q in solid and q not in seen:
                seen.add(q); dq.append(q)
    gone = solid - seen
    for p in gone:
        b.b.pop(p)
    return len(gone)


ASH = {'gray_concrete_powder': 3, 'light_gray_concrete_powder': 2, 'tuff': 2}


def ash(b, chance=0.35, mats=None, y_min=-1, depth=1):
    """맨 위 면에 화산재. 가루 블록은 단단한 블록 위에만."""
    m = M(b, mats or ASH)
    tops = {}
    for (x, y, z), s in b.b.items():
        if y >= y_min and name_of(s) in FULL and (x, y + 1, z) not in b.b:
            tops[(x, y, z)] = 1
    for (x, y, z) in tops:
        if b.rng.random() < chance:
            for k in range(1, depth + 1):
                if (x, y + k, z) in b.b:
                    break
                b.set(x, y + k, z, m())


def ground_ash(b, x0, z0, x1, z1, chance=0.5, mats=None):
    """땅 높이(y=-1)를 화산재 재질로 바꾼다(바닥이 있는 칸만)."""
    m = M(b, mats or {'tuff': 3, 'gray_concrete_powder': 2, 'gravel': 1})
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, -1, z) in b.b and b.rng.random() < chance and (x, 0, z) not in b.b:
                b.set(x, -1, z, m())


def finish(b, moss=0.0, crack=0.0):
    if moss or crack:
        b.weather(moss=moss, crack=crack)
    b.connect()
    return b
