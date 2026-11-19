"""로비마을 9차: 사용자가 준 참고 설계도(medievalhousenointerior.schem, 41×50×48)의 스타일로 만든 집 8종.

참고 건물에서 뽑은 스타일(11/19 분석):
- 몸체: 짙은 참나무 판자 벽 + 껍질 벗긴 가문비 통나무 기둥, 맨 아래는 석벽돌 기단.
- 지붕: 짙은 심층암 타일(계단·반블록·블록)로 덮은 가파른 지붕. 박공 끝·용마루·모서리 마루는 석벽돌로 테를 둘러
  회색 선이 지붕을 가르는 모습.
- 가운데 큰 몸채는 사방이 가파르고 위가 평평한 지붕(망사르드) + 위 평지붕에 짙은 참나무 난간·유리 천창.
- 네모 탑 + 아주 가파른 뾰족 지붕(모서리 석벽돌 마루, 꼭대기 짙은 참나무 갓·피뢰침), 모서리 둥근 작은 탑 + 고깔.
- 지붕창(작은 박공 창), 내민 창(1층 3칸 유리 상자), 기둥 베란다(짙은 참나무 울타리 기둥), 석벽돌 굴뚝.
- 길고 좁은 2–3칸 유리창, 창 밑 석벽돌 창턱, 층 사이 석벽돌 띠.
"""
import math
from kit2 import Build, st, stairs, slab, log, win, door, disk, ring, name_of
import lobby5 as L5
from leakcheck import repair_half_gaps
from lobby5 import DIR4

WALL = 'dark_oak_planks'
POST = 'stripped_spruce_log'
FLOOR = 'spruce_planks'
STONE = 'stone_bricks'
MAT = {'deep': ('deepslate_tile', 'deepslate_tile', 'deepslate_tiles'),
       'stone': ('stone_brick', 'stone_brick', 'stone_bricks'),
       'wood': ('dark_oak', 'dark_oak', 'dark_oak_planks')}
N8 = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
FACE_D = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


def place_roof2(b, S, role):
    """lobby8.place_roof 와 같은 반 칸 높이 지도 방식. 칸마다 재질(role: 'deep'|'stone'|'wood')을 따로 고름.
    S: (x,z)->반 칸 높이. 홀수 = 아래 반블록, 짝수 = 계단(오르막 쪽)/블록. 가장 낮은 이웃 면까지 빈틈없이 채움."""
    top, kind = {}, {}
    for (x, z), s in S.items():
        top[(x, z)] = (s // 2) if s % 2 else (s // 2 - 1)
        nb = {d: S.get((x + dx, z + dz), -999) for d, (dx, dz) in DIR4.items()}
        up = max(nb, key=nb.get)
        kind[(x, z)] = 'slab' if s % 2 else (('stairs', up) if nb[up] > s else 'full')
    eff = {c: (S[c] - 1 if kind[c] not in ('full', 'slab') else S[c]) for c in S}
    for (x, z), s in S.items():
        sm, sl, full = MAT[role.get((x, z), 'deep')]
        y = top[(x, z)]
        k = kind[(x, z)]
        if k == 'slab':
            b.set(x, y, z, slab(sl))
        elif k == 'full':
            b.set(x, y, z, full)
        else:
            b.set(x, y, z, stairs(sm, k[1]))
        ns = [eff[(x + dx, z + dz)] for (dx, dz) in DIR4.values() if (x + dx, z + dz) in eff]
        if not ns:
            continue
        sn = min(ns)
        ylo = sn // 2
        if sn % 2 and ylo < y and (x, ylo, z) not in b.b:
            b.set(x, ylo, z, slab(sl, 'top'))
            ylo += 1
        for yy in range(ylo, y):
            cur = b.b.get((x, yy, z))
            if cur is None or (name_of(cur).endswith('_slab') and 'top' not in cur):
                b.set(x, yy, z, full)
    return top


def manor(name, seed, wings, tower=None, turrets=(), porches=(), bays=(), dormers=True, chim=2):
    """wings: [(x0,z0,x1,z1,층수,지붕,기울기)] 지붕 = 'gable'(박공) | 'mansard'(사방 가파르고 위 평평) | 'hip'(모임).
    기울기 = 반 칸 단위 한 칸당 오르는 높이(2=45°, 3, 4=두 칸씩).
    tower: (cx, cz, h, 더 올릴 층) 네모 탑(한 변 2h+1). turrets: [(cx,cz)] 반지름 2 둥근 작은 탑.
    porches: [(날개 번호, 면, 깊이)], bays: [(날개 번호, 면)] 내민 창."""
    b = Build(name, seed)
    rng = b.rng
    ys = [0, 5, 9, 13, 17, 21, 25]
    cells = {}
    for (x0, z0, x1, z1, n, *_r) in wings:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cells[(x, z)] = max(cells.get((x, z), 0), n)
    F = set(cells)
    nmax = max(cells.values())
    tw = set()
    if tower:
        tcx, tcz, th, tex = tower
        tw = {(x, z) for x in range(tcx - th, tcx + th + 1) for z in range(tcz - th, tcz + th + 1)}
    # 기초·1층 바닥
    for (x, z) in F:
        b.set(x, -2, z, STONE); b.set(x, -1, z, FLOOR)
    # 층별 벽
    perim = {}
    for lv in range(nmax):
        FL = {c for c in F if cells[c] > lv}
        P = {c for c in FL if any((c[0] + dx, c[1] + dz) not in FL for dx, dz in N8)}
        perim[lv] = (FL, P)
        y0, y1 = ys[lv], ys[lv + 1] - 1
        for (x, z) in P:
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            corner = (not outs) or (any(d in ('east', 'west') for d in outs) and any(d in ('north', 'south') for d in outs))
            post = corner or (x + z) % 4 == 0
            along = 'x' if any(d in ('north', 'south') for d in outs) else 'z'
            for y in range(y0, y1 + 1):
                if lv == 0 and y <= 1:
                    s_ = STONE                                   # 석벽돌 기단 2칸
                elif corner and lv == 0:
                    s_ = STONE                                   # 1층 모서리 석벽돌 귀돌
                elif post:
                    s_ = log(POST, 'y')
                elif y == y1:
                    s_ = log(POST, along)                        # 층 사이 가로 들보
                else:
                    s_ = WALL
                b.set(x, y, z, s_)
        for c in FL - P:
            b.set(c[0], y1, c[1], FLOOR)                        # 천장 = 위층 바닥
    # 창: 1층 3칸, 위층 2칸. 창턱 석벽돌 거꾸로 계단, 창 위 짙은 참나무 다락문 차양
    for lv in range(nmax):
        FL, P = perim[lv]
        y0 = ys[lv]
        for (x, z) in sorted(P):
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            if len(outs) != 1 or (x + z) % 4 != 2:
                continue
            face = outs[0]
            sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
            if (x - sx, z - sz) not in P or (x + sx, z + sz) not in P:
                continue
            wy, h = (y0 + 1, 3) if lv == 0 else (y0, 3)
            for dy in range(h):
                b.set(x, wy + dy, z, 'glass_pane')
            dx, dz = DIR4[face]
            ox, oz = x + dx, z + dz
            if (ox, wy - 1, oz) not in b.b:
                b.set(ox, wy - 1, oz, stairs('stone_brick', st_opp(face), 'top'))
            if (ox, wy + h, oz) not in b.b:
                b.set(ox, wy + h, oz, st('dark_oak_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
    # 층 사이 석벽돌 띠(2층 바닥 높이 바깥): 회색 가로줄
    if nmax >= 2:
        FL, P = perim[1]
        for (x, z) in P:
            for d, (dx, dz) in DIR4.items():
                q = (x + dx, z + dz)
                if q in F:
                    continue
                if (q[0], ys[1] - 1, q[1]) not in b.b:
                    b.set(q[0], ys[1] - 1, q[1], stairs('stone_brick', st_opp(d), 'top'))
    # ---------- 지붕 높이 지도 ----------
    S, role, owner = {}, {}, {}
    for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
        ex0, ez0, ex1, ez1 = x0 - 1, z0 - 1, x1 + 1, z1 + 1
        base = 2 * (ys[n] - 1) + 2                           # 처마 끝 계단 = 맨 위층 벽 윗줄 높이
        along_x = (x1 - x0) >= (z1 - z0)
        half_w = ((ez1 - ez0) if along_x else (ex1 - ex0)) // 2
        for x in range(ex0, ex1 + 1):
            for z in range(ez0, ez1 + 1):
                if cells.get((x, z), 0) > n or (x, z) in tw:
                    continue
                dz_ = min(z - ez0, ez1 - z); dx_ = min(x - ex0, ex1 - x)
                if kind == 'gable':
                    d = dz_ if along_x else dx_
                    r = 'stone' if ((x in (ex0, ex1)) if along_x else (z in (ez0, ez1))) or d == half_w else 'deep'
                    s = base + pitch * d
                else:
                    d = min(dx_, dz_)
                    cap = 3 if kind == 'mansard' else 99
                    s = base + pitch * min(d, cap)
                    r = 'stone' if (dx_ == dz_ and d <= cap) else 'deep'
                    if kind == 'mansard' and d >= cap:
                        r = 'stone' if d == cap else 'wood'      # 평지붕: 가장자리 석벽돌 갓돌, 안쪽 짙은 참나무
                    if kind == 'hip' and d == min((ex1 - ex0) // 2, (ez1 - ez0) // 2):
                        r = 'stone'
                if s > S.get((x, z), -999):
                    S[(x, z)] = s; role[(x, z)] = r; owner[(x, z)] = wi
    # 지붕창: 박공 날개의 처마 쪽(긴 면), 망사르드는 네 면. 6칸마다, 창 너비 3
    dorm_front = []
    if dormers:
        for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
            if kind == 'hip':
                continue
            along_x = (x1 - x0) >= (z1 - z0)
            faces = (['north', 'south'] if along_x else ['east', 'west']) if kind == 'gable' else ['north', 'south', 'east', 'west']
            base = 2 * (ys[n] - 1) + 2
            for face in faces:
                dx, dz = DIR4[face]
                if face in ('north', 'south'):
                    lo, hi, fixed = x0 + 3, x1 - 3, (z1 if face == 'south' else z0)
                else:
                    lo, hi, fixed = z0 + 3, z1 - 3, (x1 if face == 'east' else x0)
                if hi - lo < 2:
                    continue
                for p in range(lo + (hi - lo) % 6 // 2, hi + 1, 6):
                    wx, wz = (p, fixed) if face in ('north', 'south') else (fixed, p)
                    if cells.get((wx + dx, wz + dz), 0) or any(math.hypot(wx - a, wz - c) < 5 for (a, c) in turrets) or (wx, wz) in tw:
                        continue
                    ok = True
                    add = {}
                    for o in range(-2, 3):
                        sd = base + 2 + 3 * (2 - abs(o))
                        for k in range(0, 6):
                            cx_ = wx - dx * k + (o if face in ('north', 'south') else 0)
                            cz_ = wz - dz * k + (o if face in ('east', 'west') else 0)
                            c = (cx_, cz_)
                            if c not in S or owner.get(c) != wi:
                                if k <= 1:
                                    ok = False
                                break
                            if S[c] >= sd:
                                break
                            add[c] = (sd, 'stone' if o == 0 else 'deep')
                    if not ok:
                        continue
                    for c, (sd, r) in add.items():
                        S[c] = sd; role[c] = r
                    dorm_front.append((wx, wz, face, n))
    # 둥근 작은 탑·네모 탑 자리의 몸채 지붕은 뺌(탑이 덮음)
    for (tcx_, tcz_) in turrets:
        for c in disk(tcx_, tcz_, 2):
            S.pop(c, None)
    top = place_roof2(b, S, role)
    # 박공 벽: 맨 위층 둘레 칸은 지붕 밑까지 짙은 참나무로 채움(가운데에 작은 창)
    for (x, z), yt in top.items():
        n = cells.get((x, z), 0)
        if not n:
            continue
        FLt, Pt = perim[n - 1]
        if (x, z) in Pt:
            for y in range(ys[n], yt):
                cur = b.b.get((x, y, z))
                if cur is None or name_of(cur).endswith('_slab'):
                    b.set(x, y, z, WALL)
    # 박공 삼각벽 창(박공 날개의 양 끝 가운데)
    for (x0, z0, x1, z1, n, kind, pitch) in wings:
        if kind != 'gable':
            continue
        along_x = (x1 - x0) >= (z1 - z0)
        mid = (z0 + z1) // 2 if along_x else (x0 + x1) // 2
        for end, face in (((x0, mid), 'west'), ((x1, mid), 'east')) if along_x else (((mid, z0), 'north'), ((mid, z1), 'south')):
            if (end[0] + DIR4[face][0], end[1] + DIR4[face][1]) in F:
                continue
            yt = top.get(end)
            if yt and yt - ys[n] >= 4:
                for y in (ys[n] + 1, ys[n] + 2):
                    b.set(end[0], y, end[1], 'glass_pane')
    # 지붕창 앞벽: 짙은 참나무 + 가운데 유리 2칸, 양옆 기둥
    for (wx, wz, face, n) in dorm_front:
        sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
        for o in (-1, 0, 1):
            x, z = wx + sx * o, wz + sz * o
            yt = top.get((x, z), ys[n])
            for y in range(ys[n], yt):
                b.set(x, y, z, 'glass_pane' if o == 0 and y in (ys[n], ys[n] + 1) else (log(POST, 'y') if o else WALL))
    # 망사르드 평지붕: 난간 + 유리 천창
    for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
        if kind != 'mansard':
            continue
        flat = [c for c, r in role.items() if owner.get(c) == wi and r in ('stone', 'wood') and c in top
                and S[c] == max(S[q] for q in S if owner.get(q) == wi)]
        if not flat:
            continue
        fx0 = min(c[0] for c in flat); fx1 = max(c[0] for c in flat)
        fz0 = min(c[1] for c in flat); fz1 = max(c[1] for c in flat)
        yt = max(top[c] for c in flat)
        for (x, z) in flat:
            edge = x in (fx0, fx1) or z in (fz0, fz1)
            if edge:
                b.set(x, yt + 1, z, 'dark_oak_fence')
            else:
                # 천창은 가운데 1/2만(참고 건물처럼 짙은 참나무 틀 + 유리 줄 3개), 나머지는 짙은 참나무 바닥
                ix = max(3, (fx1 - fx0) // 4); iz = max(3, (fz1 - fz0) // 4)
                if fx0 + ix <= x <= fx1 - ix and fz0 + iz <= z <= fz1 - iz:
                    long_x = (fx1 - fx0) >= (fz1 - fz0)
                    frame = x in (fx0 + ix, fx1 - ix) or z in (fz0 + iz, fz1 - iz)
                    span = (fz1 - iz) - (fz0 + iz) if long_x else (fx1 - ix) - (fx0 + ix)
                    k = (z - fz0 - iz) if long_x else (x - fx0 - ix)
                    bar = span >= 6 and k in (span // 3, 2 * span // 3)
                    b.set(x, yt, z, 'dark_oak_planks' if frame or bar else 'glass')
                    if frame:
                        b.set(x, yt + 1, z, slab('dark_oak'))
        for (x, z) in ((fx0, fz0), (fx1, fz0), (fx0, fz1), (fx1, fz1)):
            b.set(x, yt + 1, z, STONE); b.set(x, yt + 2, z, 'deepslate_tile_wall')
    # ---------- 네모 탑 ----------
    if tower:
        tcx, tcz, th, tex = tower
        ytop = ys[min(nmax + tex, len(ys) - 1)]
        for y in range(0, ytop):
            for (x, z) in tw:
                edge = abs(x - tcx) == th or abs(z - tcz) == th
                cornr = abs(x - tcx) == th and abs(z - tcz) == th
                if edge:
                    if y <= 1 or cornr:
                        s_ = STONE                               # 모서리 석벽돌 귀돌(참고 건물의 회색 세로줄)
                    elif y in [v - 1 for v in ys[1:]]:
                        s_ = log(POST, 'x' if abs(z - tcz) == th else 'z')
                    else:
                        s_ = WALL
                    b.set(x, y, z, s_)
                else:
                    b.set(x, y, z, FLOOR if y in [v - 1 for v in ys[1:]] or y == ytop - 1 else None)
        for (x, z) in tw:
            b.set(x, -1, z, FLOOR); b.set(x, -2, z, STONE)
        # 탑 창: 면 가운데, 층마다 2칸(1층은 문 쪽 제외)
        for lv in range(1, len(ys)):
            y0 = ys[lv]
            if y0 + 2 >= ytop:
                break
            for face, (dx, dz) in DIR4.items():
                x, z = tcx + dx * th, tcz + dz * th
                if face == 'north':
                    continue                                     # 북쪽 벽 안은 사다리
                if (x + dx, z + dz) in F and y0 < ys[cells.get((x + dx, z + dz), 0)]:
                    continue
                b.set(x, y0, z, 'glass_pane'); b.set(x, y0 + 1, z, 'glass_pane')
                if (x + dx, y0 + 2, z + dz) not in b.b:
                    b.set(x + dx, y0 + 2, z + dz, st('dark_oak_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
        # 사다리(북쪽 벽 안)
        for y in range(0, ytop - 1):
            b.set(tcx, y, tcz - th + 1, st('ladder', facing='south', waterlogged=False))
        # 뾰족 지붕: 아주 가파름(반 칸 5), 대각 마루 석벽돌, 처마 한 칸
        TS, TR = {}, {}
        R = th + 1
        for x in range(tcx - R, tcx + R + 1):
            for z in range(tcz - R, tcz + R + 1):
                dx_, dz_ = R - abs(x - tcx), R - abs(z - tcz)
                d = min(dx_, dz_)
                TS[(x, z)] = 2 * (ytop - 1) + 2 + 5 * d
                TR[(x, z)] = 'stone' if dx_ == dz_ or d == 0 else 'deep'
        tt = place_roof2(b, TS, TR)
        peak = max(tt.values())
        b.set(tcx, peak + 1, tcz, 'dark_oak_planks')
        b.set(tcx, peak + 2, tcz, slab('dark_oak'))
        b.set(tcx, peak + 3, tcz, 'deepslate_tile_wall')
        b.set(tcx, peak + 4, tcz, st('lightning_rod', facing='up', powered=False, waterlogged=False))
        for (x, z) in ((tcx - R, tcz - R), (tcx + R, tcz - R), (tcx - R, tcz + R), (tcx + R, tcz + R)):
            yy = tt[(x, z)] + 1
            b.set(x, yy, z, 'deepslate_tile_wall'); b.set(x, yy + 1, z, 'deepslate_tile_wall')
        # 탑 지붕창(네 면, 지붕 중턱)
        for face, (dx, dz) in DIR4.items():
            x, z = tcx + dx * th, tcz + dz * th
            yy = ytop + 1
            b.set(x, yy, z, 'glass_pane'); b.set(x, yy + 1, z, 'glass_pane')
    # ---------- 둥근 작은 탑 ----------
    for (cx, cz) in turrets:
        n = cells.get((cx, cz), max(cells.get((cx + dx, cz + dz), 0) for dx, dz in N8))
        n = max(n, 1)
        ytop = ys[n] + 3
        for y in range(0, ytop):
            for (x, z) in ring(cx, cz, 2):
                if (x, z) in F and y < ys[n] and (x, z) in perim[min(n, nmax) - 1][0]:
                    continue
                b.set(x, y, z, STONE if y <= 1 else (log(POST, 'y') if (x + z) % 3 == 0 else WALL))
            for (x, z) in disk(cx, cz, 1):
                if (x, z) in F and y < ys[n]:
                    continue
                b.set(x, y, z, FLOOR if y in (-1, ys[n] - 1, ytop - 1) else None)
        for (x, z) in disk(cx, cz, 2):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, FLOOR); b.set(x, -2, z, STONE)
        for y in range(2, ytop - 1, 4):
            for (x, z) in ((cx + 2, cz), (cx - 2, cz), (cx, cz + 2), (cx, cz - 2)):
                if (x, z) in F and y < ys[n]:
                    continue
                b.set(x, y, z, 'glass_pane'); b.set(x, y + 1, z, 'glass_pane')
        CS, CR = {}, {}
        r = 3
        H = 9
        for (x, z) in disk(cx, cz, r):
            e = max(0.0, min(1.0, (r + 0.5 - math.hypot(x - cx, z - cz)) / (r + 0.5)))
            CS[(x, z)] = 2 * ytop + 1 + int(round(2 * H * e ** 1.5))
            CR[(x, z)] = 'stone' if math.hypot(x - cx, z - cz) > r - 0.6 else 'deep'
        ct = place_roof2(b, CS, CR)
        pk = max(ct.values())
        b.set(cx, pk + 1, cz, 'deepslate_tile_wall')
        b.set(cx, pk + 2, cz, st('lightning_rod', facing='up', powered=False, waterlogged=False))
    # ---------- 베란다 ----------
    for (wi, face, depth) in porches:
        x0, z0, x1, z1, n, *_r = wings[wi]
        dx, dz = DIR4[face]
        if face in ('north', 'south'):
            run = range(x0 - 1, x1 + 2); fixed = z1 if face == 'south' else z0
            cell = lambda p, k: (p, fixed + dz * k)
        else:
            run = range(z0 - 1, z1 + 2); fixed = x1 if face == 'east' else x0
            cell = lambda p, k: (fixed + dx * k, p)
        yr = ys[1] - 1
        pl = list(run)
        for i, p in enumerate(pl):
            for k in range(1, depth + 2):
                x, z = cell(p, k)
                if (x, z) in F or any(math.hypot(x - a, z - c) < 3 for (a, c) in turrets):
                    continue
                if k <= depth:
                    b.set(x, -1, z, STONE if k == depth else FLOOR); b.set(x, -2, z, STONE)
                if k == 1:
                    b.set(x, yr, z, stairs('deepslate_tile', st_opp(face)))
                elif k <= depth:
                    b.set(x, yr, z, slab('deepslate_tile'))
                else:
                    b.set(x, yr, z, slab('stone_brick'))
                if k == depth:
                    if i % 3 == 0 or i == len(pl) - 1:
                        for y in range(0, yr):
                            b.set(x, y, z, 'dark_oak_fence' if y < yr - 1 else log(POST, 'y'))
                    else:
                        b.set(x, yr - 1, z, 'dark_oak_fence')
                        if abs(i - len(pl) // 2) > 1:
                            b.set(x, 0, z, 'dark_oak_fence')
        # 베란다 쪽 문
        mx, mz = cell(pl[len(pl) // 2], 0)
        door(b, mx, 0, mz, face, 'dark_oak')
        b.set(mx, 2, mz, WALL)
    # ---------- 내민 창 ----------
    for (wi, face) in bays:
        x0, z0, x1, z1, n, *_r = wings[wi]
        dx, dz = DIR4[face]
        if face in ('north', 'south'):
            c0 = ((x0 + x1) // 2, z1 if face == 'south' else z0); sx, sz = 1, 0
        else:
            c0 = (x1 if face == 'east' else x0, (z0 + z1) // 2); sx, sz = 0, 1
        for o in (-1, 0, 1):
            wx, wz = c0[0] + sx * o, c0[1] + sz * o
            ox, oz = wx + dx, wz + dz
            if (ox, 1, oz) in b.b:
                continue
            b.set(ox, -1, oz, FLOOR); b.set(ox, -2, oz, STONE)
            b.set(ox, 0, oz, STONE)
            for y in (1, 2, 3):
                b.set(ox, y, oz, log(POST, 'y') if o else 'glass_pane')
                b.set(wx, y, wz, None)
            b.set(ox, 4, oz, stairs('deepslate_tile', st_opp(face)))
        # 옆면 유리
        for o in (-1, 1):
            ox, oz = c0[0] + sx * o + dx, c0[1] + sz * o + dz
            for y in (1, 2, 3):
                if b.b.get((ox, y, oz), '').startswith(POST):
                    b.set(ox, y, oz, 'glass_pane')
    # 앞(남쪽) 문: 베란다가 없으면 가장 큰 날개 남쪽 가운데
    if not porches:
        wi = max(range(len(wings)), key=lambda i: wings[i][4] * 100 + wings[i][3])
        x0, z0, x1, z1, *_ = wings[wi]
        mx = (x0 + x1) // 2
        if (mx, 1, z1) in b.b and b.b[(mx, 1, z1)] == 'glass_pane':
            mx += 1
        door(b, mx, 0, z1, 'south', 'dark_oak')
        b.set(mx, 2, z1, WALL)
        b.set(mx, 3, z1 + 1, slab('stone_brick', 'top'))
        b.set(mx - 1, 3, z1 + 1, stairs('stone_brick', 'east', 'top'))
        b.set(mx + 1, 3, z1 + 1, stairs('stone_brick', 'west', 'top'))
        b.set(mx, -1, z1 + 1, STONE)
    # 사다리(가장 높은 날개)
    best = max(wings, key=lambda w: w[4])
    x0, z0, x1, z1, n, *_ = best
    lx, lz = x0 + 1, z0 + 2
    for y in range(0, ys[n] - 1 + 1):
        b.set(lx, y, lz, st('ladder', facing='east', waterlogged=False))
        b.set(x0, y, lz, log(POST, 'y') if y > 1 else STONE)          # 사다리 뒤는 창 대신 기둥
    # 굴뚝: 석벽돌, 지붕보다 3칸 위, 꼭대기 모닥불 연기
    inner = sorted(c for c in F if all((c[0] + dx, c[1] + dz) in F for dx, dz in N8) and c not in tw
                   and all(math.hypot(c[0] - a, c[1] - q) > 4 for (a, q) in turrets) and (c[0], 0, c[1]) not in b.b
                   and abs(c[0] - lx) + abs(c[1] - lz) > 2 and role.get(c) == 'deep')   # 평지붕·천창·마루에는 굴뚝 없음
    for i in range(chim):
        if not inner:
            break
        x, z = rng.choice(inner)
        tp = top.get((x, z), ys[nmax]) + 3
        for y in range(0, tp):
            b.set(x, y, z, STONE)
        b.set(x, tp, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        inner = [c for c in inner if abs(c[0] - x) + abs(c[1] - z) > 6]
    info = dict(F=F, cells=cells, ys=ys)
    return b, info


def st_opp(face):
    return {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[face]


def finish9(b, info):
    repair_half_gaps(b)
    return L5.finish(b, info)


BARREL, CHEST, SHELF, LECTERN = L5.BARREL, L5.CHEST, L5.SHELF, L5.LECTERN


def h1_cottage(seed=901):
    """작은 박공집: 2층, 남북으로 긴 가파른 박공(석벽돌 박공 테), 지붕창, 동쪽 내민 창, 남쪽 베란다."""
    b, I = manor('로비 9차 박공집', seed, [(0, 0, 10, 14, 2, 'gable', 3)], porches=[(0, 'south', 3)], bays=[(0, 'east')], chim=1)
    L5.interior(b, I, ['TABLE', BARREL, CHEST, 'crafting_table'])
    return finish9(b, I)


def h2_l_house(seed=902):
    """ㄱ자 집: 두 박공이 엇갈리는 지붕(골), 바깥 모서리 둥근 작은 탑, 서쪽 내민 창."""
    b, I = manor('로비 9차 ㄱ자 집', seed, [(0, 0, 20, 9, 2, 'gable', 3), (11, 0, 20, 20, 2, 'gable', 3)],
                 turrets=[(0, 9)], bays=[(1, 'east')], chim=2)
    L5.interior(b, I, ['TABLE', BARREL, CHEST, 'TABLE', SHELF, 'crafting_table'])
    return finish9(b, I)


def h3_t_tower(seed=903):
    """T자 집 + 가운데 네모 탑(아주 가파른 뾰족 지붕, 모서리 석벽돌 마루, 피뢰침)."""
    b, I = manor('로비 9차 탑 집', seed, [(0, 0, 24, 9, 2, 'gable', 3), (8, 9, 16, 24, 2, 'gable', 3)],
                 tower=(12, 4, 3, 2), porches=[(1, 'south', 3)], chim=2)
    L5.interior(b, I, ['TABLE', LECTERN, SHELF, CHEST, 'TABLE', BARREL])
    return finish9(b, I)


def h4_veranda(seed=904):
    """ㄴ자 베란다 집: 남·동 두 면 기둥 베란다(짙은 참나무 울타리 기둥), 날개 끝 둥근 작은 탑."""
    b, I = manor('로비 9차 베란다 집', seed, [(0, 0, 9, 22, 2, 'gable', 3), (0, 13, 24, 22, 2, 'gable', 3)],
                 porches=[(1, 'south', 3), (0, 'east', 3)], turrets=[(24, 13)], chim=2)
    L5.interior(b, I, ['TABLE', BARREL, 'TABLE', CHEST, 'COOK', SHELF])
    return finish9(b, I)


def h5_mansard(seed=905):
    """망사르드 집: 3층, 사방이 가파르고 위가 평평한 지붕(모서리 석벽돌 마루) + 난간·유리 천창, 네 면 지붕창, 앞 모서리 둥근 탑 둘."""
    b, I = manor('로비 9차 망사르드 집', seed, [(0, 0, 20, 15, 3, 'mansard', 4)], turrets=[(0, 15), (20, 15)],
                 bays=[(0, 'east'), (0, 'west')], chim=2)
    L5.interior(b, I, ['TABLE', SHELF, LECTERN, CHEST, 'TABLE', BARREL])
    L5.interior(b, I, ['TABLE', CHEST, SHELF], lv=1)
    return finish9(b, I)


def h6_manor(seed=906):
    """큰 저택(참고 건물 닮음): 가운데 3층 망사르드 몸채(천창·난간) + 양 날개 박공 + 앞 박공 날개 + 북동 네모 탑 + 남서 둥근 탑 + 서쪽 베란다."""
    b, I = manor('로비 9차 큰 저택', seed,
                 [(8, 4, 28, 22, 3, 'mansard', 4), (0, 10, 8, 32, 2, 'gable', 3), (28, 12, 38, 30, 2, 'gable', 3),
                  (14, 22, 22, 32, 2, 'gable', 4)],
                 tower=(26, 5, 3, 2), turrets=[(0, 32)], porches=[(1, 'west', 3)], bays=[(2, 'east'), (2, 'south')], chim=3)
    L5.interior(b, I, ['TABLE', SHELF, LECTERN, CHEST, 'TABLE', BARREL, 'COOK', 'TABLE', SHELF, 'crafting_table'])
    L5.interior(b, I, ['TABLE', CHEST, SHELF, 'TABLE', BARREL], lv=1)
    return finish9(b, I)


def h7_townhouse(seed=907):
    """좁고 높은 시가지 집: 4층, 길 쪽(남)으로 박공 끝을 낸 아주 가파른 지붕(반 칸 4), 지붕창, 1층 내민 창."""
    b, I = manor('로비 9차 좁은 집', seed, [(0, 0, 8, 15, 4, 'gable', 4)], bays=[(0, 'west')], chim=1)
    L5.interior(b, I, ['TABLE', BARREL, CHEST])
    L5.interior(b, I, ['TABLE', SHELF], lv=1)
    return finish9(b, I)


def h8_twin_gable(seed=908):
    """쌍둥이 박공 집: 나란한 3층 박공 두 채(사이 골), 남쪽 베란다, 북동 둥근 작은 탑."""
    b, I = manor('로비 9차 쌍둥이 박공 집', seed, [(0, 0, 9, 18, 3, 'gable', 3), (10, 0, 19, 18, 3, 'gable', 3)],
                 porches=[(0, 'south', 3)], turrets=[(19, 0)], chim=2)
    L5.interior(b, I, ['TABLE', BARREL, CHEST, SHELF, 'TABLE', 'crafting_table'])
    L5.interior(b, I, ['TABLE', CHEST, SHELF], lv=1)
    return finish9(b, I)


DESIGNS = [
    ('lob9_h1_cottage', '로비 9차 박공집(참고 설계도 스타일)', h1_cottage),
    ('lob9_h2_l_house', '로비 9차 ㄱ자 집', h2_l_house),
    ('lob9_h3_t_tower', '로비 9차 탑 집', h3_t_tower),
    ('lob9_h4_veranda', '로비 9차 베란다 집', h4_veranda),
    ('lob9_h5_mansard', '로비 9차 망사르드 집', h5_mansard),
    ('lob9_h6_manor', '로비 9차 큰 저택', h6_manor),
    ('lob9_h7_townhouse', '로비 9차 좁은 집', h7_townhouse),
    ('lob9_h8_twin_gable', '로비 9차 쌍둥이 박공 집', h8_twin_gable),
]
