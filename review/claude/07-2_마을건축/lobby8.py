"""로비마을 8차: 5차 모양 건물 20종(배치·용도·실내 그대로)에 '판타지 중세' 몸체와 곡선 지붕을 입힌다.

사용자 11/19: "지붕이 좀 더 곡선을 탄다거나, 가분수 형태를 띈다거나, 여러 판타지 중세 건축물을 참고해서".
참고(review/claude/07-4_참고자료/참고자료_학습노트.md 4절):
- 내민 층(jetty, 영국 튜더·독일 로텐부르크 목조 가옥): 위층이 아래층보다 밖으로 나와 가분수 모양. 내민 자리 밑에 받침 까치발.
- 종 모양 처마(bell-cast / sprocketed eaves): 지붕 위쪽은 가파르고 처마 끝에서 완만하게 휘어 나감 → 오목한 곡선 지붕.
- 처진 용마루(swayback): 긴 지붕은 가운데가 살짝 내려앉고 양 끝 박공이 들림(오래된 목조 집, 판타지 마을 그림의 흔한 모양).
- 마녀 모자 고깔(witch-hat turret): 둥근 탑 꼭대기를 한 칸 내밀어 넓히고(돌출 망루), 오목하게 휘는 뾰족 고깔.
- 모서리 내민 작은 탑(bartizan): 3층 이상 건물 길 쪽 모서리에 까치발로 받친 작은 탑.
"""
import math
import random as _random
from kit2 import (Build, st, stairs, slab, log, lantern, M, win, door, disk, ring, banner, hang_sign, name_of)
import lobby5 as L5
from leakcheck import repair_half_gaps
from lobby5 import DIR4, STYLES, STONE, PAVE

JET = [0, 1, 2, 2, 2, 2]          # 층별 내민 칸(누적): 2층 +1, 3층부터 +2
OPP = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}
EAVE_STEPS = [1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]   # 처마 끝에서 용마루 쪽으로 반칸 단위 오르막(종 모양)
HAT_STEPS = [1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6]                               # 고깔: 더 가파르게 오목


def _wood(planks):
    return planks.replace('_planks', '')


def _cum(steps, d):
    return sum(steps[:d]) if d <= len(steps) else sum(steps) + (d - len(steps)) * steps[-1]


def place_roof(b, S, rmat, keep=lambda c: True):
    """S: (x,z) -> 지붕 윗면 높이(반 칸 단위). 홀수면 아래 반블록, 짝수면 계단(오르막 쪽)/블록.
    11/19 틈 막기: 칸마다 '가장 낮은 이웃 면'(계단은 낮은 쪽 반 칸으로 침)까지 빈틈없이 채운다.
    이웃 면이 반 칸에서 끝나면 그 칸은 위쪽 반블록으로 메워, 아래 반블록과 위 칸 사이 반 칸 틈이 남지 않게 한다."""
    full = f'{rmat}_planks'
    top, kind = {}, {}
    for (x, z), s in S.items():
        top[(x, z)] = (s // 2) if s % 2 else (s // 2 - 1)
        nb = {d: S.get((x + dx, z + dz), -999) for d, (dx, dz) in DIR4.items()}
        up = max(nb, key=nb.get)
        kind[(x, z)] = 'slab' if s % 2 else (('stairs', up) if nb[up] > s else 'full')
    eff = {c: (S[c] - 1 if kind[c] != 'full' and kind[c] != 'slab' else S[c]) for c in S}
    for (x, z), s in S.items():
        if not keep((x, z)):
            continue
        y = top[(x, z)]
        k = kind[(x, z)]
        if k == 'slab':
            b.set(x, y, z, slab(rmat))
        elif k == 'full':
            b.set(x, y, z, full)
        else:
            b.set(x, y, z, stairs(rmat, k[1]))
        ns = [eff[(x + dx, z + dz)] for (dx, dz) in DIR4.values() if (x + dx, z + dz) in eff]
        if not ns:
            continue
        sn = min(ns)
        ylo = sn // 2
        if sn % 2 and ylo < y and (x, ylo, z) not in b.b:
            b.set(x, ylo, z, slab(rmat, 'top'))
            ylo += 1
        for yy in range(ylo, y):
            if (x, yy, z) not in b.b or name_of(b.b[(x, yy, z)]).endswith('_slab') and 'top' not in b.b[(x, yy, z)]:
                b.set(x, yy, z, full)
    return top


def witch_hat(b, cx, cz, y, r, rmat, rod=True):
    """오목한 마녀 모자 고깔: 바닥 반지름 r, 바깥 한 칸은 처마로 휘어 나감."""
    S = {}
    Ht = 2.4 * r + 2                                   # 높이 = 반지름의 약 2.4배(뾰족)
    for (x, z) in disk(cx, cz, r):
        e = max(0.0, min(1.0, (r + 0.5 - math.hypot(x - cx, z - cz)) / (r + 0.5)))
        S[(x, z)] = 2 * y + 1 + int(round(2 * Ht * e ** 1.8))   # 오목한 곡선(처마 쪽 완만, 꼭대기 가파름)
    top = place_roof(b, S, rmat)
    peak = max(top.values())
    b.set(cx, peak + 1, cz, 'spruce_fence'); b.set(cx, peak + 2, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]' if rod else 'spruce_fence')
    return peak


def corbel_ring(b, cx, cz, r, y, wood):
    """둥근 탑 둘레를 한 칸 내밀 때 밑을 받치는 까치발(거꾸로 계단, 등은 탑 쪽)."""
    for (x, z) in ring(cx, cz, r):
        dx, dz = x - cx, z - cz
        f = ('east' if dx < 0 else 'west') if abs(dx) >= abs(dz) else ('south' if dz < 0 else 'north')
        if (x, y, z) not in b.b:
            b.set(x, y, z, stairs(wood, f, 'top'))


def shaped8(name, seed, rects, style=0, ground='stone', towers=(), arcades=(), passages=(), balconies=(),
            shopfronts=(), doors=None, chim=2, roofmat=None):
    """lobby5.shaped 와 같은 인자. 달라진 점: 내민 층, 종 모양·처진 용마루 곡선 지붕, 마녀 모자 탑, 모서리 내민 작은 탑."""
    rng = _random.Random(seed)
    frame, plaster, planks, rmat = STYLES[style % len(STYLES)]
    rmat = roofmat or rmat
    wood = _wood(planks)
    b = Build(name, seed)
    b.rng = rng
    H = [5, 4, 4, 4, 4]
    ys = [0]
    for h in H:
        ys.append(ys[-1] + h)
    cells = {}
    for (x0, z0, x1, z1, n) in rects:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cells[(x, z)] = max(cells.get((x, z), 0), n)
    F = set(cells)
    for (x, z) in F:
        b.set(x, -2, z, M(b, STONE)()); b.set(x, -1, z, planks)
    N8 = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
    nmax = max(cells.values())
    # 층별 바닥: 위층은 빈 땅 쪽으로만 JET 칸 내밂(다른 날개 위로는 내밀지 않음)
    FLs = []
    for lv in range(nmax):
        base = {c for c in F if cells[c] > lv}
        j = JET[lv]
        FL = set(base)
        if j:
            for (x, z) in base:
                for dx in range(-j, j + 1):
                    for dz in range(-j, j + 1):
                        q = (x + dx, z + dz)
                        if q not in F:
                            FL.add(q)
        FLs.append(FL)
    lvJ = {}                                   # 칸 → 그 칸을 덮는 가장 높은 층 수(내민 칸 포함)
    for lv, FL in enumerate(FLs):
        for c in FL:
            lvJ[c] = lv + 1
    info = dict(F=F, cells=cells, ys=ys, frame=frame, plaster=plaster, planks=planks, rmat=rmat, rects=rects, FLs=FLs)
    perim_all = {}
    for lv in range(nmax):
        FL = FLs[lv]
        y0, y1 = ys[lv], ys[lv + 1] - 1
        P = {c for c in FL if any((c[0] + dx, c[1] + dz) not in FL for dx, dz in N8)}
        perim_all[lv] = (FL, P)
        for (x, z) in P:
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            corner = (not outs) or (any(d in ('east', 'west') for d in outs) and any(d in ('north', 'south') for d in outs))
            post = corner or (x + z) % 4 == 0
            along = 'x' if any(d in ('north', 'south') for d in outs) else 'z'
            for y in range(y0, y1 + 1):
                if post:
                    s_ = log(frame, 'y')
                elif y == y1 or (lv and y == y0):
                    s_ = log(frame, along)               # 위층은 아래 들보(문턱 들보)도 보이게
                elif lv == 0 and (ground == 'stone' or y == y0):
                    s_ = M(b, STONE)()
                elif lv == 0:
                    s_ = planks
                elif lv >= 2 and (x * 3 + z * 5 + y) % 7 == 0 and not post:
                    s_ = log(frame, 'y')                 # 위층 회벽에 가는 샛기둥(목조 무늬)
                else:
                    s_ = plaster
                b.set(x, y, z, s_)
        for c in FL:
            if c not in P:
                b.set(c[0], y1, c[1], planks)
        # 내민 칸 밑: 바닥 + 까치발
        if lv:
            below = FLs[lv - 1]
            for (x, z) in FL:
                if (x, z) in below:
                    continue
                inw = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) in below]
                inw = inw or [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) in FL]
                yb = y0 - 1
                if (x, yb, z) in b.b:
                    continue
                if (x + z) % 4 == 0 and (x, z) in P:
                    b.set(x, yb, z, log(frame, 'y'))
                    b.set(x, yb - 1, z, stairs(wood, inw[0], 'top'))          # 기둥 밑 까치발
                else:
                    b.set(x, yb, z, stairs(wood, inw[0], 'top'))
    # 창
    for lv in range(nmax):
        FL, P = perim_all[lv]
        y0 = ys[lv]
        for (x, z) in sorted(P):
            outs = [d for d, (dx, dz) in DIR4.items() if (x + dx, z + dz) not in FL]
            if len(outs) != 1 or (x + z) % 4 == 0:
                continue
            face = outs[0]
            sx, sz = (1, 0) if face in ('north', 'south') else (0, 1)
            if (x - sx, z - sz) not in P or (x + sx, z + sz) not in P:
                continue
            if (x + z) % 4 != 2:
                continue
            win(b, x, y0 + 1, z, face, h=2, shutter='spruce' if lv else None, box='spruce' if lv and rng.random() < 0.5 else None)
    # 기둥 회랑(1층)
    for (ri, face) in arcades:
        x0, z0, x1, z1, n = rects[ri]
        FL, P = perim_all[0]
        for (x, z) in P:
            dx, dz = DIR4[face]
            if (x + dx, z + dz) in F or not (x0 <= x <= x1 and z0 <= z <= z1):
                continue
            if (x + z) % 3 == 0:
                for y in range(0, 4):
                    b.set(x, y, z, log(frame))
            else:
                for y in range(0, 4):
                    b.set(x, y, z, None)
                b.set(x, 3, z, stairs('spruce', face, 'top'))
    # 진열창
    for (ri, face) in shopfronts:
        x0, z0, x1, z1, n = rects[ri]
        FL, P = perim_all[0]
        dx, dz = DIR4[face]
        for (x, z) in P:
            if (x + dx, z + dz) in F or not (x0 <= x <= x1 and z0 <= z <= z1) or (x + z) % 4 == 0:
                continue
            outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in F]
            if len(outs) != 1:
                continue
            b.set(x, 1, z, 'glass_pane'); b.set(x, 2, z, 'glass_pane')
            b.set(x + dx, 3, z + dz, st(f'{rmat}_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
    # 문
    if doors is None:
        doors = []
        FL, P = perim_all[0]
        for face in ('south', 'north', 'east', 'west'):
            cand = []
            for (x, z) in P:
                outs = [d for d, (ax, az) in DIR4.items() if (x + ax, z + az) not in F]
                if outs == [face] and (x + z) % 4 not in (0, 1, 3):
                    cand.append((x, z))
            if cand:
                cand.sort()
                picks = [cand[len(cand) // 2]] if face != 'south' else cand[len(cand) // 4::max(1, len(cand) // 2)][:2]
                for p in picks:
                    doors.append((p[0], p[1], face))
    for (x, z, face) in doors:
        door(b, x, 0, z, face, 'spruce' if rmat != 'dark_oak' else 'dark_oak')
        dx, dz = DIR4[face]
        b.set(x + dx, 0, z + dz, None)
    info['doors'] = doors
    # 통로(1층 관통)
    for (ri, ax, c, w) in passages:
        x0, z0, x1, z1, n = rects[ri]
        h = w // 2
        if ax == 'z':
            for z in range(z0 - JET[1], z1 + 1 + JET[1]):
                for x in range(c - h, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, None)
                    b.set(x, -1, z, M(b, PAVE)())
                if z0 <= z <= z1:
                    for x in (c - h - 1, c + h + 1):
                        for y in range(0, 4):
                            b.set(x, y, z, M(b, STONE)())
                b.set(c - h, 3, z, stairs('stone_brick', 'west', 'top')); b.set(c + h, 3, z, stairs('stone_brick', 'east', 'top'))
        else:
            for x in range(x0 - JET[1], x1 + 1 + JET[1]):
                for z in range(c - h, c + h + 1):
                    for y in range(0, 4):
                        b.set(x, y, z, None)
                    b.set(x, -1, z, M(b, PAVE)())
                if x0 <= x <= x1:
                    for z in (c - h - 1, c + h + 1):
                        for y in range(0, 4):
                            b.set(x, y, z, M(b, STONE)())
                b.set(x, 3, c - h, stairs('stone_brick', 'north', 'top')); b.set(x, 3, c + h, stairs('stone_brick', 'south', 'top'))
    # 곡선 지붕(반 칸 단위 높이 지도): 날개마다 종 모양 단면 + 긴 날개는 처진 용마루
    S = {}
    for (x0, z0, x1, z1, n) in rects:
        j = JET[n - 1]
        ov = j + 1                                  # 내민 벽 + 처마 1칸
        ex0, ez0, ex1, ez1 = x0 - ov, z0 - ov, x1 + ov, z1 + ov
        along_x = (x1 - x0) >= (z1 - z0)
        Lr = (ex1 - ex0) if along_x else (ez1 - ez0)
        for x in range(ex0, ex1 + 1):
            for z in range(ez0, ez1 + 1):
                if lvJ.get((x, z), 0) > n:
                    continue
                d = min(z - ez0, ez1 - z) if along_x else min(x - ex0, ex1 - x)
                s = 2 * ys[n] - 1 + _cum(EAVE_STEPS, d)
                if Lr >= 14:
                    t = ((x - ex0) if along_x else (z - ez0)) / max(1, Lr)
                    s += int(round(3 * (2 * t - 1) ** 2 * min(1.0, d / 4)))      # 양 끝 박공이 들린 처진 용마루
                if s > S.get((x, z), -999):
                    S[(x, z)] = s
    top = place_roof(b, S, rmat)
    # 박공 벽(가장 높은 층 둘레 칸이면 지붕 밑까지 회벽)
    for (x, z), yt in top.items():
        n = lvJ.get((x, z), 0)
        if not n:
            continue
        FLt, Pt = perim_all[n - 1]
        if (x, z) in Pt:
            for y in range(ys[n], yt):
                if (x, y, z) not in b.b or name_of(b.b[(x, y, z)]).endswith('_slab'):   # 반블록 자리도 꽉 채움(반 칸 틈 방지)
                    b.set(x, y, z, plaster)
    # 박공 끝 들보 장식: 처마 가장 낮은 줄 밑에 거꾸로 계단(지붕 끝이 두툼하게 말려 보이게)
    for (x, z), s in S.items():
        if any((x + dx, z + dz) not in S for dx, dz in DIR4.values()):
            y = top[(x, z)] - 1
            if (x, y, z) not in b.b and s % 2 == 0:
                inn = [d for d, (dx, dz) in DIR4.items() if S.get((x + dx, z + dz), -999) > s]
                if inn:
                    b.set(x, y, z, stairs(rmat, inn[0], 'top'))
    info['Hm'] = top
    # 둥근 탑: 꼭대기 한 칸 내민 망루 + 마녀 모자 고깔
    for (cx, cz, r, extra) in towers:
        topy = ys[nmax] + extra
        for y in range(0, topy):
            for (x, z) in ring(cx, cz, r):
                b.set(x, y, z, M(b, STONE)() if y < 5 else (plaster if y % 5 else log(frame)))
            for (x, z) in disk(cx, cz, r - 1):
                if y in ys[1:] or y == topy - 1:
                    b.set(x, y, z, planks)
                elif y >= 0:
                    b.set(x, y, z, None)
        for (x, z) in disk(cx, cz, r):
            b.set(x, -1, z, planks); b.set(x, -2, z, M(b, STONE)())
        for y in range(5, topy - 1, 5):
            for (x, z) in ((cx + r, cz), (cx - r, cz), (cx, cz + r)):
                b.set(x, y + 1, z, 'glass_pane'); b.set(x, y + 2, z, 'glass_pane')
        R2 = r + 1                                     # 내민 망루(4칸 높이)
        corbel_ring(b, cx, cz, R2, topy - 1, wood)
        for y in range(topy, topy + 4):
            for (x, z) in ring(cx, cz, R2):
                post = (x + z) % 3 == 0
                b.set(x, y, z, log(frame, 'y') if post or y == topy else ('glass_pane' if y in (topy + 1, topy + 2) and (x * 7 + z) % 4 == 1 else plaster))
            for (x, z) in disk(cx, cz, R2 - 1):
                b.set(x, y, z, planks if y == topy else None)
        witch_hat(b, cx, cz, topy + 4, R2 + 1, rmat)
        for y in range(0, topy + 3):
            b.set(cx, y, cz - r, M(b, STONE)() if y < 5 else plaster)
            b.set(cx, y, cz - r + 1, st('ladder', facing='south', waterlogged=False))
    # 모서리 내민 작은 탑(3층 이상): 남쪽 바깥 모서리, 까치발 위에 반지름 2 원통 + 고깔
    if nmax >= 3 and not towers:
        FL, P = perim_all[nmax - 1]
        cs = [(x, z) for (x, z) in P if (x + 1, z) not in FL and (x, z + 1) not in FL and (x + 1, z + 1) not in FL]
        cs = cs or [(x, z) for (x, z) in P if (x, z + 1) not in FL]
        cx, cz = max(cs, key=lambda c: (c[1], c[0]))
        cx, cz = cx + 1, cz + 1                        # 모서리 밖으로 반쯤 내밀어 붙임
        y0 = ys[nmax - 1] - 1
        corbel_ring(b, cx, cz, 1, y0 - 1, wood)
        b.set(cx, y0 - 2, cz, stairs(wood, 'north', 'top'))
        ytop = ys[nmax] + 7
        for y in range(y0, ytop):
            for (x, z) in ring(cx, cz, 2):
                b.set(x, y, z, log(frame, 'y') if (x + z) % 3 == 0 or y == y0 else
                      ('glass_pane' if (y - y0) % 4 in (1, 2) and (x * 5 + z) % 3 == 1 else plaster))
            for (x, z) in disk(cx, cz, 1):
                b.set(x, y, z, planks if y == y0 else None)
        witch_hat(b, cx, cz, ytop, 3, rmat)
    # 발코니
    for (ri, face, lv) in balconies:
        x0, z0, x1, z1, n = rects[ri]
        dx, dz = DIR4[face]
        y = ys[lv] - 1
        FL, P = perim_all[min(lv, nmax - 1)]
        for (x, z) in P:
            if (x + dx, z + dz) in FL:
                continue
            if not (x0 - 2 <= x <= x1 + 2 and z0 - 2 <= z <= z1 + 2):
                continue
            q = (x + dx, z + dz)
            if (q[0], y, q[1]) in b.b:
                continue
            b.set(q[0], y, q[1], slab('spruce', 'top'))
            b.set(q[0], y + 1, q[1], 'spruce_fence')
    # 사다리
    best = max(rects, key=lambda r: r[4])
    x0, z0, x1, z1, n = best
    lx, lz = x0 + 1, z0 + 2
    for y in range(0, ys[n] - 1):
        b.set(lx, y, lz, st('ladder', facing='east', waterlogged=False))
        b.set(x0, y, lz, log(frame))
    # 굴뚝(지붕보다 3칸 높게, 꼭대기 벽돌)
    pts = sorted(F)
    for i in range(chim):
        x, z = rng.choice(pts)
        if any(math.hypot(x - tcx, z - tcz) < tr + 3 for (tcx, tcz, tr, _) in towers):   # 탑 둘레엔 굴뚝 없음
            continue
        if all((x + dx, z + dz) in F for dx, dz in N8) and (x, 0, z) not in b.b:
            tp = top.get((x, z), 10) + 3
            for y in range(0, tp):
                b.set(x, y, z, M(b, STONE)() if y < tp - 2 else 'bricks')
            b.set(x, tp, z, 'hay_block[axis=y]')
            b.set(x, tp + 1, z, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    # 내민 층·처마 밑 땅: 돌 포장(시가지 배치가 처마 끝까지를 건물 자리로 보게 함 → 이웃 건물과 겹치지 않음)
    proj = {(x, z) for (x, y, z) in b.b if y >= 0}
    for (x, z) in proj - F:
        if (x, -1, z) not in b.b:
            b.set(x, -1, z, M(b, PAVE)())
    return b, info


def _finish8(b, info):
    repair_half_gaps(b)                                 # 11/19 반블록 틈 자동 보수
    return _orig_finish(b, info)


_orig_finish = L5.finish


def _wrap(fn):
    def g(*a, **k):
        old, oldf = L5.shaped, L5.finish
        L5.shaped, L5.finish = shaped8, _finish8
        try:
            return fn(*a, **k)
        finally:
            L5.shaped, L5.finish = old, oldf
    return g


SHAPES8 = [(n.replace('lob5_', 'lob8_'), t.replace('로비 모양', '로비 8차'), _wrap(f)) for (n, t, f) in L5.SHAPES]


def town8(seed=506, HALF=128):   # 506: 20종 모두 + 틈 집 4 (500은 계단식 세 동이 빠짐)
    """5차 확정 시가지와 같은 길·광장, 건물만 8차 몸체·지붕. 시가지에서는 내민 층을 층마다 1칸까지로 줄여
    20종이 모두 들어가게 함(처마 끝까지를 건물 자리로 보므로 이웃과 겹치지 않음)."""
    global JET
    old = JET
    JET = [0, 1, 1, 1, 1, 1]
    try:
        b = _wrap(L5.town5)(seed, HALF)
    finally:
        JET = old
    b.name = '로비 시가지 8차(곡선 지붕·내민 층)'
    return b


DESIGNS = list(SHAPES8) + [('lob8_town', '로비 시가지 8차(5차 배치 + 곡선 지붕·내민 층)', town8)]
