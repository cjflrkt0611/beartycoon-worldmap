"""입구·창 검사(11/19 사용자 "입구를 막고 있는 블럭, 창문의 격자, 창문 오류를 잡아서 수정").

door_issues(blocks)  : 문마다 안·밖 두 칸 높이가 비었는지, 문 앞 발밑이 단단한지, 문 앞이 바깥에서 걸어서 닿는지.
passage_issues(blocks, cells): 통로·회랑 입구 칸(지정한 칸)이 2칸 높이로 비었는지.
window_issues(blocks): 유리판마다
  - 외톨이: 옆(가로)으로 붙는 데가 없어 기둥처럼 보임
  - 반쪽: 한쪽만 붙어 반쪽 판으로 보임
  - 갈래: 세 방향 이상 붙어 T자·십자로 보임(격자 어긋남)
  - 막힘: 창 앞뒤(판의 두 면) 중 한쪽도 바깥 공기가 아님(지붕·다른 날개·벽에 막힌 창), 또는 안쪽이 블록으로 막힘
  - 상태 틀림: 저장된 north/east/south/west 가 게임 규칙(붙는 면)과 다름 → 붙여 넣으면 격자가 깨져 보임
window_grid(blocks, ys): 면(바깥 방향·벽 줄)마다 층별 창 기둥 위치를 모아, 위층 창이 아래층 창 줄에 맞지 않는 수.
"""
from collections import deque

PASS = ('_carpet', 'pressure_plate', 'button', 'torch', 'banner', '_sign', 'ladder', 'lever', 'tripwire', 'rail', 'vine',
        'snow[', 'flower', 'short_grass', 'fern', 'redstone_wire', 'light')


def nm(s):
    return s.split('[')[0]


def passable(s):
    if s is None:
        return True
    n = nm(s)
    if n.endswith('_door'):
        return True
    if n.endswith('_trapdoor') and 'open=true' in s:
        return True
    return any(t in s for t in PASS)


D4 = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


def _bounds(blocks):
    xs = [p[0] for p in blocks]; ys = [p[1] for p in blocks]; zs = [p[2] for p in blocks]
    return min(xs) - 2, max(xs) + 2, min(ys) - 1, max(ys) + 2, min(zs) - 2, max(zs) + 2


def walk_reach(blocks):
    """바깥 땅(테두리)에서 걸어서 닿는 발 칸. 발 칸 = 발·머리 칸이 지나갈 수 있고 발밑이 막힌 칸. 한 칸 오르내림 허용."""
    x0, x1, y0, y1, z0, z1 = _bounds(blocks)
    g = lambda x, y, z: blocks.get((x, y, z))

    def stand(x, y, z):
        return passable(g(x, y, z)) and passable(g(x, y + 1, z)) and (y <= 0 and g(x, y - 1, z) is None and y == 0 or not passable(g(x, y - 1, z)))
    seen = set(); q = deque()
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            q.append((x, 0, z))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            q.append((x, 0, z))
    while q:
        c = q.popleft()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and z0 <= z <= z1 and y0 <= y <= y1) or not stand(x, y, z):
            continue
        seen.add(c)
        for dx, dz in D4.values():
            for dy in (0, 1, -1):
                n = (x + dx, y + dy, z + dz)
                if dy == 1 and not passable(g(x, y + 2, z)):
                    continue
                q.append(n)
    return seen


def doors(blocks):
    out = []
    for (x, y, z), s in blocks.items():
        if nm(s).endswith('_door') and 'half=lower' in s:
            f = s.split('facing=')[1].split(',')[0].split(']')[0]
            out.append((x, y, z, f))
    return out


def door_issues(blocks, reach=None):
    reach = reach if reach is not None else walk_reach(blocks)
    bad = []
    for (x, y, z, f) in doors(blocks):
        dx, dz = D4[f]
        for side, k in (('앞', 1), ('뒤', -1)):
            qx, qz = x + dx * k, z + dz * k
            for yy in (y, y + 1):
                if not passable(blocks.get((qx, yy, qz))):
                    bad.append(((x, y, z), f'문 {side} 칸 막힘', (qx, yy, qz), blocks.get((qx, yy, qz))))
            if passable(blocks.get((qx, y - 1, qz))):
                bad.append(((x, y, z), f'문 {side} 발밑 빔', (qx, y - 1, qz), None))
        if blocks.get((x, y + 1, z)) is None or 'half=upper' not in blocks.get((x, y + 1, z), ''):
            bad.append(((x, y, z), '문 윗쪽 반이 없음', (x, y + 1, z), blocks.get((x, y + 1, z))))
        front = [(x + dx * k, y, z + dz * k) for k in (1, -1)]
        if not any(c in reach for c in front):
            bad.append(((x, y, z), '문이 바깥에서 걸어서 닿지 않음', front[0], None))
    return bad


def _full_face(s, toward):
    """블록 s 의 toward 쪽 면이 꽉 찼는지(유리판이 붙는 면). toward = s 에서 유리판 쪽 방향."""
    from kit2 import name_of
    import sys
    n = name_of(s)
    if n.endswith(('_pane', 'iron_bars', '_wall')) or n == 'glass_pane':
        return True
    if n.endswith('_stairs'):
        f = s.split('facing=')[1].split(',')[0].split(']')[0]
        return f == toward
    if n.endswith('_slab'):
        return 'type=double' in s
    from schemlib import FULL
    return n in FULL


def window_issues(blocks):
    """유리판 검사. 반환 [(칸, 종류, 설명)]."""
    solid = {p for p, s in blocks.items() if not passable(s)}
    out = _air_out(solid, blocks)
    res = []
    for (x, y, z), s in blocks.items():
        n = nm(s)
        if not n.endswith('glass_pane'):
            continue
        con = {}
        for d, (dx, dz) in D4.items():
            q = blocks.get((x + dx, y, z + dz))
            con[d] = bool(q) and _full_face(q, OPP[d])
        k = sum(con.values())
        if k == 0:
            res.append(((x, y, z), '외톨이', '옆으로 붙는 데가 없어 기둥처럼 보임'))
        elif k == 1:
            res.append(((x, y, z), '반쪽', '한쪽만 붙어 반쪽 판'))
        elif k >= 3:
            res.append(((x, y, z), '갈래', '세 방향 이상 붙어 T자·십자 판(격자 어긋남)'))
        # 저장된 상태
        if '[' in s:
            for d in D4:
                want = 'true' if con[d] else 'false'
                if f'{d}={want}' not in s:
                    res.append(((x, y, z), '상태 틀림', f'{d} 저장값이 게임 규칙과 다름'))
                    break
        # 창 앞뒤
        if con['east'] and con['west'] and not (con['north'] or con['south']):
            sides = ['north', 'south']
        elif con['north'] and con['south'] and not (con['east'] or con['west']):
            sides = ['east', 'west']
        else:
            sides = None
        if sides:
            o = [(x + D4[d][0], y, z + D4[d][1]) for d in sides]
            outs = [c in out for c in o]
            if not any(outs):
                res.append(((x, y, z), '막힘', '창 앞뒤 어느 쪽도 바깥이 아님(지붕·날개·탑 속을 봄)'))
            else:
                inner = o[0] if not outs[0] else o[1]
                if not outs[0] or not outs[1]:
                    if not passable(blocks.get(inner)) and inner not in out:
                        res.append(((x, y, z), '막힘', f'창 안쪽이 블록({blocks.get(inner)})으로 막힘'))
    return res


def _air_out(solid, blocks):
    from leakcheck import outside_reach
    return outside_reach(solid, None)


def window_grid(blocks, ys=(0, 5, 9, 13, 17, 21, 25, 29)):
    """면별·층별 창 기둥. 위층 창 기둥이 바로 아래층에도 같은 면 벽이 있는데 그 자리에 창이 없으면 '어긋남'."""
    cols = {}
    for (x, y, z), s in blocks.items():
        if not nm(s).endswith('glass_pane'):
            continue
        lv = max(i for i, v in enumerate(ys) if v <= y) if y >= 0 else 0
        xe = blocks.get((x + 1, y, z)); xw = blocks.get((x - 1, y, z))
        if xe and xw and not nm(xe).endswith('pane') and not nm(xw).endswith('pane'):
            plane = ('z', z); pos = x
        else:
            plane = ('x', x); pos = z
        cols.setdefault(plane, {}).setdefault(lv, set()).add(pos)
    mis = 0
    detail = []
    for plane, lvs in cols.items():
        for lv, ps in lvs.items():
            if lv == 0 or (lv - 1) not in lvs:
                continue
            below = lvs[lv - 1]
            for p in ps:
                if p not in below and all(abs(p - q) > 0 for q in below):
                    mis += 1
                    detail.append((plane, lv, p))
    return mis, detail


def report(name, blocks, ys=(0, 5, 9, 13, 17, 21, 25, 29)):
    di = door_issues(blocks)
    wi = window_issues(blocks)
    gm, gd = window_grid(blocks, ys)
    kinds = {}
    for _, k, _d in wi:
        kinds[k] = kinds.get(k, 0) + 1
    return dict(이름=name, 문=len(doors(blocks)), 문문제=len(di), 문문제예=[(a, b_, c) for a, b_, c, _ in di[:6]],
                창판=sum(1 for s in blocks.values() if nm(s).endswith('glass_pane')), 창문제=kinds, 창문제예=wi[:6],
                창줄어긋남=gm, 창줄어긋남예=gd[:6])
