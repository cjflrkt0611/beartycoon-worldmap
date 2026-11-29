"""12-16: 망루·탑류 설계도가 땅에서 걸어서·사다리로 가장 높은 바닥까지 닿는지(엄격한 사다리 규칙). 읽기만.
엄격 규칙: 사다리에서는 ① 같은 높이 옆 설 자리로 내리거나 ② 맨 위 칸 위 2칸이 비었을 때만 한 칸 더 올라 옆 설 자리로 나감(머리 위가 막힌 채 대각선으로 올라서지 못함).
열 수 있는 뚜껑문·문은 지나갈 수 있는 것으로 본다. python -I -X utf8 reach16.py [key...]"""
import sys, os, json, glob
from collections import deque
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(H), '12-7'))
from lib7 import *  # noqa
import entrycheck as E
PASS2 = tuple(t for t in E.PASS if t != 'light')


def passable(s):
    if s is None:
        return True
    n = E.nm(s)
    if n.endswith(('_door', '_trapdoor', '_fence_gate')) or n == 'light':
        return True
    return any(t in s for t in PASS2)


def analyse(B):
    xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
    x0, x1, y0, y1, z0, z1 = min(xs) - 2, max(xs) + 2, min(ys) - 1, max(ys) + 3, min(zs) - 2, max(zs) + 2
    g = B.get
    lad = {p for p, s in B.items() if E.nm(s) == 'ladder'}

    def stand(x, y, z):
        if not (passable(g((x, y, z))) and passable(g((x, y + 1, z)))):
            return False
        below = g((x, y - 1, z))
        if below is None:
            return y == 0
        return not passable(below) or E.nm(below).endswith('_trapdoor') and 'open=false' in below and 'half=top' in below
    seen = set(); dq = deque()
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            dq.append((x, 0, z))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            dq.append((x, 0, z))
    while dq:
        c = dq.popleft()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and z0 <= z <= z1 and y0 <= y <= y1):
            continue
        onl = c in lad
        air_top = (not onl) and (x, y - 1, z) in lad and passable(g(c)) and passable(g((x, y + 1, z)))   # 사다리 맨 위 칸을 지나 한 칸 더 오른 자리
        if not (onl or air_top or stand(x, y, z)):
            continue
        seen.add(c)
        if onl:
            for dx, dz in E.D4.values():
                dq.append((x + dx, y, z + dz))                                # 같은 높이 옆으로 내림(설 자리거나 다른 사다리)
            dq.append((x, y - 1, z))
            if (x, y + 1, z) in lad or (passable(g((x, y + 1, z))) and passable(g((x, y + 2, z)))):
                dq.append((x, y + 1, z))
            continue
        if air_top and not stand(x, y, z):
            for dx, dz in E.D4.values():
                if stand(x + dx, y, z + dz):
                    dq.append((x + dx, y, z + dz))
            dq.append((x, y - 1, z))
            continue
        for dx, dz in E.D4.values():
            for dy in (0, 1, -1, -2, -3):
                n = (x + dx, y + dy, z + dz)
                if dy == 1 and not passable(g((x, y + 2, z))):
                    continue
                if dy < 0 and not all(passable(g((x + dx, yy, z + dz))) for yy in range(y + dy, y + 2)):
                    continue
                dq.append(n)
            if (x + dx, y, z + dz) in lad:
                dq.append((x + dx, y, z + dz))
        if (x, y - 1, z) in lad:
            dq.append((x, y - 1, z))
    reach_stand = {c for c in seen if c not in lad and stand(*c)}
    # 바닥 = 지붕 덮인(위 8칸 안에 블록) 설 자리 4칸 이상 덩어리
    cov = set()
    for (x, y, z) in B:
        for c in ((x, y + 1, z),):
            if c[1] >= 0 and stand(*c) and any(g((c[0], yy, c[2])) is not None for yy in range(c[1] + 2, c[1] + 9)):
                cov.add(c)
    floors = []
    left = set(cov)
    while left:
        s0 = left.pop(); comp = [s0]; q = [s0]
        while q:
            a = q.pop()
            for dx, dz in E.D4.values():
                n = (a[0] + dx, a[1], a[2] + dz)
                if n in left:
                    left.remove(n); comp.append(n); q.append(n)
        if len(comp) >= 4:
            floors.append(comp)
    floors.sort(key=lambda c: -c[0][1])
    rows = [(c[0][1], len(c), sum(1 for a in c if a in reach_stand)) for c in floors]
    lads = []
    cols = {}
    for (x, y, z) in lad:
        cols.setdefault((x, z), []).append(y)
    for (x, z), yy in sorted(cols.items()):
        yy.sort()
        top = yy[-1]
        exits = [(x + dx, y, z + dz) for y in (top, top + 1) for dx, dz in E.D4.values() if stand(x + dx, y, z + dz) and (y == top or (passable(g((x, top + 1, z))) and passable(g((x, top + 2, z)))))]
        lads.append({'자리': [x, yy[0], z], '꼭대기': top, '길이': len(yy), '위 2칸': [g((x, top + 1, z)), g((x, top + 2, z))], '꼭대기에서 나갈 자리': len(exits),
                     '사다리 닿음': (x, yy[0], z) in seen or (x, top, z) in seen})
    return {'닿는 가장 높은 설 자리': max((c[1] for c in reach_stand), default=None), '바닥(높이, 칸, 닿는 칸) 위에서부터': rows[:6],
            '못 닿는 바닥': [(y, n) for (y, n, r) in rows if r == 0], '사다리': lads}


if __name__ == '__main__':
    keys = sys.argv[1:]
    if not keys:
        pats = ('tower', 'lookout', 'watch', 'lighthouse', 'pagoda', 'windmill', 'mooring', 'keep', 'beacon', 'clock', 'observatory', 'granary', 'stack')
        keys = sorted(os.path.basename(p)[:-6] for p in glob.glob(os.path.join(SCH, 'bt_*.schem')) if any(t in os.path.basename(p) for t in pats))
    out = {}
    for k in keys:
        p = os.path.join(SCH, k + '.schem')
        B = Schem(p).blocks()
        if len(B) > 60000:
            continue
        r = analyse(B)
        out[k] = r
        bad_l = [l for l in r['사다리'] if l['길이'] >= 3 and not l['꼭대기에서 나갈 자리']]
        print(k, '| 닿는 최고', r['닿는 가장 높은 설 자리'], '| 바닥', r['바닥(높이, 칸, 닿는 칸) 위에서부터'][:4], '| 못 닿는 바닥', r['못 닿는 바닥'][:4],
              '| 꼭대기 끊긴 사다리', [(l['자리'], l['꼭대기'], [str(v)[:22] for v in l['위 2칸']]) for l in bad_l][:4], flush=True)
    json.dump(out, open(os.path.join(H, '통행.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
