"""평야 성터 12차 — 사용자가 고른 샘플 S4 '허물어진 본성' 방식(12/02).

9차 성터의 배치(바깥 성벽·탑·해자·큰길·안쪽 성·아랫마을·안뜰 건물·본성)를 그대로 쓰고:
- 본성 밖 돌 구조물(성벽·탑·집·안뜰 건물): 땅 위 1–4칸 밑동만(드물게 5–7칸 토막), 걷은 돌의 약 1/5 을 발치 잔해로(풀밭 위에만).
- 본성: 남북으로 들쭉날쭉 갈라 **서쪽 반만 높게 서 있고** 동쪽 반은 2–5칸 밑동. 무너진 동쪽 반의 큰 덩어리가 동쪽 땅에 기울어 누움.
- 나무: 모두 걷음(9차의 자작 포함 — 자작나무 쓰지 않음 규칙, 길 위 나무 걷기 요청). 9차 '큰 고목'도 넣지 않음.
- 잔해는 풀밭 위에만 → 큰길·다리·해자 위에는 나무·잔해 없음.
"""
import math
import ruins3, ruins8, ruins9
from ruins10 import smooth_noise, _n

NAT = ('grass_block', 'dirt', 'moss_block', 'mud', 'gravel', 'clay', 'sand', 'coarse_dirt', 'rooted_dirt', 'podzol', 'water',
       'short_grass', 'tall_grass', 'fern', 'flower', 'bush', 'lily_pad', 'dirt_path', 'packed_mud', 'seagrass', 'kelp')
TREE = ('_log', '_wood', 'leaves', 'vine', 'azalea', 'mangrove_roots', 'moss_carpet', 'glow_lichen', 'hanging_roots')
RUB = ['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks', 'mossy_stone_bricks', 'andesite',
       'stone_brick_slab[type=bottom,waterlogged=false]', 'cobblestone_slab[type=bottom,waterlogged=false]']
KEEP_CELLS = set()


def _keep_wrap(orig):
    def f(K):
        r = orig(K)
        KEEP_CELLS.clear()
        KEEP_CELLS.update({(x + 34, z - 30) for (x, y, z) in K.b})   # ruins9.hyrule_ruin9 의 IX, IZ = 34, -30
        return r
    return f


def s4_treatment(b, seed=12):
    B = b.b
    rng = b.rng
    # 나무 전부 걷기
    for p in [p for p, s in B.items() if any(t in _n(s) for t in TREE)]:
        del B[p]
    kx = [x for x, z in KEEP_CELLS]; kz = [z for x, z in KEEP_CELLS]
    kx0, kx1, kz0, kz1 = min(kx), max(kx), min(kz), max(kz)
    kcx = (kx0 + kx1) / 2
    ground = {}
    cols = {}
    for (x, y, z), s in B.items():
        n = _n(s)
        if any(t in n for t in NAT):
            if 'water' not in n and y > ground.get((x, z), -99):
                ground[(x, z)] = y
        elif y > 0:
            cols.setdefault((x, z), []).append(y)
    removed = []
    fallen_h = 0
    for (x, z), ys in cols.items():
        g = max(ground.get((x, z), -1), -1)
        in_keep = (x, z) in KEEP_CELLS or (kx0 - 1 <= x <= kx1 + 1 and kz0 - 1 <= z <= kz1 + 1)
        if in_keep:
            split = kcx - 2 + 5 * math.sin(z * 0.23) + 3 * math.sin(z * 0.61)
            if x <= split:
                continue                                                  # 서쪽 반: 그대로 높게
            cap = g + 2 + int(3 * smooth_noise(x, z, 3, seed))
            fallen_h = max(fallen_h, max(ys) - cap)
        else:
            r = smooth_noise(x, z, 9, seed)
            cap = g + 1 + int(3.5 * r * r)
            if smooth_noise(x, z, 4, seed + 3) > 0.94:
                cap = g + 5 + int(3 * smooth_noise(x, z, 2, seed + 5))
        for y in ys:
            if y > cap:
                removed.append((x, y, z, B[(x, y, z)]))
                del B[(x, y, z)]
    # 무너진 동쪽 반: 기울어 누운 큰 벽 덩어리(본성 동쪽 땅)
    L = max(12, min(34, fallen_h // 2))
    zc = (kz0 + kz1) // 2
    for k in range(-7, 8):
        for t in range(L):
            x, z = kx1 + 4 + t, zc + k + t // 6
            y0 = max(0, ground.get((x, z), -1) + 1)
            hh = max(1, 7 - t // 4)
            for y in range(y0, y0 + hh):
                if (x, y, z) not in B:
                    B[(x, y, z)] = rng.choice(['stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone'])
    # 잔해: 걷은 돌 1/5, 발치 2–7칸, 풀밭 위에만(길·다리·해자 위 없음)
    for (x, y, z, s) in removed[::5]:
        a = rng.uniform(0, 6.283)
        d = rng.uniform(1.5, 7.0)
        px, pz = int(round(x + d * math.cos(a))), int(round(z + d * math.sin(a)))
        g = ground.get((px, pz))
        if g is None or not _n(B.get((px, g, pz))).startswith('grass_block'):
            continue
        if (px, g + 1, pz) in B:
            continue
        B[(px, g + 1, pz)] = rng.choice(RUB)
    return len(removed)


def hyrule_s4(seed=971):
    orig_keep = ruins9.ruins5_keep
    ruins9.ruins5_keep = _keep_wrap(orig_keep)

    def done(b):
        n = s4_treatment(b)
        print('  허묾', n)
        return ruins8._orig_done(b)
    old = ruins3.done
    ruins3.done = done
    try:
        b = ruins9.hyrule_ruin9(seed)
    finally:
        ruins3.done = old
        ruins9.ruins5_keep = orig_keep
    b.name = '평야 성터 12차(허물어진 본성)'
    return b


DESIGNS = [('ruin5_hyrule', '평야 성터 12차(허물어진 본성: 반으로 갈라진 본성 + 낮게 허문 성벽·탑·집, 나무 없음)', hyrule_s4)]
