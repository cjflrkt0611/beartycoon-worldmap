"""사막 큰 피라미드 5차 — 던전 내부(12/03 사용자: "대형 피라미드만 사용, 내부를 던전처럼 쓰도록 구조 재구성, 지금 큰 피라미드 자리에 설치").

겉(받침·열주 회랑·귀 탑·본체·둘레 턱·탑문)은 4차(desert_pyr4) 그대로. 속은 새로:
- 정문은 남쪽 하나만 열림(동·서·북 탑문은 막힌 가짜 문). 남문 굴 → 수호자의 전당(석상 기둥) → 둘레 회랑(네모 고리)
- 동쪽 날개: 무너진 다리 전당(바닥이 꺼진 깊은 구덩이 + 디딤 기둥) → 끝 보물 감실
- 서쪽 날개: 미로(폭 3 길, 막다른 끝 상자)
- 북쪽 날개: 열주 성소(제단·상자 2)
- 가운데: 대회랑(위로 오르는 넓은 경사 굴, 단 쌓기 천장) → 왕의 방(넓은 전투 방, 석관) → 사다리로 숨은 방
- 둘레 회랑 서쪽 안 → 내려가는 굴 → 지하 1층 묘실 거리(격자 길, 벽감 관) → 가운데 구덩이 → 지하 2층 보물·우두머리 방(기둥, 단, 상자) → 사다리 갱도로 왕의 방까지 되돌아옴
- 몹 자리·상자 자리는 meta 에 좌표로(상자는 비어 있음 — 서버에서 전리품 지정)
설치: 속은 meta['air'](빈칸) 밖을 사암으로 꽉 채우고 빈칸을 판다(설치 스크립트). 원점 = 피라미드 가운데, 땅 y=0.
"""
import math, random
from kit2 import Build, st, stairs, slab, lantern, chain, name_of, FULL, M
from ruins3 import nz
import desert_pyr3 as P3
from desert_pyr3 import papyrus_column, obelisk, box, MURAL, BAND, PAVE, SS, sand_sea, settle
from desert_pyr4 import CORE, DIRS, T, F

def exterior(name, seed, P, H, podium_h, gallery_h):
    """P: 받침 반폭, H: 전체 높이. 반환 Build(원점 = 남쪽 가운데 앞, 땅 y=0)."""
    b = Build(name, seed)
    rng = b.rng
    Ytop_pod = podium_h                        # 받침 윗면 y(이 높이가 회랑 바닥)
    G = P - podium_h - 1                       # 받침 윗면 반폭
    W = int(round(max(14, int(G * 0.18)) * 1.5))   # 회랑(계단 위 1층 베란다) 깊이 — 11/21 사용자 "지금의 1.5배"
    B = G - W                                  # 피라미드 밑변 반폭(회랑 안쪽 벽)
    Yr = Ytop_pod + gallery_h                  # 회랑 지붕(테라스) 높이
    top_half = max(8, B - (H - Yr))            # 꼭대기 평평한 면 반폭
    SH = 10                                    # 껍질 두께
    # ---------- 1) 받침(45° 비탈) ----------
    for y in range(0, Ytop_pod):
        half = P - y
        for x in range(-half, half + 1):
            for z in range(-half, half + 1):
                d = max(abs(x), abs(z))
                if d < half - 6 and y < Ytop_pod - 3:
                    continue
                if d == half:
                    if abs(x) == abs(z):
                        s = 'cut_sandstone'
                    else:
                        f = ('west' if x > 0 else 'east') if abs(x) > abs(z) else ('north' if z > 0 else 'south')
                        s = stairs('sandstone', f)
                else:
                    s = M(b, CORE)() if y < Ytop_pod - 1 else ('cut_sandstone' if (x + z) % 9 else 'chiseled_sandstone')
                b.set(x, y, z, s)
    # 네 면 큰 오르막 계단(가운데 폭 23) + 양 볼 벽
    for k in range(4):
        for y in range(0, Ytop_pod):
            v = P - y
            for u in range(-11, 12):
                x, z = T(k, u, v)
                b.set(x, y, z, stairs('smooth_sandstone', F(k, 'in')))
            for u in (-13, -12, 12, 13):
                x, z = T(k, u, v)
                for yy in range(max(0, y - 1), y + 2):
                    b.set(x, yy, z, 'cut_sandstone')
        for su in (-1, 1):                                  # 계단 아래 작은 오벨리스크 한 쌍
            x, z = T(k, su * 17, P + 6)
            obelisk(b, x, z, 14 + (P // 30))
    # ---------- 2) 열주 회랑(받침 위 둘레) ----------
    y0 = Ytop_pod
    for x in range(-G, G + 1):
        for z in range(-G, G + 1):
            d = max(abs(x), abs(z))
            if d > B and d <= G:
                b.set(x, y0 - 1, z, M(b, PAVE)())
                if d in (B + 3, B + 4) and (abs(x) > 14 and abs(z) > 14 or min(abs(x), abs(z)) > 14):
                    b.set(x, y0 - 1, z, st('water', level=0)); b.set(x, y0 - 2, z, 'cut_sandstone')
    rows = [G - 1, G - 1 - round(W * 0.31), B + round(W * 0.3)]   # 깊어진 회랑에 맞춰 기둥 줄 간격도 1.5배
    col_h = gallery_h - 2                      # 기둥머리가 회랑 지붕 밑면(Yr-2)에 바로 닿게(11/21 "천장과 맞닿지 않음")
    for x in range(-G, G + 1):
        for z in range(-G, G + 1):
            d = max(abs(x), abs(z))
            if d not in rows:
                continue
            along = abs(x) if abs(z) == d else abs(z)
            if along % 7 != 0 or (min(abs(x), abs(z)) < 16):
                continue
            papyrus_column(b, x, z, col_h, w=1) if False else None
            for y in range(y0, y0 + col_h):
                b.set(x, y, z, 'chiseled_sandstone' if y in (y0, y0 + col_h - 1) else (MURAL[(y // 4 + along) % 5] if (y - y0) % 6 == 3 else 'cut_sandstone'))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx or dz:
                        f = 'east' if dx < 0 else 'west' if dx > 0 else 'south' if dz < 0 else 'north'
                        b.set(x + dx, y0 + col_h - 1, z + dz, stairs('smooth_sandstone', f, 'top'))
    for x in range(-G - 1, G + 2):                          # 지붕(테라스) + 난간 + 처마
        for z in range(-G - 1, G + 2):
            d = max(abs(x), abs(z))
            if B < d <= G + 1:
                b.set(x, Yr - 2, z, 'cut_sandstone' if d < G + 1 else stairs('smooth_sandstone', ('west' if x > 0 else 'east') if abs(x) >= abs(z) else ('north' if z > 0 else 'south'), 'top'))
                b.set(x, Yr - 1, z, 'smooth_sandstone' if d < G + 1 else M(b, BAND)())
                if d == G + 1:
                    b.set(x, Yr, z, 'sandstone_wall')
            if B < d <= G and d == G - 4 and (x + z) % 14 == 0 and min(abs(x), abs(z)) > 16:
                b.set(x, Yr - 3, z, chain()); b.set(x, Yr - 4, z, lantern(True))
    # 회랑 안쪽 벽(피라미드 밑동) 벽화 띠
    for x in range(-B, B + 1):
        for z in range(-B, B + 1):
            d = max(abs(x), abs(z))
            if B - SH <= d <= B:
                for y in range(y0, Yr):
                    if d == B and (y - y0) % 7 in (3, 4):
                        s = MURAL[(x + z + y) % 5]
                    elif d == B:
                        s = 'smooth_sandstone' if (x + z) % 6 else 'chiseled_sandstone'
                    else:
                        s = 'sandstone'
                    b.set(x, y, z, s)
    # ---------- 3) 네 귀 작은 탑(금 갓돌) ----------
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        cx, cz = sx * (G - 6), sz * (G - 6)
        th = 16
        for y in range(Yr, Yr + th):
            ins = (y - Yr) // 6
            for x in range(cx - 5 + ins, cx + 6 - ins):
                for z in range(cz - 5 + ins, cz + 6 - ins):
                    edge = x in (cx - 5 + ins, cx + 5 - ins) or z in (cz - 5 + ins, cz + 5 - ins)
                    if edge or y == Yr + th - 1:
                        b.set(x, y, z, M(b, BAND)() if (y - Yr) % 6 == 5 else 'cut_sandstone')
        for i, r in enumerate((3, 2, 1, 0)):
            for x in range(cx - r, cx + r + 1):
                for z in range(cz - r, cz + r + 1):
                    b.set(x, Yr + th + i, z, 'gold_block' if (x + z + i) % 3 else 'raw_gold_block')
        for (dx, dz) in ((0, 5), (0, -5), (5, 0), (-5, 0)):  # 네 면 문
            for y in range(Yr, Yr + 4):
                b.b.pop((cx + dx, y, cz + dz), None)
    # ---------- 4) 본체 피라미드(45°, 껍질) ----------
    for y in range(Yr, H + 1):
        half = B - (y - Yr)
        if half < top_half:
            break
        for x in range(-half, half + 1):
            for z in range(-half, half + 1):
                d = max(abs(x), abs(z))
                if d < half - SH and y < H - 2:
                    continue
                if d == half and half > top_half:
                    if abs(x) == abs(z):
                        s = 'cut_sandstone'
                    else:
                        f = ('west' if x > 0 else 'east') if abs(x) > abs(z) else ('north' if z > 0 else 'south')
                        s = stairs('smooth_sandstone' if (y // 3) % 5 else 'sandstone', f)
                elif (y - Yr) % 12 in (6,) and d >= half - 1:
                    s = M(b, BAND)()
                else:
                    s = M(b, CORE)()
                b.set(x, y, z, s)
    Ytop = Yr + (B - top_half)
    for x in range(-top_half, top_half + 1):                 # 꼭대기 면
        for z in range(-top_half, top_half + 1):
            b.set(x, Ytop, z, 'smooth_sandstone' if (x + z) % 5 else 'cut_sandstone')
    gh = min(6, top_half // 2)
    for i in range(gh):                                       # 금 갓돌(계단식)
        r = gh - 1 - i
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                b.set(x, Ytop + 1 + i, z, 'gold_block' if (x + z + i) % 4 else 'raw_gold_block')
    for (sx, sz) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        obelisk(b, sx * (top_half - 2), sz * (top_half - 2), 8)
    # 중간 높이 둘레 턱(걷는 길 + 난간 + 네 면 작은 사당)
    yl = Yr + (Ytop - Yr) // 2
    hl = B - (yl - Yr)
    for x in range(-hl - 3, hl + 4):
        for z in range(-hl - 3, hl + 4):
            d = max(abs(x), abs(z))
            if hl < d <= hl + 3:
                b.set(x, yl - 1, z, 'cut_sandstone'); b.set(x, yl, z, 'smooth_sandstone_slab[type=bottom,waterlogged=false]' if d < hl + 3 else 'smooth_sandstone')
                b.set(x, yl - 2, z, stairs('smooth_sandstone', ('west' if x > 0 else 'east') if abs(x) >= abs(z) else ('north' if z > 0 else 'south'), 'top')) if d == hl + 3 else None
                if d == hl + 3:
                    b.set(x, yl + 1, z, 'sandstone_wall')
    for k in range(4):                                        # 네 면 작은 사당(문틀 + 석상 받침)
        for u in range(-4, 5):
            for y in range(yl + 1, yl + 8):
                x, z = T(k, u, hl)
                if abs(u) == 4 or y == yl + 7:
                    b.set(x, y, z, 'chiseled_sandstone' if y == yl + 7 else 'cut_sandstone')
                else:
                    b.b.pop((x, y, z), None)
        x, z = T(k, 0, hl - 2)
        b.set(x, yl + 1, z, 'gold_block')
    # ---------- 5) 네 면 입구 탑문 + 굴 ----------
    for k in range(4):
        for su in (-1, 1):
            for y in range(y0, Yr + 10):
                ins = (y - y0) // 7
                for u in range(su * 6, su * 15 + su, su):
                    if abs(u) > 15 - ins:
                        continue
                    for v in range(G - 6 + ins // 2, G + 4 - ins // 2):
                        x, z = T(k, u, v)
                        edge = abs(u) in (6, 15 - ins) or v in (G - 6 + ins // 2, G + 3 - ins // 2) or y == Yr + 9
                        if edge:
                            b.set(x, y, z, M(b, BAND)() if (y - y0) % 7 == 6 else ('cut_sandstone' if (v == G + 3 - ins // 2 and (y // 2 + u) % 5) else 'sandstone'))
        for u in range(-5, 6):                                # 문 위 상인방
            for v in range(G - 6, G + 4):
                x, z = T(k, u, v)
                for y in range(y0 + 13, Yr + 2):
                    b.set(x, y, z, 'cut_sandstone' if y < Yr + 1 else M(b, BAND)())
        x, z = T(k, 0, G + 4)
        b.set(x, y0 + 14, z, 'gold_block')
    return b, dict(P=P, H=H, G=G, B=B, W=W, y0=y0, Yr=Yr, Ytop=Ytop, SH=SH, top_half=top_half, yl=yl, hl=hl)


WALL = {'cut_sandstone': 5, 'smooth_sandstone': 2, 'sandstone': 2, 'chiseled_sandstone': 1}
OLD = {'sandstone': 4, 'cut_sandstone': 2, 'smooth_sandstone': 1, 'chiseled_sandstone': 1}


def dungeon(b, D, seed=5):
    """속 던전. b.b 에 안벽·장식, b.meta['air'] 에 빈칸."""
    rng = random.Random(seed)
    P, B, y0, Yr, Ytop, G, SH = D['P'], D['B'], D['y0'], D['Yr'], D['Ytop'], D['G'], D['SH']
    A = set()
    MOB, CHEST, NOTE = [], [], {}

    def carve(x0, x1, y0_, y1, z0, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0_, y1), max(y0_, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    A.add((x, y, z))

    def inside(x, y, z):
        d = max(abs(x), abs(z))
        if y < 0:
            return True
        if y < y0:
            return d <= P - y
        if y <= Ytop:
            return d <= B - max(0, y - Yr)
        return False

    F1 = y0                                   # 1층 걷는 높이(바닥 블록은 y0-1)
    # 1) 남문 굴(폭 7, 높이 12) — 탑문 사이부터 몸체 안 수호자의 전당까지
    carve(-3, 3, F1, F1 + 11, 70, G + 4)
    NOTE['남문'] = (0, F1, G + 2)
    # 막힌 가짜 문(동·서·북 탑문): 탑문 사이를 조각 돌로 막음
    for k in (1, 2, 3):
        for u in range(-5, 6):
            for v in (G - 6, G - 5):
                x, z = T(k, u, v)
                for y in range(F1, F1 + 13):
                    b.set(x, y, z, 'chiseled_sandstone' if (abs(u) == 5 or y == F1 + 12) else ('cut_sandstone' if (u + y) % 4 else 'orange_terracotta'))
    # 2) 수호자의 전당
    carve(-18, 18, F1, F1 + 14, 50, 69)
    NOTE['수호자의 전당'] = (0, F1, 60)
    MOB += [(-8, F1, 58), (8, F1, 58), (0, F1, 52)]
    # 3) 전당 → 둘레 회랑
    carve(-2, 2, F1, F1 + 6, 44, 49)
    # 4) 둘레 회랑(네모 고리, d 40–44)
    for x in range(-44, 45):
        for z in range(-44, 45):
            if 40 <= max(abs(x), abs(z)) <= 44:
                for y in range(F1, F1 + 7):
                    A.add((x, y, z))
    MOB += [(42, F1, 42), (-42, F1, 42), (42, F1, -42), (-42, F1, -42)]
    NOTE['둘레 회랑'] = (0, F1, 42)
    # 5) 동쪽 날개: 무너진 다리 전당
    carve(45, 48, F1, F1 + 6, -2, 2)
    carve(49, 84, F1, F1 + 14, -12, 12)
    carve(52, 80, 2, F1 - 1, -10, 10)                                       # 꺼진 바닥(깊이 14)
    carve(85, 87, F1, F1 + 4, -3, 3)                                        # 끝 감실
    NOTE['무너진 다리 전당'] = (50, F1, 0)
    CHEST.append((86, F1, 0, 'west'))
    MOB += [(82, F1, 8), (82, F1, -8)]
    # 6) 서쪽 날개: 미로(폭 3, 높이 4)
    carve(-48, -45, F1, F1 + 4, -2, 2)
    mx0, mz0, NX, NZ = -84, -36, 9, 18
    cells = {(i, j) for i in range(NX) for j in range(NZ)}
    start = (NX - 1, NZ // 2)
    seen, stack, edges = {start}, [start], []
    depth = {start: 0}
    while stack:
        c = stack[-1]
        nb = [(c[0] + di, c[1] + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + di, c[1] + dj) in cells and (c[0] + di, c[1] + dj) not in seen]
        if not nb:
            stack.pop(); continue
        n = rng.choice(nb); seen.add(n); depth[n] = depth[c] + 1; edges.append((c, n)); stack.append(n)
    def cxz(c):
        return mx0 + 4 * c[0] + 1, mz0 + 4 * c[1] + 1
    for c in cells:
        x, z = cxz(c); carve(x, x + 2, F1, F1 + 3, z, z + 2)
    for (c, n) in edges:
        x, z = cxz(c); xn, zn = cxz(n)
        carve(min(x, xn), max(x, xn) + 2, F1, F1 + 3, min(z, zn), max(z, zn) + 2)
    sx, sz = cxz(start); carve(sx + 3, -48, F1, F1 + 3, -1, 1)
    far = max(depth, key=depth.get); fx, fz = cxz(far)
    CHEST.append((fx + 1, F1, fz + 1, 'east'))
    NOTE['미로'] = (-66, F1, 0)
    MOB += [(cxz((2, 4))[0] + 1, F1, cxz((2, 4))[1] + 1), (cxz((4, 14))[0] + 1, F1, cxz((4, 14))[1] + 1)]
    # 7) 북쪽 날개: 열주 성소
    carve(-2, 2, F1, F1 + 6, -48, -45)
    carve(-20, 20, F1, F1 + 14, -84, -49)
    NOTE['열주 성소'] = (0, F1, -66)
    CHEST += [(-6, F1, -81, 'south'), (6, F1, -81, 'south')]
    MOB += [(0, F1, -60), (-12, F1, -70), (12, F1, -70)]
    # 8) 대회랑(오르막, 한 칸에 한 칸) → 왕의 방
    gal = []
    for z in range(39, -3, -1):
        yf = F1 + (39 - z)
        carve(-3, 3, yf + 1, yf + 8, z, z)
        carve(-1, 1, yf + 9, yf + 11, z, z)
        gal.append((z, yf))
    NOTE['대회랑'] = (0, F1 + 1, 36)
    KY = F1 + 41                                                            # 왕의 방 바닥 블록 높이(57)
    carve(-14, 14, KY + 1, KY + 15, -30, -3)
    NOTE['왕의 방'] = (0, KY + 1, -16)
    MOB += [(0, KY + 1, -16)]
    carve(-10, 14, KY + 19, KY + 24, -30, -12)                              # 숨은 방
    NOTE['숨은 방'] = (0, KY + 19, -20)
    CHEST.append((0, KY + 19, -29, 'south'))
    ladders = []
    for y in range(KY + 1, KY + 19):
        A.add((13, y, -30)); ladders.append((13, y, -30, 'south'))
    # 9) 내려가는 굴(서쪽 안, 남→북) → 지하 1층
    B1F = -21                                                               # 지하 1층 바닥 블록
    desc = []
    for z in range(39, 2, -1):
        yf = F1 - 1 - (39 - z)
        if yf < B1F:
            yf = B1F
        carve(-38, -35, yf + 1, yf + 5, z, z)
        desc.append((z, yf))
    carve(-38, -35, B1F + 1, B1F + 5, 1, 3)
    carve(-39, -39, F1, F1 + 5, 36, 39)                                     # 회랑과 이음
    NOTE['내려가는 굴'] = (-36, F1, 38)
    # 10) 지하 1층 묘실 거리
    for c in (-48, -24, 0, 24, 48):
        carve(c - 1, c + 1, B1F + 1, B1F + 5, -60, 60)
        carve(-60, 60, B1F + 1, B1F + 5, c - 1, c + 1)
    carve(-9, 9, B1F + 1, B1F + 9, -9, 9)
    for sx_ in (-1, 1):
        for sz_ in (-1, 1):
            cx, cz = sx_ * 54, sz_ * 54
            carve(cx - 4, cx + 4, B1F + 1, B1F + 5, cz - 4, cz + 4)
            CHEST.append((cx, B1F + 1, cz, 'south' if sz_ < 0 else 'north'))
            MOB.append((cx, B1F + 1, cz - 2 * sz_))
    NOTE['지하 1층 묘실 거리'] = (0, B1F + 1, 24)
    B2F = -45
    carve(-3, 3, B2F + 15, B1F, -3, 3)                                      # 가운데 구덩이(지하 2층 천장까지)
    # 11) 지하 2층 보물·우두머리 방
    carve(-24, 24, B2F + 1, B2F + 15, -24, 24)
    NOTE['지하 2층 보물방'] = (0, B2F + 1, 10)
    MOB += [(0, B2F + 1, 6)]
    for y in range(B2F + 1, B2F + 16):                                     # 되돌아가는 사다리 갱도 → 왕의 방
        pass
    for y in range(B2F + 1, KY + 1):
        A.add((-13, y, -25)); ladders.append((-13, y, -25, 'south'))
    # ---------- 빈칸 확정: 설계 블록 걷기 ----------
    for p in A:
        b.b.pop(p, None)
    # ---------- 안벽(채움 영역 안에서만) ----------
    for (x, y, z) in list(A):
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + dx, y + dy, z + dz)
            if q in A or q in b.b or not inside(*q):
                continue
            if dy == -1:
                s = 'smooth_sandstone' if (q[0] + q[2]) % 5 else 'chiseled_sandstone'
            elif dy == 1:
                s = 'cut_sandstone' if (q[0] * 3 + q[2]) % 7 else 'smooth_sandstone'
            else:
                band = (y - F1) % 9 == 4 if y >= F1 else (y - B1F) % 6 == 3
                s = MURAL[(q[0] + q[2] + y) % 5] if band and rng.random() < 0.7 else M(b, OLD if y < 0 else WALL)()
            b.b[q] = s
    # ---------- 장식 ----------
    def put(x, y, z, s):
        A.discard((x, y, z)); b.b[(x, y, z)] = s
    for (z, yf) in gal:                                                     # 대회랑 계단
        for x in range(-3, 4):
            put(x, yf, z, stairs('sandstone', 'north'))
        if z % 6 == 0:
            put(-3, yf + 6, z, lantern(False)) if False else None
    for (z, yf) in desc:
        for x in range(-38, -34):
            put(x, yf, z, stairs('sandstone', 'south') if yf > B1F else 'smooth_sandstone')
    for (x, y, z, f) in ladders:
        put(x, y, z, st('ladder', facing=f, waterlogged=False))
        dx, dz = {'south': (0, -1), 'north': (0, 1), 'east': (-1, 0), 'west': (1, 0)}[f]
        if (x + dx, y, z + dz) in A:
            put(x + dx, y, z + dz, 'cut_sandstone')
    # 수호자 석상 기둥(3×3, 꼭대기 금)
    for x in (-10, 10):
        for z in (54, 60, 66):
            for y in range(F1, F1 + 15):
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        s = 'chiseled_sandstone' if y in (F1, F1 + 14) else (MURAL[(y + x) % 5] if (y - F1) % 5 == 2 else 'cut_sandstone')
                        put(x + dx, y, z + dz, s)
            put(x, F1 + 9, z + (1 if True else 0), 'carved_pumpkin[facing=south]') if False else None
    # 동쪽 전당 디딤 기둥(꺼진 바닥 위 굽은 길)
    for i, x in enumerate(range(53, 80, 4)):
        z = round(5 * math.sin(i * 0.9))
        for y in range(2, F1):
            for dx in (0, 1):
                for dz in (0, 1):
                    put(x + dx, y, z + dz, 'cut_sandstone' if y < F1 - 1 else 'chiseled_sandstone')
    for x in range(52, 81):
        for z in range(-10, 11):
            if (x, 1, z) not in A and rng.random() < 0.15:
                put(x, 2, z, 'bone_block') if (x, 2, z) in A else None
            if (x, 3, z) in A and rng.random() < 0.05:
                put(x, 3, z, 'cobweb')
    for y in range(2, F1):                                                  # 구덩이 서벽 사다리
        put(52, y, 0, st('ladder', facing='east', waterlogged=False))
    # 북 성소 기둥 두 줄 + 제단
    for x in (-12, 12):
        for z in range(-80, -50, 6):
            for y in range(F1, F1 + 15):
                for dx in (0, 1):
                    for dz in (0, 1):
                        put(x + dx, y, z + dz, 'chiseled_sandstone' if y in (F1, F1 + 14) else ('cut_sandstone' if (y - F1) % 6 else 'orange_terracotta'))
    for x in range(-4, 5):
        for z in range(-83, -79):
            put(x, F1, z, 'cut_sandstone'); put(x, F1 + 1, z, 'smooth_sandstone_slab[type=bottom,waterlogged=false]') if abs(x) < 3 else None
    put(0, F1 + 1, -82, 'gold_block')
    # 왕의 방: 석관 + 기둥 4 + 화로
    box(b, -3, 3, KY + 1, KY + 2, -24, -18, 'polished_blackstone')
    for (x, z) in ((-3, -24), (3, -24), (-3, -18), (3, -18)):
        A.discard((x, KY + 1, z)); A.discard((x, KY + 2, z))
    for x in range(-3, 4):
        for z in range(-24, -17):
            A.discard((x, KY + 1, z)); A.discard((x, KY + 2, z))
    for (x, z) in ((-9, -24), (9, -24), (-9, -9), (9, -9)):
        for y in range(KY + 1, KY + 16):
            for dx in (0, 1):
                for dz in (0, 1):
                    put(x + dx, y, z + dz, 'chiseled_sandstone' if y in (KY + 1, KY + 15) else 'cut_sandstone')
    for (x, z) in ((-13, -5), (13, -5), (-13, -28), (11, -28)):
        put(x, KY + 1, z, 'soul_campfire[lit=true,facing=south,signal_fire=false,waterlogged=false]')
    # 지하 1층: 벽감 관(뼈 블록)·거미줄
    for c in (-48, -24, 24, 48):
        for t in range(-58, 59, 4):
            for side in (-2, 2):
                q = (c + side, B1F + 2, t)
                if q not in A and (c + side, B1F + 1, t) not in A and inside(*q) and abs(t) > 10:
                    A.add(q); A.add((q[0], q[1] + 1, q[2]))
                    b.b.pop(q, None); b.b.pop((q[0], q[1] + 1, q[2]), None)
                    put(q[0], q[1], q[2], 'bone_block[axis=z]' if rng.random() < 0.6 else 'skeleton_skull[rotation=0]')
    for p in [p for p in A if B1F < p[1] < 0 and p[1] == B1F + 5 and rng.random() < 0.03]:
        put(*p, 'cobweb')
    # 지하 2층: 기둥 4, 단, 물웅덩이(구덩이 착지)
    for (x, z) in ((-14, -14), (14, -14), (-14, 14), (14, 14)):
        for y in range(B2F + 1, B2F + 16):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    put(x + dx, y, z + dz, 'chiseled_sandstone' if y in (B2F + 1, B2F + 15) else ('cut_sandstone' if (y - B2F) % 5 else 'blue_terracotta'))
    for x in range(-3, 4):
        for z in range(-3, 4):
            put(x, B2F, z, st('water', level=0)); put(x, B2F - 1, z, st('water', level=0)); put(x, B2F - 2, z, 'smooth_sandstone')
            for xx, zz in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if max(abs(xx), abs(zz)) == 4:
                    put(xx, B2F - 1, zz, 'cut_sandstone')
    for i, h in enumerate((1, 2)):
        for x in range(-8 + i * 2, 9 - i * 2):
            for z in range(-23, -15 + (0 if i else 1) - i * 2):
                put(x, B2F + h, z, 'cut_sandstone' if (x + z) % 3 else 'chiseled_sandstone')
    for x in (-4, 0, 4):
        CHEST.append((x, B2F + 3, -20, 'south'))
    for (x, z) in ((-6, -22), (6, -22)):
        put(x, B2F + 3, z, 'gold_block')
    # 상자(비어 있음)
    for (x, y, z, f) in CHEST:
        put(x, y, z, st('chest', facing=f, type='single', waterlogged=False))
    # 매단 등(넓은 방 천장)
    for (x0, x1, z0, z1, yc) in ((-18, 18, 50, 69, F1 + 14), (49, 84, -12, 12, F1 + 14), (-20, 20, -84, -49, F1 + 14),
                                 (-14, 14, -30, -3, KY + 15), (-24, 24, -24, 24, B2F + 15), (-9, 9, -9, 9, B1F + 9)):
        for x in range(x0 + 4, x1 - 3, 8):
            for z in range(z0 + 4, z1 - 3, 8):
                if (x, yc, z) in A and (x, yc + 1, z) not in A:
                    put(x, yc, z, chain()); put(x, yc - 1, z, st('soul_lantern', hanging=True, waterlogged=False))
    for p in [p for p in A if p[1] == F1 + 6 and max(abs(p[0]), abs(p[2])) in (40, 44) and (p[0] + p[2]) % 12 == 0]:
        put(*p, st('soul_lantern', hanging=True, waterlogged=False)) if (p[0], p[1] + 1, p[2]) not in A else None
    for p in [p for p in A if B1F < p[1] < 0 and p[1] == B1F + 5 and (p[0] * 7 + p[2]) % 23 == 0]:
        if (p[0], p[1] + 1, p[2]) not in A:
            put(*p, st('soul_lantern', hanging=True, waterlogged=False))
    b.meta = {'air': A, 'mob': MOB, 'chest': [c[:3] for c in CHEST], 'note': NOTE, 'dims': D}
    return b


def great5(seed=21):
    b, D = exterior('큰 피라미드 5차(던전)', seed, P=151, H=130, podium_h=16, gallery_h=22)
    dungeon(b, D)
    P = D['P']
    top = {}
    for (x, y, z) in b.b:
        if y > top.get((x, z), -99):
            top[(x, z)] = y
    sand_sea(b, -P - int(P * 0.45), -P + int(P * 0.12), -P - 20, P + 20, max(8, 16 + 4), top, span=(-P, P))
    return b


DESIGNS = [('des5_pyr_great', '사막 큰 피라미드 5차(던전 내부: 수호자의 전당·둘레 회랑·무너진 다리·미로·열주 성소·대회랑·왕의 방·숨은 방·지하 묘실·지하 보물방)', great5)]
