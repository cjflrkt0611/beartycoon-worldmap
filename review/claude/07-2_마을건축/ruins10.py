"""평야 성터 10차(12/01 사용자 "옛 성터는 지금보다 더 터만 남은 느낌으로, 성벽과 탑을 허물어").

ruins8 의 평야 성터(9차) 위에 '허물기' 단계를 더한다.
- 돌·벽돌·지붕·나무 구조물(성벽·탑·건물)은 칸마다 남는 높이 상한을 둔다: 대부분 땅 위 0–4칸(밑동·터),
  약 7% 자리만 6–11칸 들쭉날쭉한 토막(탑 모서리·문기둥처럼).
- 걷어 낸 돌의 약 1/4 을 발치 3–7칸 안에 잔해(조약돌·이끼 돌·금 간 돌·반블록)로 흩음.
- 남기는 것: 큰 고목(통나무·잎·덩굴), 해자 물, 땅·바위 무덤(흙·풀·이끼·바위), y≤0 기초.
"""
import math
from collections import Counter
import ruins8

KEEP_NAT = ('_log', '_wood', 'leaves', 'vine', 'water', 'grass_block', 'dirt', 'moss_block', 'moss_carpet', 'mud', 'gravel', 'clay',
            'sand', 'coarse_dirt', 'rooted_dirt', 'podzol', 'short_grass', 'tall_grass', 'fern', 'flower', 'bush', 'azalea', 'mangrove_roots',
            'hanging_roots', 'glow_lichen', 'lily_pad', 'cobweb')
RUBBLE = ['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks', 'mossy_stone_bricks', 'stone_brick_slab[type=bottom,waterlogged=false]',
          'cobblestone_slab[type=bottom,waterlogged=false]', 'andesite']


def _n(s):
    return s.split('[')[0] if s else ''


def _noise(x, z, s, seed):
    return (math.sin(x * 12.9898 / s + z * 78.233 / s + seed) * 43758.5453) % 1.0


def smooth_noise(x, z, s, seed):
    gx, gz = x / s, z / s
    x0, z0 = math.floor(gx), math.floor(gz)
    fx, fz = gx - x0, gz - z0
    v = [[_noise(x0 + i, z0 + j, 1, seed) for j in (0, 1)] for i in (0, 1)]
    a = v[0][0] * (1 - fx) + v[1][0] * fx
    c = v[0][1] * (1 - fx) + v[1][1] * fx
    return a * (1 - fz) + c * fz


def _tree_cells(B):
    """큰 고목: 통나무 덩어리 중 가장 큰 것 + 그 둘레 12칸 안 잎·덩굴."""
    logs = {p for p, s in B.items() if any(t in _n(s) for t in ('_log', '_wood'))}
    seen = set(); best = []
    for p in logs:
        if p in seen:
            continue
        comp = [p]; seen.add(p); st = [p]
        while st:
            x, y, z = st.pop()
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + d[0], y + d[1], z + d[2])
                if q in logs and q not in seen:
                    seen.add(q); comp.append(q); st.append(q)
        if len(comp) > len(best):
            best = comp
    xs = [p[0] for p in best]; zs = [p[2] for p in best]
    if not best:
        return set()
    bx0, bx1, bz0, bz1 = min(xs) - 12, max(xs) + 12, min(zs) - 12, max(zs) + 12
    return set(best) | {p for p, s in B.items() if bx0 <= p[0] <= bx1 and bz0 <= p[2] <= bz1
                        and any(t in _n(s) for t in ('leaves', 'vine', '_log', '_wood'))}


def raze(b, seed=7):
    """구조물 칸을 남는 높이 상한 위로 걷고 잔해를 흩는다. 반환: (걷은 칸, 잔해 칸)."""
    B = b.b
    rng = b.rng
    # 칸마다 땅 높이(자연 재질 중 가장 높은 y, 없으면 0)
    ground = {}
    struct = {}
    tree = _tree_cells(B)
    for (x, y, z), s in B.items():
        n = _n(s)
        if (x, y, z) in tree:
            continue
        if any(t in n for t in KEEP_NAT) and not any(t in n for t in ('vine', 'leaves', 'glow_lichen', 'cobweb', '_log', '_wood', 'moss_carpet')):
            if not any(t in n for t in ('_log', '_wood', 'leaves', 'vine', 'water')) and y > ground.get((x, z), -99):
                ground[(x, z)] = y
        elif y > 0:
            struct.setdefault((x, z), []).append(y)
    removed = []
    for (x, z), ys in struct.items():
        g = max(ground.get((x, z), -1), -1)
        r = smooth_noise(x, z, 9, seed)
        if smooth_noise(x, z, 4, seed + 3) > 0.93:
            cap = g + 6 + int(5 * smooth_noise(x, z, 2, seed + 5))      # 드문 높은 토막
        else:
            cap = g + int(4.5 * r * r)                                    # 대부분 0–4칸 밑동
        for y in ys:
            if y > cap:
                removed.append((x, y, z, B[(x, y, z)]))
                del B[(x, y, z)]
    # 잔해: 걷은 칸의 약 1/4, 발치 3–7칸 안 빈 땅 위
    placed = 0
    for (x, y, z, s) in removed[::4]:
        a = rng.uniform(0, 6.283)
        d = rng.uniform(1.0, 6.5)
        px, pz = int(round(x + d * math.cos(a))), int(round(z + d * math.sin(a)))
        yy = 0
        while (px, yy, pz) in B and yy < 40:
            yy += 1
        top = B.get((px, yy - 1, pz))
        if yy > 6 or (top and 'water' in top) or (top and any(t in _n(top) for t in ('leaves', '_log', 'slab', 'stairs'))):
            continue
        B[(px, yy, pz)] = rng.choice(RUBBLE)
        placed += 1
    # 떠 버린 칸(밑이 걷혀 공중에 남은 구조물 조각) 정리: 땅·구조물과 6방향으로 이어지지 않는 덩어리 제거
    fl = b.floating()
    for p in fl:
        if p in B and not any(t in _n(B[p]) for t in ('_log', 'leaves', 'vine')):
            del B[p]
    return len(removed), placed


def hyrule_ruin10(seed=971):
    fn = dict((k, f) for k, t, f in ruins8.DESIGNS)['ruin5_hyrule']
    b = fn(seed)
    raze(b)
    b.name = '평야 성터 10차(성벽·탑을 허물어 터만)'
    return b


DESIGNS = [('ruin5_hyrule', '평야 성터 10차(성벽·탑을 허물어 터·밑동만 + 잔해·큰 고목)', hyrule_ruin10)]
