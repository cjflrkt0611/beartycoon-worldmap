"""사막마을 3차: 2차 건물 15종에 '흙벽 외장 다듬기'를 덧씌운다(캠프 5종은 그대로).

참고 자료에서 가져온 규칙(review/claude/07-4_참고자료/참고자료_학습노트.md):
- 벽 그라데이션: 아래(빗물·모래 튐)는 어둡고 거친 사암, 위로 갈수록 매끄러운 사암. 점 찍듯 흩지 않고 덩어리로.
- 깊이: 벽 앞으로 나온 요소가 구조적 이유가 있어야 함 → 기단(밑돌 계단), 창턱·창 위 차양돌, 층마다 나온 들보 끝(비가).
- 창: 좁은 창 옆 아카시아 덧문(열린 뚜껑문), 아래 창턱.
- 지붕: 평지붕 위 생활 소품(항아리·말리는 천·물통) 조금.
"""
import desert2 as D
from leakcheck import repair_half_gaps
from kit2 import stairs, slab, name_of, trapdoor, log
from ruins3 import nz
import schemlib as _sl
_sl.COL.update({'acacia_trapdoor': (168, 90, 50), 'sandstone_stairs': (210, 196, 146), 'sandstone_slab': (210, 196, 146),
                'smooth_sandstone_slab': (222, 206, 160), 'smooth_sandstone_stairs': (222, 206, 160)})

WALLM = {'smooth_sandstone', 'sandstone', 'cut_sandstone'}
WIN = {'iron_bars', 'glass_pane'}
DIRS = [(1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')]


def exterior(b):
    """바깥 공기 칸(건물 테두리 바깥에서 막히지 않고 닿는 빈칸)."""
    ks = list(b.b)
    x0 = min(k[0] for k in ks) - 2; x1 = max(k[0] for k in ks) + 2
    z0 = min(k[2] for k in ks) - 2; z1 = max(k[2] for k in ks) + 2
    y0 = -1; y1 = max(k[1] for k in ks) + 2
    seen = set(); st_ = [(x0, y1, z0)]
    while st_:
        c = st_.pop()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1) or c in b.b:
            continue
        seen.add(c)
        st_.extend([(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)])
    return seen


def adobe_pass(b):
    rng = b.rng
    ext = exterior(b)
    face = {}                                    # 벽 칸 → 바깥 방향 목록
    for (x, y, z), s in b.b.items():
        if y < 0 or name_of(s) not in WALLM:
            continue
        ds = [d for d in DIRS if (x + d[0], y, z + d[1]) in ext]
        if ds:
            face[(x, y, z)] = ds
    # 1) 벽 그라데이션(덩어리): 아래 두 줄 거친 사암, 가운데 군데군데 얼룩, 띠(깎은 사암)는 그대로
    for (x, y, z), ds in face.items():
        s = name_of(b.b[(x, y, z)])
        if s == 'cut_sandstone':
            continue
        n = nz(b, x * 1.0 + y * 0.6, z * 1.0 - y * 0.8, 5, 3)
        if y <= 1:
            b.set(x, y, z, 'sandstone' if n > -0.35 else 'smooth_sandstone')
        elif y == 2:
            b.set(x, y, z, 'sandstone' if n > 0.15 else 'smooth_sandstone')
        else:
            b.set(x, y, z, 'sandstone' if n > 0.55 else 'smooth_sandstone')
    # 2) 기단: 벽 밑 바깥 칸에 사암 계단(벽 쪽이 높음), 모서리는 반블록
    plinth = set()
    for (x, y, z), ds in face.items():
        if y != 0:
            continue
        for dx, dz, f in ds:
            c = (x + dx, 0, z + dz)
            if c in ext and (c[0], -1, c[2]) in b.b and c not in plinth:
                opp = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}[f]
                b.set(*c, stairs('sandstone', opp)); plinth.add(c)
    for (x, y, z), ds in face.items():
        if y != 0 or len(ds) < 2:
            continue
        for (ax, az, _), (bx, bz, _) in ((ds[0], ds[1]),):
            c = (x + ax + bx, 0, z + az + bz)
            if ax != bx and c in ext and c not in b.b and (c[0], -1, c[2]) in b.b:
                b.set(*c, slab('sandstone'))
    # 2b) 모서리 버팀벽: 바깥 모서리 두 옆 칸에 아래 2단 사암 + 3단째 계단(흙벽 집의 두꺼운 모서리)
    for (x, y, z), ds in face.items():
        if y != 0 or len(ds) < 2 or ds[0][0] == ds[1][0]:
            continue
        hgt = 0
        while (x, hgt + 1, z) in face and hgt < 8:
            hgt += 1
        if hgt < 4:
            continue
        for dx, dz, f in ds[:2]:
            c = (x + dx, z + dz)
            if any((c[0], y2, c[1]) not in ext for y2 in range(0, 3)):
                continue
            opp = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}[f]
            b.set(c[0], 0, c[1], 'sandstone'); b.set(c[0], 1, c[1], 'sandstone')
            b.set(c[0], 2, c[1], stairs('sandstone', opp))
    # 3) 창: 창턱(아래 위쪽 반블록) + 창 위 차양돌(거꾸로 계단) + 양옆 아카시아 덧문
    wins = {}
    for (x, y, z), s in list(b.b.items()):
        if name_of(s) not in WIN:
            continue
        for dx, dz, f in DIRS:
            o = (x + dx, y, z + dz)
            if o in ext:
                wins.setdefault((x, z, f), []).append(y)
    for (x, z, f), ys in wins.items():
        dx, dz = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[f]
        lo, hi = min(ys), max(ys)
        if lo >= 2 and (x + dx, lo - 1, z + dz) in ext and (x, lo - 1, z) in b.b:
            b.set(x + dx, lo - 1, z + dz, slab('smooth_sandstone', 'top'))
        if (x + dx, hi + 1, z + dz) in ext and (x, hi + 1, z) in b.b:
            opp = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}[f]
            b.set(x + dx, hi + 1, z + dz, stairs('smooth_sandstone', opp, 'top'))
        side = [(dz, dx), (-dz, -dx)] if (x * 5 + z * 3) % 2 == 0 and lo >= 2 else []   # 덧문은 위층 창 절반만
        for sx, sz in side:
            for y in ys:
                c = (x + dx + sx, y, z + dz + sz)
                if c in ext and (x + sx, y, z + sz) in face:
                    b.set(*c, trapdoor('acacia', f, 'bottom', True))
    # 4) 들보 끝(비가): 천장 높이마다 벽 밖으로 한 칸, 세 칸 간격
    for (x, y, z), ds in face.items():
        if y < 2:
            continue
        for dx, dz, f in ds:
            inn = (x - dx, y, z - dz)
            if inn not in b.b or (x - dx, y - 1, z - dz) in b.b:      # 안쪽이 천장(아래가 빈 방)일 때만
                continue
            if (x * 7 + z * 3) % 3:
                continue
            c = (x + dx, y, z + dz)
            if c in ext and (c[0], c[1] - 1, c[2]) not in b.b:
                b.set(*c, log('stripped_acacia_log', 'x' if dx else 'z'))
    # 5) 평지붕 소품: 항아리·물통·널어 둔 천
    roof = [(x, y, z) for (x, y, z), s in b.b.items()
            if name_of(s) == 'smooth_sandstone' and y >= 4 and (x, y + 1, z) in ext and (x, y - 1, z) not in b.b]
    rng.shuffle(roof)
    for (x, y, z) in roof[:max(1, len(roof) // 40)]:
        r = rng.random()
        if r < 0.45:
            b.set(x, y + 1, z, D.POT)
        elif r < 0.7:
            b.set(x, y + 1, z, 'barrel[facing=up,open=false]')
        else:
            b.set(x, y + 1, z, rng.choice(['red_carpet', 'orange_carpet', 'yellow_carpet', 'cyan_carpet']))
    return b


_orig_done = D.done


def _done(b):
    adobe_pass(b)
    repair_half_gaps(b)                                 # 11/19 반블록 틈 자동 보수
    return _orig_done(b)


def _wrap(fn):
    def g(*a, **k):
        D.done = _done
        try:
            return fn(*a, **k)
        finally:
            D.done = _orig_done
    return g


DESIGNS = [(n.replace('des_d', 'des3_d'), t + ' (3차 외장)', _wrap(f)) for (n, t, f) in D.DESIGNS if n.startswith('des_d')]
