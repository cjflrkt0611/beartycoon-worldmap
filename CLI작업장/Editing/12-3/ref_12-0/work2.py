"""2차 덧검사: 점프 없는 걷기(반 칸 이하 오르내림 + 사다리)로 문에 닿는지, 사다리 위치를 탑 축/벽/방 가운데로 나누기.
python -I -X utf8 work2.py <i> <n>  → p2_<i>.json"""
import sys, os, json, time, traceback
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ld  # noqa
import passcheck as PC, entrycheck  # noqa
from entrycheck import passable, nm, D4  # noqa
from work import top_of, sky_open  # noqa


def surfaces(B):
    """칸마다 설 수 있는 높이(반 칸 단위 정수 h2 = 높이*2)와 그때 발 칸 y."""
    cols = {}
    for (x, y, z), s in B.items():
        if s is not None and not passable(s):
            cols.setdefault((x, z), []).append(y)
    return cols


def nojump_reach(B):
    xs = [p[0] for p in B]; zs = [p[2] for p in B]; ys = [p[1] for p in B]
    x0, x1, z0, z1 = min(xs) - 2, max(xs) + 2, min(zs) - 2, max(zs) + 2
    ymin, ymax = min(ys), max(ys)
    cols = surfaces(B)
    lad = {p for p, s in B.items() if nm(s) == 'ladder'}
    lad_cols = {}
    for (x, y, z) in lad:
        lad_cols.setdefault((x, z), set()).add(y)

    cache = {}

    def stands(x, z):
        k = (x, z)
        if k in cache:
            return cache[k]
        out = []
        for y in cols.get(k, ()):
            s = B[(x, y, z)]
            h = top_of(s, y)
            if h > y + 1:                                   # 담장 위는 설 곳 아님
                continue
            fy = y + 1 if h == y + 1 else y                 # 발이 들어가는 칸(반블록이면 같은 칸 위쪽 반)
            if h == y + 1:
                ok = passable(B.get((x, y + 1, z))) and passable(B.get((x, y + 2, z)))
            else:
                ok = passable(B.get((x, y + 1, z))) and passable(B.get((x, y + 2, z)))
            if ok:
                out.append(int(h * 2))
                if nm(s).endswith('_stairs') and 'half=top' not in s:
                    out.append(int(h * 2) + 1)                  # 계단 높은 쪽 반(같은 칸 안에서 반 칸 오름)
        # 세계 땅(y=-1 빈칸 위 y=0)
        if B.get((x, -1, z)) is None and passable(B.get((x, 0, z))) and passable(B.get((x, 1, z))):
            out.append(0)
        for y in lad_cols.get(k, ()):                       # 사다리 칸 = 그 높이에 선 것으로
            out.append(y * 2)
            if y + 1 not in lad_cols[k]:
                out.append((y + 1) * 2)
        cache[k] = sorted(set(out))
        return cache[k]

    seen = set(); q = deque()
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            q.append((x, z, 0))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            q.append((x, z, 0))
    while q:
        c = q.popleft()
        if c in seen:
            continue
        x, z, h2 = c
        if h2 not in stands(x, z):
            continue
        seen.add(c)
        onlad = (x, z) in lad_cols and (h2 // 2 in lad_cols[(x, z)] or (h2 // 2 - 1) in lad_cols[(x, z)])
        for dx, dz in D4.values():
            nx, nz = x + dx, z + dz
            if not (x0 <= nx <= x1 and z0 <= nz <= z1):
                continue
            for hh in stands(nx, nz):
                lim = 2 if (onlad or ((nx, nz) in lad_cols and (hh // 2 in lad_cols[(nx, nz)]))) else 1
                if abs(hh - h2) <= lim and (nx, nz, hh) not in seen:
                    q.append((nx, nz, hh))
        for hh in stands(x, z):                             # 같은 칸 안 계단 낮은 쪽↔높은 쪽
            if abs(hh - h2) == 1 and (x, z, hh) not in seen:
                q.append((x, z, hh))
        if (x, z) in lad_cols:                              # 사다리 오르내림
            for hh in stands(x, z):
                if abs(hh - h2) == 2 and (hh // 2 in lad_cols[(x, z)] or h2 // 2 in lad_cols[(x, z)]):
                    q.append((x, z, hh))
    return seen


def door_jump(B):
    ys = [p[1] for p in B]; ymax = max(ys)
    R = nojump_reach(B)
    W = PC.walk_reach(B)
    res = []
    for (x, y, z, f) in entrycheck.doors(B):
        dx, dz = D4.get(f, (0, 1))
        ext = False
        for k in (1, -1):
            for t in range(1, 7):
                cx, cz = x + dx * k * t, z + dz * k * t
                if not (passable(B.get((cx, y, cz))) and passable(B.get((cx, y + 1, cz)))):
                    break
                if sky_open(B, cx, y, cz, ymax):
                    ext = True; break
        if not ext:
            continue
        cells = [(x, z), (x + dx, z + dz), (x - dx, z - dz)]
        hit = any((cx, cz, hh) in R for cx, cz in cells for hh in (2 * y - 1, 2 * y, 2 * y + 1))
        walk = any((cx, y, cz) in W for cx, cz in cells)
        if not hit:
            res.append(dict(문=[x, y, z], 방향=f, 점프하면닿음=walk))
    return res


def ladder_class(B):
    out = []
    ymax_all = max(p[1] for p in B)
    lb = {}
    for (px, py, pz) in B:
        if py >= 0:
            a = lb.get(py)
            lb[py] = (min(a[0], px), max(a[1], px), min(a[2], pz), max(a[3], pz)) if a else (px, px, pz, pz)
    for (x, z, f, run) in PC.ladders(B):
        if len(run) < 3:
            continue
        ym = run[len(run) // 2]
        if ym not in lb:
            continue
        a0, a1, b0, b1 = lb[ym]
        cx, cz = (a0 + a1) / 2, (b0 + b1) / 2
        span = max(a1 - a0, b1 - b0) + 1
        ix, iz = PC.FACING_IN.get(f, (0, 1))
        sx, sz = x + ix, z + iz
        sup = B.get((sx, ym, sz))
        # 받침 블록이 바깥벽(받침 너머로 2칸 안에 바깥 공기)인가
        outer = False
        for t in range(1, 3):
            qx, qz = sx + ix * t, sz + iz * t
            if passable(B.get((qx, ym, qz))) and sky_open(B, qx, ym - 1, qz, ymax_all):
                outer = True; break
        nb = sum(1 for ddx, ddz in D4.values() if (sx + ddx, sz + ddz) != (x, z) and B.get((sx + ddx, ym, sz + ddz)) and not passable(B.get((sx + ddx, ym, sz + ddz))))
        side = sum(1 for ddx, ddz in ((iz, ix), (-iz, -ix)) if passable(B.get((x + ddx, ym, z + ddz))))
        axis = abs(x - cx) <= 2.5 and abs(z - cz) <= 2.5
        if sup is None or passable(sup):
            kind = '받침 없음'
        elif nb == 0 and side == 2 and not axis and span > 9:
            kind = '방 가운데 홀로 선 기둥'
        elif nb == 0 and side == 2 and axis:
            kind = '탑 가운데 축 기둥'
        elif outer:
            kind = '바깥벽'
        else:
            kind = '안벽·모서리'
        out.append(dict(사다리=[x, run[0], z], 길이=len(run), 종류=kind, 층폭=span))
    return out


if __name__ == '__main__':
    i, n = int(sys.argv[1]), int(sys.argv[2])
    fl = ld.file_list()
    res = {}
    for idx, k in enumerate(fl):
        if idx % n != i:
            continue
        t = time.time()
        try:
            B, _ = ld.load(fl[k])
            res[k] = {'정문점프2': door_jump(B), '사다리종류': ladder_class(B)}
        except Exception as e:
            res[k] = {'오류': repr(e), 'tb': traceback.format_exc()[-700:]}
        res[k]['초'] = round(time.time() - t, 1)
        print(k, res[k]['초'], len(res[k].get('정문점프2', [])), flush=True)
        json.dump(res, open(os.path.join(HERE, f'p2_{i}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
