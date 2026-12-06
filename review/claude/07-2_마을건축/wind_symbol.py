"""14-3(12/05 사용자 "석상이 너무 코브라 같이 나왔어. 코챨케아틀처럼 혹은 바람이나 공기와 관련된 심볼처럼 보였으면 해. 각각 시안을 3개씩"):
똬리 뱀 석상 자리(b250 maya_condor)를 바꿀 시안 6종.
  Q1–Q3 깃털뱀(케찰코아틀): 넓은 목덜미 없음. 길쭉한 주둥이 끝이 위로 말리고, 깃털은 머리 둘레 방사형 목도리·등 깃 다발·꼬리 깃 부채로.
  W1–W3 바람 상징(에에카틀 소용돌이·바람 보석·회오리).
양식: 바람마을 돌(광택 안산암·매끈한 돌·방해석 흰 테) + 초록 깃(초록 콘크리트·초록/연두 테라코타·녹슨 구리 청록).
1배로 설계하고 pipe09 SCALE(1.7배)로 키움. 앞 = 남쪽(+z), 바닥 y = 0(땅 윗면 y = -1), 가운데 cz = -8(옛 석상과 같은 자리).
"""
import math
from kit2 import Build, stairs
from wind_village import _spear_post
from wind_serpent import _bez

CZ = -8
BODY = 'green_terracotta'
BACK = ('green_concrete', 'oxidized_copper', 'green_concrete')
BELLY = 'lime_terracotta'
PLUME = ('green_concrete', 'oxidized_copper', 'lime_terracotta')


# ---------------------------------------------------------------- 받침
def _mesobase(b, half=6, tiers=3, stair=True):
    """계단식 네모 받침(탈루드·타블레로): 단마다 몸 안산암, 윗 테 방해석, 앞뒤 가운데 초록 판. 앞(남)에 가운데 계단."""
    for x in range(-half - 1, half + 2):
        for z in range(CZ - half - 1, CZ + half + 2):
            b.set(x, -1, z, 'polished_andesite' if (x + z) % 3 else 'smooth_stone')
    for k in range(tiers):
        h = half - k
        y = k
        for x in range(-h, h + 1):
            for z in range(CZ - h, CZ + h + 1):
                edge = max(abs(x), abs(z - CZ)) == h
                if edge:
                    m = 'calcite' if (x + z) % 2 == 0 else 'polished_andesite'
                    if abs(x) <= h - 2 and abs(z - CZ) == h:
                        m = 'green_terracotta'
                else:
                    m = 'smooth_stone'
                b.set(x, y, z, m)
    if stair:
        for k in range(tiers):
            for x in (-1, 0, 1):
                b.set(x, k, CZ + half - k, stairs('polished_andesite', 'north'))
            for x in (-2, 2):
                b.set(x, k, CZ + half - k, 'calcite')
    return tiers                                                        # 윗면 높이(그 위에 놓음)


def _roundbase(b, r=6.4, tiers=2):
    for x in range(-8, 9):
        for z in range(CZ - 8, CZ + 9):
            d = math.hypot(x, z - CZ)
            if d <= r + 0.6:
                b.set(x, -1, z, 'polished_andesite' if int(d) % 3 else 'calcite')
            for k in range(tiers):
                rr = r - 1.2 * k
                if d <= rr:
                    b.set(x, k, z, 'calcite' if d > rr - 0.9 else ('smooth_stone' if k == tiers - 1 else 'polished_andesite'))
    return tiers


# ---------------------------------------------------------------- 몸·깃
def _tube(b, pts, rad, plume_every=0.0, plume_len=2.5):
    """등뼈 점 따라 몸. 칸은 가장 가까운 점 기준: 위 = 등(초록·청록 띠), 아래 = 배(연두), 옆 = 비늘(초록 테라코타).
    plume_every > 0 이면 그 길이마다 등에서 양옆 위로 깃 다발."""
    best = {}
    acc = 0.0
    prev = pts[0]
    marks = []
    nxt = plume_every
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
        if plume_every and acc >= nxt and 0.05 < i / len(pts) < 0.9:
            nxt += plume_every
            j = min(i + 1, len(pts) - 1)
            t = [pts[j][k] - pts[i - 1][k] for k in range(3)]
            marks.append((p, t, r))
    for (x, y, z), (_, dy, r, s) in best.items():
        if dy < -0.4 * r:
            m = BELLY
        elif dy > 0.5 * r:
            m = BACK[int(s / 1.5) % 3]
        else:
            m = BODY
        b.set(x, y, z, m)
    for (p, t, r) in marks:
        tl = math.hypot(*t) or 1
        tx, ty, tz = (v / tl for v in t)
        sx, sz = -tz, tx                                                # 옆(수평)
        sl_ = math.hypot(sx, sz) or 1
        sx, sz = sx / sl_, sz / sl_
        for s in (-1, 1):
            _feather(b, (p[0] + s * sx * r * 0.7, p[1] + r * 0.6, p[2] + s * sz * r * 0.7), (s * sx * 0.8 - tx * 0.4, 0.6, s * sz * 0.8 - tz * 0.4), plume_len, 1)
    return best


def _feather(b, base, d, L, w=1, cols=PLUME):
    """깃 하나: base에서 방향 d로 길이 L, 뿌리 초록 → 가운데 청록·연두 → 끝 방해석 흰 깃."""
    dl = math.sqrt(sum(v * v for v in d)) or 1
    d = [v / dl for v in d]
    n = max(2, int(L * 2.5))
    for i in range(n + 1):
        t = L * i / n
        p = [base[k] + d[k] * t for k in range(3)]
        u = t / max(L, .1)
        m = 'calcite' if u > 0.78 else cols[min(len(cols) - 1, int(u * len(cols)))]
        ww = w if u < 0.6 else 0
        for dx in range(-ww, ww + 1):
            b.set(int(round(p[0] + dx * abs(d[2]))), int(round(p[1])), int(round(p[2] + dx * abs(d[0]))), m)


def _collar(b, cx, cy, cz, r0, r1, n=14, lean=1.2, skip_bottom=None):
    """머리 둘레 방사형 깃 목도리(앞에서 보면 꽃잎처럼 둥근 고리, 깃 사이 틈). 목도리는 뒤로 lean칸 기울어짐."""
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        ca, sa = math.cos(a), math.sin(a)
        if skip_bottom is not None and cy + sa * r1 < skip_bottom:
            continue
        cols = (PLUME[k % 3], PLUME[(k + 1) % 3], 'lime_terracotta')
        for t10 in range(int(r0 * 4), int(r1 * 4) + 1):
            t = t10 / 4
            u = (t - r0) / max(r1 - r0, .1)
            wid = 0.9 if u < 0.65 else 0.4
            for wq in (-wid, 0, wid):
                x = cx + ca * t - sa * wq
                y = cy + sa * t + ca * wq
                z = cz - lean * u
                m = 'calcite' if u > 0.82 else cols[min(2, int(u * 3))]
                b.set(int(round(x)), int(round(y)), int(round(z)), m)
    for x in range(int(cx - r0), int(cx + r0) + 1):                     # 목도리 가운데 판(머리 뒤를 막음)
        for y in range(int(cy - r0), int(cy + r0) + 1):
            if math.hypot(x - cx, y - cy) <= r0 + 0.3:
                b.set(x, y, int(round(cz)), 'green_terracotta' if math.hypot(x - cx, y - cy) < r0 - 1 else 'calcite')


def _qhead(b, hx, hy, hz, w=2.0, h=1.6, l=3.4, crest=0):
    """케찰코아틀 머리: 남쪽을 보는 길쭉한 머리, 입 벌림, 송곳니 흰 돌, 위로 말린 주둥이 끝(흰 돌 소용돌이), 눈 위 깃 눈썹.
    혀 없음, 목덜미 없음. crest > 0 이면 머리 위에서 뒤로 흐르는 긴 깃 볏."""
    cells = set()
    for x in range(int(hx - w - 1), int(hx + w + 2)):
        for y in range(int(hy - h - 2), int(hy + h + 2)):
            for z in range(int(hz - l - 1), int(hz + l + 2)):
                q = ((x - hx) / w) ** 2 + ((y - hy) / h) ** 2 + ((z - hz) / l) ** 2
                if q <= 1:
                    front = z - hz > 0.25 * l
                    if front and abs(y - hy) < 0.5:
                        continue
                    b.set(x, y, z, BELLY if y < hy - 0.5 else ('green_concrete' if y > hy + 0.5 else BODY)); cells.add((x, y, z))
    X, Y = int(round(hx)), int(round(hy))
    zf = max(c[2] for c in cells if c[1] > Y)                           # 윗턱 앞 끝
    top = max(c[1] for c in cells if c[2] == zf)
    for x in range(X - 1, X + 2):                                       # 위로 말린 주둥이(흰 돌 + 연두)
        b.set(x, top + 1, zf, 'calcite'); b.set(x, top + 2, zf - 1, 'calcite'); b.set(x, top + 1, zf - 1, 'lime_terracotta')
    b.set(X, top + 2, zf, 'calcite')
    for s in (-1, 1):
        fx = int(round(hx + s * (w - 0.7)))
        b.set(fx, Y, zf - 1, 'calcite')                                 # 송곳니
        ex = int(round(hx + s * (w - 0.2)))
        b.set(ex, Y + 1, int(round(hz + 0.2 * l)), 'yellow_concrete')   # 눈
        b.set(ex, Y + 2, int(round(hz + 0.2 * l)), 'oxidized_copper')    # 깃 눈썹
        b.set(ex, Y + 2, int(round(hz + 0.2 * l)) - 1, 'lime_terracotta')
    if crest:
        for k in range(crest):
            zz = int(round(hz - 0.3 * l)) - k
            ty = max([c[1] for c in cells if c[0] == X and c[2] == max(zz, int(hz - l) + 1)] or [Y + 1]) + 1
            for j in range(3 + (k % 2)):
                b.set(X, ty + j - k // 3, zz - j // 2, PLUME[(j + k) % 3] if j < 2 + (k % 2) else 'calcite')
    return zf


def _tailfan(b, p, L=3.0, n=5, up=1.0, back=(0, 0, -1)):
    for k in range(n):
        a = math.pi * (0.15 + 0.7 * k / (n - 1))
        _feather(b, p, (math.cos(a) * 1.0 + back[0], math.sin(a) * up, back[2]), L, 0, PLUME)


# ---------------------------------------------------------------- Q 깃털뱀 3종
def q_collar_head(seed=1531):
    """Q1 깃털 목도리 뱀머리: 계단식 받침 위로 몸이 한 바퀴 휘감고, 큰 머리가 깃 목도리(방사형 꽃잎)를 두르고 남쪽을 봄(테오티와칸 깃털뱀 머리처럼)."""
    b = Build('바람 깃털뱀 석상 Q1 — 깃 목도리 머리', seed)
    y0 = _mesobase(b, half=7, tiers=3)
    coil = []
    n = 120
    for i in range(n):
        u = i / (n - 1)
        a = math.pi * 0.5 - u * 2 * math.pi * 1.15
        r = 4.6 - 1.4 * u
        coil.append((r * math.cos(a), y0 + 0.9 + 2.2 * u, CZ - 0.5 + r * math.sin(a)))
    e = coil[-1]
    neck = _bez(e, (e[0] * 0.4, y0 + 5.5, CZ - 1.0), (0, y0 + 7.0, CZ - 0.5), (0, y0 + 7.2, CZ + 1.0), 40)
    _tube(b, coil + neck[1:], lambda u: 0.8 + 0.6 * min(1, u * 4), plume_every=3.2, plume_len=1.8)
    hy = y0 + 7.4
    _collar(b, 0, hy, CZ + 0.5, 2.6, 6.2, n=14, lean=1.5, skip_bottom=y0 - 0.5)
    _qhead(b, 0, hy, CZ + 3.4, w=2.3, h=1.9, l=3.2)
    _tailfan(b, coil[0], L=2.6, n=4)
    for (x, z) in ((-6, CZ + 6), (6, CZ + 6)):
        _spear_post(b, x, z, 0, 2)
    return b


def q_rising(seed=1532):
    """Q2 솟는 깃털뱀: 둥근 받침에 낮은 똬리 → 몸이 S자로 높이 솟아 남쪽으로 고개를 숙임. 등을 따라 깃 다발, 머리에 뒤로 흐르는 긴 깃 볏, 꼬리 끝 깃 부채."""
    b = Build('바람 깃털뱀 석상 Q2 — 솟는 깃털뱀', seed)
    y0 = _roundbase(b, r=6.6, tiers=2)
    coil = []
    n = 100
    for i in range(n):
        u = i / (n - 1)
        a = -math.pi * 0.5 + u * 2 * math.pi * 1.25
        r = 4.6 - 1.0 * u
        coil.append((r * math.cos(a), y0 + 0.4 + 1.4 * u, CZ + r * math.sin(a)))
    e = coil[-1]
    s1 = _bez(e, (e[0] - 2.5, y0 + 5.0, e[2] - 2.0), (2.5, y0 + 9.0, CZ - 3.5), (1.0, y0 + 12.0, CZ - 1.5), 60)
    s2 = _bez(s1[-1], (-0.5, y0 + 14.5, CZ + 0.0), (0, y0 + 15.5, CZ + 1.5), (0, y0 + 14.8, CZ + 3.0), 40)
    _tube(b, coil + s1[1:] + s2[1:], lambda u: 0.75 + 0.55 * min(1, u * 3) if u < 0.93 else 1.3 - (u - 0.93) * 3, plume_every=2.6, plume_len=2.4)
    _qhead(b, 0, y0 + 14.6, CZ + 5.2, w=1.9, h=1.5, l=2.8, crest=6)
    _tailfan(b, coil[0], L=3.0, n=5)
    return b


def q_pillar(seed=1533):
    """Q3 기둥 감은 깃털뱀: 계단식 받침 가운데 흰 띠 돌기둥, 깃털뱀이 두 바퀴 감아 올라 기둥머리 위에서 남쪽을 봄. 목에 작은 깃 목도리."""
    b = Build('바람 깃털뱀 석상 Q3 — 기둥 감은 깃털뱀', seed)
    y0 = _mesobase(b, half=6, tiers=2)
    H = 13
    for y in range(y0, y0 + H):
        for x in range(-2, 3):
            for z in range(CZ - 2, CZ + 3):
                if math.hypot(x, z - CZ) <= 1.9:
                    b.set(x, y, z, 'calcite' if (y - y0) % 4 == 3 else ('polished_andesite' if (x + z + y) % 3 else 'smooth_stone'))
    for x in range(-3, 4):                                              # 기둥머리
        for z in range(CZ - 3, CZ + 4):
            if math.hypot(x, z - CZ) <= 3.0:
                b.set(x, y0 + H, z, 'calcite' if math.hypot(x, z - CZ) > 2.2 else 'smooth_stone')
    sp = []
    n = 170
    for i in range(n):
        u = i / (n - 1)
        a = math.pi * 0.5 + u * 2 * math.pi * 2.0
        sp.append((3.0 * math.cos(a), y0 + 0.9 + (H - 2.5) * u, CZ + 3.0 * math.sin(a)))
    e = sp[-1]
    neck = _bez(e, (e[0], e[1] + 2.0, e[2]), (0, y0 + H + 3.0, CZ - 0.5), (0, y0 + H + 3.4, CZ + 1.0), 40)
    _tube(b, sp + neck[1:], lambda u: 0.7 + 0.45 * min(1, u * 4), plume_every=3.0, plume_len=1.6)
    hy = y0 + H + 3.6
    _collar(b, 0, hy, CZ + 0.6, 2.0, 4.4, n=11, lean=1.0, skip_bottom=y0 + H + 0.5)
    _qhead(b, 0, hy, CZ + 3.2, w=1.9, h=1.6, l=2.8)
    _tailfan(b, sp[0], L=2.4, n=4)
    return b


# ---------------------------------------------------------------- W 바람 상징 3종
def _spiral_cells(R, turns=1.75, r0=0.8):
    """평면 소용돌이(아르키메데스 r = r0 + k·θ)를 곡선 따라 찍은 (u, v) 칸 집합. u 가로, v 세로. 안쪽 끝은 작은 눈(가운데 칸)."""
    out = set()
    k = (R - r0) / (2 * math.pi * turns)
    n = 2000
    for i in range(n + 1):
        th = 2 * math.pi * turns * i / n
        r = r0 + k * th
        out.add((int(round(r * math.cos(th + math.pi / 2))), int(round(r * math.sin(th + math.pi / 2)))))
    out.add((0, 0))
    return out


def w_spiral_stele(seed=1541):
    """W1 바람 소용돌이 비석(에에카틀): 계단식 받침 위 둥근 머리 비석, 앞·뒤 면에 흰 돌 소용돌이가 한 칸 도드라짐, 머리 위 작은 소용돌이 두 개."""
    b = Build('바람 상징 석상 W1 — 소용돌이 비석', seed)
    y0 = _mesobase(b, half=6, tiers=2)
    W, H = 5, 14
    for x in range(-W, W + 1):
        for y in range(y0, y0 + H + 1):
            top = y0 + H - W + math.sqrt(max(0, W * W - x * x))
            if y > top:
                continue
            for z in range(CZ - 1, CZ + 2):
                edge = abs(x) == W or y + 1 > top
                b.set(x, y, z, 'calcite' if edge else ('green_terracotta' if z != CZ else 'polished_andesite'))
    cy = y0 + H - W + 0.5
    for (u, v) in _spiral_cells(4.6, 1.6):
        for z, sgn in ((CZ + 2, 1), (CZ - 2, -1)):
            b.set(u * sgn, int(cy) + v, z, 'calcite' if math.hypot(u, v) > 1.2 else 'oxidized_copper')
    for s in (-1, 1):                                                   # 비석 옆 바람 깃
        for k in range(4):
            _feather(b, (s * (W + 0.5), y0 + 2 + k * 2.5, CZ), (s * 1.0, 0.45, 0), 2.2, 0)
    for (x, z) in ((-6, CZ + 5), (6, CZ + 5)):
        _spear_post(b, x, z, 0, 2)
    return b


def w_wind_jewel(seed=1542):
    """W2 바람 보석(에에카틀 소라 단면): 남쪽을 보는 세운 원판. 흰 테 고리 안에 다섯 갈래 굽은 갈고리가 바람개비처럼 돌고 가운데 청록 원. 두 돌 받침다리."""
    b = Build('바람 상징 석상 W2 — 바람 보석 원판', seed)
    y0 = _mesobase(b, half=6, tiers=2)
    R = 7.0
    cy = y0 + R + 1.5
    for x in range(-8, 9):
        for y in range(y0, int(cy + R) + 2):
            r = math.hypot(x, y - cy)
            if r > R + 0.4:
                continue
            a = math.atan2(y - cy, x)
            # 다섯 갈고리: 각도가 반지름 따라 휘어 감김
            hook = ((a - 0.55 * (r - 2.2)) * 5 / (2 * math.pi)) % 1.0
            if r > R - 0.9:
                m = 'calcite'
            elif r < 1.9:
                m = 'oxidized_copper'
            elif r < 2.6:
                m = 'calcite'
            elif hook < 0.26:
                m = 'calcite'
            elif hook < 0.40:
                m = 'lime_terracotta'
            else:
                m = 'green_terracotta'
            for z in (CZ, CZ - 1):
                b.set(x, y, z, m if z == CZ or r > R - 0.9 else 'polished_andesite')
    for s in (-1, 1):                                                   # 받침다리(원판 아래 양쪽)
        for y in range(y0, int(cy - R * 0.6) + 1):
            for x in (s * 3, s * 4):
                for z in (CZ, CZ - 1):
                    b.set(x, y, z, 'polished_andesite' if y % 3 else 'calcite')
    for x in range(-5, 6):
        for z in (CZ + 1, CZ - 2):
            b.set(x, y0, z, 'calcite')
    for (x, z) in ((-6, CZ + 5), (6, CZ + 5)):
        _spear_post(b, x, z, 0, 2)
    return b


def w_whirlwind(seed=1543):
    """W3 회오리 기둥: 둥근 받침에서 위로 갈수록 넓어지는 깔때기. 흰 돌·연두·청록 세 띠가 비틀려 감아 오르고, 띠 사이는 비어 바람이 지나가는 듯."""
    b = Build('바람 상징 석상 W3 — 회오리 기둥', seed)
    y0 = _roundbase(b, r=6.0, tiers=2)
    H = 16
    for y in range(y0, y0 + H):
        u = (y - y0) / (H - 1)
        rr = 1.4 + 5.2 * u ** 1.4
        for x in range(-8, 9):
            for z in range(CZ - 8, CZ + 9):
                d = math.hypot(x, z - CZ)
                if d > rr + 0.5:
                    continue
                inner = d < rr - 1.4
                if inner and y > y0 + 2:
                    continue
                a = math.atan2(z - CZ, x)
                band = ((a + 0.55 * (y - y0)) * 3 / (2 * math.pi)) % 1.0
                if band < 0.30:
                    m = 'calcite'
                elif band < 0.42:
                    m = 'lime_terracotta'
                elif band < 0.55 or y <= y0 + 3:
                    m = 'oxidized_copper' if band < 0.55 else 'polished_andesite'
                else:
                    continue                                            # 띠 사이 틈
                b.set(x, y, z, m)
    for (x, z) in ((-5, CZ + 4), (5, CZ + 4)):
        _spear_post(b, x, z, 0, 2)
    return b


SAMPLES = [
    ('maya_symbol_q1', '깃털뱀 Q1 — 깃 목도리 머리(계단 받침, 한 바퀴 휘감은 몸)', q_collar_head),
    ('maya_symbol_q2', '깃털뱀 Q2 — 솟는 깃털뱀(S자 몸, 등 깃·깃 볏·꼬리 깃)', q_rising),
    ('maya_symbol_q3', '깃털뱀 Q3 — 기둥 감은 깃털뱀(목 깃 목도리)', q_pillar),
    ('maya_symbol_w1', '바람 상징 W1 — 소용돌이 비석', w_spiral_stele),
    ('maya_symbol_w2', '바람 상징 W2 — 바람 보석 원판(소라 단면 갈고리)', w_wind_jewel),
    ('maya_symbol_w3', '바람 상징 W3 — 회오리 기둥', w_whirlwind),
]
