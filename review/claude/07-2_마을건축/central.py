"""15-0 가운데 들 소재(12/07 사용자 "가운데 들 소재는 다 좋아 보여 전부 채용, 꽃봉오리 샘은 황혼의 숲 곳곳 3곳").
RPG(엘든링·젤다)에서 '성격'만 빌려 이 맵에 맞게 새로 설계한 원작 구조물. 특정 게임 건물을 옮기지 않는다.
좌표: +X 동, +Z 남(앞), y=-1 땅 윗면, 원점 = 붙일 때 발 칸(가운데). 땅 밑으로 파는 칸은 'cave_air'(설치 때 땅을 팜), 'air'/빈칸은 땅을 건드리지 않음.
 1 cen_giant_bones   쓰러진 거인의 뼈 들판(2차 12/08: 옆으로 쓰러져 웅크린 거인, 1/3 묻힘, 갈비 아치 밑을 걸음, 두개골 속 굴, 이끼·얼룩·흙 둔덕, 1.3배)
 2 cen_old_stump     벼락 맞은 거목 그루터기(속 빈 그루터기, 안벽 나선 판자길, 활처럼 솟은 뿌리) — 12/07 섬 조각에서 바꿈
 3 cen_battlefield   옛 전장 터(2차: 무너진 성문 두 탑 + 문에 박힌 공성 망치 + 무덤 둔덕·쓰러진 공성탑)
 4 cen_catacomb      지하 묘지(2차: 팔각 영묘·구리 지붕·두건 석상 여섯 + 지하 방 셋)
 5 cen_flower_spring 꽃봉오리 샘(꽃잎 여섯 장이 벌어진 둥근 샘, 색 세 가지: maple·amber·blush)
 6 cen_machine       잠든 고대 기계 잔해(반쯤 묻힌 둥근 몸통, 꺾인 다리 여섯, 녹슨 구리, 속 방)
 7 cen_stone_head    쓰러진 왕의 거상(2차: 하늘 보고 누운 왕관 얼굴, 입으로 들어가는 속 방, 칼자루 쥔 거대한 손)
 8 cen_great_hole    땅 밑으로 뚫린 큰 구멍(지름 약 40, 벽 따라 나선 계단길, 바닥 못과 굴 방)
"""
import math
from kit2 import Build, st, stairs, lantern, fill, clear, disk, ring, M
from waystone2 import done

CA = 'cave_air'
MOSSY = {'stone_bricks': 3, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 2, 'mossy_cobblestone': 1}
BONE = {'bone_block[axis=y]': 8, 'calcite': 2}


def _facing(dx, dz):
    if abs(dx) >= abs(dz): return 'east' if dx > 0 else 'west'
    return 'south' if dz > 0 else 'north'


def _noise(seed):
    import random
    r = random.Random(seed); ph = [r.random() * 6.283 for _ in range(6)]
    return lambda a, k=1.0: k * (0.5 * math.sin(3 * a + ph[0]) + 0.3 * math.sin(5 * a + ph[1]) + 0.2 * math.sin(9 * a + ph[2]))


def _mound(b, cx, cz, r, h, mat='coarse_dirt', top='grass_block[snowy=false]'):
    """낮은 흙 둔덕(땅 위)."""
    for (x, z) in disk(cx, cz, r):
        d = math.hypot(x - cx, z - cz) / max(r, 1); hh = int(round(h * (1 - d * d)))
        for y in range(0, hh): b.set(x, y, z, mat if y < hh - 1 else top)


# ------------------------------------------------------------------ 1 쓰러진 거인의 뼈 들판
# 2차(12/08 사용자 "대자로 뻗은 자세가 우스꽝스러움, 뼈 블록만이라 오래된 느낌 없음, 이끼·부식, 더 크게"):
#  옆으로 쓰러져 몸을 웅크린 거인(등뼈가 활처럼 굽음), 몸의 1/3쯤 땅에 묻힘. 위쪽 갈비뼈가 높은 아치(밑으로 걸어 지남),
#  무릎을 배 쪽으로 당긴 다리, 앞으로 뻗다 꺾인 팔과 반쯤 묻힌 손, 옆으로 누운 두개골(위로 난 눈구멍, 뒤통수 굴 → 속 방), 벌어진 턱.
#  크기 약 1.3배(등뼈 180칸, 갈비 아치 최고 약 30칸). 재질: 뼈 블록 + 방해석·섬록암(바랜 뼈)·점적석 블록·응회암(얼룩),
#  아래쪽일수록 이끼·흙 껍질, 윗면 이끼 덩어리와 풀·고사리, 옆면 덩굴, 깎여 나간 구멍, 몸 둘레·갈비 안 흙 둔덕.
def cen_giant_bones(seed=1511):
    b = Build('쓰러진 거인의 뼈', seed); R = b.rng
    import random
    nz = random.Random(seed + 7); ph = [nz.random() * 6.283 for _ in range(9)]
    def patch(x, y, z):                                                      # 넓은 얼룩(-1..1)
        return 0.5 * math.sin(x / 9 + ph[0]) * math.cos(z / 11 + ph[1]) + 0.3 * math.sin((x + z) / 6 + ph[2]) + 0.2 * math.sin(y / 4 + x / 13 + ph[3])
    def bone(x, y, z, axis='y'):
        if y < -1: return                                                    # 땅속(묻힘)
        pt = patch(x, y, z); r = R.random()
        if y <= 1 and r < 0.30: s_ = 'dripstone_block' if r < 0.12 else 'tuff'
        elif pt > 0.45 and r < 0.55: s_ = 'calcite' if r < 0.3 else 'diorite'
        elif pt < -0.5 and r < 0.35: s_ = 'dripstone_block'
        elif r < 0.08: s_ = 'calcite'
        else: s_ = f'bone_block[axis={axis}]'
        b.set(x, y, z, s_)
    def ax(d):
        a = [abs(v) for v in d]; return 'xyz'[a.index(max(a))]
    def tube(p, q, r, axis=None):
        d = [q[k] - p[k] for k in range(3)]; axis = axis or ax(d)
        n = int(max(abs(v) for v in d)) + 1
        for i in range(n + 1):
            t = i / max(n, 1); cx, cy, cz = (p[k] + d[k] * t for k in range(3))
            rr = r if callable(r) is False else r(t)
            ri = int(math.ceil(rr))
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    for dz in range(-ri, ri + 1):
                        if dx * dx + dy * dy + dz * dz <= rr * rr + 0.5: bone(int(round(cx + dx)), int(round(cy + dy)), int(round(cz + dz)), axis)
    # 등뼈: 꼬리(x -90) → 목(x 92), 배 쪽(+z)으로 웅크려 활처럼 굽음. 마디 5칸마다 굵게, 등 쪽(-z)으로 가시 돌기
    def spine(x): return -24 * (1 - (x / 92) ** 2)                          # z(가운데가 등 쪽으로 밀림)
    for x in range(-90, 93):
        z0 = spine(x); r = 4 if x % 5 == 0 else 3
        for dy in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if dy * dy + dz * dz <= r * r and R.random() > 0.04: bone(x, dy, int(round(z0 + dz)), 'x')
        if x % 5 == 0 and R.random() < 0.8:                                   # 가시 돌기(등 쪽, 살짝 위로)
            L_ = 7 + R.randint(0, 4)
            tube((x, 2, z0 - 3), (x - 2, 5 + R.randint(0, 3), z0 - 3 - L_), lambda t: 1.6 - t, 'z')
    # 갈비뼈(가슴 x -20..60): 위쪽 갈비는 등뼈에서 솟아 배 쪽으로 넘어가 땅에 닿는 높은 아치(밑을 걸음)
    for x in range(-20, 61, 8):
        t = (x + 20) / 80; H = 16 + 14 * math.sin(math.pi * min(1, t * 1.15)); W = 22 + 12 * math.sin(math.pi * t)
        z0 = spine(x)
        if R.random() < 0.05: continue                                        # 빠진 갈비
        stop = 1.0 if R.random() < 0.7 else 0.6 + R.random() * 0.25           # 부러진 끝
        for i in range(0, 140):
            th = math.pi * (i / 139) * stop
            y = H * math.sin(th) + 1; z = z0 + W * (1 - math.cos(th)) / 2 * 1.0 + 2
            xx = x + int(round(3 * math.sin(th)))                              # 아치가 꼬리 쪽으로 살짝 누움
            rr = 1.5 if th < 0.6 else 1.1
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    if dx * dx + dy * dy <= rr * rr: bone(xx + dx, int(round(y)) + dy, int(round(z)), 'y')
        if stop < 1.0 and R.random() < 0.8:                                    # 떨어진 끝 조각(땅에 누움)
            zz = int(z0 + W * 0.9 + R.randint(2, 8))
            tube((x - 3, 0, zz), (x + 4, 0, zz + R.randint(-3, 3)), 1.2, 'x')
        # 아래쪽 갈비: 묻혀 등뼈 옆으로 짧게만 나옴
        tube((x, 0, z0 + 2), (x + 1, -1, z0 + 9), 1.3, 'z')
    for k in range(4):                                                         # 가슴뼈 조각(배 쪽 땅 위)
        xx = 5 + k * 11; zz = int(spine(xx) + 30 + R.randint(0, 6)); tube((xx, 0, zz), (xx + 7, 0, zz + 1), 1.5, 'x')
    # 골반(꼬리 x -90): 옆으로 누워 엉덩이뼈 날개가 세로로 섬(구멍 난 판)
    pz = spine(-90)
    for i in range(-14, 15):
        for j in range(0, 20):
            q = (i / 14) ** 2 + ((j - 6) / 14) ** 2
            if q <= 1 and not ((i / 5) ** 2 + ((j - 9) / 4) ** 2 <= 1):
                for th_ in (0, 1): bone(-92 - th_ - j // 4, j - 1, int(pz + 6 + i), 'y')
    # 다리: 무릎을 배 쪽으로 당김. 위 다리(위에 얹힘)와 아래 다리(묻힘)
    hip = (-86, 2, int(pz + 10))
    k1 = (-38, 7, int(pz + 40)); a1 = (-78, 2, int(pz + 60))                 # 무릎은 가슴 밑으로 당기고, 정강이는 꼬리 쪽으로 접힘
    tube(hip, k1, lambda t: 3.2 - 0.6 * t); tube(k1, a1, lambda t: 2.6 - 0.6 * t)
    tube((k1[0] - 1, k1[1], k1[2]), (k1[0] + 2, k1[1] + 2, k1[2] + 3), 3.5)          # 무릎뼈
    k2 = (-46, 0, int(pz + 34)); a2 = (-86, -1, int(pz + 50))
    tube((-88, 0, int(pz + 8)), k2, 2.6); tube(k2, a2, 2.2)
    for f in range(5):                                                         # 발뼈(흩어짐)
        tube((a1[0], 1, a1[2]), (a1[0] - 8 - f, 0, a1[2] + 2 * f - 4), 0.9, 'x')
    # 팔: 위 팔은 어깨(x 66)에서 배 쪽 앞으로 뻗다 팔꿈치에서 꺾여 머리 쪽으로, 손은 반쯤 묻혀 땅을 움켜쥠
    sh = (66, 4, int(spine(66) + 6)); el = (46, 8, int(spine(66) + 40)); wr = (92, 2, int(spine(66) + 46))   # 팔꿈치는 가슴 앞, 손은 얼굴 밑
    tube(sh, el, lambda t: 3.0 - 0.5 * t); tube(el, wr, lambda t: 2.3 - 0.4 * t)
    for f in range(5):
        tip = (wr[0] + 10 + R.randint(-2, 3), -1 + (f % 2), wr[2] - 8 + 4 * f)
        mid = ((wr[0] + tip[0]) // 2, 3, (wr[2] + tip[2]) // 2)
        tube(wr, mid, 1.2); tube(mid, tip, 1.0)
    tube((72, 0, int(spine(72) + 4)), (82, -1, int(spine(72) + 24)), 2.2)    # 아래 팔(거의 묻힘)
    for f in range(3): tube((82, 0, int(spine(72) + 24)), (90 + f, -1, int(spine(72) + 20 + 4 * f)), 0.9)
    # 두개골(목 x 92 너머): 옆으로 누움(정수리가 +x, 얼굴이 +z쪽 아래), 속은 굴, 위로 난 눈구멍, 뒤통수 입구
    cx, cy, cz, rx, ry, rz = 112, 10, int(spine(92) + 12), 21, 15, 18          # 머리는 가슴 쪽으로 숙임
    for x in range(cx - rx, cx + rx + 1):
        for y in range(-1, cy + ry + 1):
            for z in range(cz - rz, cz + rz + 1):
                q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                if q <= 1.0:
                    if q >= 0.72:
                        if R.random() > 0.03: bone(x, y, z, 'y')
                    else: b.set(x, y, z, CA if y < 0 else 'air')
    ex, ez = cx + 4, cz + 9                                                    # 위쪽 눈구멍 하나(아래쪽은 땅에 묻힘)
    for x in range(ex - 6, ex + 7):
        for z in range(ez - 5, ez + 6):
            for y in range(cy + 2, cy + ry + 1):
                if ((x - ex) / 6) ** 2 + ((z - ez) / 5) ** 2 <= 1: b.set(x, y, z, None)
    for z in range(cz - 6, cz + 7):                                            # 뒤통수(목 쪽) 입구, 걸어 들어감
        for y in range(0, 8):
            if (z - cz) ** 2 / 36 + (y - 2) ** 2 / 30 <= 1:
                for x in range(cx - rx - 1, cx - rx + 4): b.set(x, y, z, None)
    for x in range(cx - rx + 4, cx + rx - 3):                                  # 속 바닥 다짐
        for z in range(cz - rz + 4, cz + rz - 3):
            if ((x - cx) / (rx - 4)) ** 2 + ((z - cz) / (rz - 4)) ** 2 <= 1 and b.get(x, 0, z) in (None, 'air'): b.set(x, -1, z, 'coarse_dirt')
    jaw0 = (cx + 8, 0, cz + rz - 2)                                            # 벌어진 아래턱(배 쪽 땅 위)
    tube((cx - 8, 1, cz + rz - 4), jaw0, 2.4); tube(jaw0, (cx + 26, 0, cz + rz + 8), 2.2); tube((cx + 26, 0, cz + rz + 8), (cx + 20, 0, cz + rz + 20), 2.0)
    for k in range(6):                                                         # 이빨(위턱 끝, 아래턱 위)
        t_ = k / 5; x_ = int(cx + 10 + 14 * t_); z_ = int(cz + rz - 2 + 8 * t_)
        if b.get(x_, 2, z_) is None: b.set(x_, 2, z_, 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]') if b.get(x_, 1, z_) else None
    b.set(cx - 6, 0, cz, 'chest[facing=west,type=single,waterlogged=false]')
    b.set(cx - 4, 0, cz + 4, 'lantern[hanging=false,waterlogged=false]')
    # ---------------------------------------------------------------- 오래됨: 깎인 구멍, 이끼, 흙 껍질, 풀
    cells = list(b.b.items())
    def solid(x, y, z):
        s_ = b.b.get((x, y, z)); return s_ is not None and s_ not in ('air', CA) and not s_.startswith(('chest', 'lantern', 'pointed'))
    for (x, y, z), s_ in cells:                                                # 깎인 구멍(속이 꽉 찬 곳만)
        if s_ in ('air', CA) or s_.startswith(('chest', 'lantern', 'pointed')): continue
        n6 = sum(solid(x + a, y + c, z + d) for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
        if n6 == 6 and patch(x, y, z) < -0.2 and R.random() < 0.10 and y > 2: b.set(x, y, z, None)
    for (x, y, z), s_ in list(b.b.items()):                                    # 이끼(윗면) · 흙 껍질(아래)
        if not solid(x, y, z): continue
        up = b.b.get((x, y + 1, z))
        if up is None or up == 'air':
            pm = patch(x * 0.8, 0, z * 0.8) + (0.35 if y <= 4 else 0.0)
            if pm > 0.15 and R.random() < 0.75:
                b.set(x, y, z, 'moss_block')
                rr_ = R.random()
                if rr_ < 0.35: b.set(x, y + 1, z, 'moss_carpet')
                elif rr_ < 0.50: b.set(x, y + 1, z, 'short_grass')
                elif rr_ < 0.56: b.set(x, y + 1, z, 'fern')
            elif y <= 1 and R.random() < 0.5: b.set(x, y, z, R.choice(['coarse_dirt', 'rooted_dirt', 'moss_block']))
    # 몸 둘레·갈비 안 흙 둔덕(묻힌 느낌)
    def lump(mx, mz, r, h):                                                    # 둥글지 않은 흙 더미(가장자리 들쭉날쭉, 뼈에 기댐)
        ph_ = [R.random() * 6.283 for _ in range(3)]
        for x in range(mx - 2 * r, mx + 2 * r + 1):
            for z in range(mz - 2 * r, mz + 2 * r + 1):
                a_ = math.atan2(z - mz, x - mx); rr_ = r * (1 + 0.35 * math.sin(2 * a_ + ph_[0]) + 0.25 * math.sin(3 * a_ + ph_[1]) + 0.15 * math.sin(5 * a_ + ph_[2]))
                d_ = math.hypot(x - mx, z - mz) / max(rr_, 1)
                if d_ > 1: continue
                hh = int(round(h * (1 - d_ ** 1.5) + R.random() * 0.6))
                for y in range(0, hh):
                    if b.get(x, y, z) is None: b.set(x, y, z, 'coarse_dirt' if y < hh - 1 else R.choice(['grass_block[snowy=false]'] * 3 + ['moss_block', 'rooted_dirt']))
                if hh > 0 and b.get(x, hh, z) is None and R.random() < 0.25: b.set(x, hh, z, R.choice(['short_grass', 'fern', 'moss_carpet']))
    for x in range(-86, 90, 14):
        z0 = spine(x)
        lump(x + R.randint(-4, 4), int(z0 - 4), 4 + R.randint(0, 2), 3)                      # 등 쪽에 쌓인 흙
        if R.random() < 0.6: lump(x + R.randint(-4, 4), int(z0 + 6 + R.randint(0, 8)), 4 + R.randint(0, 3), 2)
    lump(cx - 6, cz + rz, 6, 3); lump(-60, int(pz + 30), 6, 3)
    b.vines(140, max_len=6, y_min=5, y_max=34)
    return done(b, 0, 0)


# ------------------------------------------------------------------ 5 꽃봉오리 샘
PAL = {'maple': ('red_terracotta', 'orange_terracotta', 'red_concrete'), 'amber': ('orange_terracotta', 'yellow_terracotta', 'orange_concrete'),
       'blush': ('pink_terracotta', 'white_terracotta', 'pink_concrete')}


def cen_flower_spring(seed=1505, col='maple'):
    b = Build(f'꽃봉오리 샘({col})', seed); R = b.rng; c0, c1, c2 = PAL[col]
    # 가운데 못(반지름 8, 깊이 3) + 바닥 빛
    for (x, z) in disk(0, 0, 10):
        r = math.hypot(x, z)
        if r <= 8:
            for y in (-3, -2, -1): b.set(x, y, z, 'water')
            b.set(x, -4, z, 'sea_lantern' if (x + z) % 5 == 0 and r < 6 else 'moss_block')
        else:
            for y in (-4, -3, -2): b.set(x, y, z, 'mossy_stone_bricks')
            b.set(x, -1, z, M(b, {'moss_block': 2, 'mossy_stone_bricks': 2, 'grass_block[snowy=false]': 1})())
    for _ in range(9):
        a = R.random() * 6.283; r = R.random() * 6
        b.set(int(round(r * math.cos(a))), 0, int(round(r * math.sin(a))), 'lily_pad')
    # 꽃잎 여섯: 못 둘레(반지름 9)에서 일어나 바깥으로 벌어지며 오름. 잎맥 = c2, 끝 = c1
    for k in range(6):
        a0 = math.radians(k * 60 + R.uniform(-6, 6)); hmax = 11 + R.randint(0, 3)
        for i in range(0, 60):
            t = i / 59; r = 9 + 6 * t ** 1.6; y = int(round(hmax * t ** 0.85))
            half = math.radians(24 * (1 - t ** 2.2) + 3)
            for j in range(-10, 11):
                a = a0 + half * j / 10; x = int(round(r * math.cos(a))); z = int(round(r * math.sin(a)))
                m = c1 if t > 0.82 else (c2 if abs(j) <= 1 else c0)
                b.set(x, y, z, m)
                if t < 0.3: b.set(x, y - 1, z, c0) if y > 0 else None
    # 꽃받침(밑동 둘레 초록 잎)
    for (x, z) in ring(0, 0, 10):
        b.set(x, 0, z, 'moss_block'); b.set(x, 1, z, 'azalea_leaves[distance=1,persistent=true,waterlogged=false]') if R.random() < 0.5 else None
    # 수술: 못 가운데 작은 섬 위 빛 기둥
    for y in range(-1, 3): b.set(0, y, 0, 'mossy_stone_bricks' if y < 2 else 'shroomlight')
    b.set(0, -1, 0, 'mossy_stone_bricks')
    for (x, z) in ((1, 0), (-1, 0), (0, 1), (0, -1)): b.set(x, -1, z, 'mossy_stone_bricks'); b.set(x, 0, z, 'glow_lichen[down=true,east=false,north=false,south=false,up=false,west=false,waterlogged=false]') if R.random() < 0.5 else None
    b.set(0, -4, 0, 'chest[facing=south,type=single,waterlogged=true]')        # 샘 바닥 상자(비움)
    # 둘레 꽃밭
    for _ in range(40):
        a = R.random() * 6.283; r = 11 + R.random() * 5
        b.set(int(round(r * math.cos(a))), 0, int(round(r * math.sin(a))), R.choice(['pink_tulip', 'oxeye_daisy', 'allium', 'lily_of_the_valley', 'azure_bluet', 'short_grass']))
    return done(b, 0, 0)


# ------------------------------------------------------------------ 6 잠든 고대 기계 잔해
def cen_machine(seed=1506):
    b = Build('잠든 고대 기계 잔해', seed); R = b.rng
    CU = {'oxidized_copper': 4, 'weathered_copper': 3, 'oxidized_cut_copper': 3, 'deepslate_tiles': 1}
    rad = 12; cy = 2
    for x in range(-rad, rad + 1):
        for z in range(-rad, rad + 1):
            for y in range(-3, cy + rad + 1):
                d = math.hypot(x, (y - cy) * 1.25, z)
                if d <= rad:
                    if d >= rad - 1.6:
                        m = M(b, CU)()
                        if abs(y - (cy + 3)) <= 0 and d >= rad - 1: m = 'polished_blackstone_bricks'    # 허리 띠
                        b.set(x, y, z, m)
                    elif d <= rad - 4 and y >= 0: b.set(x, y, z, 'air')
                    elif y < 0 and d <= rad - 4: b.set(x, y, z, 'polished_deepslate' if y == -1 else 'deepslate')   # 몸통 속 바닥(상자가 뜨지 않게)
    # 눈(앞 남쪽): 검은 테 + 꺼진 빛
    for (x, y) in ((0, cy + 4),):
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if dx * dx + dy * dy <= 9: b.set(x + dx, y + dy, rad - 1 if dx * dx + dy * dy > 4 else rad, 'polished_blackstone' if dx * dx + dy * dy > 4 else 'black_stained_glass')
        b.set(x, y, rad, 'crying_obsidian')
    # 깨진 판(서쪽) = 들어가는 구멍
    for z in range(-2, 3):
        for y in range(0, 4): b.set(-rad, y, z, None); b.set(-rad + 1, y, z, None); b.set(-rad + 2, y, z, None)
    for _ in range(14): b.set(-rad - R.randint(1, 6), 0, R.randint(-5, 5), R.choice(['oxidized_cut_copper_slab[type=bottom,waterlogged=false]', 'oxidized_copper', 'chain[axis=x,waterlogged=false]']))
    b.set(2, 0, 0, 'chest[facing=west,type=single,waterlogged=false]')
    b.set(0, cy + 6, 0, lantern(True))
    for y in range(cy + 7, cy + 30):                                            # 천장 닿을 때까지 사슬
        g = b.get(0, y, 0)
        if g and not str(g).startswith(('air', 'cave_air')): break
        b.set(0, y, 0, 'chain[axis=y,waterlogged=false]')
    # 다리 여섯(몸통 → 무릎 → 땅), 둘은 꺾여 떨어짐
    for k in range(6):
        a = math.radians(30 + k * 60); broken = k in (1, 4)
        p0 = (rad * math.cos(a), cy + 2, rad * math.sin(a)); knee = (19 * math.cos(a), cy + 9, 19 * math.sin(a)); foot = (25 * math.cos(a), -1, 25 * math.sin(a))
        segs = [(p0, knee)] + ([] if broken else [(knee, foot)])
        for (p, q) in segs:
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]), abs(q[2] - p[2]))) + 1
            for i in range(n + 1):
                t = i / n; x, y, z = (p[j] + (q[j] - p[j]) * t for j in range(3))
                for dx in (0, 1):
                    for dz in (0, 1): b.set(int(round(x)) + dx, int(round(y)), int(round(z)) + dz, M(b, CU)())
        if broken:                                                              # 떨어진 정강이(땅에 누움)
            for i in range(10): b.set(int(round((21 + i * 0.5) * math.cos(a + 0.3))), 0, int(round((21 + i * 0.5) * math.sin(a + 0.3))), 'oxidized_cut_copper')
        b.set(int(round(19 * math.cos(a))), cy + 10, int(round(19 * math.sin(a))), 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    b.vines(30, max_len=5, y_min=2, y_max=14)
    for _ in range(40):
        x, z = R.randint(-10, 10), R.randint(-10, 10); y = cy + int(math.sqrt(max(0, rad * rad - x * x - z * z)) / 1.25)
        if b.get(x, y, z) and not b.get(x, y + 1, z): b.set(x, y + 1, z, 'moss_carpet')
    return done(b, 0, 0)


# ------------------------------------------------------------------ 8 땅 밑으로 뚫린 큰 구멍
def cen_great_hole(seed=1508, depth=58):
    b = Build('땅 밑 큰 구멍', seed); R = b.rng; nzf = _noise(seed)
    RA = 19
    def rr(a, y): return RA + 2.2 * nzf(a + y * 0.03) - (0 if y > -depth + 8 else 2)
    for x in range(-RA - 4, RA + 5):
        for z in range(-RA - 4, RA + 5):
            a = math.atan2(z, x); r = math.hypot(x, z)
            for y in range(-depth, 0):
                if r <= rr(a, y): b.set(x, y, z, CA)
                elif r <= rr(a, y) + 1.5: b.set(x, y, z, M(b, {'stone': 4, 'andesite': 2, 'tuff': 2, 'deepslate': 1})() if y < -30 else M(b, {'stone': 4, 'andesite': 2, 'tuff': 1})())
            # 둘레 테(둥근 돌·이끼, 땅 위 0–1)
            if rr(a, -1) + 0.5 < r <= rr(a, -1) + 3.5:
                b.set(x, -1, z, M(b, {'mossy_cobblestone': 2, 'cobblestone': 1, 'gravel': 1, 'moss_block': 2})())
                if R.random() < 0.18: b.set(x, 0, z, M(b, {'mossy_cobblestone': 1, 'cobblestone_wall': 1})())
    # 나선 계단길(벽 따라, 폭 3, 3칸 가면 1칸 내려감) — 시계 반대로 내려감
    s = 0.0; y = -1; step = 0; i = 0
    while y > -depth + 2:
        a = s / (RA - 2)
        for w in (0, 1, 2):
            r = RA - 1.5 - w; x = int(round(r * math.cos(a))); z = int(round(r * math.sin(a)))
            tx, tz = -math.sin(a), math.cos(a)                               # 내려가는 방향
            up = _facing(-tx, -tz)
            b.set(x, y, z, stairs('stone_brick', up) if step == 0 else 'stone_bricks')
            b.set(x, y - 1, z, 'stone_bricks')
            if w == 2 and i % 18 == 0 and step == 1: b.set(x, y + 1, z, 'stone_brick_wall'); b.set(x, y + 2, z, lantern(False))
        s += 1.0; step = (step + 1) % 3; i += 1
        if step == 0: y -= 1
    # 바닥: 못과 빛, 굴 방(남쪽)
    for x in range(-RA, RA + 1):
        for z in range(-RA, RA + 1):
            r = math.hypot(x, z)
            if r <= RA - 3:
                b.set(x, -depth - 1, z, 'mossy_cobblestone' if r > 9 else 'gravel')
                if r <= 8: b.set(x, -depth, z, 'air'); b.set(x, -depth - 1, z, 'water'); b.set(x, -depth - 2, z, 'clay')   # 못은 바닥보다 한 칸 낮게(옆으로 안 흐름)
    for _ in range(16):
        a = R.random() * 6.283; r = R.uniform(10, RA - 3)
        b.set(int(r * math.cos(a)), -depth, int(r * math.sin(a)), R.choice(['ochre_froglight', 'shroomlight', 'pointed_dripstone[thickness=tip,vertical_direction=up,waterlogged=false]', 'moss_block']))
    for z in range(RA - 2, RA + 12):                                             # 굴(남쪽 10칸) + 방
        for x in range(-2, 3):
            for yy in range(-depth, -depth + 4): b.set(x, yy, z, CA)
    for x in range(-5, 6):
        for z in range(RA + 12, RA + 22):
            for yy in range(-depth, -depth + 6): b.set(x, yy, z, CA)
            b.set(x, -depth - 1, z, 'moss_block')
    b.set(0, -depth, RA + 20, 'chest[facing=north,type=single,waterlogged=false]')
    b.set(3, -depth, RA + 18, 'shroomlight'); b.set(-3, -depth, RA + 14, 'shroomlight')
    return done(b, 0, 0)


# ------------------------------------------------------------------ 3 옛 전장 터(2차)
def cen_battlefield(seed=1503):
    """3 옛 전장 터(2차, 12/07 사용자 디자인 변경): 들판에 홀로 남은 무너진 성문과 그 문에 박힌 거대한 공성 망치.
    문 앞(남쪽)은 그을린 땅·창 꽂힌 무덤 둔덕·옆으로 쓰러진 공성탑. 성문 동쪽 탑 꼭대기에 상자(안 사다리)."""
    b = Build('옛 전장 터', seed); R = b.rng
    W = {'stone_bricks': 4, 'cracked_stone_bricks': 3, 'mossy_stone_bricks': 2, 'cobblestone': 1, 'andesite': 1}
    nz = _noise(seed)
    # 성문 두 탑(9×9, 높이 24 / 서쪽 탑은 윗부분 무너짐)
    for (cx, top, broken) in ((-11, 24, True), (11, 24, False)):
        for x in range(cx - 4, cx + 5):
            for z in range(-4, 5):
                edge = x in (cx - 4, cx + 4) or z in (-4, 4)
                h = top
                if broken: h = int(top - 8 - 6 * (0.5 + 0.5 * math.sin(x * 1.7 + z * 0.9)) - (x - cx + 4) * 0.6)
                for y in range(0, h):
                    if edge: b.set(x, y, z, M(b, W)())
                    elif y in (0, 8, 16): b.set(x, y, z, 'spruce_planks')
                if edge and not broken and (x + z) % 2 == 0: b.set(x, top, z, M(b, W)())                       # 톱니 성가퀴
                if edge and not broken: b.set(x, top - 1, z, M(b, W)())
        for y in range(3, 20, 6):                                                    # 화살 구멍
            for (x, z) in ((cx, 4), (cx - 4, 0), (cx + 4, 0)): b.set(x, y, z, None); b.set(x, y + 1, z, None)   # 북쪽 면은 사다리 받침이라 뚫지 않음
    for y in range(1, 23):                                                           # 동쪽 탑 안 사다리
        b.set(11, y, -3, st('ladder', facing='south', waterlogged='false'))
        if y in (8, 16): b.set(11, y, -3, st('ladder', facing='south', waterlogged='false'))
    b.set(11, 0, 4, None); b.set(11, 1, 4, None); b.set(11, 2, 4, None)               # 탑 문(남)
    for x in range(8, 15):                                                          # 동쪽 탑 꼭대기 바닥(사다리 구멍)
        for z in range(-3, 4):
            if (x, z) != (11, -3): b.set(x, 23, z, 'spruce_planks')
    b.set(12, 24, 1, 'chest[facing=west,type=single,waterlogged=false]')
    for y in range(24, 25): b.set(11, y, -3, None)
    # 문 사이 아치 벽(x -6..6, 문 구멍 높이 12, 위 벽 19까지), 꺾인 내리닫이 쇠창살
    for x in range(-6, 7):
        for z in (-2, -1, 0, 1, 2):
            arch = 12 + int(round(2.2 * math.cos(x / 6.5 * math.pi / 2)))
            for y in range(arch, 20): b.set(x, y, z, M(b, W)())
            if abs(z) == 2 and y == 19 and x % 2 == 0: pass
        if x % 2 == 0: b.set(x, 20, 2, M(b, W)()); b.set(x, 20, -2, M(b, W)())
    for x in range(-5, 6):
        for y in range(7, 12): b.set(x, y, 0, 'iron_bars' if (x * 7 + y) % 5 else None)       # 휘어진 채 걸린 창살
    for x in range(-4, 5):
        for z in range(5, 9): b.set(x + (z - 5), 0, z, 'iron_bars') if R.random() < 0.55 else None   # 떨어진 창살
    # 성벽 날개(동서로 끊기며 낮아짐)
    for side in (-1, 1):
        for i in range(26):
            x = side * (16 + i); h = int(14 - i * 0.55 + 3 * nz(i * 0.4))
            if R.random() < 0.15 or h <= 0: continue
            for z in (-2, -1, 0, 1):
                for y in range(0, h): b.set(x, y, z, M(b, W)())
            if R.random() < 0.4:
                for _ in range(4): b.set(x + R.randint(-1, 1), 0, R.randint(2, 6), R.choice(['cobblestone', 'cracked_stone_bricks', 'stone_brick_slab[type=bottom,waterlogged=false]']))
    # 공성 망치: 문에 박힌 굵은 통나무(3×3, 길이 22) + 쇠머리 + 무너진 지붕 틀
    for z in range(-1, 22):
        for x in (-1, 0, 1):
            for y in (2, 3, 4):
                if abs(x) + abs(y - 3) <= 1 or z > 0: b.set(x, y, z, 'dark_oak_wood[axis=z]')
    for x in (-2, -1, 0, 1, 2):
        for y in range(1, 6): b.set(x, y, -2, 'iron_block' if abs(x) < 2 and 1 < y < 5 else None)
    for x in (-2, 2):
        for y in range(2, 5): b.set(x, y, -2, 'chain[axis=z,waterlogged=false]')
    for z in range(4, 22, 5):                                                       # 바퀴 + 기둥 + 지붕 판자
        for x in (-4, 4):
            b.set(x, 0, z, 'dark_oak_log[axis=x]'); b.set(x, 1, z, 'dark_oak_log[axis=x]')
            for y in range(2, 8 if z < 15 else 5): b.set(x, y, z, 'spruce_log[axis=y]')
    for z in range(4, 15):
        for x in range(-4, 5):
            y = 8 - abs(x) // 2
            if R.random() < 0.7: b.set(x, y, z, stairs('spruce', 'east' if x < 0 else 'west') if x else 'spruce_planks')
    for z in range(15, 22):                                                          # 뒤쪽 지붕은 주저앉음
        for x in range(-4, 5):
            if R.random() < 0.45: b.set(x, 5 - (z - 15) // 3, z, 'spruce_slab[type=bottom,waterlogged=false]')
    # 남쪽 들: 그을린 땅·창 꽂힌 무덤 둔덕·쓰러진 공성탑
    for _ in range(18):
        cx, cz, r = R.randint(-40, 40), R.randint(8, 48), R.randint(3, 7)
        for (x, z) in disk(cx, cz, r):
            if R.random() < 0.7: b.set(x, -1, z, R.choice(['coarse_dirt', 'gravel', 'coarse_dirt', 'rooted_dirt', 'soul_soil']))
    for _ in range(12):
        cx, cz = R.randint(-38, 38), R.randint(26, 50)
        if abs(cx) < 8: continue
        _mound(b, cx, cz, 2, 2)
        for _ in range(R.randint(2, 4)):
            sx, sz = cx + R.randint(-2, 2), cz + R.randint(-2, 2)
            hh = R.randint(2, 4)
            for y in range(1, hh): b.set(sx, y, sz, 'spruce_fence')
            b.set(sx, hh, sz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        b.set(cx, 2, cz, f'skeleton_skull[rotation={R.randint(0, 15)}]')
    tx, tz = 28, 30                                                                  # 옆으로 쓰러진 공성탑(서→동으로 누움)
    for i in range(18):
        for (dy, dz) in ((0, -3), (0, 3), (6, -3), (6, 3)):
            b.set(tx + i, dy, tz + dz, 'dark_oak_log[axis=x]')
        if i % 5 == 0:
            for dy in range(0, 7):
                for dz in range(-3, 4):
                    if dy in (0, 6) or dz in (-3, 3): b.set(tx + i, dy, tz + dz, 'spruce_planks' if R.random() < 0.8 else None)
    for (dy, dz) in ((0, -4), (0, 4)):
        b.set(tx - 1, dy, tz + dz, 'spruce_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]')
    for p in b.floating(): b.b.pop(p, None)
    return done(b, 0, 0)


# ------------------------------------------------------------------ 4 지하 묘지 입구
def cen_catacomb(seed=1504):
    """4 지하 묘지(2차, 12/07 사용자 디자인 변경): 팔각 영묘(둥근 지붕·첨탑)와 둘레의 두건 쓴 수호 석상 여섯(둘은 쓰러짐).
    영묘 안 계단으로 내려가 통로 → 관 벽감 방 → 기둥 큰 묘실(석관 위 상자)."""
    b = Build('지하 묘지 입구', seed); R = b.rng
    W = {'stone_bricks': 3, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 2, 'deepslate_bricks': 1}
    D = {'deepslate_tiles': 3, 'deepslate_bricks': 2, 'cracked_deepslate_tiles': 1}
    def octa(x, z, r): return max(abs(x), abs(z), (abs(x) + abs(z)) / 1.42) <= r
    CZ = -3
    # 팔각 마당과 길(남쪽)
    for x in range(-13, 14):
        for z in range(CZ - 13, CZ + 14):
            if octa(x, z - CZ, 12.5) and R.random() < 0.85: b.set(x, -1, z, M(b, {'stone_bricks': 2, 'mossy_stone_bricks': 2, 'cobblestone': 1, 'gravel': 1})())
    for z in range(CZ + 12, CZ + 26):
        for x in range(-2, 3):
            if R.random() < 0.8: b.set(x, -1, z, M(b, {'stone_bricks': 2, 'mossy_stone_bricks': 2, 'gravel': 1})())
    # 영묘: 팔각 벽(반지름 7, 높이 9) + 처마 + 둥근 지붕 + 첨탑
    for x in range(-8, 9):
        for z in range(CZ - 8, CZ + 9):
            dz = z - CZ
            if octa(x, dz, 7) and not octa(x, dz, 6):
                for y in range(0, 9):
                    pil = (abs(x) == abs(dz)) or x == 0 or dz == 0
                    b.set(x, y, z, M(b, D)() if pil and (abs(x) == abs(dz)) else M(b, W)())
                b.set(x, 9, z, 'chiseled_stone_bricks' if (x + dz) % 3 == 0 else 'stone_bricks')
            if octa(x, dz, 8) and not octa(x, dz, 7): b.set(x, 8, z, 'stone_brick_slab[type=top,waterlogged=false]')
            if octa(x, dz, 6.5):
                r = math.hypot(x, dz)
                if r <= 7:
                    hy = 9 + int(round(math.sqrt(max(0, 49 - r * r)) * 0.9))
                    b.set(x, hy, z, 'oxidized_copper' if R.random() < 0.7 else 'weathered_copper')
                    if r > 5.5: b.set(x, hy - 1, z, 'stone_bricks')
    for y in range(16, 22): b.set(0, y, CZ, 'deepslate_brick_wall' if y < 21 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    b.set(0, 16, CZ, 'chiseled_deepslate')
    # 창: 동서 좁은 틈(빛), 남쪽 문(폭 3 높이 5) + 문 위 박공
    for (x, z) in ((7, CZ), (-7, CZ)):
        for y in (3, 4, 5): b.set(x, y, z, 'iron_bars')
    for x in range(-1, 2):
        for y in range(0, 5): b.set(x, y, CZ + 7, None); b.set(x, y, CZ + 6, None)
    for x in (-2, 2):
        for y in range(0, 6): b.set(x, y, CZ + 8, M(b, D)())
        b.set(x, 6, CZ + 8, 'soul_lantern[hanging=false,waterlogged=false]')
    for x in range(-1, 2): b.set(x, 5, CZ + 8, stairs('deepslate_brick', 'south', 'top'))
    # 안: 바닥 + 가운데 계단 구멍(북쪽으로 내려감) + 촛불
    for x in range(-6, 7):
        for z in range(CZ - 6, CZ + 7):
            if octa(x, z - CZ, 6): b.set(x, -1, z, M(b, {'polished_deepslate': 2, 'deepslate_tiles': 2})())
    for (x, z) in ((-4, CZ + 4), (4, CZ + 4), (-4, CZ - 4), (4, CZ - 4)): b.set(x, 0, z, 'candle[candles=3,lit=true,waterlogged=false]')
    b.set(0, 8, CZ, 'soul_lantern[hanging=true,waterlogged=false]')
    for i in range(14):                                                             # z 2 → -11, 바닥 y -14
        z = 2 - i; fy = -i - 1
        for x in range(-1, 2):
            for y in range(fy + 1, fy + 5): b.set(x, y, z, CA if y < 0 else 'air')
            b.set(x, fy, z, stairs('stone_brick', 'south'))
        for x in (-2, 2):
            for y in range(fy, min(fy + 5, 0)): b.set(x, y, z, M(b, W)())
        for x in range(-2, 3):
            if fy + 5 < -1: b.set(x, fy + 5, z, M(b, W)())
    for z in range(-1, 3):                                                          # 계단 구멍 난간
        for x in (-2, 2): b.set(x, 0, z, 'deepslate_brick_wall')
    # 둘레 두건 쓴 수호 석상 여섯(가운데를 봄, 둘은 쓰러짐)
    def warden(cx, cz, ang, fallen):
        ux, uz = math.cos(ang), math.sin(ang)                                       # 석상에서 바깥쪽
        cells = []
        for y in range(0, 9):
            rr = 1.6 if y < 6 else (1.3 if y < 8 else 0.8)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if dx * dx + dz * dz <= rr * rr + 0.3:
                        nm = 'deepslate_tiles' if y >= 6 else ('polished_andesite' if y < 5 else 'stone')
                        if y == 6 and (dx * -ux + dz * -uz) > 0.9: nm = 'blackstone'       # 두건 속 얼굴(어둠)
                        cells.append((dx, y, dz, nm))
        for y in (3, 4):                                                             # 앞으로 모은 손(칼자루)
            cells.append((int(round(-ux * 2)), y, int(round(-uz * 2)), 'stone'))
        for y in range(0, 5): cells.append((int(round(-ux * 3)), y - 0, int(round(-uz * 3)), 'iron_bars' if y < 4 else 'stone_button[face=floor,facing=north,powered=false]'))
        b.set(cx, -1, cz, 'stone_bricks')
        for (dx, y, dz, nm) in cells:
            if fallen:                                                               # 바깥쪽으로 누움
                x = cx + int(round(dx + ux * y)); z = cz + int(round(dz + uz * y)); yy = max(0, 1 + int(round(-(dx * -ux + dz * -uz) * 0.5)))
                if nm.startswith(('iron_bars', 'stone_button')): continue
                b.set(x, yy - 1 if yy > 1 else 0, z, nm)
            else:
                b.set(cx + dx, y, cz + dz, nm)
    for k in range(6):
        ang = math.radians(90 + 30 + k * 60)
        warden(int(round(16 * math.cos(ang))), CZ + int(round(16 * math.sin(ang))), ang, k in (2, 4))
    # 지하 통로와 방(바닥 y -14) — 1차와 같음
    FY = -14
    def room(x0, z0, x1, z1, h):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                for y in range(FY, FY + h + 2):
                    edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1) or y in (FY, FY + h + 1)
                    b.set(x, y, z, M(b, W)() if edge else CA)
    room(-1, -26, 1, -12, 4); room(-5, -36, 5, -27, 5); room(-1, -44, 1, -37, 4); room(-7, -60, 7, -45, 7)
    for z in range(-34, -28, 3):
        for x in (-5, 5):
            b.set(x, FY + 1, z, 'smooth_stone_slab[type=top,waterlogged=false]')
            b.set(x, FY + 2, z, f'skeleton_skull[rotation={R.randint(0, 15)}]' if R.random() < 0.5 else 'candle[candles=2,lit=true,waterlogged=false]')
    for (px, pz) in ((-4, -48), (4, -48), (-4, -54), (4, -54)):
        for y in range(FY + 1, FY + 8): b.set(px, y, pz, 'polished_deepslate' if y % 3 else 'deepslate_tiles')
    for x in range(-1, 2):
        for z in range(-58, -55): b.set(x, FY + 1, z, 'polished_deepslate')
    b.set(0, FY + 2, -58, 'chest[facing=south,type=single,waterlogged=false]')
    for (x, z) in ((-2, -56), (2, -56), (0, -30), (-6, -46), (6, -46)): b.set(x, FY + 1, z, 'candle[candles=3,lit=true,waterlogged=false]')
    for (x, z) in ((0, -20), (0, -40), (0, -50)): b.set(x, FY + 4 + (3 if z < -44 else 0), z, 'soul_lantern[hanging=true,waterlogged=false]')   # 큰 묘실은 천장(FY+8) 바로 밑
    for _ in range(30):
        x, z = R.randint(-6, 6), R.randint(-59, -27)
        if b.get(x, FY + 1, z) == CA: b.set(x, FY + 1, z, R.choice(['cobweb', 'bone_block[axis=x]', 'cobweb']))
    for p in b.floating(): b.b.pop(p, None)
    return done(b, 0, 0)


# ------------------------------------------------------------------ 7 쓰러진 왕의 거상
def cen_stone_head(seed=1507):
    """7 반쯤 묻힌 석상(2차, 12/07 사용자 디자인 변경): 하늘을 보고 누운 왕관 쓴 거상의 얼굴(눈 감음·코·입술·수염)과
    옆 땅에서 솟은 거대한 손(부러진 칼자루를 쥠). 벌린 입으로 들어가면 머리 속 방(상자)."""
    b = Build('쓰러진 왕의 거상', seed); R = b.rng
    ST = {'stone': 4, 'andesite': 3, 'cobblestone': 1, 'mossy_cobblestone': 1, 'cracked_stone_bricks': 1}
    MS = {'stone': 2, 'andesite': 1, 'mossy_cobblestone': 2, 'moss_block': 1}
    AX, AZ, AY, YC = 10.5, 14.0, 11.0, -3                                            # 머리(정수리 북쪽 -Z, 턱 남쪽 +Z)
    def top_of(x, z):
        lx, lz = x / AX, (z + 1) / AZ
        q = 1 - lx * lx - lz * lz
        if q <= 0: return None
        h = YC + AY * math.sqrt(q)
        if -5 <= z <= -3 and abs(x) <= 7: h += 1.0                                  # 눈썹 뼈
        if -2 <= z <= 6 and abs(x) <= 1: h += 1 + (z + 2) * 0.35                     # 콧대
        if 5 <= z <= 6 and 2 <= abs(x) <= 2: h += 1.5                               # 콧방울
        if 8 <= z <= 9 and abs(x) <= 4: h += 0.8                                     # 입술
        if 1 <= z <= 4 and 5 <= abs(x) <= 8: h += 0.6                                # 광대
        return int(round(h))
    for x in range(-12, 13):
        for z in range(-16, 15):
            h = top_of(x, z)
            if h is None: continue
            for y in range(-6, h + 1):
                nm = M(b, ST)() if y < h - 1 or abs(x) > 8 else M(b, {'stone': 3, 'andesite': 2, 'smooth_stone': 1})()
                if z < -9 and y >= h - 1: nm = M(b, MS)()                            # 정수리 이끼
                b.set(x, y, z, nm)
            if z in (-1, 0) and 2 <= abs(x) <= 6: b.set(x, h, z, 'polished_deepslate')                      # 감은 눈(어두운 줄)
            if -5 <= z <= -3 and 1 <= abs(x) <= 7: b.set(x, h, z, 'polished_andesite')                        # 눈썹
            if z == 8 and abs(x) <= 4 and abs(x) > 2: b.set(x, h, z, 'polished_deepslate')                     # 입술 선
    # 머리 속 방 + 벌린 입(남쪽 입술 사이로 들어감)
    for x in range(-5, 6):
        for z in range(-6, 9):
            for y in range(-2, 4):
                if (x / 5.5) ** 2 + ((z - 1) / 7.5) ** 2 + ((y - 0.5) / 3.5) ** 2 <= 1: b.set(x, y, z, CA if y < 0 else 'air')
    for x in range(-2, 3):
        for z in range(7, 13):
            for y in range(-1, 3): b.set(x, y, z, CA if y < 0 else 'air')
    for x in range(-5, 6):
        for z in range(-6, 9):
            if (x / 5.5) ** 2 + ((z - 1) / 7.5) ** 2 <= 1: b.set(x, -3, z, 'polished_andesite')
    for z in range(7, 13):
        for x in range(-2, 3): b.set(x, -2, z, 'polished_andesite')
    for i, z in enumerate(range(13, 17)):                                            # 입 앞 내리막
        for x in range(-2, 3): b.set(x, -1 - (1 if i < 2 else 0), z, 'cobblestone') ; b.set(x, 0, z, None)
    b.set(0, -2, -3, 'chest[facing=south,type=single,waterlogged=false]'); b.set(2, -2, -1, 'candle[candles=3,lit=true,waterlogged=false]')
    b.set(0, 3, 1, 'chain[axis=y,waterlogged=false]'); b.set(0, 2, 1, lantern(True))
    # 수염(턱 아래 남쪽으로 흘러 땅에 퍼짐)
    for z in range(12, 26):
        w = 7 - (z - 12) * 0.42
        for x in range(-int(w), int(w) + 1):
            hh = int(round(1.5 + 1.2 * math.sin(x * 1.3 + z * 0.4) - (z - 12) * 0.08))
            if abs(x) <= 2 and z <= 16: continue                                     # 입 앞 길은 비움
            for y in range(0, max(1, hh)): b.set(x, y, z, M(b, {'tuff': 3, 'andesite': 2, 'mossy_cobblestone': 1})())
    # 왕관(이마 둘레에 붙은 띠 + 바깥으로 뻗은 뿔 일곱, 녹슨 청동)
    for z in (-9, -10):
        sc = math.sqrt(max(0.05, 1 - ((z + 1) / AZ) ** 2)); ax, ay = AX * sc, AY * sc
        for x in range(-13, 14):
            for y in range(-1, 12):
                e = math.hypot(x / ax, (y - YC) / ay)
                if 0.97 <= e <= 1.0 + 1.6 / ax: b.set(x, y, z, 'oxidized_copper' if (x + y) % 4 else 'oxidized_cut_copper')
        if z == -9:
            for k in range(7):
                a = math.radians(10 + k * 26.7); ln = 5 if k % 2 == 0 else 3
                for t in range(1, ln + 1):
                    x = int(round((ax + t) * math.cos(a))); y = int(round(YC + (ay + t) * math.sin(a)))
                    if y >= 0: b.set(x, y, z, 'oxidized_copper' if t < 3 else 'weathered_copper'); b.set(x, y, z - 1, 'oxidized_copper') if t == 1 else None
    # 땅에서 솟은 거대한 손(머리 동쪽, 손바닥이 하늘로, 부러진 칼자루를 쥠)
    HX, HZ = 26, 2
    for y in range(0, 9):                                                            # 팔뚝
        for (x, z) in disk(HX, HZ, 3):
            b.set(x, y, z, M(b, MS)() if y < 3 else M(b, ST)())
    for (x, z) in disk(HX, HZ, 5):                                                   # 팔이 나온 흙더미
        if math.hypot(x - HX, z - HZ) > 3.4: b.set(x, 0, z, M(b, {'coarse_dirt': 2, 'mossy_cobblestone': 1, 'rooted_dirt': 1})())
    for x in range(HX - 4, HX + 5):                                                  # 손바닥
        for z in range(HZ - 3, HZ + 4):
            for y in range(9, 12): b.set(x, y, z, M(b, ST)())
    for k, fx in enumerate((HX - 3, HX - 1, HX + 1, HX + 3)):                         # 손가락 넷(가운데로 굽음)
        ln = (6, 8, 7, 5)[k]
        for t in range(ln):
            y = 12 + t; z = HZ - 2 + (1 if t > ln - 3 else 0)
            for dx in (0, 1):
                if fx + dx <= HX + 4: b.set(fx + dx - (1 if k > 1 else 0), y, z, M(b, ST)())
    for t in range(5): b.set(HX - 5 - (1 if t > 2 else 0), 11 + t, HZ + 1, M(b, ST)()); b.set(HX - 5, 11 + t, HZ + 2, M(b, ST)())   # 엄지
    for y in range(12, 20): b.set(HX, y, HZ, 'polished_basalt[axis=y]')               # 칼자루
    for x in range(HX - 3, HX + 4): b.set(x, 20, HZ, 'polished_blackstone')            # 칼 막이
    for y in range(21, 23): b.set(HX, y, HZ, 'polished_blackstone_wall')
    for x, y in ((HX - 1, 21), (HX + 1, 22)): b.set(x, y, HZ, 'iron_bars')
    b.vines(50, max_len=5, y_min=2, y_max=16)
    for p in b.floating(): b.b.pop(p, None)
    return done(b, 0, 0)


# ------------------------------------------------------------------ 2 벼락 맞은 거목 그루터기
def cen_old_stump(seed=1502):
    """2(2차, 12/07 사용자 "2번도 다른 소재나 디자인으로"): 벼락 맞아 부러진 거목의 속 빈 그루터기.
    지름 약 28, 부러진 윗단 높이 16–32(까맣게 탐), 둘레 뿌리 아홉이 땅 위로 활처럼 솟았다 묻힘.
    남쪽 갈라진 틈으로 들어가 안벽을 따라 도는 나선 판자길로 윗단 전망대(상자)까지 오름. 자작 계열 쓰지 않음."""
    b = Build('벼락 맞은 거목 그루터기', seed); R = b.rng; nz = _noise(seed)
    BARK = {'dark_oak_wood[axis=y]': 5, 'spruce_wood[axis=y]': 2, 'mangrove_wood[axis=y]': 1}
    CHAR = {'basalt[axis=y]': 2, 'blackstone': 2, 'stripped_dark_oak_wood[axis=y]': 1, 'coal_block': 1}
    RO = 14.0
    def rout(a): return RO + 1.6 * nz(a)
    def htop(a): return int(round(24 + 7 * math.sin(2 * a + 0.7) + 3 * nz(a * 2.0)))
    for x in range(-18, 19):
        for z in range(-18, 19):
            a = math.atan2(z, x); r = math.hypot(x, z); ro = rout(a)
            if r > ro: continue
            if r < ro - 3.2:                                                        # 속: 이끼 바닥
                b.set(x, -1, z, M(b, {'moss_block': 3, 'rooted_dirt': 1, 'podzol': 1})())
                if R.random() < 0.08: b.set(x, 0, z, R.choice(['fern', 'moss_carpet', 'brown_mushroom', 'red_mushroom']))
                continue
            h = htop(a) + (2 if r < ro - 1.5 else 0)
            crack = abs(math.atan2(z, x) - math.pi / 2) < 0.13 and True                  # 남쪽 갈라진 틈
            for y in range(-1, h):
                if crack and y < 9 + int(2 * math.cos(x)): continue
                b.set(x, y, z, M(b, CHAR)() if y >= h - 3 - (x * 7 + z) % 3 else M(b, BARK)())
    # 바깥 버섯 선반·발광
    for _ in range(26):
        a = R.random() * 6.283; y = R.randint(3, 20); r = rout(a) + 1
        x, z = int(round(r * math.cos(a))), int(round(r * math.sin(a)))
        for (dx, dz) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            if b.get(x + dx, y, z + dz) is None: b.set(x + dx, y, z + dz, 'brown_mushroom_block[down=false,east=true,north=true,south=true,up=true,west=true]')
    # 안벽 나선 판자길(폭 2, 시계 방향으로 오름) + 난간 등
    y = 0.0; a = math.pi / 2 + 0.35; i = 0
    while y < 22:
        for w in (0, 1):
            r = rout(a) - 3.6 - w; x, z = int(round(r * math.cos(a))), int(round(r * math.sin(a)))
            b.set(x, int(y), z, 'spruce_planks' if (int(y * 2) % 2 == 0) else 'spruce_slab[type=top,waterlogged=false]')
            if w == 1 and i % 14 == 0: b.set(x, int(y) + 1, z, 'spruce_fence'); b.set(x, int(y) + 2, z, lantern(False))
        a += 0.085; y += 0.32; i += 1
    # 윗단 전망대(북쪽 높은 곳 안쪽 받침) + 상자
    for x in range(-4, 5):
        for z in range(-int(RO) + 2, -int(RO) + 7):
            if math.hypot(x, z) < rout(math.atan2(z, x)) - 2: b.set(x, 22, z, 'spruce_planks')
    b.set(0, 23, -int(RO) + 4, 'chest[facing=south,type=single,waterlogged=false]')
    for x in (-4, 4): b.set(x, 23, -int(RO) + 6, 'spruce_fence'); b.set(x, 24, -int(RO) + 6, lantern(False))
    for _ in range(10):                                                             # 안벽 버섯불
        a = R.random() * 6.283; yy = R.randint(2, 18); r = rout(a) - 3
        b.set(int(round(r * math.cos(a))), yy, int(round(r * math.sin(a))), 'shroomlight')
    # 뿌리 아홉: 줄기에서 밖으로, 땅 위로 활처럼 솟았다(최고 5–8) 묻힘. 굵기 2–3
    for k in range(9):
        a0 = k * 6.283 / 9 + R.uniform(-0.15, 0.15)
        if abs(math.atan2(math.sin(a0), math.cos(a0)) - math.pi / 2) < 0.35: continue    # 틈 앞은 비움
        L = R.randint(16, 26); hmax = R.uniform(4, 8); th = R.choice((1, 1, 2))
        for t in range(0, L * 2):
            s = t / 2.0; a = a0 + 0.25 * math.sin(s * 0.25 + k)
            r = RO - 1 + s; cx, cz = r * math.cos(a), r * math.sin(a)
            cy = hmax * math.sin(math.pi * min(1, s / L)) * (1 - 0.3 * s / L) - 1 + (3 if s < 3 else 0)
            for dx in range(-th, th + 1):
                for dy in range(-th, th + 1):
                    if dx * dx + dy * dy > th * th + 0.5: continue
                    x = int(round(cx - math.sin(a) * dx)); z = int(round(cz + math.cos(a) * dx)); yy = int(round(cy + dy))
                    if yy >= -2: b.set(x, yy, z, M(b, BARK)() if yy >= 0 else M(b, {'rooted_dirt': 2, 'dark_oak_wood[axis=y]': 1})())
    # 둘레 부러진 윗동(남동쪽에 누운 줄기 토막)
    for t in range(22):
        cx, cz = 18 + t * 0.9, 14 + t * 0.4
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if dx * dx + dy * dy <= 9.5 and dx * dx + dy * dy >= (2.5 if 3 < t < 19 else 0):
                    b.set(int(round(cx)), 3 + dy, int(round(cz + dx)), M(b, CHAR)() if t > 18 else 'dark_oak_wood[axis=x]')
    b.vines(60, max_len=7, y_min=3, y_max=26)
    for p in b.floating(): b.b.pop(p, None)
    return done(b, 0, 0)


DESIGNS = [('cen_giant_bones', '가운데 들 1. 쓰러진 거인의 뼈', cen_giant_bones),
           ('cen_old_stump', '가운데 들 2. 벼락 맞은 거목 그루터기', cen_old_stump),
           ('cen_battlefield', '가운데 들 3. 옛 전장 터(무너진 성문)', cen_battlefield),
           ('cen_catacomb', '가운데 들 4. 지하 묘지(팔각 영묘)', cen_catacomb),
           ('cen_flower_spring_maple', '가운데 들 5a. 꽃봉오리 샘(단풍)', lambda: cen_flower_spring(1505, 'maple')),
           ('cen_flower_spring_amber', '가운데 들 5b. 꽃봉오리 샘(호박)', lambda: cen_flower_spring(1515, 'amber')),
           ('cen_flower_spring_blush', '가운데 들 5c. 꽃봉오리 샘(연분홍)', lambda: cen_flower_spring(1525, 'blush')),
           ('cen_machine', '가운데 들 6. 잠든 고대 기계 잔해', cen_machine),
           ('cen_stone_head', '가운데 들 7. 쓰러진 왕의 거상', cen_stone_head),
           ('cen_great_hole', '가운데 들 8. 땅 밑 큰 구멍', cen_great_hole)]
