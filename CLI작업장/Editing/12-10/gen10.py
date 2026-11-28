"""12-10 화산 굴뚝 최종(붕괴 틈을 정면 쪽으로) + 아칼라 봉화 밑 건초. 설계도 폴더·세계에는 넣지 않음.
  schem/bt_vol_v11_stack.schem   (12-7 시안 2 를 바탕으로: 붕괴 = 남~남동 윗몸통, 잔해 = 문 오른쪽 앞, 꼭대기 남동쪽 깨짐)
  schem/bt_aka_h5_beacon.schem   (12-7 보정판에서 봉화 모닥불 밑 조약돌 1칸만 건초로)
python -I -X utf8 gen10.py
"""
import sys
sys.dont_write_bytecode = True
import os, json, pickle  # noqa
H10 = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(H10), "12-7")
sys.path.insert(0, P7)
from lib7 import *  # noqa
import gen7 as G7  # noqa
G = G7.G
az = G.az
from kit2 import Build, st, stairs, slab, door  # noqa
from kit import Mat, ground_ash  # noqa
import volcano2 as V2  # noqa
import entrycheck as E  # noqa
OUT10 = os.path.join(H10, 'schem')
os.makedirs(OUT10, exist_ok=True)


def vol_stack3(seed=2131):
    b = Build('화산 중턱 11. 무너진 굴뚝 탑', seed)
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
    for x in range(-14, 15):
        for z in range(-8, 10):
            b.set(x, -2, z, FOUND()); b.set(x, -1, z, FOUND() if rng.random() < 0.5 else 'tuff')
    ground_ash(b, -14, -8, 14, 9, chance=0.55, mats={'tuff': 3, 'gray_concrete_powder': 3, 'light_gray_concrete_powder': 1, 'gravel': 2})
    for y in range(0, TOP + 1):
        r = R(y)
        for x in range(-7, 8):
            for z in range(-7, 8):
                if not ind(x, z, r):
                    continue
                hollow = max(abs(x), abs(z)) <= 2 if y <= 20 else ind(x, z, r - 1.6)
                if hollow:
                    continue
                edge = not all(ind(x + dx, z + dz, r) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                inner = y >= 21 and any(ind(x + dx, z + dz, r - 1.6) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if y <= 1:
                    s = FOUND()
                elif inner and not edge:
                    s = 'blackstone'                                          # 연도 안쪽은 그을음(틈으로 검게 보임)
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
    for (ya, yb) in ((11, 12), (20, 21), (28, 29), (35, 36)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                if ind(x, z, R(ya)) and not ind(x, z, R(yb)) and (x, yb, z) not in b.b:
                    b.set(x, yb, z, slab('polished_tuff', 'bottom'))
    for x in range(-2, 3):
        for z in range(-2, 3):
            b.set(x, -1, z, FLOOR()); b.set(x, 20, z, 'polished_tuff')
    for y in range(0, 21):
        b.set(0, y, 0, 'polished_basalt[axis=y]')
    b.set(0, 36, 0, 'blackstone'); b.set(0, 37, 0, 'blackstone')
    b.set(0, 38, 0, 'hay_block[axis=y]')                                      # 신호 연기는 모닥불 밑 건초가 있어야 유지됨
    b.set(0, 39, 0, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    b.set(0, 40, 0, None)
    for z in range(3, 7):
        for y in (0, 1):
            b.set(0, y, z, None)
        b.set(0, 2, z, 'chiseled_tuff')
    door(b, 0, 0, 6, 'south', 'dark_oak')
    end, path = G.spiral(b, 2, 0, 21, 'polished_blackstone', lambda: 'polished_tuff')
    for (x, z, s, kind) in path:
        if s < 21 and s + 2 >= 20:
            b.set(x, 20, z, None)
    sg = lambda v: (v > 0) - (v < 0)
    for (x, z, s, kind) in path:
        if s == 0 and kind == 'land':
            continue
        ix = x - sg(x) if abs(x) == 2 else x
        iz = z - sg(z) if abs(z) == 2 else z
        if (ix, iz) != (0, 0) and (ix, s, iz) not in b.b:
            b.set(ix, s, iz, 'iron_bars')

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
    # ---- 무너짐 1: 정면(남)~남동 윗몸통. 가운데가 가장 높이 뜯기고(y21–30) 양옆으로 낮아짐 → 정면에서 V자 틈으로 보임
    for x in range(-2, 7):
        for z in range(1, 7):
            if not ind(x, z, 4.3):
                continue
            peak = 30 - abs(x - 2) * 2 - (2 if z <= 2 and x <= 0 else 0) + rng.randint(-1, 1)
            for y in range(21, max(21, peak) + 1):
                b.b.pop((x, y, z), None)
            if not ind(x, z, 3.3) and rng.random() < 0.4 and x >= 3:
                b.set(x, 21, z, RUB())                                        # 깨진 그루터기(동쪽 가장자리만, 턱으로 나가는 길은 비움)
    for y in (21, 22):                                                        # 계단 끝(남서 모서리) 머리 위 비움 → 턱으로 나감
        b.b.pop((-2, y, 2), None); b.b.pop((-2, y, 1), None); b.b.pop((-1, y, 2), None)
    # ---- 무너짐 2: 꼭대기 테 남동쪽이 깨져 낮음(정면에서 윤곽이 비뚤게)
    for x in range(-3, 4):
        for z in range(-3, 4):
            if (x, z) == (0, 0):
                continue
            cut = 40 - max(0, (x + z) * 2 + rng.randint(0, 1))
            for y in range(max(cut + 1, 36 if abs(x) <= 1 and abs(z) <= 1 else 33), 41):
                if (x, y, z) in b.b and '_slab' not in b.b[(x, y, z)]:
                    b.b.pop((x, y, z), None)
    # ---- 양옆 가마 방
    for sx in (-1, 1):
        K = [(sx * ax, z) for ax in range(4, 13) for z in range(-5, 6) if not ind(ax, z, 6.3)]
        for (x, z) in K:
            ax = abs(x)
            roof = 4 + (12 - ax) if ax >= 8 else 9
            wall = ax == 12 or abs(z) == 5
            b.set(x, -1, z, FLOOR())
            if wall:
                for y in range(0, roof):
                    b.set(x, y, z, FOUND() if y == 0 else REDM() if (y == 2 and ax == 12) else WALL())
            b.set(x, roof, z, stairs('polished_blackstone', 'east' if sx < 0 else 'west') if ax >= 8 else 'polished_blackstone')
        for ax in (8, 9, 10):
            for y in (0, 1, 2):
                b.set(sx * ax, y, 5, None)
        b.set(sx * 8, 2, 5, stairs('stone_brick', 'east' if sx > 0 else 'west', 'top'))
        b.set(sx * 10, 2, 5, stairs('stone_brick', 'west' if sx > 0 else 'east', 'top'))
        b.set(sx * 7, 0, -1, f"blast_furnace[facing={'east' if sx > 0 else 'west'},lit=true]")
        b.set(sx * 7, 0, 1, f"blast_furnace[facing={'east' if sx > 0 else 'west'},lit=true]")
        b.set(sx * 7, -1, 0, 'magma_block'); b.set(sx * 7, 1, -1, WALL()); b.set(sx * 7, 1, 1, WALL())
        b.set(sx * 7, 0, 0, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        b.set(sx * 7, 2, 0, 'chiseled_tuff'); b.set(sx * 7, 2, -1, WALL()); b.set(sx * 7, 2, 1, WALL())
    b.set(-11, 0, -4, 'water_cauldron[level=3]'); b.set(-11, 0, -2, 'anvil[facing=north]'); b.set(-11, 0, 3, 'smithing_table')
    b.set(11, 0, -4, V2.AMPHORA); b.set(11, 0, -3, V2.AMPHORA_C); b.set(10, 0, -4, 'barrel[facing=up,open=false]')
    b.set(11, 0, -1, 'gray_concrete_powder'); b.set(11, 1, -1, 'gray_concrete_powder'); b.set(11, 0, 0, 'gray_concrete_powder')
    # ---- 잔해: 문 오른쪽 앞(문 앞 x-1..1 과 가마 아치 앞 x8..10 은 비움) + 동쪽 가마 방 지붕 위에 떨어진 덩이, 지붕 앞 귀퉁이 깨짐
    keep = lambda x, z: (abs(x) <= 1 and z >= 6) or (8 <= abs(x) <= 10 and z >= 5)
    for x in range(2, 8):
        for z in range(6, 10):
            if keep(x, z) or (x, 0, z) in b.b:
                continue
            d = ((x - 4.5) ** 2 + (z - 7.6) ** 2) ** 0.5
            h = int(max(0, 3.4 - d * 0.9 + rng.random() * 0.9))
            for y in range(0, h):
                b.set(x, y, z, RUB())
            if h and rng.random() < 0.5:
                b.set(x, h, z, rng.choice([slab('stone_brick'), slab('cobbled_deepslate'), 'gray_concrete_powder', 'gravel']))
    for (x, z) in ((12, 7), (13, 7), (12, 8), (-3, 8), (-4, 7)):
        if not keep(x, z):
            b.set(x, 0, z, RUB())
    for (x, z, h) in ((5, 3, 2), (6, 2, 1), (4, 4, 1), (6, 4, 1)):
        if (x, 9, z) in b.b:
            for y in range(10, 10 + h):
                b.set(x, y, z, RUB())
    for (x, y, z) in ((12, 3, 5), (12, 4, 5), (11, 5, 5), (12, 4, 4), (11, 4, 5)):
        b.b.pop((x, y, z), None)
    # ---- 화산재
    for x in range(-14, 15):
        for z in range(-8, 10):
            if (x, 0, z) in b.b or (x, -1, z) not in b.b:
                continue
            if ind(x, z, 6.4) or (4 <= abs(x) <= 12 and abs(z) <= 5) or keep(x, z):
                continue
            near = any((x + dx, 0, z + dz) in b.b and E.nm(b.b[(x + dx, 0, z + dz)]) in G._sl.FULL for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near and not (z >= 6 and abs(x) <= 11) and rng.random() < 0.55:
                b.set(x, 0, z, ASH())
    for (x, y, z), s in list(b.b.items()):
        if '_slab' in s and y in (12, 21, 29, 36) and (x, y - 1, z) not in b.b:
            b.b.pop((x, y, z), None)                                          # 무너진 자리 위에 뜬 턱 반블록은 걷음
        elif '_slab' in s and y in (12, 29, 36) and rng.random() < 0.3:
            b.set(x, y, z, ASH() if y == 12 else 'gray_concrete_powder')
    for sx in (-1, 1):
        for ax in range(4, 8):
            for z in range(-5, 6):
                if (sx * ax, 9, z) in b.b and (sx * ax, 10, z) not in b.b and rng.random() < 0.35:
                    b.set(sx * ax, 10, z, ASH())
    b.connect()
    b.shift(0, -9)
    return b


if __name__ == '__main__':
    res = {}
    key, title, name = 'vol_v11_stack', '화산 중턱 11 무너진 굴뚝 탑', '화산 중턱 11. 무너진 굴뚝 탑'
    raw = vol_stack3()
    b, rr = az.build(key, title, vol_stack3)
    n = 0
    for p, v in list(b.b.items()):
        if p[1] >= 21 and 'glass' in v:
            if p in raw.b:
                b.b[p] = raw.b[p]
            else:
                del b.b[p]
            n += 1
    az.norm(b)
    d = diff(dict(raw.b), dict(b.b))
    pickle.dump({'b': dict(b.b), 'raw': dict(raw.b), 'rules': rr}, open(os.path.join(H10, 'vol_v11_stack.pkl'), 'wb'))
    bb = Build(name, 1); bb.b = dict(b.b)
    errs = G._sl.validate(list(bb.b.values()), az.JAR, os.path.join(G.HERE, '_속성기준.json'))
    path = os.path.join(OUT10, 'bt_vol_v11_stack.schem')
    W, H, L, npal = bb.save_schem(path)
    s = Schem(path)
    print('vol', [W, H, L], len(bb.b), '이름', s.name, '기준점', s.off, '이름·속성 오류', errs, '왕복', G._sl.read_schem(path) == {k: G._sl.bare(v) for k, v in bb.b.items()},
          '윗몸통 창 되돌림', n, '규칙이 바꾼 칸', len(d), [(p, a, c) for p, a, c in d][:30])
    res['vol'] = {'규칙이 바꾼 칸': [[list(p), a, c] for p, a, c in d], '규칙': rr}
    # 아칼라 봉화: 모닥불 밑 1칸만 건초로
    S = Schem(os.path.join(P7, 'schem', 'bt_aka_h5_beacon.schem'))
    A = S.blocks()
    fires = [p for p, v in A.items() if E.nm(v) == 'campfire' and 'signal_fire=true' in v]
    assert len(fires) == 1
    fx, fy, fz = fires[0]
    below = A[(fx, fy - 1, fz)]
    S.set(fx, fy - 1, fz, 'hay_block[axis=y]')
    out = os.path.join(OUT10, 'bt_aka_h5_beacon.schem')
    S.save(out)
    B2 = Schem(out).blocks()
    dd = diff(A, B2)
    FLAM = ('planks', '_log', '_wood', 'fence', 'bamboo', 'hay', 'wool', 'leaves', 'cobweb', 'slab', 'stairs', 'kelp')
    near = {(dx, dy, dz): B2.get((fx + dx, fy + dy, fz + dz)) for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2) for dz in (-1, 0, 1) if B2.get((fx + dx, fy + dy, fz + dz))}
    print('aka 모닥불', fires[0], '밑', below, '→ hay_block. 바뀐 칸', len(dd), dd, '\n   불 둘레(±1, 위 2칸) 블록', near)
    res['aka'] = {'모닥불': list(fires[0]), '바뀐 칸': [[list(p), a, c] for p, a, c in dd], '불 둘레 블록': {str(k): v for k, v in near.items()}}
    json.dump(res, open(os.path.join(H10, '만들기.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
