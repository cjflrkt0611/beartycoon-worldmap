"""12-7 새 건물 4채(생성기 원본은 안 고침 — 12-3 gen.py 와 10-1_아즈텍.py 부품을 읽어 씀).

  az_alchemy      → schem/bt_az_alchemy.schem           (12-3 시안 그대로, 이름 "약초 치료사 집 — 연금술")
  az_shop_obs     → schem/bt_az_shop_obsidian.schem     (12-3 시안 그대로, 이름 "흑요석 공예 가게 — 상점")
  aka_h5_beacon   → schem/bt_aka_h5_beacon.schem        (12-3 시안 + 계단 안쪽 난간 + 층마다 맞춘 창)
  vol_stack2      → schem/bt_vol_stack_시안2.schem      (다시 시안: 둥근 굴뚝 + 무너짐·화산재 + 가마 방)
python -I -X utf8 gen7.py   (만들기 → 규칙 → 설계도 저장 → 이름·속성 검사·왕복)
"""
import sys
sys.dont_write_bytecode = True
import os, json, pickle, random  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib7 import *  # noqa
import gen as G  # noqa  (12-3)
az = G.az
from kit2 import Build, st, stairs, slab, door  # noqa
from kit import Mat, ground_ash  # noqa
import volcano2 as V2  # noqa
import entrycheck as E  # noqa

SNAP = os.path.join(HERE, 'snap')
os.makedirs(SNAP, exist_ok=True); os.makedirs(OUT7, exist_ok=True)
G._sl.COL.update({'gravel': (128, 122, 118), 'light_gray_concrete_powder': (170, 170, 166), 'magma_block': (190, 80, 30),
                  'stone_brick_slab': (130, 128, 126), 'cobbled_deepslate_slab': (78, 78, 82), 'blast_furnace': (90, 90, 96)})


def pane_state(B, p, name):
    x, y, z = p
    con = {d: bool(B.get((x + dx, y, z + dz))) and E._full_face(B.get((x + dx, y, z + dz)), E.OPP[d]) for d, (dx, dz) in E.D4.items()}
    return st(name, waterlogged=False, **con)


# ---------------------------------------------------------------- 아칼라 봉화 등대 망루(난간 + 창 맞춤)
def aka_beacon2():
    b = G.aka_beacon()
    DZ = -11
    P = G.IH.AKA
    fence = f"{P['wood']}_fence"
    dummy = Build('d', 1)
    _, path = G.spiral(dummy, 2, 3, 21, P['wood'], P['plank'])
    sg = lambda v: (v > 0) - (v < 0)
    for (x, z, s, kind) in path:                                              # 계단 안쪽(우물 쪽) 난간
        if s == 3 and kind == 'land':
            continue
        ix = x - sg(x) if abs(x) == 2 else x
        iz = z - sg(z) if abs(z) == 2 else z
        if (ix, iz) == (0, 0):
            continue
        p = (ix, s, iz + DZ)
        if p not in b.b:
            b.set(*p, fence)
    for (x, z) in ((0, -1), (1, -1), (2, -1), (3, -2), (0, -3), (1, -3), (2, -3)):   # 꼭대기 마루 구멍 둘레 난간
        if (x, 21, z + DZ) not in b.b:
            b.set(x, 21, z + DZ, fence)
    b.connect()
    return b


def aka_windows(b):
    """규칙이 낸 탑 몸체 창을 걷고 네 면 가운데에 같은 높이로(3단, 남쪽 맨 아래는 문). 반환 (걷은 칸, 낸 칸)."""
    P = G.IH.AKA
    LOGX, LOGZ = st(P['log'], axis='x'), st(P['log'], axis='z')
    DZ = -11
    removed = 0
    for (x, y, z), s in list(b.b.items()):
        zz = z - DZ
        if 3 <= y <= 19 and abs(x) <= 3 and abs(zz) <= 3 and (abs(x) == 3 or abs(zz) == 3) and 'glass' in s:
            b.b[(x, y, z)] = LOGX if abs(zz) == 3 else LOGZ
            removed += 1
    for (x, y, z), s in list(b.b.items()):                                    # 걷은 창에 달렸던 덧문
        if '_trapdoor' in s and 3 <= y <= 19 and max(abs(x), abs(z - DZ)) == 4:
            del b.b[(x, y, z)]
    cells = []
    for (y0, faces) in ((5, 'ENW'), (11, 'ENWS'), (17, 'ENWS')):
        for f in faces:
            x, z = {'E': (3, 0), 'W': (-3, 0), 'N': (0, -3), 'S': (0, 3)}[f]
            for y in (y0, y0 + 1):
                b.b[(x, y, z + DZ)] = 'glass_pane'
                cells.append((x, y, z + DZ))
    for p in cells:
        b.b[p] = pane_state(b.b, p, 'glass_pane')
    return removed, len(cells)


# ---------------------------------------------------------------- 화산 굴뚝(시안 2)
def vol_stack2(seed=2127):
    """둥근 가마 굴뚝. 위로 갈수록 가늘어지는 5단(지름 13→11→9→7→5), 꼭대기는 그을음과 연기.
    남서쪽 윗몸통이 무너져(y21–27) 그 자리가 전망 턱이 되고, 잔해가 남서 땅에 쌓였다. 꼭대기 테도 북동쪽이 깨져 낮다.
    안쪽 계단은 무너진 턱(발 높이 21)까지만 — 그 위는 속이 좁은 연도(지름 5–9칸)라 계단이 들어가지 않는다.
    양옆은 앞이 트인 가마 방(달개 지붕), 화산재가 턱·땅·잔해에 쌓임."""
    b = Build('화산 마을 굴뚝(시안 2)', seed)
    rng = b.rng
    WALL, WALL2, FOUND, REDM, FLOOR = Mat(b, V2.WALL), Mat(b, V2.WALL2), Mat(b, V2.FOUND), Mat(b, V2.RED), Mat(b, V2.FLOOR)
    CRK = Mat(b, {'cracked_stone_bricks': 5, 'stone_bricks': 1, 'cobbled_deepslate': 2, 'tuff': 1})
    SCOR = Mat(b, {'blackstone': 4, 'cobbled_deepslate': 2, 'cracked_stone_bricks': 1})
    ASH = Mat(b, {'gray_concrete_powder': 3, 'light_gray_concrete_powder': 2, 'tuff': 2, 'gravel': 1})
    RUB = Mat(b, {'cracked_stone_bricks': 4, 'cobbled_deepslate': 3, 'blackstone': 2, 'tuff': 2, 'stone_bricks': 1})

    def R(y):
        return 6.3 if y <= 11 else 5.3 if y <= 20 else 4.3 if y <= 28 else 3.4 if y <= 35 else 2.5
    ind = lambda x, z, r: x * x + z * z <= r * r
    TOP = 40
    # 땅
    for x in range(-14, 15):
        for z in range(-8, 10):
            b.set(x, -2, z, FOUND()); b.set(x, -1, z, FOUND() if rng.random() < 0.5 else 'tuff')
    ground_ash(b, -14, -8, 14, 9, chance=0.55, mats={'tuff': 3, 'gray_concrete_powder': 3, 'light_gray_concrete_powder': 1, 'gravel': 2})
    # 몸통
    for y in range(0, TOP + 1):
        r = R(y)
        for x in range(-7, 8):
            for z in range(-7, 8):
                if not ind(x, z, r):
                    continue
                if y <= 20:
                    hollow = max(abs(x), abs(z)) <= 2
                else:
                    hollow = ind(x, z, r - 1.6)
                if hollow:
                    continue
                edge = not all(ind(x + dx, z + dz, r) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if y <= 1:
                    s = FOUND()
                elif edge and y in (10, 19):
                    s = REDM()
                elif edge and y in (11, 20, 28, 35):
                    s = 'chiseled_tuff'
                elif y >= 33:
                    s = SCOR()
                elif y >= 24:
                    s = SCOR() if rng.random() < (y - 22) / 14 else CRK()
                elif y >= 12:
                    s = CRK() if rng.random() < 0.6 else WALL()
                else:
                    s = WALL() if edge else WALL2()
                b.set(x, y, z, s)
    for (ya, yb) in ((11, 12), (20, 21), (28, 29), (35, 36)):                   # 단 턱 반블록
        for x in range(-7, 8):
            for z in range(-7, 8):
                if ind(x, z, R(ya)) and not ind(x, z, R(yb)) and (x, yb, z) not in b.b:
                    b.set(x, yb, z, slab('polished_tuff', 'bottom'))
    # 안: 바닥·연도·꼭대기 연기
    for x in range(-2, 3):
        for z in range(-2, 3):
            b.set(x, -1, z, FLOOR()); b.set(x, 20, z, 'polished_tuff')
    for y in range(0, 21):
        b.set(0, y, 0, 'polished_basalt[axis=y]')
    b.set(0, 36, 0, 'blackstone'); b.set(0, 37, 0, 'blackstone')
    b.set(0, 38, 0, 'hay_block[axis=y]')
    b.set(0, 39, 0, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    b.set(0, 40, 0, None)
    # 입구
    for z in range(3, 7):
        for y in (0, 1):
            b.set(0, y, z, None)
        b.set(0, 2, z, 'chiseled_tuff')
    door(b, 0, 0, 6, 'south', 'dark_oak')
    # 계단(발 높이 0 → 21, 남서 모서리에서 끝)
    end, path = G.spiral(b, 2, 0, 21, 'polished_blackstone', lambda: 'polished_tuff')
    for (x, z, s, kind) in path:
        if s < 21 and s + 2 >= 20:
            b.set(x, 20, z, None)
    sg = lambda v: (v > 0) - (v < 0)
    for (x, z, s, kind) in path:                                              # 안쪽 난간(철창)
        if s == 0 and kind == 'land':
            continue
        ix = x - sg(x) if abs(x) == 2 else x
        iz = z - sg(z) if abs(z) == 2 else z
        if (ix, iz) != (0, 0) and (ix, s, iz) not in b.b:
            b.set(ix, s, iz, 'iron_bars')
    # 계단참 틈창
    def edge_at(y, x=None, z=None, sign=1):
        r = R(y); t = 3
        while ind(x if x is not None else sign * (t + 1), z if z is not None else sign * (t + 1), r):
            t += 1
        return t
    for (side, s) in (('N', 6), ('W', 9), ('S', 12), ('E', 15), ('N', 18)):
        y = s + 1
        if side == 'N':
            t1 = edge_at(y, x=-2, sign=-1)
            for t in range(3, t1 + 1):
                b.set(-2, y, -t, 'iron_bars' if t == t1 else None)
        elif side == 'S':
            t1 = edge_at(y, x=2, sign=1)
            for t in range(3, t1 + 1):
                b.set(2, y, t, 'iron_bars' if t == t1 else None)
        elif side == 'W':
            t1 = edge_at(y, z=2, sign=-1)
            for t in range(3, t1 + 1):
                b.set(-t, y, 2, 'iron_bars' if t == t1 else None)
        else:
            t1 = edge_at(y, z=-2, sign=1)
            for t in range(3, t1 + 1):
                b.set(t, y, -2, 'iron_bars' if t == t1 else None)
    for t in range(3, 7):
        b.set(0, 1, -t, 'iron_bars' if t == 6 else None)
    # 무너짐 1: 남서쪽 윗몸통(y21–27) → 전망 턱. 바깥 테에 깨진 그루터기 조금
    for x in range(-6, 0):
        for z in range(1, 7):
            lim = 27 - (0 if (x, z) in ((-1, 1), (-2, 1), (-1, 2)) else rng.randint(0, 2)) + (1 if x <= -3 and z >= 3 else 0)
            for y in range(21, lim + 1):
                b.b.pop((x, y, z), None)
            if ind(x, z, 4.3) and not ind(x, z, 3.3) and rng.random() < 0.45 and (x, z) not in ((-2, 2), (-3, 2), (-2, 3)):
                b.set(x, 21, z, RUB())
    for (x, z) in ((0, 3), (0, 4), (-3, 0), (-4, 0)):                           # 깨진 가장자리 들쭉날쭉
        for y in range(21, 21 + rng.randint(2, 5)):
            if rng.random() < 0.7:
                b.b.pop((x, y, z), None)
    # 무너짐 2: 꼭대기 테 북동쪽이 낮음
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x, z) == (0, 0):
                continue
            cut = 40 - max(0, x - z + rng.randint(0, 1))
            for y in range(max(cut + 1, 38), 41):
                b.b.pop((x, y, z), None)
    # 양옆 가마 방(앞이 트임)
    for sx in (-1, 1):
        K = [(sx * ax, z) for ax in range(4, 13) for z in range(-5, 6) if not ind(ax, z, 6.3)]
        Ks = set(K)
        for (x, z) in K:
            ax = abs(x)
            roof = 4 + (12 - ax) if ax >= 8 else 9
            wall = ax == 12 or abs(z) == 5
            b.set(x, -1, z, FLOOR())
            if wall:
                for y in range(0, roof):
                    b.set(x, y, z, FOUND() if y == 0 else REDM() if (y == 2 and ax == 12) else WALL())
            b.set(x, roof, z, stairs('polished_blackstone', 'east' if sx < 0 else 'west') if ax >= 8 else 'polished_blackstone')
        for ax in (8, 9, 10):                                                 # 앞(남) 아치
            for y in (0, 1, 2):
                b.set(sx * ax, y, 5, None)
        b.set(sx * 8, 2, 5, stairs('stone_brick', 'east' if sx > 0 else 'west', 'top'))
        b.set(sx * 10, 2, 5, stairs('stone_brick', 'west' if sx > 0 else 'east', 'top'))
        # 가마: 굴뚝 몸통에 붙여 용광로 + 마그마 + 불
        b.set(sx * 7, 0, -1, f"blast_furnace[facing={'east' if sx > 0 else 'west'},lit=true]")
        b.set(sx * 7, 0, 1, f"blast_furnace[facing={'east' if sx > 0 else 'west'},lit=true]")
        b.set(sx * 7, -1, 0, 'magma_block'); b.set(sx * 7, 1, -1, WALL()); b.set(sx * 7, 1, 1, WALL())
        b.set(sx * 7, 0, 0, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        b.set(sx * 7, 2, 0, 'chiseled_tuff'); b.set(sx * 7, 2, -1, WALL()); b.set(sx * 7, 2, 1, WALL())
    b.set(-11, 0, -4, 'water_cauldron[level=3]'); b.set(-11, 0, -2, 'anvil[facing=north]'); b.set(-11, 0, 3, 'smithing_table')
    b.set(11, 0, -4, V2.AMPHORA); b.set(11, 0, -3, V2.AMPHORA_C); b.set(10, 0, -4, 'barrel[facing=up,open=false]')
    b.set(11, 0, -1, 'gray_concrete_powder'); b.set(11, 1, -1, 'gray_concrete_powder'); b.set(11, 0, 0, 'gray_concrete_powder')
    # 잔해 더미(남서 땅) + 서쪽 가마 방 지붕 귀퉁이가 맞아 깨짐
    for x in range(-13, -3):
        for z in range(4, 10):
            d = ((x + 8.5) ** 2 + (z - 7.5) ** 2) ** 0.5
            h = int(max(0, 3.2 - d * 0.75 + rng.random() * 0.9))
            if z <= 5 and -12 <= x:                                           # 가마 방 안쪽으로는 쌓지 않음(앞 벽 밖만)
                h = 0
            for y in range(0, h):
                b.set(x, y, z, RUB())
            if h and rng.random() < 0.5:
                b.set(x, h, z, rng.choice([slab('stone_brick'), slab('cobbled_deepslate'), 'gray_concrete_powder', 'gravel']))
    for (x, z, y) in ((-12, 5, 3), (-12, 5, 4), (-11, 5, 5), (-12, 4, 4), (-11, 5, 4)):
        b.b.pop((x, y, z), None)
    # 화산재: 땅(북·서 벽 밑에 쌓임), 턱, 가마 방 평지붕
    for x in range(-14, 15):
        for z in range(-8, 10):
            if (x, 0, z) in b.b or (x, -1, z) not in b.b:
                continue
            if ind(x, z, 6.4) or (4 <= abs(x) <= 12 and abs(z) <= 5):       # 굴뚝 속·가마 방 안에는 쌓지 않음(통행)
                continue
            near = any((x + dx, 0, z + dz) in b.b and E.nm(b.b[(x + dx, 0, z + dz)]) in G._sl.FULL for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            front = z >= 6 and abs(x) <= 11                                   # 입구·가마 앞은 비워 둠
            if near and not front and rng.random() < 0.55:
                b.set(x, 0, z, ASH())
    for (x, y, z), s in list(b.b.items()):
        if '_slab' in s and y in (12, 29, 36) and rng.random() < 0.3:
            b.set(x, y, z, ASH() if y == 12 else 'gray_concrete_powder')
    for sx in (-1, 1):
        for ax in range(4, 8):
            for z in range(-5, 6):
                if (sx * ax, 9, z) in b.b and (sx * ax, 10, z) not in b.b and rng.random() < 0.35:
                    b.set(sx * ax, 10, z, ASH())
    b.connect()
    b.shift(0, -9)
    return b


DESIGNS = [
    ('az_alchemy', '바람(아즈텍) 시안 약초 치료사 집', G.alchemy2, 'bt_az_alchemy', '약초 치료사 집 — 연금술'),
    ('az_shop_obs', '바람(아즈텍) 시안 흑요석 공예 가게', G.shop_obs2, 'bt_az_shop_obsidian', '흑요석 공예 가게 — 상점'),
    ('aka_h5_beacon', '아칼라 5 봉화 등대 망루', aka_beacon2, 'bt_aka_h5_beacon', '아칼라 5. 봉화 등대 망루'),
    ('vol_stack2', '화산 마을 시안2 굴뚝', vol_stack2, 'bt_vol_stack_시안2', '화산 마을 굴뚝(시안 2)'),
]

if __name__ == '__main__':
    only = set(sys.argv[1:])
    props = os.path.join(G.HERE, '_속성기준.json')
    res = {}
    for key, title, fn, fname, name in DESIGNS:
        if only and key not in only:
            continue
        raw = fn()
        b, rr = az.build(key, title, fn)
        extra = {}
        if key == 'aka_h5_beacon':
            extra['창 맞춤(걷은 칸, 낸 칸)'] = aka_windows(b)
        if key == 'vol_stack2':
            n = 0
            for p, v in list(b.b.items()):                                    # 연도(윗몸통)에 규칙이 낸 창은 되돌림
                if p[1] >= 21 and 'glass' in v:
                    b.b[p] = raw.b.get(p, 'cracked_stone_bricks'); n += 1
            extra['윗몸통 창 되돌림'] = n
            d = diff({k: v for k, v in raw.b.items()}, dict(b.b))
            extra['규칙이 바꾼 칸'] = len(d)
        az.norm(b)
        pickle.dump({'key': key, 'title': title, 'b': dict(b.b), 'rules': rr, 'raw': dict(raw.b)}, open(os.path.join(SNAP, key + '.pkl'), 'wb'))
        bb = Build(name, 1); bb.b = dict(b.b)
        errs = G._sl.validate(list(bb.b.values()), az.JAR, props)
        path = os.path.join(OUT7, fname + '.schem')
        W, H, L, npal = bb.save_schem(path)
        same = G._sl.read_schem(path) == {k: G._sl.bare(v) for k, v in bb.b.items()}
        s = Schem(path)
        names = sorted({G._sl.name_of(v) for v in bb.b.values()})
        banned = [n for n in names if 'birch' in n or 'sign' in n or 'banner' in n]
        res[key] = {'파일': path, '이름': s.name, '기준점': s.off, '크기(X·Y·Z)': [W, H, L], '블록': len(bb.b), '이름속성오류': errs, '왕복': same,
                    '금지블록': banned, '규칙': rr, **extra}
        print(key, [W, H, L], len(bb.b), '이름', s.name, '기준점', s.off, '오류', errs[:4], '왕복', same, '금지', banned, extra,
              {k: v for k, v in rr.items() if v and k in ('굴뚝 걷음', '창·톱니', '통행 보수', '광원 추가', '대칭 창·문')}, flush=True)
    old = json.load(open(os.path.join(HERE, '새건물.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, '새건물.json')) else {}
    old.update(res)
    json.dump(old, open(os.path.join(HERE, '새건물.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
