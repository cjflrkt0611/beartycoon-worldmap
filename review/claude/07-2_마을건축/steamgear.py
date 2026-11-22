"""스팀 묶음 톱니바퀴 배치(09-1). gear.py 의 바퀴를 건물마다 자동으로 붙인다(창 다시 내기 전에: 창이 톱니 뒤로 나지 않게).

- 발전소·주조 공방·증기 대장간: 벽에 드러난 큰 기어열(큰 바퀴 지름 15↑ + 작은 바퀴 2개) + 다른 면 플라이휠(철, 지름 13)
- 시계탑: 시계판 테를 톱니 테로, 판 아래 드러난 작은 기어
- 부유 기지: 지휘탑 몸체 둘레 눕힌 큰 톱니 고리 + 높은 벽 축 기어 3
- 그 밖(집·상점·창고 등): 입구 면 박공·벽에 자리가 있으면 작은 톱니(지름 7–9), 없으면 정문 위 반원 톱니만, 그것도 안 되면 없음
  (11/22 사용자: 모든 건물에 넣을 필요 없음)
"""
import random
from collections import Counter
from gear import (FACE_D, COPPER, IRON, gear_cells, draw, train, toothed_ring, wall_spots, _P)
import schemlib as _sl

BIG = ('p1_powerplant', 'p8_foundry', 'p12_smithy')
_sl.COL.update({'gold_block': (240, 200, 60), 'iron_block': (214, 214, 214), 'waxed_cut_copper': (196, 108, 76),
                'waxed_exposed_cut_copper': (160, 120, 100), 'waxed_weathered_cut_copper': (100, 150, 110),
                'waxed_oxidized_cut_copper': (80, 160, 140), 'waxed_copper_block': (196, 108, 76),
                'waxed_exposed_copper_block': (160, 120, 100), 'waxed_weathered_copper_block': (100, 150, 110),
                'waxed_oxidized_copper_block': (80, 160, 140), 'polished_blackstone_bricks': (48, 42, 54)})


def is_steam(key):
    return key.startswith('sp3_') or key.startswith('sp_p11')


def _front_face(b):
    from windowplan import _closed, _outside
    B = b.b
    out = _outside(B, _closed(B))
    c = Counter()
    doors = [(x, y, z) for (x, y, z), s in B.items() if s and s.split('[')[0].endswith('_door') and 'half=lower' in s]
    for (x, y, z) in doors:
        for f, (dx, dz) in FACE_D.items():
            if (x + dx, y, z + dz) in out:
                c[(f, y)] += 1
    if not c:
        return None, doors
    (f, y), _ = min(c.items(), key=lambda kv: kv[0][1])
    return f, doors


def _pick(spots, face=None, high=True):
    if not spots:
        return None
    if face:
        fs = [s for s in spots if s[1] == face]
        if fs:
            spots = fs
    return max(spots, key=lambda s: ((s[0] if high else -s[0]) - 0.6 * s[4]))


def decorate(b, key, title=''):
    """반환: [(종류, 지름, 면, 중심)]."""
    rng = random.Random(sum(map(ord, key)))
    done = []
    front, doors = _front_face(b)
    stage = rng.choice([0, 1, 2])
    if any(k in key for k in BIG):
        for r in (9, 8, 7):
            pick = _pick(wall_spots(b, r + 5), None) or _pick(wall_spots(b, r + 1), None)
            if not pick:
                continue
            _, f, c, plane, _ = pick
            dx, dz = FACE_D[f]
            tr = train(b, c, plane, [r, max(3, r // 2), 3], [COPPER(stage), IRON, COPPER(min(3, stage + 1))],
                       angle0=-0.5, axle_back=(-1 if (dx + dz) > 0 else 1, 1))
            done += [('기어열', 2 * rr + 3, f, cc) for (cc, rr) in tr]
            avoid = [cc for cc, _ in tr]
            sp3 = [s for s in wall_spots(b, 6, avoid=avoid) if s[1] != f] or wall_spots(b, 6, avoid=avoid) or wall_spots(b, 5, avoid=avoid)
            p3 = _pick(sp3, None)
            if p3:
                _, f3, c3, pl3, _ = p3
                draw(b, c3, 5, pl3, IRON, spokes=6)
                done.append(('플라이휠', 13, f3, c3))
            break
        if not done:
            st_ = stand_gear(b, [7, 4, 3], [COPPER(stage), IRON, COPPER(min(3, stage + 1))], prefer=front)
            done += [('세운 기어열', 2 * rr + 3, f, cc) for (cc, rr, f) in st_]
        if not any(t == '플라이휠' for t, *_ in done):
            used = done[0][2] if done else None
            fw = stand_gear(b, [5], [dict(IRON)], avoid_face=used)
            done += [('플라이휠', 13, f, cc) for (cc, rr, f) in fw]
    elif 'p7_clock' in key:
        cent = []
        for (x, y, z), s in b.b.items():
            if s != 'polished_blackstone' or y < 18:
                continue
            for plane in ('x', 'z'):
                W_ = 'white_terracotta'
                if b.b.get((x, y - 1, z)) == W_ and b.b.get((x, y - 2, z)) == W_ and b.b.get(_P(plane, (x, y, z), -1, 0)) == W_:
                    cent.append(((x, y, z), plane))
        for (c, plane) in cent:
            toothed_ring(b, c, 4, plane, 'waxed_cut_copper', teeth=12)
            done.append(('톱니 시계 테', 11, plane, c))
        for f in ('south', 'north', 'east', 'west'):
            sp = [s for s in wall_spots(b, 3) if 7 < s[0] < 18 and s[1] == f]
            p = _pick(sp, None)
            if p:
                _, f_, c_, pl, _ = p
                draw(b, c_, 3, pl, COPPER(1))
                done.append(('작은 기어', 9, f_, c_))
    elif key.startswith('sp_p11_base'):
        cols = {}
        for (x, y, z) in b.b:
            if y > cols.get((x, z), -99):
                cols[(x, z)] = y
        (tx, tz), ty = max(cols.items(), key=lambda kv: kv[1])
        ym = int(ty * 0.55)
        sec = [(x, z) for (x, y, z) in b.b if y == ym and abs(x - tx) <= 20 and abs(z - tz) <= 20]
        if sec:
            rr = max(max(abs(x - tx), abs(z - tz)) for (x, z) in sec) + 2
            rr = min(16, max(6, rr))
            for (a, c), part in gear_cells(rr, spokes=1).items():
                if part in ('rim', 'tooth', 'edge') and (tx + a, ym, tz + c) not in b.b:
                    b.b[(tx + a, ym, tz + c)] = COPPER(1)[part]
            done.append(('몸체 톱니 고리', 2 * rr + 3, 'y', (tx, ym, tz)))
        used = []
        for s in sorted(wall_spots(b, 3), key=lambda s: -s[0]):
            if len(used) >= 3:
                break
            if any(abs(s[2][0] - u[0]) + abs(s[2][2] - u[2]) < 20 for u in used):
                continue
            _, f, c, pl, _ = s
            draw(b, c, 3, pl, COPPER(2))
            used.append(c)
            done.append(('축 기어', 9, f, c))
    else:
        for r_ in (3, 2):
            sp = wall_spots(b, r_, min_y=4)
            p = _pick(sp, front) if sp else None
            if p:
                _, f, c, pl, _ = p
                draw(b, c, r_, pl, COPPER(stage))
                done.append(('작은 기어', 2 * r_ + 3, f, c))
                break
        # 11/22 사용자 "모든 건축물에 포함될 필요는 없어": 벽에 자연스러운 자리가 없으면 넣지 않음(땅에 따로 세우지 않음),
        # 작은 톱니가 들어간 건물은 문 위 반원 톱니를 겹쳐 넣지 않음
        if not done and doors and front:
            half_gear_over_door(b, doors, front, done)
    return done


def stand_gear(b, sizes, mats_list, prefer=None, avoid_face=None):
    """벽 자리가 없을 때: 건물 옆 땅에 세운 바퀴(아래 톱니가 땅에 닿음) + 벽까지 이은 축(철골 대장간·선거 등 벽이 트인 건물).
    sizes 여러 개면 맞물린 기어열(가로로 이어짐). 반환: [(중심, 반지름, 면)] 또는 []."""
    from entrycheck import passable
    B = b.b
    faces = list(FACE_D)
    if prefer in faces:                                                 # 입구 면은 마지막에
        faces.remove(prefer); faces.append(prefer)
    for f in faces:
        if f == avoid_face:
            continue
        dx, dz = FACE_D[f]
        plane = 'x' if dz else 'z'
        F = {}
        for (x, y, z), st in B.items():
            if y < 0 or st is None or passable(st):
                continue
            u = x if dz else z
            d = x * dx + z * dz
            if (u, y) not in F or d > F[(u, y)][0]:
                F[(u, y)] = (d, st)
        if not F:
            continue
        us = sorted({k[0] for k in F})
        umid = (us[0] + us[-1]) // 2
        r0 = sizes[0]
        D = max(v[0] for (u, y), v in F.items() if abs(u - umid) <= r0 + 2 and y <= 2 * r0 + 3) + 2
        for shift in (0, -4, 4, -8, 8, -12, 12, -16, 16):
            u0 = umid + shift
            cen = (u0, r0 + 1, D * dz) if dz else (D * dx, r0 + 1, u0)
            trial = {}
            from schemlib import Build
            tb = Build('t', 1)
            tb.b = trial
            if len(sizes) > 1:
                tr = train(tb, cen, plane, sizes, mats_list, angle0=-0.15)
            else:
                draw(tb, cen, sizes[0], plane, mats_list[0])
                tr = [(cen, sizes[0])]
            if any(p in B for p in trial) or min(p[1] for p in trial) < 0:
                continue
            bad = False                                                 # 바퀴 뒤 벽에 유리·문·움푹 들어간 입구가 있으면 안 됨
            for (x, y, z) in trial:
                u = x if dz else z
                v = F.get((u, y))
                if v is None:
                    continue
                if 'glass' in v[1] or '_door' in v[1] or (y <= 3 and v[0] < D - 4):
                    bad = True
                    break
            if bad:
                continue
            B.update(trial)
            for (cc, rr) in tr:                                         # 축: 바퀴 가운데에서 벽까지
                x, y, z = cc
                for k in range(1, 6):
                    q = (x - dx * k, y, z - dz * k)
                    if q in B:
                        break
                    B[q] = 'waxed_copper_block' if k == 1 else 'iron_block'
            return [(cc, rr, f) for (cc, rr) in tr]
    return []


def half_gear_over_door(b, doors, front, done):
    """정문 위 벽에 반원 톱니(반지름 2, 위 절반)."""
    dx, dz = FACE_D[front]
    plane = 'x' if dz else 'z'
    low = min(d[1] for d in doors)
    cells = {k: v for k, v in gear_cells(2).items() if k[1] >= 0}
    for (x, y, z) in sorted(doors, key=lambda d: d[1]):
        if y != low:
            continue
        c = (x + dx, y + 2, z + dz)
        ok = True
        for (a, c2) in cells:
            p = _P(plane, c, a, c2)
            w = (p[0] - dx, p[1], p[2] - dz)
            if p in b.b or w not in b.b or 'glass' in b.b[w] or '_door' in b.b[w]:
                ok = False
                break
        if not ok:
            continue
        for (a, c2), part in cells.items():
            b.b[_P(plane, c, a, c2)] = COPPER(0)[part]
        done.append(('문 위 반원 톱니', 5, front, c))
        return
