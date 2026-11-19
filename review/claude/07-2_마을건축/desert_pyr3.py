"""사막 피라미드 3차(11/19): 크기 조건 없이 완성도 위주로 새로 설계.

사용자 11/19: "월드에 있는 피라미드와 크기가 같을 필요 없어. 그 조건은 없애고 완성도에 신경 써줘".
참고: 기자(카프라 피라미드 = 꼭대기만 매끈한 겉돌이 남고 아래는 층층 속돌, 높이 들린 북쪽 입구와 ㅅ자 돌, 왕비 피라미드,
장제전 → 둑길 → 하안 신전, 스핑크스), 카르나크(탑문·열주실·오벨리스크), 사카라 조세르(6단 계단 피라미드, 오목·볼록 무늬 둘레 담).

1) 피라미드 단지(des3_pyr_complex)
   - 큰 참피라미드: 밑변 121, 높이 77(약 52°). 위 1/3은 매끈한 겉돌(계단으로 비탈을 매끄럽게), 아래는 2칸 층돌이 드러난
     거친 계단, 경계는 들쭉날쭉. 밑동 군데군데 겉돌 남음. 꼭대기 금 갓돌.
   - 남쪽 면 높이 든 입구(ㅅ자 돌) + 오르는 돌계단 → 내려가는 굴 → 가운데 무덤방(기둥 넷·석관·금·단지·벽화 띠).
   - 둘레 담(군데군데 무너짐), 남쪽 장제전(기둥 마당), 둑길(벽·지붕돌 일부), 열주실(가운데 높은 통로), 탑문, 오벨리스크 둘.
   - 둑길 옆 스핑크스(모래에 반쯤 묻힘), 동쪽 왕비 피라미드 셋(하나는 반쯤 무너짐).
   - 서쪽 초승달 모래 언덕: 담을 넘어 피라미드 서쪽 아래를 묻고, 땅 위 물결 무늬.
2) 계단 피라미드(des3_pyr_step): 조세르식 6단(단마다 비탈진 벽), 오목·볼록 무늬 둘레 담, 남쪽 열주 입구, 작은 신전, 모래.
3) 오아시스 호수: 2차 그대로.
"""
import math
from kit2 import Build, st, stairs, slab, lantern, chain, name_of, FULL, disk, M
from ruins3 import nz
import desert_pyr as P2
import schemlib as _sl

_sl.COL.update({'smooth_sandstone_stairs': (222, 206, 160), 'sandstone_stairs': (216, 202, 152), 'sandstone_slab': (216, 202, 152),
                'terracotta': (152, 94, 67), 'blue_terracotta': (74, 60, 91), 'yellow_terracotta': (186, 133, 35),
                'cyan_terracotta': (87, 92, 92), 'polished_blackstone': (54, 49, 57), 'gold_block': (240, 200, 50),
                'raw_gold_block': (210, 160, 60), 'chiseled_sandstone': (196, 176, 124), 'cut_sandstone_slab': (216, 200, 150),
                'smooth_sandstone_slab': (222, 206, 160), 'sandstone_wall': (216, 202, 152)})

SS = 'smooth_sandstone'
CORE = {'sandstone': 5, 'cut_sandstone': 2, 'smooth_sandstone': 1}
CORE_DARK = {'sandstone': 3, 'cut_sandstone': 4}
PAVE = {'smooth_sandstone': 4, 'cut_sandstone': 2, 'sandstone': 1}
BAND = {'chiseled_sandstone': 4, 'cut_sandstone': 1, 'orange_terracotta': 1}
MURAL = ['blue_terracotta', 'yellow_terracotta', 'orange_terracotta', 'cyan_terracotta', 'yellow_terracotta']
DIR = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}


def box(b, x0, x1, y0, y1, z0, z1, s):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                b.set(x, y, z, s() if callable(s) else s)


def clear(b, x0, x1, y0, y1, z0, z1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                b.b.pop((x, y, z), None)


# ---------------- 큰 참피라미드 ----------------
def true_pyramid(b, cx, cz, W, H, casing_frac=0.66, gold=True):
    """반환: 칸 → 윗면 y. 속은 꽉 채움(굴·방은 나중에 뚫음)."""
    Hw = W // 2
    k = H / (Hw + 1)
    top = {}
    for x in range(cx - Hw, cx + Hw + 1):
        for z in range(cz - Hw, cz + Hw + 1):
            dx, dz = x - cx, z - cz
            d = max(abs(dx), abs(dz))
            yt = int(math.ceil((Hw - d + 1) * k)) - 1
            n1 = nz(b, x * 1.0, z * 1.0, 11, 1) * 4 + nz(b, x * 1.0, z * 1.0, 4, 2) * 1.5
            casing = yt >= H * casing_frac + n1
            base_rem = yt < 7 and nz(b, x * 1.0, z * 1.0, 7, 3) > 0.35        # 밑동에 남은 겉돌
            if casing or base_rem:
                for y in range(0, yt):
                    b.set(x, y, z, SS if y > yt - 4 else 'sandstone')
                if abs(dx) == abs(dz):
                    b.set(x, yt, z, SS)
                else:
                    f = ('west' if dx > 0 else 'east') if abs(dx) > abs(dz) else ('north' if dz > 0 else 'south')
                    b.set(x, yt, z, stairs('smooth_sandstone', f))
                top[(x, z)] = yt
            else:                                       # 겉돌 벗겨진 속: 한 칸 들어가고 2칸 층돌
                yc = yt - 1
                yc -= yc % 2
                yc = max(0, yc)
                course = yc // 2
                dark = nz(b, x * 1.0, z * 1.0, 9, 6) > 0.4
                for y in range(0, yc + 1):
                    if y >= yc - 1:
                        s_ = M(b, CORE_DARK if dark else CORE)()
                        if course % 3 == 0 and not dark:
                            s_ = 'cut_sandstone'
                    else:
                        s_ = 'sandstone'
                    b.set(x, y, z, s_)
                top[(x, z)] = yc
    if gold:                                            # 금 갓돌(꼭대기 4층)
        for (x, z), yt in top.items():
            if yt >= H - 4:
                for y in range(H - 5, yt + 1):
                    b.set(x, y, z, 'gold_block' if (y + x + z) % 5 else 'raw_gold_block')
    # 층돌 위 떨어진 돌 조각·모래
    for (x, z), yt in top.items():
        r = b.rng.random()
        if yt < H * 0.6 and r < 0.012:
            b.set(x, yt + 1, z, b.rng.choice([slab('sandstone'), slab('cut_sandstone'), 'sand']))
    return top


def entrance(b, cx, cz, W, H, top):
    """남쪽 면 높이 든 입구(ㅅ자 돌) + 앞 돌계단 + 내려가는 굴 → 무덤방."""
    Hw = W // 2
    k = H / (Hw + 1)
    E = int(H * 0.2)
    zf = cz + Hw - int(E / k)                           # 입구 높이에서 면의 z
    # 굴: 남→북, 2칸마다 1칸 내려감, 폭 3, 높이 4
    z, y = zf + 2, E
    path = []
    while y > 1:
        path.append((z, y))
        z -= 1
        if (zf + 2 - z) % 2 == 0:
            y -= 1
    while z > cz + 10:
        path.append((z, 1)); z -= 1
    for (z, y) in path:
        for x in range(cx - 2, cx + 3):
            for yy in range(y - 1, y + 5):
                if abs(x - cx) == 2 or yy in (y - 1, y + 4):
                    b.set(x, yy, z, 'chiseled_sandstone' if yy == y + 4 and z % 6 == 0 else 'cut_sandstone')
                else:
                    b.b.pop((x, yy, z), None)
        if z % 8 == 0:
            b.set(cx, y + 3, z, lantern(True))
    for i in range(len(path) - 1):                      # 내려가는 칸 바닥 계단
        (z0, y0), (z1, y1) = path[i], path[i + 1]
        if y1 < y0:
            for x in range(cx - 1, cx + 2):
                b.set(x, y1 - 1 + 1 - 1, z1, 'cut_sandstone')
                b.set(x, y0 - 1, z0, stairs('smooth_sandstone', 'south'))
    # 입구 앞: 면에서 뚫고 나오는 문틀 + ㅅ자 돌(거대한 계단돌 두 겹)
    for zz in range(zf, zf + 4):
        for x in range(cx - 1, cx + 2):
            for yy in range(E, E + 4):
                b.b.pop((x, yy, zz), None)
    for zz in range(zf, zf + 4):
        for side in (-2, 2):
            for yy in range(E - 1, E + 5):
                b.set(cx + side, yy, zz, 'cut_sandstone')
        b.set(cx - 2, E + 5, zz, stairs('smooth_sandstone', 'east')); b.set(cx + 2, E + 5, zz, stairs('smooth_sandstone', 'west'))
        b.set(cx - 1, E + 5, zz, 'chiseled_sandstone'); b.set(cx + 1, E + 5, zz, 'chiseled_sandstone')
        for x in range(cx - 1, cx + 2):
            b.set(x, E + 4, zz, 'cut_sandstone')
        b.set(cx, E + 6, zz, 'chiseled_sandstone')
        for x in (cx - 3, cx + 3):                     # 바깥 ㅅ자
            b.set(x, E + 4, zz, stairs('smooth_sandstone', 'east' if x < cx else 'west'))
        b.set(cx - 2, E + 6, zz, stairs('smooth_sandstone', 'east')); b.set(cx + 2, E + 6, zz, stairs('smooth_sandstone', 'west'))
        b.set(cx - 1, E + 6, zz, SS); b.set(cx + 1, E + 6, zz, SS); b.set(cx, E + 7, zz, slab('smooth_sandstone'))
        for x in range(cx - 1, cx + 2):
            b.set(x, E - 1, zz, 'cut_sandstone')
    # 오르는 돌계단(면 앞에 붙은 경사로, 폭 5): 땅 → 입구
    zs = zf + 4 + E
    for i in range(E):
        z = zs - i
        for x in range(cx - 3, cx + 4):
            if abs(x - cx) == 3:
                for yy in range(0, i + 2):
                    b.set(x, yy, z, 'cut_sandstone' if yy < i + 1 else slab('cut_sandstone'))
            else:
                for yy in range(0, i):
                    if (x, yy, z) not in b.b:
                        b.set(x, yy, z, 'sandstone')
                b.set(x, i, z, stairs('smooth_sandstone', 'north'))
    for z in range(zf + 4, zf + 4 + 1):
        for x in range(cx - 3, cx + 4):
            for yy in range(0, E):
                b.set(x, yy, z, 'sandstone') if (x, yy, z) not in b.b else None
            b.set(x, E - 1, z, SS)
    return zs


def tomb(b, cx, cz):
    """가운데 무덤방: 17×17, 높이 10, 기둥 넷, 석관 단, 금·단지, 벽화 띠, 등."""
    R = 8
    for x in range(cx - R, cx + R + 1):
        for z in range(cz - R, cz + R + 1):
            for y in range(0, 12):
                edge = abs(x - cx) == R or abs(z - cz) == R
                if y == 0:
                    b.set(x, y, z, 'cut_sandstone' if (x + z) % 2 else 'chiseled_sandstone')
                elif y == 11:
                    b.set(x, y, z, 'cut_sandstone')
                elif edge:
                    b.set(x, y, z, MURAL[(x + z + y) % 5] if y in (6, 7) else ('chiseled_sandstone' if y == 8 else 'cut_sandstone'))
                else:
                    b.b.pop((x, y, z), None)
    for (px, pz) in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        for y in range(1, 11):
            for dx in (0, 1):
                for dz in (0, 1):
                    b.set(cx + px + dx - (1 if px > 0 else 0), y, cz + pz + dz - (1 if pz > 0 else 0),
                          MURAL[y % 5] if y in (4, 5) else ('chiseled_sandstone' if y in (1, 10) else SS))
    # 석관 단 + 석관
    box(b, cx - 2, cx + 2, 1, 1, cz - 3, cz + 3, 'cut_sandstone')
    box(b, cx - 1, cx + 1, 2, 2, cz - 2, cz + 2, 'polished_blackstone')
    for z in range(cz - 2, cz + 3):
        b.set(cx, 3, z, slab('polished_blackstone_brick') if z in (cz - 2, cz + 2) else 'gold_block')
    for (dx, dz) in ((-6, -6), (6, -6), (-6, 6), (6, 6), (-6, 0), (6, 0)):
        b.set(cx + dx, 1, cz + dz, 'decorated_pot[facing=south,waterlogged=false,cracked=false]')
    for (dx, dz) in ((-5, -7), (-4, -7), (5, -7), (4, -7)):
        b.set(cx + dx, 1, cz + dz, 'gold_block' if (dx + dz) % 2 else 'raw_gold_block')
    b.set(cx - 5, 2, cz - 7, 'gold_block')
    b.set(cx + 7, 1, cz - 7, st('chest', facing='south', type='single', waterlogged=False))
    b.set(cx - 7, 1, cz - 7, st('chest', facing='south', type='single', waterlogged=False))
    for (dx, dz) in ((-7, 3), (7, 3), (-3, -7)):
        b.set(cx + dx, 1, cz + dz, st('suspicious_sand', dusted=0))
    for (dx, dz) in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        b.set(cx + dx, 10, cz + dz, chain()); b.set(cx + dx, 9, cz + dz, lantern(True))


def pylon(b, cx, z0, f=1.0, flags=True):
    """탑문: 사다리꼴 탑 둘 + 가운데 문(상인방), 깃대. z0 = 탑문 가운데 z."""
    D = 10; TH = int(30 * f); TW = int(11 * f); gate = 4
    for side in (-1, 1):
        xc = cx + side * (gate + TW + 1)
        for y in range(0, TH):
            ins = y // 5
            hw = TW - ins; hd = D // 2 - ins // 3
            for x in range(xc - hw, xc + hw + 1):
                for z in range(z0 - hd, z0 + hd + 1):
                    if abs(x - xc) == hw or abs(z - z0) == hd or y in (0, TH - 1):
                        if y % 8 == 4:
                            s_ = M(b, BAND)()
                        elif abs(z - z0) == hd and abs(x - xc) < hw - 1 and 6 < y < TH - 6 and (x - xc) % 4 == 0 and z > z0:
                            s_ = MURAL[(y // 3 + x) % 5]                 # 앞면 큰 벽화(칠 흔적)
                        else:
                            s_ = 'cut_sandstone' if (x + y) % 7 else SS
                        b.set(x, y, z, s_)
        thw = TW - (TH - 1) // 5; thd = D // 2 - ((TH - 1) // 5) // 3
        for x in range(xc - thw - 1, xc + thw + 2):     # 갈매기 돌림띠(위가 밖으로)
            for z in range(z0 - thd - 1, z0 + thd + 2):
                if abs(x - xc) == thw + 1 or abs(z - z0) == thd + 1:
                    b.set(x, TH, z, 'chiseled_sandstone')
                    b.set(x, TH - 1, z, stairs('smooth_sandstone', ('west' if x > xc else 'east') if abs(x - xc) == thw + 1 else ('north' if z > z0 else 'south'), 'top'))
                else:
                    b.set(x, TH, z, SS)
        if flags:
            for kk in (-1, 1):
                fx = xc + kk * (TW // 2)
                fz = z0 + D // 2 + 1
                for y in range(0, TH + 5):
                    if (fx, y, fz) not in b.b:
                        b.set(fx, y, fz, 'dark_oak_fence')
                for y in (TH - 2, TH - 9):
                    hd_ = D // 2 - (y // 5) // 3
                    b.set(fx, y, z0 + hd_ + 1, st('red_wall_banner', facing='south'))
    gh = int(18 * f)
    for x in range(cx - gate - 1, cx + gate + 2):
        for z in range(z0 - 3, z0 + 4):
            for y in range(gh, gh + 4):
                b.set(x, y, z, M(b, BAND)() if y == gh + 2 else 'cut_sandstone')
            b.set(x, gh + 4, z, stairs('smooth_sandstone', 'north' if z > z0 else 'south', 'top') if abs(z - z0) == 3 else SS)
    for x in (cx - gate - 1, cx + gate + 1):
        for z in range(z0 - 3, z0 + 4):
            for y in range(0, gh):
                b.set(x, y, z, 'chiseled_sandstone' if y % 5 == 0 else 'cut_sandstone')
    b.set(cx, gh + 1, z0 + 4, 'gold_block'); b.set(cx - 1, gh + 1, z0 + 4, stairs('smooth_sandstone', 'east', 'top'))
    b.set(cx + 1, gh + 1, z0 + 4, stairs('smooth_sandstone', 'west', 'top'))      # 날개 해 원반


def papyrus_column(b, x, z, h, w=2):
    """파피루스 기둥: w×w 몸통, 밑 받침, 위 넓은 머리(한 칸씩 밖으로)."""
    for y in range(0, h):
        for dx in range(w):
            for dz in range(w):
                if y == 0:
                    s_ = 'chiseled_sandstone'
                elif y % 5 == 3 and y < h - 3:
                    s_ = MURAL[(y // 5 + x) % 5]
                else:
                    s_ = 'cut_sandstone' if (y + dx) % 4 else SS
                b.set(x + dx, y, z + dz, s_)
    for dx in range(-1, w + 1):
        for dz in range(-1, w + 1):
            if 0 <= dx < w and 0 <= dz < w:
                b.set(x + dx, h, z + dz, 'chiseled_sandstone')
            else:
                f = 'east' if dx < 0 else 'west' if dx >= w else 'south' if dz < 0 else 'north'
                b.set(x + dx, h, z + dz, stairs('smooth_sandstone', f, 'top'))
    for dx in range(-1, w + 1):
        for dz in range(-1, w + 1):
            b.set(x + dx, h + 1, z + dz, 'cut_sandstone')


def hypostyle(b, cx, z0, z1, rows=((4, 16), (10, 12), (16, 12)), step=6, ruin=0.3):
    """열주실: rows = (가운데에서 x 거리, 기둥 높이). 가운데 통로 높음, 지붕돌(일부 무너짐), 바깥 벽."""
    zs = list(range(z0, z1 - 1, step))
    hmax = rows[0][1] + 2
    for sx in (-1, 1):
        for (off, h) in rows:
            for z in zs:
                x = cx + sx * off - (1 if sx < 0 else 0)
                fallen = b.rng.random() < 0.08 and off != rows[0][0]
                if fallen:
                    for j in range(h - 2):
                        b.set(x + sx * (2 + j), 0, z, 'cut_sandstone' if j % 4 else 'chiseled_sandstone')
                        b.set(x + sx * (2 + j), 0, z + 1, 'cut_sandstone')
                    box(b, x, x + 1, 0, 1, z, z + 1, 'cut_sandstone')
                else:
                    papyrus_column(b, x, z, h)
        # 지붕돌: 각 줄 높이에 얹음
        for (off, h) in rows:
            y = h + 2
            xa = cx + sx * (off - (3 if off == rows[0][0] else 3))
            xb = cx + sx * (off + 3)
            for x in range(min(xa, xb), max(xa, xb) + 1):
                for z in range(z0 - 1, z1 + 2):
                    if off == rows[0][0] and abs(x - cx) < off:
                        continue
                    if nz(b, x * 1.0, z * 1.0, 6, 8) > 1 - ruin * 2.2 or (x, y, z) in b.b:
                        continue
                    if (x, h + 1, z) in b.b or any((x, h + 1, z + dz) in b.b for dz in (-2, -1, 1, 2)) or True:
                        b.set(x, y, z, slab('cut_sandstone', 'bottom') if (x + z) % 3 == 0 else 'cut_sandstone')
        # 바깥 벽(높이 = 바깥 줄 높이)
        xo = cx + sx * (rows[-1][0] + 4)
        for z in range(z0 - 2, z1 + 3):
            for y in range(0, rows[-1][1] + 3):
                if nz(b, xo * 1.0, z * 1.0 + y * 0.7, 5, 9) > 0.55 and y > 3:
                    continue
                b.set(xo, y, z, MURAL[(z // 3) % 5] if y in (6, 7) and z % 3 else 'cut_sandstone')
    # 가운데 통로 위 높은 들보(돌창 = 빛 드는 틈)
    for z in zs[::2]:
        for x in range(cx - rows[0][0], cx + rows[0][0] + 1):
            b.set(x, rows[0][1] + 2, z, 'cut_sandstone'); b.set(x, rows[0][1] + 2, z + 1, 'cut_sandstone')
    for x in range(cx - rows[-1][0] - 4, cx + rows[-1][0] + 5):
        for z in range(z0 - 2, z1 + 3):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, M(b, PAVE)())
    return hmax


def obelisk(b, x, z, h, broken=False):
    for y in range(0, h):
        w = 1 if y < h - 3 else 0
        for dx in range(-w, w + 1):
            for dz in range(-w, w + 1):
                b.set(x + dx, y, z + dz, 'chiseled_sandstone' if y % 6 == 2 and w else 'cut_sandstone')
    if broken:
        for j in range(h // 2):
            b.set(x + 2 + j, 0, z + 1, 'cut_sandstone'); b.set(x + 2 + j, 0, z, 'cut_sandstone')
    else:
        b.set(x, h, z, 'gold_block')
    box(b, x - 2, x + 2, -1, -1, z - 2, z + 2, 'chiseled_sandstone')


def sphinx(b, sx, z0, L=44, face='south'):
    """누운 스핑크스: 몸통·앞발·머리(줄무늬 두건)·떨어진 코. z0 = 꼬리 쪽 끝."""
    Wd, Hb = 11, 9
    for z in range(z0, z0 + L):
        for x in range(sx - Wd // 2, sx + Wd // 2 + 1):
            t = (z - z0) / L
            hh = Hb - (1 if abs(x - sx) == Wd // 2 else 0) - (2 if t < 0.12 else 0) + (1 if 0.45 < t < 0.8 and abs(x - sx) < 3 else 0)
            for y in range(0, hh):
                b.set(x, y, z, 'sandstone' if y < hh - 1 else SS)
    for kk in (-1, 1):
        for z in range(z0 + L, z0 + L + 12):
            for x in (sx + kk * 3, sx + kk * 4):
                b.set(x, 0, z, 'cut_sandstone'); b.set(x, 1, z, SS)
                b.set(x, 2, z, slab('smooth_sandstone')) if z < z0 + L + 10 else None
    hz = z0 + L - 4
    for y in range(Hb, Hb + 12):
        for x in range(sx - 5, sx + 6):
            for z in range(hz - 4, hz + 4):
                inner = abs(x - sx) <= 3 and z >= hz + 1
                if y > Hb + 9 and abs(x - sx) > 3:
                    continue
                if abs(x - sx) >= 4 or z < hz:
                    b.set(x, y, z, 'yellow_terracotta' if (y + x) % 2 else 'blue_terracotta')
                elif inner or z >= hz:
                    b.set(x, y, z, SS if y > Hb + 2 else 'cut_sandstone')
    for y in range(Hb + 3, Hb + 9):                     # 얼굴: 눈·코 자리
        pass
    b.set(sx - 2, Hb + 7, hz + 4, stairs('smooth_sandstone', 'north', 'top')); b.set(sx + 2, Hb + 7, hz + 4, stairs('smooth_sandstone', 'north', 'top'))
    b.set(sx, Hb + 5, hz + 4, None)                     # 떨어져 나간 코 자리
    for z in range(hz - 3, hz + 4):
        b.set(sx, Hb + 12, z, 'yellow_terracotta')     # 두건 위 줄
    for y in range(Hb - 4, Hb):                         # 턱수염 조각(부러짐)
        b.set(sx, y, hz + 4, 'cut_sandstone') if y > Hb - 3 else None


def small_true(b, cx, cz, W, collapse=False, temple=True):
    H = int(W * 0.62)
    top = true_pyramid(b, cx, cz, W, H, casing_frac=0.8, gold=False)
    if collapse:                                        # 동쪽 절반이 무너져 돌무더기
        for (x, z), yt in list(top.items()):
            if x > cx - 2:
                cut = int((x - cx + 2) * 0.9 + nz(b, x * 1.0, z * 1.0, 5, 4) * 3)
                for y in range(max(1, yt - cut), yt + 1):
                    b.b.pop((x, y, z), None)
                top[(x, z)] = max(0, yt - cut)
        for _ in range(W * 4):
            x = cx + int(b.rng.uniform(W * 0.2, W * 0.75)); z = cz + int(b.rng.uniform(-W * 0.5, W * 0.5))
            if (x, 0, z) not in b.b:
                b.set(x, 0, z, b.rng.choice(['sandstone', 'cut_sandstone', slab('sandstone'), SS]))
                if b.rng.random() < 0.35:
                    b.set(x, 1, z, b.rng.choice(['sandstone', slab('cut_sandstone')]))
    if temple:                                          # 동쪽 작은 제단 + 남쪽 문
        for x in range(cx - 2, cx + 3):
            for y in range(0, 3):
                b.b.pop((x, y, cz + W // 2), None)
        for x in (cx - 3, cx + 3):
            for y in range(0, 4):
                b.set(x, y, cz + W // 2 + 1, 'cut_sandstone')
        for x in range(cx - 3, cx + 4):
            b.set(x, 4, cz + W // 2 + 1, 'chiseled_sandstone' if x == cx else 'cut_sandstone')
    return top


def enclosure(b, x0, x1, z0, z1, h=7, gaps=(), ruin=0.25):
    """둘레 담: 두께 2, 위 돌림띠, 군데군데 무너짐. gaps = [(x 또는 z 범위...)] 문 자리(남쪽 x 범위)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x0 + 1, x1 - 1, x1) or z in (z0, z0 + 1, z1 - 1, z1)):
                continue
            if any(z in (z1 - 1, z1) and g0 <= x <= g1 for (g0, g1) in gaps):
                continue
            n = nz(b, x * 1.0, z * 1.0, 8, 10)
            hh = h if n < 1 - ruin * 2 else max(1, int(h * (1 - (n - (1 - ruin * 2)) * 2.5)))
            for y in range(0, hh):
                b.set(x, y, z, 'cut_sandstone' if y < hh - 1 else ('chiseled_sandstone' if (x + z) % 6 == 0 else SS))
            if hh < h and b.rng.random() < 0.4:
                for j in range(1, 3):
                    q = (x + b.rng.choice((-j, j)), 0, z + b.rng.choice((-j, j)))
                    if q not in b.b:
                        b.set(*q, b.rng.choice([slab('cut_sandstone'), 'cut_sandstone', slab('sandstone')]))


def dune(b, x0, x1, z0, z1, peak, horn_dir='east', base=None):
    """초승달 모래 언덕(바르한): 바람(서→동). 등은 완만, 동쪽 미끄럼면은 가파름, 남북 뿔이 바람 아래로. 표면 물결."""
    base = base or {}
    cxw, czw = (x0 + x1) / 2, (z0 + z1) / 2
    Lx, Lz = (x1 - x0) / 2, (z1 - z0) / 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u = (x - cxw) / Lx                        # -1(서) … 1(동)
            v = (z - czw) / Lz                        # -1 … 1
            horn = 0.55 * v * v                         # 뿔: 가장자리일수록 동쪽으로 밀림
            uu = u - horn
            if abs(v) > 1:
                continue
            if uu < 0:
                prof = (1 - (uu / -1.0) ** 2) if uu > -1 else 0       # 바람받이 완만
            else:
                prof = max(0.0, 1 - uu / 0.35)                         # 미끄럼면 가파름
            prof *= (1 - v * v) ** 0.6
            if prof <= 0:
                continue
            h = peak * prof + 0.8 * math.sin(x * 0.45 + z * 0.12) * min(1.0, prof * 3)
            h += 2.0 * nz(b, x * 1.0, z * 1.0, 22, 11) * prof
            hs = int(round(h))
            g = base.get((x, z), -1)
            for y in range(0, hs):
                if y > g and ((x, y, z) not in b.b or name_of(b.b[(x, y, z)]) not in FULL):
                    b.set(x, y, z, 'sand')
            if hs > 0 and hs > g and b.rng.random() < 0.003:
                b.set(x, hs, z, 'dead_bush')


def sand_sea(b, xw, xe, z0, z1, peak, base, wave=34, amp=3.5, span=None):
    """바람(서→동) 모래 바다: 바람에 수직인 물결 언덕이 줄지어 서고, 동쪽 끝(건물 쪽)으로 갈수록 높게 쌓임.
    가장자리는 노이즈로 흐려 네모가 보이지 않게."""
    for x in range(xw, xe + 1):
        t = (x - xw) / (xe - xw)
        for z in range(z0, z1 + 1):
            nn = nz(b, x * 1.0, z * 1.0, 26, 19)
            fz = min(1.0, (z - z0) / 45 + nn * 0.4, (z1 - z) / 45 + nn * 0.4)
            fx = min(1.0, (x - xw) / 35 + nz(b, z * 1.0, x * 1.0, 20, 20) * 0.4)
            m = max(0.0, min(fz, fx))
            if m <= 0:
                continue
            m = m * m * (3 - 2 * m)
            ph = (x + 7 * nz(b, 0.0, z * 1.0, 40, 21)) * 2 * math.pi / wave
            ridge = amp * max(0.0, math.sin(ph)) ** 1.6 * (0.6 + 0.4 * nn)
            ramp = peak * max(0.0, (t - 0.5) / 0.5) ** 1.7
            if span:                                   # 쌓임은 막아 선 면(남북 구간) 앞에서만, 모서리 밖은 서서히 낮아짐
                dz_ = max(span[0] - z, 0, z - span[1])
                ramp *= max(0.0, 1 - dz_ / 30) ** 2
            h = m * (1.0 + ridge + ramp) + 0.5 * math.sin(x * 0.55 + z * 0.17) * m
            hs = int(round(h))
            g = base.get((x, z), -1)
            for y in range(0, hs):
                if y > g and ((x, y, z) not in b.b or name_of(b.b[(x, y, z)]) not in FULL):
                    b.set(x, y, z, 'sand')
            if hs > g and hs > 0 and b.rng.random() < 0.002:
                b.set(x, hs, z, 'dead_bush')


def settle(b):
    """모래 가라앉히기: 밑이 빈 모래는 아래로 내리고, 모래에 덮인 덤불은 모래로."""
    for (x, y, z) in sorted([k for k, v in b.b.items() if name_of(v) == 'sand'], key=lambda k: k[1]):
        if (x, y, z) not in b.b:
            continue
        yy = y
        while yy > 0:
            below = b.b.get((x, yy - 1, z))
            if below is None:
                yy -= 1
            elif name_of(below) == 'dead_bush' or name_of(below) not in FULL:   # 덤불·반블록 잔해는 모래에 묻힘
                b.b.pop((x, yy - 1, z)); yy -= 1
            else:
                break
        if yy != y:
            b.b.pop((x, y, z)); b.set(x, yy, z, 'sand')


def complex_(seed=11):
    b = Build('피라미드 단지', seed)
    W, H = 85, 54                                       # 11/19 사용자: 규모 0.7배(121·77 → 85·54)
    cx, cz = 0, 0
    Hw = W // 2
    top = true_pyramid(b, cx, cz, W, H)
    zs = entrance(b, cx, cz, W, H, top)
    tomb(b, cx, cz)
    # 둘레 담(피라미드에서 10칸), 남쪽 장제전 자리 비움
    e0, e1 = -Hw - 9, Hw + 9
    enclosure(b, e0, e1, e0, e1, h=6, gaps=[(-15, 15)])
    # 장제전: 담 남쪽 문 자리, 기둥 마당(가로 37 × 세로 26)
    t0 = e1 - 6; t1 = t0 + 20
    for x in range(-14, 15):
        for z in range(t0, t1 + 1):
            b.set(x, -1, z, M(b, PAVE)())
            edge = abs(x) in (13, 14) or z in (t1 - 1, t1)
            if edge and not (abs(x) <= 3 and z >= t1 - 1):
                for y in range(0, 8):
                    b.set(x, y, z, MURAL[(x + z) % 5] if y in (4, 5) and (x + z) % 3 == 0 else 'cut_sandstone')
                b.set(x, 8, z, 'chiseled_sandstone' if (x + z) % 4 == 0 else SS)
    for x in range(-11, 12, 5):                         # 마당 둘레 네모 기둥 + 지붕(회랑)
        for z in (t0 + 3, t1 - 4):
            box(b, x, x + 1, 0, 6, z, z + 1, 'cut_sandstone')
            b.set(x, 4, z, MURAL[x % 5]); b.set(x + 1, 4, z + 1, MURAL[(x + 2) % 5])
    for x in range(-12, 13):
        for z in list(range(t0, t0 + 6)) + list(range(t1 - 6, t1)):
            if (x, 7, z) not in b.b and nz(b, x * 1.0, z * 1.0, 6, 12) < 0.5:
                b.set(x, 7, z, 'cut_sandstone' if (x + z) % 3 else slab('cut_sandstone', 'top'))
    for x in (-3, 3):                                   # 남쪽 문 기둥 + 상인방
        for y in range(0, 10):
            b.set(x, y, t1 + 1, 'chiseled_sandstone' if y % 4 == 0 else 'cut_sandstone')
    for x in range(-4, 5):
        b.set(x, 10, t1 + 1, 'cut_sandstone'); b.set(x, 11, t1 + 1, M(b, BAND)())
    box(b, -1, 1, 0, 1, t0 + 8, t0 + 10, 'polished_blackstone')                      # 제단
    b.set(0, 2, t0 + 9, 'gold_block')
    # 둑길(남쪽, 길이 70, 폭 9: 벽 둘 + 지붕돌 일부, 위로 빛 틈)
    c0, c1 = t1 + 2, t1 + 51
    for z in range(c0, c1 + 1):
        for x in range(-4, 5):
            b.set(x, -1, z, M(b, PAVE)())
        for x in (-4, 4):
            for y in range(0, 6):
                b.set(x, y, z, MURAL[(z // 2) % 5] if y == 3 and z % 4 == 0 else 'cut_sandstone')
        if z % 9 not in (0, 1) and nz(b, 0.0, z * 1.0, 10, 13) < 0.45:
            for x in range(-4, 5):
                b.set(x, 6, z, 'cut_sandstone' if abs(x) == 4 else slab('cut_sandstone'))
        if z % 12 == 0:
            b.set(0, 5, z, lantern(True)) if (0, 6, z) in b.b else None
    # 열주실(둑길 남쪽 끝) + 탑문 + 오벨리스크
    h0 = c1 + 1
    hypostyle(b, 0, h0 + 2, h0 + 32, rows=((4, 13), (9, 10), (14, 10)), step=5)
    pz = h0 + 39
    pylon(b, 0, pz, f=0.8)
    for x in range(-6, 7):                              # 탑문 문 바닥
        for z in range(h0 + 32, pz + 12):
            b.set(x, -1, z, M(b, PAVE)())
    obelisk(b, -10, pz + 12, 18)
    obelisk(b, 10, pz + 12, 16, broken=True)
    for x in range(-9, 10):                             # 탑문 앞 광장 + 숫양 스핑크스 길(작은 받침 줄)
        for z in range(pz + 6, pz + 32):
            if b.rng.random() < 0.85 and (x, -1, z) not in b.b:
                b.set(x, -1, z, M(b, PAVE)())
    for z in range(pz + 17, pz + 32, 5):
        for x in (-8, 8):
            box(b, x - 1, x + 1, 0, 0, z - 1, z + 1, 'cut_sandstone')
            box(b, x - 1, x + 1, 1, 2, z, z + 1, 'sandstone')
            b.set(x, 3, z + 1, 'chiseled_sandstone')
    # 스핑크스(둑길 동쪽, 남쪽을 봄)
    sphinx(b, 26, c0 + 3, L=34)
    # 왕비 피라미드 셋(동쪽 담 밖, 남북 줄)
    qx = e1 + 19
    for i, (qz, coll) in enumerate(((-28, False), (0, True), (28, False))):
        small_true(b, qx, qz, 19, collapse=coll)
    # 서쪽 모래 바다: 담 너머에서 물결 언덕이 줄지어 오고, 피라미드 서쪽 면 아래를 높이 16까지 묻음
    base = dict(top)
    sand_sea(b, -Hw - 70, -Hw + 15, -Hw - 28, Hw + 42, 11, base, span=(-Hw, Hw - 7))
    # 장제전·둑길 서쪽 발치 모래
    for z in range(t0, c1 + 40):
        for x in range(-30, -4):
            d = -4 - x
            hs = int(4 - d * 0.18 + nz(b, x * 1.0, z * 1.0, 9, 14) * 2)
            for y in range(0, max(0, hs)):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, 'sand')
    settle(b)
    fl = b.floating()
    for p in fl:
        b.b.pop(p, None)
    print('  외톨이 정리', len(fl))
    return P2.center_front(b)


# ---------------- 계단 피라미드(조세르) ----------------
def step_pyramid(seed=12):
    b = Build('계단 피라미드', seed)
    # 6단: 남북으로 조금 긴 직사각(조세르처럼), 단마다 비탈진 벽(바깥 쪽 계단돌로 기울기)
    tiers = [(29, 25, 7), (25, 21, 7), (21, 17, 6), (17, 13, 6), (13, 9, 6), (9, 6, 5)]     # (반폭 x, 반폭 z, 높이) 11/19 0.7배
    y = 0
    for i, (hx, hz, th) in enumerate(tiers):
        for yy in range(y, y + th):
            ins = (yy - y) // 4                         # 단 안에서 안으로 기움
            for x in range(-hx + ins, hx - ins + 1):
                for z in range(-hz + ins, hz - ins + 1):
                    edge = abs(x) == hx - ins or abs(z) == hz - ins
                    if edge:
                        n = nz(b, x * 1.0 + yy, z * 1.0, 6, 15)
                        s_ = 'cut_sandstone' if yy % 3 == 0 else ('sandstone' if n > 0.35 else SS)
                        b.set(x, yy, z, s_)
                    elif yy == y + th - 1 or yy < 2:
                        b.set(x, yy, z, 'sandstone')
                    else:
                        b.set(x, yy, z, 'sandstone')
        # 기울기 계단돌: 단 안에서 안으로 들어가는 칸 위에 계단
        for yy in range(y + 3, y + th, 4):
            ins = (yy + 1 - y) // 4
            for x in range(-hx + ins - 1, hx - ins + 2):
                for z in range(-hz + ins - 1, hz - ins + 2):
                    if abs(x) == hx - ins + 1 or abs(z) == hz - ins + 1:
                        if (x, yy, z) in b.b and (x, yy + 1, z) not in b.b:
                            f = ('west' if x > 0 else 'east') if abs(x) == hx - ins + 1 and abs(z) < hz - ins + 1 else ('north' if z > 0 else 'south')
                            if abs(x) == hx - ins + 1 and abs(z) == hz - ins + 1:
                                continue
                            b.set(x, yy, z, stairs('smooth_sandstone', f))
        y += th
    ytop = y
    for x in range(-5, 6):                              # 꼭대기 작은 사당 + 금
        for z in range(-3, 4):
            b.set(x, ytop, z, SS)
    for (x, z) in ((-4, -2), (4, -2), (-4, 2), (4, 2)):
        for yy in range(ytop + 1, ytop + 5):
            b.set(x, yy, z, 'cut_sandstone')
    for x in range(-4, 5):
        for z in range(-2, 3):
            b.set(x, ytop + 5, z, slab('cut_sandstone') if abs(x) < 4 or abs(z) < 2 else 'chiseled_sandstone')
    b.set(0, ytop + 1, 0, 'gold_block'); b.set(0, ytop + 2, 0, 'raw_gold_block')
    # 남쪽 가운데 문 + 굴 + 방
    for z in range(0, 27):
        for x in range(-1, 2):
            for yy in range(0, 4):
                b.b.pop((x, yy, z), None)
        for x in (-2, 2):
            for yy in range(0, 5):
                b.set(x, yy, z, 'cut_sandstone' if z % 6 else 'chiseled_sandstone')
        for x in range(-2, 3):
            b.set(x, 4, z, 'cut_sandstone'); b.set(x, -1, z, 'cut_sandstone')
        if z % 8 == 4:
            b.set(0, 3, z, lantern(True))
    for x in range(-6, 7):
        for z in range(-6, 7):
            for yy in range(0, 8):
                if abs(x) == 6 or abs(z) == 6:
                    b.set(x, yy, z, 'blue_terracotta' if yy in (3, 4) and (x + z) % 2 else 'cyan_terracotta' if yy in (3, 4) else 'cut_sandstone')
                elif yy < 7:
                    b.b.pop((x, yy, z), None)
            b.set(x, -1, z, 'chiseled_sandstone' if (x + z) % 2 else 'cut_sandstone')
    for z in range(-1, 2):
        b.b.pop((0, 0, 6), None); b.b.pop((0, 1, 6), None); b.b.pop((0, 2, 6), None)
        for x in range(-1, 2):
            for yy in range(0, 4):
                b.b.pop((x, yy, 6), None)
    box(b, -1, 1, 0, 0, -2, 2, 'polished_blackstone'); b.set(0, 1, 0, 'gold_block')
    for (dx, dz) in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        b.set(dx, 0, dz, 'decorated_pot[facing=south,waterlogged=false,cracked=false]')
    b.set(0, 6, 0, lantern(True)); b.set(0, 7, 0, chain())
    # 오목·볼록 무늬 둘레 담(조세르): 3칸마다 한 칸 들어간 홈, 남쪽 열주 입구
    X0, X1, Z0, Z1 = -44, 44, -40, 58
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if not (x in (X0, X1) or z in (Z0, Z1)):
                continue
            alongx = z in (Z0, Z1)
            t = x if alongx else z
            niche = t % 6 in (2, 3)
            if z == Z1 and -6 <= x <= 6:
                continue
            n = nz(b, x * 1.0, z * 1.0, 9, 16)
            hh = 9 if n < 0.5 else max(2, int(9 - (n - 0.5) * 22))
            ox, oz = (0, (1 if z == Z0 else -1)) if alongx else ((1 if x == X0 else -1), 0)
            for yy in range(0, hh):
                if niche and 1 <= yy < hh - 1:
                    b.set(x + ox, yy, z + oz, 'smooth_sandstone')       # 홈: 안으로 한 칸
                else:
                    b.set(x, yy, z, 'smooth_sandstone' if yy < hh - 1 else 'chiseled_sandstone')
                    b.set(x + ox, yy, z + oz, 'sandstone')
            if hh < 9 and b.rng.random() < 0.3:
                b.set(x - ox * 2, 0, z - oz * 2, b.rng.choice([slab('smooth_sandstone'), 'smooth_sandstone', slab('sandstone')]))
    # 남쪽 열주 입구(지붕 덮인 통로, 붙은 기둥 두 줄)
    for z in range(Z1 - 17, Z1 + 1):
        for x in range(-6, 7):
            b.set(x, -1, z, M(b, PAVE)())
        for x in (-6, 6):
            for yy in range(0, 8):
                b.set(x, yy, z, 'smooth_sandstone')
        if z % 3 == 0:
            for x in (-4, 4):
                for yy in range(0, 7):
                    b.set(x, yy, z, 'cut_sandstone' if yy % 2 else 'smooth_sandstone')
                b.set(x + (1 if x < 0 else -1), 0, z, 'cut_sandstone')
        for x in range(-6, 7):
            if nz(b, x * 1.0, z * 1.0, 5, 17) < 0.5:
                b.set(x, 8, z, slab('smooth_sandstone') if abs(x) < 6 else 'chiseled_sandstone')
    # 안뜰: 남쪽 마당 + 제단 + 작은 신전(동쪽)
    for (ax, az) in ((-16, 40), (16, 40)):
        box(b, ax - 2, ax + 2, -1, -1, az - 2, az + 2, 'chiseled_sandstone')
        box(b, ax - 1, ax + 1, 0, 1, az - 1, az + 1, 'smooth_sandstone')
        b.set(ax, 2, az, st('campfire', facing='north', lit=False, signal_fire=False, waterlogged=False))
    for x in range(31, 41):
        for z in range(-14, 8):
            edge = x in (31, 40) or z in (-14, 7)
            for yy in range(0, 8 if edge else 0):
                b.set(x, yy, z, 'smooth_sandstone' if yy < 7 else 'chiseled_sandstone')
            b.set(x, -1, z, M(b, PAVE)())
            if not edge and nz(b, x * 1.0, z * 1.0, 4, 18) < 0.3:
                b.set(x, 8, z, slab('smooth_sandstone'))
    for z in range(-3, 0):
        for yy in range(0, 4):
            b.b.pop((31, yy, z), None)
    for z in range(-12, 6, 4):
        box(b, 34, 34, 0, 6, z, z, 'cut_sandstone'); box(b, 37, 37, 0, 6, z, z, 'cut_sandstone')
    # 모래: 서쪽 언덕 + 담 안 서쪽 쌓임
    top = {}
    for (x, yy, z) in b.b:
        if yy > top.get((x, z), -1):
            top[(x, z)] = yy
    sand_sea(b, X0 - 56, -14, Z0 - 21, Z1 - 7, 8, top, span=(-25, 25))
    settle(b)
    fl = b.floating()
    for p in fl:
        b.b.pop(p, None)
    print('  외톨이 정리', len(fl))
    return P2.center_front(b)


DESIGNS = [
    ('des3_pyr_complex', '사막 피라미드 단지 3차(참피라미드·왕비 피라미드·장제전·둑길·열주실·탑문·스핑크스)', complex_),
    ('des3_pyr_step', '사막 계단 피라미드 3차(조세르식 6단·홈 무늬 둘레 담·열주 입구)', step_pyramid),
    ('des_oasis_lake', '사막 오아시스 호수(2차 그대로)', P2.oasis),
]
