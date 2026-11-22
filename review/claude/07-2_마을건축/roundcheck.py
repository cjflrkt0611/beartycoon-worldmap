"""원형 구조물 창 검사(09-1). 층마다 원에 맞는 방(windowplan._is_round)을 탑으로 묶고:
- 원 맞춤 오차(가장자리 반지름 표준편차 ÷ 평균)
- 층마다 창 각도 집합(45° 단위)이 같은지(창 있는 층끼리)
- 4방·8방 회전 대칭: 각도 집합이 180° 돌려도 같은지(빠진 방향은 창 너머 10칸 안이 막힌 경우만 허용)
- 외톨이·반쪽 유리판(그 방 둘레 벽)
report(blocks) -> {'탑': n, '문제': [..], '탑별': [...]}
"""
import math
import windowplan as W
from entrycheck import window_issues

DIRS8 = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def _ang8(dx, dz):
    a = math.atan2(dz, dx)
    return DIRS8[int(round(a / (math.pi / 4))) % 8]


def report(B):
    from schemlib import Build
    b = Build('rc', 1)
    b.b = B
    ctx = W.Ctx(b)
    rooms = [c for c in W._rooms(b, ctx) if len(c) >= 4]
    ctx.room = {c for comp in rooms for c in comp}
    towers = []
    for ri, comp in enumerate(rooms):
        r = W._is_round(comp)
        if not r:
            continue
        cx, cz, dia = r
        for t in towers:
            if abs(t['c'][0] - cx) <= 1 and abs(t['c'][1] - cz) <= 1 and abs(t['d'] - dia) <= 4:
                t['rooms'].append(ri)
                break
        else:
            towers.append({'c': (cx, cz), 'd': dia, 'rooms': [ri]})
    glass = {p for p, s in B.items() if W.is_glass(s)}
    wi = {p: k for p, k, _ in window_issues(B) if k in ('외톨이', '반쪽', '갈래')}
    probs = []
    out = []
    for t in towers:
        cx, cz = t['c']
        per = []
        bad_glass = 0
        fit = 0.0
        for ri in t['rooms']:
            comp = rooms[ri]
            y = comp[0][1]
            S = {(p[0], p[2]) for p in comp}
            edge = [(x, z) for (x, z) in S if any((x + a, z + c) not in S for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            ds = [math.hypot(x - cx, z - cz) for (x, z) in edge]
            m = sum(ds) / len(ds)
            fit = max(fit, (sum((d - m) ** 2 for d in ds) / len(ds)) ** 0.5 / max(m, 1))
            angs = set()
            for (x, z) in edge:
                for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for k in (1, 2):
                        for yy in range(y, y + 5):
                            q = (x + a * k, yy, z + c * k)
                            if q in glass:
                                angs.add(_ang8(q[0] - cx, q[2] - cz))
                                if q in wi:
                                    bad_glass += 1
            per.append((y, frozenset(angs)))
        sets = [s for _, s in per if s]
        same = len(set(sets)) <= 1
        union = set().union(*sets) if sets else set()
        sym = all((-a, -c) in union for (a, c) in union)
        rec = {'중심': (cx, cz), '지름': t['d'], '층': len(per), '원오차': round(fit, 3), '층별각도': [(y, sorted(s)) for y, s in per],
               '각도같음': same, '180대칭': sym, '외톨이반쪽': bad_glass}
        out.append(rec)
        if fit > 0.075:
            probs.append(('원 맞춤 오차', rec['중심']))
        if not same:
            probs.append(('층마다 각도 다름', rec['중심']))
        if bad_glass:
            probs.append(('외톨이·반쪽 유리', rec['중심'], bad_glass))
        if not sym:
            probs.append(('회전 대칭 아님', rec['중심'], sorted(union)))
    return {'탑': len(towers), '문제': probs, '탑별': out}
