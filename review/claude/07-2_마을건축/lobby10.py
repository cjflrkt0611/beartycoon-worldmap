"""로비마을 10차: 로비 건축물을 참고 설계도(medievalhousenointerior.schem) 양식으로 통일.

사용자 11/19: "로비마을의 건축물 디자인을 해당 파일의 양식과 디자인으로 통일. 입구를 막고 있는 블럭, 창문의 격자, 창문 오류를 잡아서 수정".
- 양식은 9차(lobby9.py)와 같음: 짙은 참나무 벽·가문비 기둥·석벽돌 기단, 심층암 타일 지붕 + 석벽돌 박공 테·용마루·마루,
  망사르드 평지붕(난간·천창), 탑 뾰족 지붕·둥근 탑 고깔, 지붕창, 베란다, 내민 창, 석벽돌 굴뚝.
- 9차에서 고친 것(entrycheck.py 검사로 찾음):
  1) 창 격자: 벽 면(직선 구간)마다 창을 가운데 기준 대칭으로 4칸 간격 배치, 창 사이 가운데에 기둥.
     같은 면은 모든 층이 같은 창 줄을 씀(아래층 줄을 위층이 이어 받음). 지붕창도 맨 위층 창 줄 위에.
  2) 창 오류: 다른 날개 지붕 밑·탑 속을 보는 창은 만들지 않음. 내민 창은 모서리 기둥으로 유리판 양끝을 받침
     (9차는 양끝이 허공이라 반쪽 판·T자 판). 마지막에 검사해서 남은 막힌 창·외톨이·반쪽 판은 벽으로 바꿈.
  3) 입구: 문은 창·기둥·사다리·내민 창·작은 탑 자리를 피해 놓고, 문 앞뒤 두 칸 높이를 비우고 앞 발밑을 깔고,
     베란다 기둥·난간은 문 앞을 비움. 마지막에 검사해서 막힌 것은 치움(구조 벽이면 문을 옮김).
- 로비 모양 건물 20종(lobby5.SHAPES 의 배치·용도·실내 그대로)과 시가지(5차 배치)를 이 양식으로 다시 지음.
"""
import math
from kit2 import Build, st, stairs, slab, log, door, disk, ring, name_of
import lobby5 as L5
from leakcheck import repair_half_gaps
from lobby5 import DIR4
from lobby9 import place_roof2, WALL, POST, FLOOR, STONE, N8, st_opp
import entrycheck as EC

YS = [0, 5, 9, 13, 17, 21, 25, 29, 33]
PAVE = L5.PAVE


def _runs(P, FL, f):
    """face f 쪽으로만 바깥인 둘레 칸을 직선 구간으로 묶음. 반환 [(plane, a, b)] (plane = 고정 좌표, a..b = 따라가는 좌표)."""
    dx, dz = DIR4[f]
    cs = []
    for (x, z) in P:
        outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in FL]
        if outs == [f]:
            cs.append((x, z))
    alongx = f in ('north', 'south')
    groups = {}
    for (x, z) in cs:
        plane, pos = (z, x) if alongx else (x, z)
        groups.setdefault(plane, []).append(pos)
    out = []
    for plane, ps in groups.items():
        ps.sort()
        a = prev = ps[0]
        for p in ps[1:] + [None]:
            if p is None or p != prev + 1:
                out.append((plane, a, prev))
                if p is not None:
                    a = p
            if p is not None:
                prev = p
    return out


def _cols(a, b):
    """구간 a..b 의 창 기둥(가운데 대칭, 4칸 간격)과 기둥 자리."""
    L = b - a + 1
    if L < 3:
        return [], []
    nw = max(1, (L + 1) // 4)
    span = 4 * (nw - 1)
    start = a + (L - 1 - span) // 2
    wins = [start + 4 * i for i in range(nw)]
    posts = sorted({w + s for w in wins for s in (-2, 2) if a + 1 <= w + s <= b - 1})
    return wins, posts


def _cell(f, plane, pos):
    return (pos, plane) if f in ('north', 'south') else (plane, pos)


def build10(name, seed, wings, sq_tower=None, round_towers=(), turrets=(), porches=(), bays=(), arcades=(), passages=(),
            balconies=(), shopfronts=(), chim=2, dormers=True):
    """wings: [(x0,z0,x1,z1,층수,지붕,기울기)] 지붕 'gable'|'mansard'|'hip'.
    sq_tower: (cx,cz,h,더 올릴 층) 네모 탑. round_towers: [(cx,cz,r,더 높이)] 둥근 탑(5차 탑 자리).
    turrets: [(cx,cz)] 작은 둥근 탑. porches: [(날개, 면, 깊이)], bays: [(날개, 면)],
    arcades: [(날개, 면)] 1층 기둥 회랑, passages: [(날개, 'x'|'z', 가운데, 폭)], balconies: [(날개, 면, 층)],
    shopfronts: [(날개, 면)] 1층 진열창."""
    b = Build(name, seed)
    rng = b.rng
    ys = YS
    cells = {}
    for (x0, z0, x1, z1, n, *_r) in wings:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cells[(x, z)] = max(cells.get((x, z), 0), n)
    F = set(cells)
    nmax = max(cells.values())
    tw = set()
    if sq_tower:
        tcx, tcz, th, tex = sq_tower
        tw = {(x, z) for x in range(tcx - th, tcx + th + 1) for z in range(tcz - th, tcz + th + 1)}
    rtw = set()
    for (cx, cz, r, ex) in round_towers:
        rtw |= set(disk(cx, cz, r))
    for (x, z) in F:
        b.set(x, -2, z, STONE); b.set(x, -1, z, FLOOR)
    # ---------- 면 배치(창 줄·기둥 줄): 같은 면은 아래층 줄을 위층이 이어 받음 ----------
    perim, runs = {}, {}
    colmap = {}          # (face, plane) -> [(a, b, wins, posts)]
    for lv in range(nmax):
        FL = {c for c in F if cells[c] > lv}
        P = {c for c in FL if any((c[0] + dx, c[1] + dz) not in FL for dx, dz in N8)}
        perim[lv] = (FL, P)
        for f in DIR4:
            for (plane, a, b_) in _runs(P, FL, f):
                key = (f, plane)
                hit = None
                for (pa, pb, w, p) in colmap.get(key, []):
                    if pa <= a and b_ <= pb:
                        hit = ([q for q in w if a <= q <= b_], [q for q in p if a + 1 <= q <= b_ - 1])
                        break
                if hit is None:
                    # 아래층 구간과 겹치는 자리는 아래층 창·기둥 줄을 그대로 이어 받고, 새로 생긴 자리만 새로 나눔
                    iw, ip, cov = [], [], set()
                    for (pa, pb, w0, p0) in colmap.get(key, []):
                        if pb < a or pa > b_:
                            continue
                        iw += [q for q in w0 if a <= q <= b_]
                        ip += [q for q in p0 if a + 1 <= q <= b_ - 1]
                        cov |= set(range(max(a, pa), min(b_, pb) + 1))
                    w, p = list(iw), list(ip)
                    seg = [q for q in range(a, b_ + 1) if q not in cov]
                    segs, cur = [], []
                    for q in seg:
                        if cur and q != cur[-1] + 1:
                            segs.append(cur); cur = []
                        cur.append(q)
                    if cur:
                        segs.append(cur)
                    for sg in segs:
                        sw, sp = _cols(sg[0] - (1 if sg[0] > a else 0), sg[-1] + (1 if sg[-1] < b_ else 0))
                        w += [q for q in sw if all(abs(q - r) >= 3 for r in iw)]
                        p += [q for q in sp if q not in w and all(abs(q - r) >= 2 for r in iw)]
                    w, p = sorted(set(w)), sorted(set(p) - set(w))
                    colmap.setdefault(key, []).append((a, b_, w, p))
                    hit = (w, p)
                runs.setdefault(lv, []).append((f, plane, a, b_, hit[0], hit[1]))
    postset, winset = {}, {}
    for lv, rs in runs.items():
        for (f, plane, a, b_, w, p) in rs:
            for q in p:
                postset[(lv, _cell(f, plane, q))] = 1
            for q in w:
                winset[(lv, _cell(f, plane, q))] = f
    # ---------- 벽 ----------
    for lv in range(nmax):
        FL, P = perim[lv]
        y0, y1 = ys[lv], ys[lv + 1] - 1
        for (x, z) in P:
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            corner = len(outs) != 1
            post = corner or (lv, (x, z)) in postset
            along = 'x' if any(d in ('north', 'south') for d in outs) else 'z'
            for y in range(y0, y1 + 1):
                if lv == 0 and y <= 1:
                    s_ = STONE
                elif corner and lv == 0:
                    s_ = STONE
                elif post:
                    s_ = log(POST, 'y')
                elif y == y1:
                    s_ = log(POST, along)
                else:
                    s_ = WALL
                b.set(x, y, z, s_)
        for c in FL - P:
            b.set(c[0], y1, c[1], FLOOR)
    # 층 사이 석벽돌 띠
    if nmax >= 2:
        FL, P = perim[1]
        for (x, z) in P:
            for d, (dx, dz) in DIR4.items():
                q = (x + dx, z + dz)
                if q in F:
                    continue
                if (q[0], ys[1] - 1, q[1]) not in b.b:
                    b.set(q[0], ys[1] - 1, q[1], stairs('stone_brick', st_opp(d), 'top'))
    # ---------- 지붕 ----------
    S, role, owner = {}, {}, {}
    for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
        ex0, ez0, ex1, ez1 = x0 - 1, z0 - 1, x1 + 1, z1 + 1
        base = 2 * (ys[n] - 1) + 2
        along_x = (x1 - x0) >= (z1 - z0)
        half_w = ((ez1 - ez0) if along_x else (ex1 - ex0)) // 2
        for x in range(ex0, ex1 + 1):
            for z in range(ez0, ez1 + 1):
                if cells.get((x, z), 0) > n or (x, z) in tw or (x, z) in rtw:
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
                        r = 'stone' if d == cap else 'wood'
                    if kind == 'hip' and d == min((ex1 - ex0) // 2, (ez1 - ez0) // 2):
                        r = 'stone'
                if s > S.get((x, z), -999):
                    S[(x, z)] = s; role[(x, z)] = r; owner[(x, z)] = wi
    # 지붕창: 맨 위층 창 줄 위(한 줄 걸러), 날개 끝 3칸 안쪽
    dorm_front = []
    if dormers:
        for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
            if kind == 'hip':
                continue
            along_x = (x1 - x0) >= (z1 - z0)
            faces = (['north', 'south'] if along_x else ['east', 'west']) if kind == 'gable' else list(DIR4)
            base = 2 * (ys[n] - 1) + 2
            for face in faces:
                dx, dz = DIR4[face]
                fixed = {'south': z1, 'north': z0, 'east': x1, 'west': x0}[face]
                lo, hi = ((x0 + 3, x1 - 3) if face in ('north', 'south') else (z0 + 3, z1 - 3))
                cols = []
                for (f, plane, a, b_, w, p) in runs.get(n - 1, []):
                    if f == face and plane == fixed:
                        cols += [q for q in w if lo <= q <= hi]
                cols.sort()
                picked = []
                for q in cols:
                    if not picked or q - picked[-1] >= 8:
                        picked.append(q)
                for q in picked:
                    wx, wz = _cell(face, fixed, q)
                    if cells.get((wx + dx, wz + dz), 0) or any(math.hypot(wx - a, wz - c) < 5 for (a, c) in turrets) \
                            or (wx, wz) in tw or any(math.hypot(wx - a, wz - c) < r + 3 for (a, c, r, e) in round_towers):
                        continue
                    ok, add = True, {}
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
    for (tcx_, tcz_) in turrets:
        for c in disk(tcx_, tcz_, 2):
            S.pop(c, None)
    top = place_roof2(b, S, role)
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
    upper_panes = []                                   # 박공·지붕창 유리: 바로 아래층 같은 줄에 창이 없으면 나중에 벽으로
    # 박공 삼각벽 창: 아래층 창 줄과 같은 자리(삼각벽이 그 자리에서 3칸 이상 높을 때만)
    for (x0, z0, x1, z1, n, kind, pitch) in wings:
        if kind != 'gable':
            continue
        along_x = (x1 - x0) >= (z1 - z0)
        ends = (('west', x0), ('east', x1)) if along_x else (('north', z0), ('south', z1))
        for face, fixed in ends:
            cols = [q for (f, plane, a, b_, w, p) in runs.get(n - 1, []) if f == face and plane == fixed for q in w]
            dx, dz = DIR4[face]
            for q in cols:
                ex, ez = _cell(face, fixed, q)
                if (ex + dx, ez + dz) in F:
                    continue
                yt = top.get((ex, ez))
                if yt and yt - ys[n] >= 4:
                    for y in (ys[n] + 1, ys[n] + 2):
                        b.set(ex, y, ez, 'glass_pane')
                    upper_panes.append((ex, ez, n, [ys[n] + 1, ys[n] + 2]))
    for (wx, wz, face, n) in dorm_front:
        sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
        for o in (-1, 0, 1):
            x, z = wx + sx * o, wz + sz * o
            yt = top.get((x, z), ys[n])
            for y in range(ys[n], yt):
                b.set(x, y, z, 'glass_pane' if o == 0 and y in (ys[n], ys[n] + 1) else (log(POST, 'y') if o else WALL))
        upper_panes.append((wx, wz, n, [ys[n], ys[n] + 1]))
    # 망사르드 평지붕: 난간 + 천창
    for wi, (x0, z0, x1, z1, n, kind, pitch) in enumerate(wings):
        if kind != 'mansard':
            continue
        smax = max(S[q] for q in S if owner.get(q) == wi)
        flat = [c for c, r in role.items() if owner.get(c) == wi and r in ('stone', 'wood') and c in top and S[c] == smax]
        if not flat:
            continue
        fx0 = min(c[0] for c in flat); fx1 = max(c[0] for c in flat)
        fz0 = min(c[1] for c in flat); fz1 = max(c[1] for c in flat)
        yt = max(top[c] for c in flat)
        for (x, z) in flat:
            if x in (fx0, fx1) or z in (fz0, fz1):
                b.set(x, yt + 1, z, 'dark_oak_fence')
            else:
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
    if sq_tower:
        _square_tower(b, sq_tower, tw, F, cells, nmax)
    # ---------- 둥근 탑(5차 탑 자리) ----------
    for (cx, cz, r, ex) in round_towers:
        _round_tower(b, cx, cz, r, ys[nmax] + ex, F, cells, perim)
    # ---------- 작은 둥근 탑 ----------
    for (cx, cz) in turrets:
        _turret(b, cx, cz, F, cells, perim, nmax)
    # ---------- 1층 통로·회랑 ----------
    opened = set()
    for (ri, ax, c, w) in passages:
        x0, z0, x1, z1, n, *_r = wings[ri]
        h = w // 2
        rngp = range(z0, z1 + 1) if ax == 'z' else range(x0, x1 + 1)
        for t in rngp:
            for u in range(c - h, c + h + 1):
                x, z = (u, t) if ax == 'z' else (t, u)
                for y in range(0, 4):
                    b.set(x, y, z, None)
                b.set(x, -1, z, 'stone_bricks' if (x + z) % 2 else 'polished_andesite')
                opened.add((x, z))
            for u in (c - h - 1, c + h + 1):
                x, z = (u, t) if ax == 'z' else (t, u)
                for y in range(0, 4):
                    b.set(x, y, z, STONE)
            if ax == 'z':
                b.set(c - h, 3, t, stairs('stone_brick', 'west', 'top')); b.set(c + h, 3, t, stairs('stone_brick', 'east', 'top'))
            else:
                b.set(t, 3, c - h, stairs('stone_brick', 'north', 'top')); b.set(t, 3, c + h, stairs('stone_brick', 'south', 'top'))
    arc_faces = set()
    for (ri, face) in arcades:
        x0, z0, x1, z1, n, *_r = wings[ri]
        for (f, plane, a, b_, w, p) in runs.get(0, []):
            if f != face:
                continue
            for q in range(a, b_ + 1):
                x, z = _cell(f, plane, q)
                if not (x0 <= x <= x1 and z0 <= z <= z1):
                    continue
                arc_faces.add((x, z))
                if (q - a) % 3 == 0 or q == b_:
                    for y in range(0, 4):
                        b.set(x, y, z, STONE)                       # 석벽돌 기둥
                else:
                    for y in range(0, 3):
                        b.set(x, y, z, None)
                    b.set(x, 3, z, stairs('stone_brick', face, 'top'))
                    opened.add((x, z))
    # ---------- 사다리(가장 높은 날개) ----------
    best = max(wings, key=lambda w_: w_[4])
    x0, z0, x1, z1, n, *_ = best
    lx, lz = x0 + 1, z0 + 2
    for y in range(0, ys[n]):
        b.set(lx, y, lz, st('ladder', facing='east', waterlogged=False))
        b.set(x0, y, lz, log(POST, 'y') if y > 1 else STONE)
    winset.pop((0, (x0, lz)), None)
    for lv in range(1, n):
        winset.pop((lv, (x0, lz)), None)
    reserved = {(lx, lz), (x0, lz)}
    # ---------- 문 ----------
    shop_cells = set()
    for (ri, face) in shopfronts:
        x0_, z0_, x1_, z1_, *_r = wings[ri]
        for (f, plane, a, b_, w, p) in runs.get(0, []):
            if f == face:
                for q in range(a, b_ + 1):
                    x, z = _cell(f, plane, q)
                    if x0_ <= x <= x1_ and z0_ <= z <= z1_:
                        shop_cells.add((x, z))
    bay_cells = {}
    for (wi, face) in bays:
        x0_, z0_, x1_, z1_, *_r = wings[wi]
        cands = [(abs(q - (a + b_) / 2), f, plane, q) for (f, plane, a, b_, w, p) in runs.get(0, []) if f == face
                 for q in w if (x0_ <= _cell(f, plane, q)[0] <= x1_ and z0_ <= _cell(f, plane, q)[1] <= z1_) and a + 2 <= q <= b_ - 2]
        if cands:
            _, f, plane, q = min(cands)
            for o in range(-2, 3):
                bay_cells[_cell(f, plane, q + o)] = (f, plane, q, o)
    porch_faces = {(wi, face) for (wi, face, dep) in porches}
    door_list = []

    def door_ok(x, z, f):
        dx, dz = DIR4[f]
        o = (x + dx, z + dz); i = (x - dx, z - dz)
        if o in F or (x, z) in opened or (x, z) in shop_cells or (x, z) in bay_cells or (x, z) in reserved or i in reserved:
            return False
        if any(math.hypot(x - a, z - c) < 3.5 for (a, c) in turrets) or (x, z) in tw or (x, z) in rtw:
            return False
        if any(math.hypot(o[0] - a, o[1] - c) <= r + 0.5 for (a, c, r, e) in round_towers):
            return False
        if b.b.get((x, 0, z)) is None or name_of(b.b[(x, 0, z)]) not in (STONE, WALL, POST):
            return False
        if b.b.get((i[0], 0, i[1])) is not None or b.b.get((i[0], 1, i[1])) is not None:
            return False
        return True
    for f in ('south', 'north', 'east', 'west'):
        rs = sorted([r_ for r_ in runs.get(0, []) if r_[0] == f], key=lambda r_: -(r_[3] - r_[2]))
        need = 2 if f == 'south' and rs and rs[0][3] - rs[0][2] >= 22 else 1
        if f != 'south' and not any(pf == f for (_, pf) in porch_faces) and len(door_list) >= 3:
            continue
        got = 0
        for (f_, plane, a, b_, w, p) in rs:
            if b_ - a < 3:
                continue
            # 11/21 "창문과 출입문의 열을 맞출 것": 문은 창 기둥 줄(위층 창 바로 아래)에 먼저 놓고, 안 되면 예전처럼 빈 벽
            cand_w = [q for q in w if a < q < b_]
            cand_o = [q for q in range(a + 1, b_) if q not in w and q not in p]
            mid = (a + b_) / 2
            if need == 2:
                targets = [a + (b_ - a) / 4, b_ - (b_ - a) / 4]
            else:
                targets = [mid]
            for tg in targets:
                for q in sorted(cand_w, key=lambda q: abs(q - tg)) + sorted(cand_o, key=lambda q: abs(q - tg)):
                    x, z = _cell(f, plane, q)
                    if door_ok(x, z, f) and all(abs(x - u) + abs(z - v) > 4 for (u, v, _) in door_list):
                        door_list.append((x, z, f)); got += 1
                        break
            if got >= need:
                break
    for (x, z, f) in door_list:
        dx, dz = DIR4[f]
        door(b, x, 0, z, f, 'dark_oak')
        b.set(x, 2, z, WALL if b.b.get((x, 2, z)) != STONE else STONE)
        for yy in (0, 1):
            b.set(x + dx, yy, z + dz, None)
            b.set(x - dx, yy, z - dz, None)
        if (x + dx, -1, z + dz) not in b.b:
            b.set(x + dx, -1, z + dz, STONE)
        reserved |= {(x, z), (x + dx, z + dz), (x - dx, z - dz)}
    # ---------- 진열창 ----------
    for (x, z) in shop_cells:
        if (x, z) in reserved or (0, (x, z)) in postset:
            continue
        outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in F]
        if len(outs) != 1:
            continue
        face = outs[0]; dx, dz = DIR4[face]
        b.set(x, 1, z, 'glass_pane'); b.set(x, 2, z, 'glass_pane'); b.set(x, 3, z, WALL)
        b.set(x + dx, 3, z + dz, st('dark_oak_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
        winset.pop((0, (x, z)), None)
    # ---------- 베란다 ----------
    for (wi, face, depth) in porches:
        x0_, z0_, x1_, z1_, n_, *_r = wings[wi]
        dx, dz = DIR4[face]
        if face in ('north', 'south'):
            pl = list(range(x0_ - 1, x1_ + 2)); fixed = z1_ if face == 'south' else z0_
            cell = lambda p_, k: (p_, fixed + dz * k)
            dcol = [x for (x, z, f) in door_list if f == face and z == fixed]
        else:
            pl = list(range(z0_ - 1, z1_ + 2)); fixed = x1_ if face == 'east' else x0_
            cell = lambda p_, k: (fixed + dx * k, p_)
            dcol = [z for (x, z, f) in door_list if f == face and x == fixed]
        yr = ys[1] - 1
        for i, p_ in enumerate(pl):
            near_door = any(abs(p_ - d) <= 1 for d in dcol)
            for k in range(1, depth + 2):
                x, z = cell(p_, k)
                if (x, z) in F or any(math.hypot(x - a, z - c) < 3 for (a, c) in turrets) or (x, z) in rtw:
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
                    post = (i % 3 == 0 or i == len(pl) - 1) and not near_door
                    if post:
                        for y in range(0, yr):
                            b.set(x, y, z, 'dark_oak_fence' if y < yr - 1 else log(POST, 'y'))
                    else:
                        b.set(x, yr - 1, z, 'dark_oak_fence')
                        if not near_door:
                            b.set(x, 0, z, 'dark_oak_fence')
                if near_door:
                    reserved.add((x, z))
    # ---------- 내민 창(모서리 기둥이 유리판 양끝을 받침) ----------
    for (x, z), (f, plane, q, o) in bay_cells.items():
        dx, dz = DIR4[f]
        ox, oz = x + dx, z + dz
        b.set(ox, -1, oz, FLOOR); b.set(ox, -2, oz, STONE); b.set(ox, 0, oz, STONE)
        for y in (1, 2, 3):
            b.set(ox, y, oz, log(POST, 'y') if abs(o) == 2 else 'glass_pane')
            if abs(o) <= 1:
                b.set(x, y, z, None)
        b.set(ox, 4, oz, stairs('deepslate_tile', st_opp(f)) if abs(o) < 2 else slab('stone_brick'))
        winset.pop((0, (x, z)), None)
    # ---------- 창(층마다 같은 줄, 다른 날개 지붕 밑·탑 속은 만들지 않음) ----------
    door_cells = {(x, z) for (x, z, f) in door_list}
    for (lv, (x, z)), f in winset.items():
        if ((x, z) in reserved and not (lv > 0 and (x, z) in door_cells)) or (x, z) in opened or (x, z) in tw or (x, z) in rtw or (x, z) in bay_cells:
            continue
        if lv == 0 and ((x, z) in shop_cells or (x, z) in arc_faces):
            continue
        dx, dz = DIR4[f]
        ox, oz = x + dx, z + dz
        wy, h = (ys[lv] + 1, 3) if lv == 0 else (ys[lv], 3)
        if (ox, oz) in F:
            continue
        if any((x - dx, y, z - dz) in b.b for y in range(wy, wy + h)):
            continue                                    # 창 안쪽이 탑 벽·굴뚝 등으로 막힘
        if any(math.hypot(ox - a, oz - c) <= 2.5 for (a, c) in turrets) or (ox, oz) in rtw:
            continue
        if any((ox, y, oz) in b.b and not name_of(b.b[(ox, y, oz)]).endswith(('_trapdoor', '_stairs', '_slab'))
               for y in range(wy, wy + h)):
            continue
        if any(name_of(b.b.get((x, y, z), '')) not in (WALL, POST) for y in range(wy, wy + h)):
            continue
        for dy in range(h):
            b.set(x, wy + dy, z, 'glass_pane')
        if (ox, wy - 1, oz) not in b.b:
            b.set(ox, wy - 1, oz, stairs('stone_brick', st_opp(f), 'top'))
        if (ox, wy + h, oz) not in b.b:
            b.set(ox, wy + h, oz, st('dark_oak_trapdoor', facing=f, half='top', open=False, powered=False, waterlogged=False))
    # 박공·지붕창 유리: 아래층 같은 줄에 창이 없으면(사다리·통로·탑 때문에 빠진 줄) 벽으로 → 격자 맞춤
    for (x, z, n, yl) in upper_panes:
        if name_of(b.b.get((x, ys[n - 1] + 1, z), '')) != 'glass_pane':
            for y in yl:
                if name_of(b.b.get((x, y, z), '')) == 'glass_pane':
                    b.set(x, y, z, WALL)
    # ---------- 발코니 ----------
    for (ri, face, lv) in balconies:
        x0_, z0_, x1_, z1_, n_, *_r = wings[ri]
        lv = min(lv, n_ - 1)
        dx, dz = DIR4[face]
        y = ys[lv] - 1
        for (f, plane, a, b_, w, p) in runs.get(lv, []):
            if f != face:
                continue
            for q in range(a, b_ + 1):
                x, z = _cell(f, plane, q)
                if not (x0_ - 1 <= x <= x1_ + 1 and z0_ - 1 <= z <= z1_ + 1):
                    continue
                ox, oz = x + dx, z + dz
                if (ox, oz) in F:
                    continue
                b.set(ox, y, oz, slab('dark_oak', 'top'))
                if (ox, y + 1, oz) not in b.b:
                    b.set(ox, y + 1, oz, 'dark_oak_fence')
                if (ox, y - 1, oz) not in b.b:
                    b.set(ox, y - 1, oz, stairs('dark_oak', st_opp(face), 'top'))
    # ---------- 굴뚝 ----------
    inner = sorted(c for c in F if all((c[0] + dx, c[1] + dz) in F for dx, dz in N8) and c not in tw and c not in rtw
                   and all(math.hypot(c[0] - a, c[1] - q) > 4 for (a, q) in turrets) and (c[0], 0, c[1]) not in b.b
                   and c not in reserved and c not in opened and abs(c[0] - lx) + abs(c[1] - lz) > 2 and role.get(c) == 'deep'
                   and all(abs(c[0] - u) + abs(c[1] - v) > 3 for (u, v, _) in door_list)
                   and not any(name_of(b.b.get((c[0] + dx, y, c[1] + dz), '')) == 'glass_pane'
                               for dx, dz in N8 for y in range(0, YS[nmax] + 2)))   # 창 바로 안쪽엔 굴뚝 없음
    for i in range(chim):
        if not inner:
            break
        x, z = rng.choice(inner)
        tp = top.get((x, z), ys[nmax]) + 3
        for y in range(0, tp):
            b.set(x, y, z, STONE)
        b.set(x, tp, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
        inner = [c for c in inner if abs(c[0] - x) + abs(c[1] - z) > 6]
    info = dict(F=F, cells=cells, ys=ys, doors=door_list, reserved=reserved, opened=opened)
    return b, info


def _square_tower(b, tower, tw, F, cells, nmax):
    ys = YS
    tcx, tcz, th, tex = tower
    ytop = ys[min(nmax + tex, len(ys) - 1)]
    beams = [v - 1 for v in ys[1:]]
    for y in range(0, ytop):
        for (x, z) in tw:
            edge = abs(x - tcx) == th or abs(z - tcz) == th
            cornr = abs(x - tcx) == th and abs(z - tcz) == th
            if edge:
                if y <= 1 or cornr:
                    s_ = STONE
                elif y in beams:
                    s_ = log(POST, 'x' if abs(z - tcz) == th else 'z')
                else:
                    s_ = WALL
                b.set(x, y, z, s_)
            else:
                b.set(x, y, z, FLOOR if y in beams or y == ytop - 1 else None)
    for (x, z) in tw:
        b.set(x, -1, z, FLOOR); b.set(x, -2, z, STONE)
    # 탑과 건물 잇는 문간(층마다, 건물 안쪽 칸과 맞닿는 탑 벽 가운데)
    for face, (dx, dz) in DIR4.items():
        if face == 'north':
            continue                                    # 북쪽 벽은 사다리를 받침
        x, z = tcx + dx * th, tcz + dz * th
        q = (x + dx, z + dz)
        for lv in range(nmax):
            if q in F and cells[q] > lv:
                y0 = ys[lv]
                b.set(x, y0, z, None); b.set(x, y0 + 1, z, None)
    for lv in range(1, len(ys)):
        y0 = ys[lv]
        if y0 + 2 >= ytop:
            break
        for face, (dx, dz) in DIR4.items():
            if face == 'north':
                continue
            x, z = tcx + dx * th, tcz + dz * th
            q = (x + dx, z + dz)
            if q in F and y0 < YS[cells[q]] + 6:
                continue                                # 건물 안이나 지붕 밑을 보는 창은 만들지 않음
            for yy in range(y0, y0 + 3):
                b.set(x, yy, z, 'glass_pane')
            if (x + dx, y0 + 3, z + dz) not in b.b:
                b.set(x + dx, y0 + 3, z + dz, st('dark_oak_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
    for y in range(0, ytop - 1):
        b.set(tcx, y, tcz - th + 1, st('ladder', facing='south', waterlogged=False))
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


def _round_tower(b, cx, cz, r, ytop, F, cells, perim):
    """둥근 탑: 석벽돌 기단, 짙은 참나무 벽 + 가문비 기둥, 층마다 같은 자리 창(동·서·남), 석벽돌 처마 + 심층암 고깔."""
    ys = YS
    beams = [v - 1 for v in ys[1:]] + list(range(ys[-1] + 3, ytop, 4))
    rg = list(ring(cx, cz, r)); dk = set(disk(cx, cz, r - 1))
    for y in range(0, ytop):
        for (x, z) in rg:
            b.set(x, y, z, STONE if y <= 1 else (log(POST, 'y') if (x, z) in ((cx + r, cz + 1), (cx + r, cz - 1), (cx - r, cz + 1),
                                                                            (cx - r, cz - 1), (cx + 1, cz + r), (cx - 1, cz + r),
                                                                            (cx + 1, cz - r), (cx - 1, cz - r)) else WALL))
        for (x, z) in dk:
            b.set(x, y, z, FLOOR if (y in beams or y == ytop - 1) else None)
    for (x, z) in disk(cx, cz, r):
        b.set(x, -1, z, FLOOR); b.set(x, -2, z, STONE)
    # 건물과 잇는 문간: 탑 벽 칸 중 바깥쪽 이웃이 건물 안쪽(둘레 아님)인 칸
    FL0, P0 = perim[0]
    links = 0
    for (x, z) in sorted(rg, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cz) ** 2):
        if abs(x - cx) <= 1 and z == cz - r:
            continue                                    # 사다리 받치는 북쪽 벽
        for dx, dz in DIR4.values():
            q = (x + dx, z + dz)
            if q in dk or q in rg:
                continue
            if q in F and q not in P0 and links < 1:
                for lv in range(cells[q]):
                    y0 = ys[lv]
                    b.set(x, y0, z, None); b.set(x, y0 + 1, z, None)
                links += 1
    # 창: 동·서·남 세 점, 층마다(건물 안을 보는 자리는 건너뜀)
    yl = [ys[i] for i in range(1, len(ys)) if ys[i] + 3 < ytop] + list(range(ys[-1] + 4, ytop - 3, 4))
    for y0 in yl:
        for (x, z, f) in ((cx + r, cz, 'east'), (cx - r, cz, 'west'), (cx, cz + r, 'south')):
            dx, dz = DIR4[f]
            q = (x + dx, z + dz)
            if q in F and y0 < ys[cells[q]] + 6:
                continue
            for yy in (y0, y0 + 1, y0 + 2):
                b.set(x, yy, z, 'glass_pane')
    for y in range(0, ytop - 1):
        b.set(cx, y, cz - r + 1, st('ladder', facing='south', waterlogged=False))
    if not links:
        x, z = cx, cz + r
        door(b, x, 0, z, 'south', 'dark_oak')
        b.set(x, 2, z, WALL)
        b.set(x, -1, z + 1, STONE)
        for yy in (0, 1):
            b.set(x, yy, z + 1, None); b.set(x, yy, z - 1, None)
    # 처마 + 고깔
    for (x, z) in ring(cx, cz, r + 1):
        dx, dz = x - cx, z - cz
        f = ('east' if dx < 0 else 'west') if abs(dx) >= abs(dz) else ('south' if dz < 0 else 'north')
        if (x, ytop - 1, z) not in b.b:
            b.set(x, ytop - 1, z, stairs('stone_brick', f, 'top'))
    R = r + 1
    CS, CR = {}, {}
    H = 2.3 * R + 2
    for (x, z) in disk(cx, cz, R):
        e = max(0.0, min(1.0, (R + 0.5 - math.hypot(x - cx, z - cz)) / (R + 0.5)))
        CS[(x, z)] = 2 * ytop + 1 + int(round(2 * H * e ** 1.5))
        CR[(x, z)] = 'stone' if math.hypot(x - cx, z - cz) > R - 0.6 else 'deep'
    ct = place_roof2(b, CS, CR)
    pk = max(ct.values())
    b.set(cx, pk + 1, cz, 'dark_oak_planks')
    b.set(cx, pk + 2, cz, 'deepslate_tile_wall')
    b.set(cx, pk + 3, cz, st('lightning_rod', facing='up', powered=False, waterlogged=False))


def _turret(b, cx, cz, F, cells, perim, nmax):
    ys = YS
    n = cells.get((cx, cz), max([cells.get((cx + dx, cz + dz), 0) for dx, dz in N8] + [1]))
    ytop = ys[n] + 3
    FLn = perim[min(n, nmax) - 1][0]
    for y in range(0, ytop):
        for (x, z) in ring(cx, cz, 2):
            if (x, z) in F and y < ys[n] and (x, z) in FLn:
                continue
            b.set(x, y, z, STONE if y <= 1 else (log(POST, 'y') if (x + z) % 3 == 0 else WALL))
        for (x, z) in disk(cx, cz, 1):
            if (x, z) in F and y < ys[n]:
                continue
            b.set(x, y, z, FLOOR if y in (-1, ys[n] - 1, ytop - 1) else None)
    for (x, z) in disk(cx, cz, 2):
        if (x, -1, z) not in b.b:
            b.set(x, -1, z, FLOOR); b.set(x, -2, z, STONE)
    # 작은 탑 창: 꼭대기 층(지붕 위로 솟은 부분)만, 바깥 세 방향
    for (x, z, f) in ((cx + 2, cz, 'east'), (cx - 2, cz, 'west'), (cx, cz + 2, 'south'), (cx, cz - 2, 'north')):
        dx, dz = DIR4[f]
        if (x + dx, z + dz) in F:
            continue
        for y in (ys[n], ys[n] + 1):
            b.set(x, y, z, 'glass_pane')
    CS, CR = {}, {}
    r, H = 3, 9
    for (x, z) in disk(cx, cz, r):
        e = max(0.0, min(1.0, (r + 0.5 - math.hypot(x - cx, z - cz)) / (r + 0.5)))
        CS[(x, z)] = 2 * ytop + 1 + int(round(2 * H * e ** 1.5))
        CR[(x, z)] = 'stone' if math.hypot(x - cx, z - cz) > r - 0.6 else 'deep'
    ct = place_roof2(b, CS, CR)
    pk = max(ct.values())
    b.set(cx, pk + 1, cz, 'deepslate_tile_wall')
    b.set(cx, pk + 2, cz, st('lightning_rod', facing='up', powered=False, waterlogged=False))


# ---------------- 마무리: 틈 보수 → 입구·창 검사로 남은 것 고침 ----------------
STRUCT = ('_planks', '_bricks', '_log', 'deepslate_tiles', 'stone_bricks', '_wall', 'glass_pane', '_door')


def fix_entries_windows(b, info):
    """검사(entrycheck)로 남은 문제를 고친다. 반환: 고친 수 목록."""
    log_ = {'문 앞뒤 치움': 0, '문 발밑 깔기': 0, '막힌 창→벽': 0, '외톨이·반쪽 판→벽': 0, '갈래 판→벽': 0}
    for _ in range(3):
        di = EC.door_issues(b.b)
        changed = False
        for (dpos, kind, q, s) in di:
            if '막힘' in kind and s is not None and not any(t in name_of(s) for t in ('_planks', '_bricks', '_log', 'deepslate_tiles')):
                b.set(*q, None); log_['문 앞뒤 치움'] += 1; changed = True
            elif '발밑' in kind:
                b.set(*q, STONE); log_['문 발밑 깔기'] += 1; changed = True
        b.connect()
        wi = EC.window_issues(b.b)
        for (p, kind, d) in wi:
            if kind == '막힘':
                b.set(*p, WALL); log_['막힌 창→벽'] += 1; changed = True
            elif kind in ('외톨이', '반쪽'):
                b.set(*p, WALL); log_['외톨이·반쪽 판→벽'] += 1; changed = True
            elif kind == '갈래':
                b.set(*p, WALL); log_['갈래 판→벽'] += 1; changed = True
        b.connect()
        if not changed:
            break
    return log_


def finish10(b, info):
    # 통로·회랑 입구 칸에 실내 소품이 놓였으면 치움(입구 막힘)
    n_clear = 0
    for (x, z) in info.get('opened', ()):
        for y in (0, 1, 2):
            if (x, y, z) in b.b:
                b.set(x, y, z, None); n_clear += 1
    repair_half_gaps(b)
    b.connect()
    b.fixlog = fix_entries_windows(b, info)
    b.fixlog['통로 소품 치움'] = n_clear
    repair_half_gaps(b)
    return _orig_finish(b, info)


_orig_finish = L5.finish


# ---------------- 집 8종(9차와 같은 배치) ----------------
BARREL, CHEST, SHELF, LECTERN = L5.BARREL, L5.CHEST, L5.SHELF, L5.LECTERN


def _h(title, seed, wings, items=(), items2=(), **kw):
    b, I = build10(title, seed, wings, **kw)
    if items:
        L5.interior(b, I, list(items))
    if items2:
        L5.interior(b, I, list(items2), lv=1)
    return finish10(b, I)


HOUSES = [
    ('lob10_h1_cottage', '로비 10차 박공집', lambda: _h('로비 10차 박공집', 901, [(0, 0, 10, 14, 2, 'gable', 3)],
                                                    ['TABLE', BARREL, CHEST, 'crafting_table'], porches=[(0, 'south', 3)], bays=[(0, 'east')], chim=1)),
    ('lob10_h2_l_house', '로비 10차 ㄱ자 집', lambda: _h('로비 10차 ㄱ자 집', 902, [(0, 0, 20, 9, 2, 'gable', 3), (11, 0, 20, 20, 2, 'gable', 3)],
                                                     ['TABLE', BARREL, CHEST, 'TABLE', SHELF, 'crafting_table'], turrets=[(0, 9)], bays=[(1, 'east')])),
    ('lob10_h3_t_tower', '로비 10차 탑 집', lambda: _h('로비 10차 탑 집', 903, [(0, 0, 24, 9, 2, 'gable', 3), (8, 9, 16, 24, 2, 'gable', 3)],
                                                   ['TABLE', LECTERN, SHELF, CHEST, 'TABLE', BARREL], sq_tower=(12, 4, 3, 2), porches=[(1, 'south', 3)])),
    ('lob10_h4_veranda', '로비 10차 베란다 집', lambda: _h('로비 10차 베란다 집', 904, [(0, 0, 9, 22, 2, 'gable', 3), (0, 13, 24, 22, 2, 'gable', 3)],
                                                      ['TABLE', BARREL, 'TABLE', CHEST, 'COOK', SHELF], porches=[(1, 'south', 3), (0, 'east', 3)], turrets=[(24, 13)])),
    ('lob10_h5_mansard', '로비 10차 망사르드 집', lambda: _h('로비 10차 망사르드 집', 905, [(0, 0, 20, 15, 3, 'mansard', 4)],
                                                       ['TABLE', SHELF, LECTERN, CHEST, 'TABLE', BARREL], ['TABLE', CHEST, SHELF],
                                                       turrets=[(0, 15), (20, 15)], bays=[(0, 'east'), (0, 'west')])),
    ('lob10_h6_manor', '로비 10차 큰 저택', lambda: _h('로비 10차 큰 저택', 906,
                                                  [(8, 4, 28, 22, 3, 'mansard', 4), (0, 10, 8, 32, 2, 'gable', 3), (28, 12, 38, 30, 2, 'gable', 3),
                                                   (14, 22, 22, 32, 2, 'gable', 4)],
                                                  ['TABLE', SHELF, LECTERN, CHEST, 'TABLE', BARREL, 'COOK', 'TABLE', SHELF, 'crafting_table'],
                                                  ['TABLE', CHEST, SHELF, 'TABLE', BARREL],
                                                  sq_tower=(26, 5, 3, 2), turrets=[(0, 32)], porches=[(1, 'west', 3)], bays=[(2, 'east'), (2, 'south')], chim=3)),
    ('lob10_h7_townhouse', '로비 10차 좁은 집', lambda: _h('로비 10차 좁은 집', 907, [(0, 0, 8, 15, 4, 'gable', 4)],
                                                     ['TABLE', BARREL, CHEST], ['TABLE', SHELF], bays=[(0, 'west')], chim=1)),
    ('lob10_h8_twin_gable', '로비 10차 쌍둥이 박공 집', lambda: _h('로비 10차 쌍둥이 박공 집', 908,
                                                         [(0, 0, 9, 18, 3, 'gable', 3), (10, 0, 19, 18, 3, 'gable', 3)],
                                                         ['TABLE', BARREL, CHEST, SHELF, 'TABLE', 'crafting_table'], ['TABLE', CHEST, SHELF],
                                                         porches=[(0, 'south', 3)], turrets=[(19, 0)])),
]


# ---------------- 로비 모양 건물 20종: lobby5.shaped 자리에 10차 양식 ----------------
def shaped10(name, seed, rects, style=0, ground='stone', towers=(), arcades=(), passages=(), balconies=(),
             shopfronts=(), doors=None, chim=2, roofmat=None):
    wings = []
    for (x0, z0, x1, z1, n) in rects:
        w, l = x1 - x0 + 1, z1 - z0 + 1
        if n >= 2 and min(w, l) >= 13 and max(w, l) / min(w, l) <= 1.6:
            wings.append((x0, z0, x1, z1, n, 'mansard', 4))
        else:
            wings.append((x0, z0, x1, z1, n, 'gable', 3))
    b, I = build10(name.replace('로비', '로비 10차'), seed, wings, round_towers=towers, arcades=arcades, passages=passages,
                   balconies=balconies, shopfronts=shopfronts, chim=chim)
    return b, I


def _wrap(fn):
    def g(*a, **k):
        old, oldf, oldr = L5.shaped, L5.finish, L5.recolor
        L5.shaped, L5.finish, L5.recolor = shaped10, finish10, (lambda b, sty: b)   # 시가지에서도 색 바꾸지 않음(양식 통일)
        try:
            return fn(*a, **k)
        finally:
            L5.shaped, L5.finish, L5.recolor = old, oldf, oldr
    return g


SHAPES10 = [(n.replace('lob5_', 'lob10_'), t.replace('로비 모양', '로비 10차'), _wrap(f)) for (n, t, f) in L5.SHAPES]


def town10(seed=506, HALF=128):
    b = _wrap(L5.town5)(seed, HALF)
    b.name = '로비 시가지 10차(참고 설계도 양식)'
    return b


DESIGNS = list(HOUSES) + list(SHAPES10) + [('lob10_town', '로비 시가지 10차(5차 배치 + 참고 설계도 양식)', town10)]
