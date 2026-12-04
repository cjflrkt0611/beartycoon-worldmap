"""14-2(12/04 사용자 "동상은 새가 아니라 날개달린 뱀, 혹은 그냥 뱀(초록색)으로 변경"): 콘도르 석상 자리(b250)를 바꿀 뱀 석상 샘플 3종.

양식: 바람마을 받침(둥근 판·흰 테), 초록 비늘 몸(초록 테라코타 + 등 줄 초록 콘크리트 + 배 연두 테라코타), 깃 끝 흰 돌.
앞(머리가 보는 쪽) = 남쪽(+z), 앞 끝 z = -1, 바닥 y = 0. 받침 가운데 cz = -8(콘도르와 같은 자리 → 옛 석상 칸을 덮음).
"""
import math
from kit2 import Build
from wind_village import _spear_post

CZ = -8
SCALE = 'green_terracotta'
RIDGE = ('green_concrete', 'green_concrete', 'lime_terracotta')
BELLY = 'lime_terracotta'


def _bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        out.append(tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def _tube(b, pts, rad):
    """pts: 등뼈 점(실수). rad(u): u=0..1 굵기. 칸 중심이 가장 가까운 등뼈 점 반지름 안이면 몸. 재질은 그 점 기준 위(등)·아래(배)."""
    best = {}
    acc = 0.0
    prev = pts[0]
    for i, p in enumerate(pts):
        acc += math.dist(p, prev); prev = p
        r = rad(i / (len(pts) - 1))
        R = int(math.ceil(r)) + 1
        cx, cy, cz = (round(v) for v in p)
        for x in range(cx - R, cx + R + 1):
            for y in range(cy - R, cy + R + 1):
                for z in range(cz - R, cz + R + 1):
                    d = math.dist((x, y, z), p)
                    q = d / max(r, .1)
                    if d <= r and ((x, y, z) not in best or q < best[(x, y, z)][0]):
                        best[(x, y, z)] = (q, y - p[1], r, acc)
    for (x, y, z), (_, dy, r, s) in best.items():
        if dy < -0.45 * r:
            m = BELLY
        elif s % 4.2 < 0.9:
            m = 'lime_terracotta'                                         # 비늘 마디 띠(몸 마디가 읽히게)
        elif dy > 0.55 * r:
            m = RIDGE[int(s / 1.6) % 3]
        else:
            m = SCALE
        b.set(x, y, z, m)


def _plinth(b, rx=6.4, rz=6.4, cx=0, step=True):
    for x in range(-15, 16):
        for z in range(CZ - 8, CZ + 9):
            r = math.hypot((x - cx) / rx, (z - CZ) / rz) * 6.4
            if r <= 6.4:
                b.set(x, -1, z, 'polished_andesite' if int(r) % 3 else 'calcite')
                b.set(x, 0, z, 'polished_andesite' if r > 5.5 else 'smooth_stone')
            if step and r <= 5.0:
                b.set(x, 1, z, 'calcite' if r > 4.1 else 'polished_andesite')


def _head(b, hx, hy, hz, w=1.6, h=1.3, l=2.7, crest=True, hood=0.0, tongue=True):
    """머리: 남쪽을 보는 길쭉한 타원. 입 벌림(아래턱 한 칸 내림), 눈 노랑, 혀 빨강 두 갈래, 송곳니 흰 돌."""
    cells = set()
    for x in range(int(hx - w - 1), int(hx + w + 2)):
        for y in range(int(hy - h - 2), int(hy + h + 2)):
            for z in range(int(hz - l - 1), int(hz + l + 2)):
                q = ((x - hx) / w) ** 2 + ((y - hy) / h) ** 2 + ((z - hz) / l) ** 2
                if q <= 1:
                    front = z - hz > 0.3 * l
                    if front and abs(y - hy) < 0.5:
                        continue                                      # 벌린 입
                    b.set(x, y, z, BELLY if y < hy - 0.5 else (RIDGE[0] if y > hy + 0.5 else SCALE)); cells.add((x, y, z))
    zf = int(round(hz + l))
    X, Y = int(round(hx)), int(round(hy))
    YJ = max(c[1] for c in cells if c[0] == X and c[1] < Y)               # 아래턱 줄
    zj = max(c[2] for c in cells if c[0] == X and c[1] == YJ)             # 아래턱 앞 끝
    if tongue:
        b.set(X, YJ, zj + 1, 'red_terracotta'); b.set(X, YJ, zj + 2, 'red_terracotta')   # 혀(아래턱에 붙음) + 두 갈래
        b.set(X - 1, YJ, zj + 2, 'red_terracotta'); b.set(X + 1, YJ, zj + 2, 'red_terracotta')
    for s in (-1, 1):
        b.set(int(round(hx + s * (w - 0.6))), int(round(hy)), zf - 1, 'calcite')    # 송곳니(윗턱에서 내려옴)
        b.set(int(round(hx + s * (w - 0.6))), int(round(hy + 0.7)), int(round(hz + 0.4 * l)), 'yellow_concrete')   # 눈
    if crest:                                                           # 머리 뒤 깃 볏
        for k, z in enumerate(range(int(hz - l) + 1, int(hz + 1))):
            ty = max(c[1] for c in cells if c[0] == X and c[2] == z) + 1
            for x in range(X - 1, X + 2):
                b.set(x, ty, z, 'calcite' if k % 2 else 'lime_terracotta')
            b.set(X, ty + 1, z, 'lime_terracotta' if k % 2 else 'green_concrete')
            if k % 2 == 0:
                b.set(X, ty + 2, z, 'calcite')
    if hood:                                                            # 목 뒤 넓은 목덜미(코브라처럼)
        for x in range(-6, 7):
            for y in range(int(hy - 5), int(hy + 2)):
                q = (x / hood) ** 2 + ((y - hy + 1.5) / 3.6) ** 2
                if q <= 1:
                    for z in (int(hz - l), int(hz - l) - 1):
                        b.set(int(hx) + x, y, z, BELLY if z == int(hz - l) and abs(x) < hood - 1.5 and q < 0.7 else SCALE)


def _wing(b, rx, ry, rz, s, span=11, lift=0.5, sweep=0.18):
    """깃 날개: 뿌리(rx,ry,rz)에서 s(±1) 쪽으로 펼침. 줄마다 초록·연두 깃, 아래 끝 흰 깃이 들쭉날쭉."""
    for ax in range(1, span + 1):
        x = rx + s * ax
        top = ry + ax * lift
        hgt = max(1.5, 4.6 - ax * 0.3)
        bot = top - hgt
        z0 = rz - int(ax * sweep)
        depth = 3 if ax < span * 0.4 else 2
        for y in range(int(math.floor(bot)) - (1 if ax % 2 else 0), int(round(top)) + 1):
            for dz in range(depth):
                k = int(round(top)) - y
                m = 'calcite' if y <= math.floor(bot) and ax > 2 else ('green_concrete' if k == 0 else ('lime_terracotta' if k % 2 else SCALE))
                b.set(int(x), y, z0 - dz, m)
        if ax >= span - 3:                                              # 끝 깃 손가락
            b.set(int(x), int(round(top)) + 1, z0, 'lime_terracotta' if ax % 2 else 'calcite')


# A 날개 달린 뱀: 받침 위에 한 바퀴 반 똬리 → 목이 곧게 솟아 남쪽을 봄, 목 중간에서 깃 날개를 활짝
def sp_feathered(seed=1501):
    b = Build('바람 깃털뱀 석상', seed)
    _plinth(b)
    coil = []
    n = 90
    for i in range(n):
        u = i / (n - 1)
        a = math.pi * 0.5 + u * 2 * math.pi * 1.6
        r = 4.3 - 1.6 * u
        coil.append((r * math.cos(a), 2.4 + 2.6 * u, CZ + r * math.sin(a)))
    e = coil[-1]
    neck = _bez(e, (e[0] * 0.3, 8.0, CZ - 1.0), (0, 13.5, CZ - 2.0), (0, 16.0, CZ + 1.0), 80)
    pts = coil + neck[1:]
    _tube(b, pts, lambda u: 0.75 + 0.5 * min(1, u * 4) if u < 0.92 else 1.25 - (u - 0.92) * 2)
    for s in (-1, 1):
        _wing(b, s * 1.0, 11.0, CZ - 1, s, span=12, lift=0.55)
    _head(b, 0, 16.6, CZ + 3.6, w=1.8, h=1.4, l=3.0)
    for (x, z) in ((-5, CZ + 3), (5, CZ + 3)):
        _spear_post(b, x, z, 1, 2)
    return b


# B 똬리 튼 뱀(날개 없음): 굵은 몸 세 겹 똬리 → 목을 세우고 넓은 목덜미, 남쪽을 내려다봄
def sp_coiled(seed=1502, tongue=True):
    b = Build('바람 똬리 뱀 석상', seed)
    _plinth(b)
    coil = []
    n = 150
    for i in range(n):
        u = i / (n - 1)
        a = -math.pi * 0.5 + u * 2 * math.pi * 2.6
        r = 4.4 - 2.6 * u
        coil.append((r * math.cos(a), 2.4 + 5.2 * u, CZ + r * math.sin(a)))
    e = coil[-1]
    neck = _bez(e, (0, 9.5, CZ - 0.5), (0, 12.0, CZ - 1.2), (0, 13.0, CZ + 0.8), 50)
    pts = coil + neck[1:]
    _tube(b, pts, lambda u: 0.75 + 0.7 * min(1, u * 5) if u < 0.8 else 1.45 - (u - 0.8) * 1.2)
    _head(b, 0, 13.0, CZ + 3.3, w=1.9, h=1.7, l=2.8, crest=False, hood=4.4, tongue=tongue)
    for (x, z) in ((-5, CZ + 3), (5, CZ + 3)):
        _spear_post(b, x, z, 1, 2)
    return b


# C 넘실대는 날개뱀: 길쭉한 받침 위로 몸이 세 번 물결쳐 솟았다 잠기고, 동쪽 끝에서 머리를 높이 들어 남쪽을 봄. 앞쪽 물결에 작은 깃 날개
def sp_wave(seed=1503):
    b = Build('바람 물결 깃털뱀 석상', seed)
    _plinth(b, rx=15.0, rz=6.0, step=False)
    pts = []
    n = 180
    for i in range(n):
        u = i / (n - 1)
        x = -13.5 + 20.0 * u
        y = 1.3 + 6.5 * math.sin(math.pi * u * 2) ** 2 * (0.7 + 0.3 * u)
        z = CZ + 1.4 * math.sin(u * math.pi * 1.3)
        pts.append((x, y, z))
    e = pts[-1]
    neck = _bez(e, (e[0] + 2.0, e[1] + 2.0, e[2] - 0.5), (8.0, 12.0, CZ - 0.5), (6.5, 14.0, CZ + 1.5), 50)
    pts += neck[1:]
    _tube(b, pts, lambda u: 0.75 + 0.5 * min(1, u * 4) if u < 0.93 else 1.25 - (u - 0.93) * 2)
    for s in (-1, 1):
        _wing(b, 6.5 + s * 1.0, 10.0, CZ - 1, s, span=7, lift=0.6, sweep=0.25)
    _head(b, 6.5, 14.6, CZ + 3.8)
    return b


def sp_coiled_final():
    """12/04 사용자 "뱀 석상은 똬리 튼 모습으로, 혀는 없애줘" → B, 혀 없음. 콘도르 석상 자리(b250 maya_condor)에 들어감."""
    b = sp_coiled(tongue=False)
    b.name = '바람 똬리 뱀 석상'
    return b


SAMPLES = [
    ('maya_serpent_sa', '깃털뱀 석상 A — 날개 달린 뱀(똬리 위로 솟은 목, 깃 날개)', sp_feathered),
    ('maya_serpent_sb', '뱀 석상 B — 똬리 튼 뱀(날개 없음, 넓은 목덜미)', sp_coiled),
    ('maya_serpent_sc', '깃털뱀 석상 C — 물결치는 몸, 작은 깃 날개', sp_wave),
]
