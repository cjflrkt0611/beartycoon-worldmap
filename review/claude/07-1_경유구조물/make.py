"""설정집 7.9 경유 구조물 5종 × 2안 → .schem + 시안 그림 + 검사 결과.

실행: python -I make.py [jar경로] [props.json]
- 결과: out/<이름>.schem, out/<이름>.png, out/검사.json
- 모든 구조물은 남쪽(+Z)을 앞으로 짓는다. 붙일 때 //rotate 로 돌린다.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schemlib import (Build, st, stairs, slab, log, ladder, lantern, chain, candle, trapdoor, lever,
                      name_of, read_schem, validate, render)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

STONE = {'stone': 4, 'andesite': 3, 'cobblestone': 1, 'tuff': 1}


# =============== 1. 낮은 석재 표석 ===============
def marker(seed, pair):
    b = Build('표석', seed)
    r = b.rng
    # 묻히는 기초와 땅 높이(y=-1) 받침돌: 둥글지 않게 들쭉날쭉
    for x in range(-1, 3):
        for z in range(-1, 3):
            b.set(x, -2, z, 'cobblestone')
            if (0 <= x <= 1 and 0 <= z <= 1) or r.random() < 0.55:
                b.set(x, -1, z, b.pick({'andesite': 3, 'cobblestone': 2, 'stone': 2}))
    h1 = 2
    h = 4 if not pair else 5
    for y in range(0, h1):
        for x in (0, 1):
            for z in (0, 1):
                b.set(x, y, z, b.pick(STONE))
    # 위쪽 기둥 한 칸, 꼭대기에서 한 칸 기울어짐
    lean = r.choice([(0, 0), (1, 0), (0, 1)])
    col = (r.choice([0, 1]), r.choice([0, 1]))
    for y in range(h1, h):
        cx, cz = col
        if y == h - 1 and lean != (0, 0):
            cx = min(1, max(0, cx + lean[0])); cz = min(1, max(0, cz + lean[1]))
            if (cx, y - 1, cz) not in b.b:
                b.set(cx, y - 1, cz, b.pick(STONE))
        b.set(cx, y, cz, b.pick(STONE))
        col = (cx, cz)
    b.set(col[0], h, col[1], slab('andesite'))
    # 앞(남쪽) 면에 새긴 돌
    b.set(r.choice([0, 1]), 1, 1, 'chiseled_stone_bricks')
    # 어깨에 반 블록과 공물 초
    sh = [(x, z) for x in (0, 1) for z in (0, 1) if (x, h1, z) not in b.b]
    r.shuffle(sh)
    if sh:
        b.set(sh[0][0], h1, sh[0][1], slab(r.choice(['andesite', 'cobblestone'])))
    if len(sh) > 1:
        b.set(sh[1][0], h1, sh[1][1], candle(r.randint(1, 3)))
    if pair:
        # 옆에 작은 돌 하나 (높이 2)
        sx, sz = r.choice([(3, -1), (-2, 2), (3, 2)])
        b.set(sx, -2, sz, 'cobblestone'); b.set(sx, -1, sz, 'andesite')
        b.set(sx, 0, sz, b.pick(STONE)); b.set(sx, 1, sz, slab('cobblestone'))
    b.weather(moss=0.35, crack=0.0)
    b.rubble(4 if pair else 3, [slab('cobblestone'), slab('mossy_cobblestone'), slab('andesite')])
    b.moss_carpets(0.3)
    b.vines(1, max_len=2)
    return b


# =============== 2. 폐허형 도로 사당 ===============
def shrine(seed, wide):
    b = Build('도로 사당', seed)
    r = b.rng
    W = 9 if wide else 7
    cx = W // 2
    D = 9  # z: -1·0 뒷벽, 1–3 단, 4 단 계단, 5–7 바닥, 7 앞 기둥
    # 기초(묻힘)·바닥(땅과 같은 높이)
    for x in range(0, W):
        for z in range(-1, D - 1):
            b.set(x, -2, z, 'cobblestone')
            edge = x in (0, W - 1) or z >= D - 2
            if not edge or r.random() < 0.6:
                b.set(x, -1, z, b.pick({'stone_bricks': 6, 'cobblestone': 1}))
    # 안쪽 단(한 칸 높이) + 계단
    for x in range(2, W - 2):
        for z in range(1, 4):
            b.set(x, 0, z, 'stone_bricks')
        if r.random() < 0.8:
            b.set(x, 0, 4, stairs('stone_brick', 'north'))
    # 뒷벽 두 겹(y0–4) + 뒷면 박공 삼각형
    for x in range(0, W):
        for z in (-1, 0):
            for y in range(0, 5):
                b.set(x, y, z, 'stone_bricks')
    K = W // 2
    for k in range(0, K + 1):
        for x in range(k + 1, W - 1 - k):
            b.set(x, 5 + k, -1, 'stone_bricks')
    # 벽감(아치)
    for x in range(cx - 1, cx + 2):
        for y in range(1, 4):
            b.set(x, y, 0, None)
    b.set(cx - 1, 3, 0, stairs('stone_brick', 'west', 'top'))
    b.set(cx + 1, 3, 0, stairs('stone_brick', 'east', 'top'))
    b.set(cx, 1, 0, lantern(False))
    # 제단과 초
    b.set(cx, 1, 1, 'chiseled_stone_bricks')
    b.set(cx, 2, 1, candle(3))
    if wide:
        b.set(cx - 1, 1, 1, slab('stone_brick')); b.set(cx + 1, 1, 1, slab('stone_brick'))
    # 옆벽: 뒤는 높고 앞으로 낮아짐
    hs = {1: 5, 2: 5, 3: 4, 4: 3}
    for x in (0, W - 1):
        for z, hh in hs.items():
            for y in range(0, hh):
                b.set(x, y, z, 'stone_bricks')
    # 앞 기둥 두 개, 하나는 부러짐
    broken = r.choice([1, W - 2])
    for x in (1, W - 2):
        top = 5 if x != broken else r.randint(1, 2)
        for y in range(0, top):
            b.set(x, y, 7, 'stone_bricks')
        if x != broken:
            b.set(x, 5, 7, slab('stone_brick'))
    # 부러진 기둥 조각이 앞으로 쓰러져 누워 있음
    for k in range(r.randint(2, 3)):
        b.set(broken + r.choice([0, 0, 1 if broken == 1 else -1]), 0, 8 + k, r.choice(['stone_bricks', 'cracked_stone_bricks']))
    b.set(broken, 0, 8 + 3, stairs('stone_brick', r.choice(['east', 'west', 'south'])))
    # 지붕: 박공(용마루가 남북), 뒤쪽 반만 남고 앞쪽은 무너짐
    for k in range(0, K + 1):
        for z in range(-2, 6):
            if z >= 2:
                prev = (k, 5 + k, z - 1) in b.b or (W - 1 - k, 5 + k, z - 1) in b.b
                keep = prev and r.random() < {2: 0.85, 3: 0.6, 4: 0.35, 5: 0.15}[z]
                if not keep:
                    continue
            if k < K or W % 2 == 0:
                b.set(k, 5 + k, z, stairs('spruce', 'east'))
                b.set(W - 1 - k, 5 + k, z, stairs('spruce', 'west'))
            if k == K and W % 2 == 1:
                b.set(K, 5 + K, z, 'spruce_planks')
    # 떨어진 지붕 조각
    for _ in range(r.randint(3, 5)):
        x = r.randint(1, W - 2); z = r.randint(5, 7)
        if (x, 0, z) not in b.b and (x, -1, z) in b.b:
            b.set(x, 0, z, slab('spruce'))
    # 매단 등
    for y in range(4, 5 + K):
        b.set(cx, y, 2, chain())
    b.set(cx, 4, 2, None)
    b.set(cx, 4, 2, lantern(True))
    b.weather(moss=0.32, crack=0.16)
    b.erode_tops([(0, 3), (0, 4), (W - 1, 3), (W - 1, 4)], chance=0.5, max_depth=2)
    b.vines(7, max_len=4, y_max=5)
    b.moss_carpets(0.12)
    b.rubble(4, [slab('cobblestone'), slab('stone_brick'), slab('mossy_stone_brick')])
    b.shift(-cx, -8)  # 원점 = 앞쪽 가운데(길에서 들어오는 자리)
    return b


# =============== 3. 소형 전망 망루 ===============
def tower(seed, tall):
    b = Build('전망 망루', seed)
    r = b.rng
    P = 9 if not tall else 11      # 전망대 바닥 높이
    SB = 2 if not tall else 3      # 돌 밑단 꼭대기
    logm = 'spruce_log' if not tall else 'dark_oak_log'
    for x in range(0, 5):
        for z in range(0, 5):
            b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, b.pick({'cobblestone': 3, 'stone': 1}))
    # 돌 밑단(속 빈 네모), 남쪽 문
    for y in range(0, SB + 1):
        for x in range(0, 5):
            for z in range(0, 5):
                if x in (0, 4) or z in (0, 4):
                    b.set(x, y, z, b.pick({'cobblestone': 5, 'stone': 1, 'andesite': 1}))
    for y in (0, 1):
        b.set(2, y, 4, None)
    b.set(2, 2, 4, stairs('cobblestone', 'south', 'top'))
    # 모서리 기둥
    for x in (0, 4):
        for z in (0, 4):
            for y in range(0, P + 4):
                b.set(x, y, z, log(logm))
    # 북쪽 판자벽(사다리 받침), 들보
    for y in range(SB + 1, P):
        for x in (1, 2, 3):
            b.set(x, y, 0, 'spruce_planks')
    mid = (SB + P) // 2 + 1
    for yb in (SB + 1, mid, P - 1):
        for k in (1, 2, 3):
            b.set(k, yb, 4, log(logm, 'x')); b.set(0, yb, k, log(logm, 'z')); b.set(4, yb, k, log(logm, 'z'))
            if yb != SB + 1:
                b.set(k, yb, 0, log(logm, 'x'))
    # 사다리
    for y in range(0, P):
        b.set(2, y, 1, ladder('south'))
    # 전망대 바닥 7×7(가장자리는 반 블록), 뚜껑문
    for x in range(-1, 6):
        for z in range(-1, 6):
            if (x, P, z) in b.b:
                continue
            ring = x in (-1, 5) or z in (-1, 5)
            b.set(x, P, z, slab('spruce') if ring else 'spruce_planks')
    b.set(2, P, 1, trapdoor('spruce', 'south'))
    # 난간
    for x in range(-1, 6):
        for z in range(-1, 6):
            if x in (-1, 5) or z in (-1, 5):
                b.set(x, P + 1, z, 'spruce_fence')
    for _ in range(2):  # 빠진 난간
        x, z = r.choice([(r.randint(0, 4), -1), (r.randint(0, 4), 5), (-1, r.randint(0, 4)), (5, r.randint(0, 4))])
        b.set(x, P + 1, z, None)
    # 지붕: 7×7 → 5×5 → 3×3, 모서리는 판자
    for lvl, (lo, hi) in enumerate([(-1, 5), (0, 4), (1, 3)]):
        y = P + 3 + lvl
        for x in range(lo, hi + 1):
            for z in range(lo, hi + 1):
                if not (x in (lo, hi) or z in (lo, hi)):
                    continue
                if (x in (lo, hi)) and (z in (lo, hi)):
                    b.set(x, y, z, 'spruce_planks')
                elif z == lo:
                    b.set(x, y, z, stairs('spruce', 'south'))
                elif z == hi:
                    b.set(x, y, z, stairs('spruce', 'north'))
                elif x == lo:
                    b.set(x, y, z, stairs('spruce', 'east'))
                else:
                    b.set(x, y, z, stairs('spruce', 'west'))
    # 기둥이 지붕 첫 단 위로 튀어나오지 않게 정리
    for x in (0, 4):
        for z in (0, 4):
            for y in range(P + 4, P + 8):
                if name_of(b.get(x, y, z) or 'air') == logm:
                    b.set(x, y, z, 'spruce_planks' if y == P + 4 else None)
    b.set(2, P + 5, 2, 'spruce_planks')
    for x in (1, 2, 3):  # 위 지붕 단 밑받침(속은 안 보임)
        for z in (1, 2, 3):
            if (x, z) != (2, 2):
                b.set(x, P + 4, z, 'spruce_planks')
    b.set(2, P + 6, 2, slab('spruce'))
    b.set(2, P + 4, 2, chain())
    b.set(2, P + 3, 2, lantern(True))
    b.weather(moss=0.22, crack=0.0)
    b.erode_tops([(x, z) for x in range(5) for z in range(5) if (x in (0, 4) or z in (0, 4)) and (x not in (0, 4) or z not in (0, 4)) and z != 0], chance=0.0)
    b.vines(5, max_len=SB + 1, y_max=SB)
    b.rubble(3, [slab('cobblestone'), slab('mossy_cobblestone')])
    b.shift(-2, -2)  # 원점 = 망루 가운데
    return b


# =============== 4. 무너진 다리 표식 ===============
def bridge(seed, long):
    b = Build('무너진 다리', seed)
    r = b.rng
    span = 5 if not long else 7
    X = range(-2, 3)
    mat = (lambda: b.pick({'stone_bricks': 6, 'cobblestone': 1})) if not long else \
          (lambda: b.pick({'stone_bricks': 4, 'cobblestone': 2, 'andesite': 1}))
    # 기슭 받침(묻힘)과 오르막
    for x in X:
        for z in range(-1, 5):
            for y in range(-3, 0):
                b.set(x, y, z, mat())
        b.set(x, 0, 1, stairs('stone_brick', 'south'))
        b.set(x, 0, 2, mat()); b.set(x, 1, 2, stairs('stone_brick', 'south'))
        b.set(x, 0, 3, mat()); b.set(x, 1, 3, mat()); b.set(x, 2, 3, stairs('stone_brick', 'south'))
        for y in range(-3, 3):
            b.set(x, y, 4, mat())
    # 다리판: 칸마다 끊긴 길이가 다름
    base_len = max(2, int(span * r.uniform(0.5, 0.7)))
    for x in X:
        L = base_len + r.choice([-1, 0, 0, 1]) - (1 if abs(x) == 2 else 0)
        for k in range(max(1, L)):
            z = 5 + k
            b.set(x, 2, z, mat())
            if k == 0:
                b.set(x, 1, z, stairs('stone_brick', 'north', 'top'))
        # 끝 칸은 금 간 블록
        zend = 5 + max(1, L) - 1
        if b.get(x, 2, zend):
            b.set(x, 2, zend, 'cracked_stone_bricks')
    # 난간: 다리판 위 담장, 군데군데 빠짐
    for x in (-2, 2):
        for z in range(3, 5 + span):
            under = b.get(x, 2, z)
            if under and name_of(under) != 'stone_brick_stairs' and r.random() < 0.75:
                b.set(x, 3, z, 'stone_brick_wall')
    # 길 표식 기둥: 기슭 끝 양쪽, 한쪽 위에 등
    for x in (-2, 2):
        b.set(x, 0, 0, 'stone_bricks'); b.set(x, 1, 0, 'stone_brick_wall')
    lx = r.choice([-2, 2])
    b.set(lx, 1, 0, 'stone_bricks'); b.set(lx, 2, 0, lantern(False))
    # 건너편 부러진 교각
    zp = 5 + span + 1
    for x in (-1, 0, 1):
        for z in (zp, zp + 1):
            top = r.randint(-1, 1 if not long else 2)
            for y in range(-3, top + 1):
                b.set(x, y, z, mat())
    # 떨어진 조각(교각 둘레·끊긴 끝 밑)
    for _ in range(r.randint(3, 5)):
        x = r.randint(-2, 2); z = r.choice([zp - 1, zp + 2, 5 + base_len])
        if (x, 0, z) not in b.b:
            b.set(x, -1, z, r.choice(['stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks']))
            if r.random() < 0.4:
                b.set(x, 0, z, stairs('stone_brick', r.choice(['north', 'south', 'east', 'west'])))
    b.weather(moss=0.3, crack=0.14)
    b.vines(5, max_len=3)
    b.moss_carpets(0.1)
    return b


# =============== 5. 수로 제어 폐허 ===============
def sluice(seed, big):
    b = Build('수로 제어 폐허', seed)
    r = b.rng
    Z = range(-3, 4)
    # 물길 양옆 안벽(땅속까지)
    for z in Z:
        for x in (-2, 2):
            for y in range(-3, 0):
                b.set(x, y, z, 'stone_bricks')
    # 왼쪽 수문집 x=-6..-2, 벽 y0–4
    for x in range(-6, -1):
        for z in Z:
            b.set(x, -2, z, 'cobblestone')
            per = x in (-6, -2) or z in (-3, 3)
            b.set(x, -1, z, 'stone_bricks' if per or r.random() < 0.7 else 'cobblestone')
            if per:
                for y in range(0, 5):
                    b.set(x, y, z, 'stone_bricks')
    for y in (0, 1):
        b.set(-6, y, 0, None)          # 서쪽 문
    b.set(-6, 2, 0, stairs('stone_brick', 'west', 'top'))
    b.set(-2, 2, -2, 'iron_bars')       # 물길 쪽 창
    b.set(-4, 2, -3, 'iron_bars'); b.set(-4, 2, 3, 'iron_bars')
    b.set(-3, 1, -1, lever('wall', 'west'))  # 수문 손잡이(안쪽 동벽)
    # 무너진 지붕 들보 1–2개
    for z in r.sample([-2, -1, 1, 2], 2 if big else 1):
        for x in range(-6, -1):
            b.set(x, 5, z, log('spruce_log', 'x'))
    # 오른쪽: 낮은 담(작은 안) / 작은 탑(큰 안)
    xr = range(2, 6) if not big else range(2, 7)
    for x in xr:
        for z in Z:
            b.set(x, -2, z, 'cobblestone')
            if r.random() < 0.8:
                b.set(x, -1, z, b.pick({'stone_bricks': 4, 'cobblestone': 2}))
    for z in Z:
        hh = 2 if abs(z) > 1 else 3
        for y in range(0, hh):
            b.set(2, y, z, 'stone_bricks')
        if not big and r.random() < 0.6:
            b.set(3, 0, z, 'cobblestone')
    if big:
        for x in (4, 5, 6):
            for z in (-3, -2, -1):
                if x in (4, 6) or z in (-3, -1):
                    for y in range(0, r.randint(3, 4)):
                        b.set(x, y, z, 'stone_bricks')
    # 수문 기둥(오른쪽)과 들보, 철창 수문
    for y in range(0, 6):
        b.set(2, y, 0, 'stone_bricks')
    for y in range(5, 6):
        b.set(-2, y, 0, 'stone_bricks')
    for x in (-1, 0, 1):
        b.set(x, 5, 0, 'stone_bricks')
    b.set(0, 5, 0, 'cracked_stone_bricks')
    for x in (-1, 0, 1):
        for y in range(2, 5):
            b.set(x, y, 0, 'iron_bars')
    b.set(r.choice([-1, 1]), 2, 0, None)    # 휜 창살 하나 빠짐
    b.set(0, 4, 1, None)
    # 수문 사슬
    b.set(-1, 5, -1, 'stone_bricks')
    b.set(-1, 4, -1, chain())
    b.weather(moss=0.36, crack=0.16)
    house_top = [(x, z) for x in range(-6, -1) for z in Z if (x in (-6, -2) or z in (-3, 3)) and (x, z) not in ((-2, 0), (-2, -1))]
    b.erode_tops(house_top, chance=0.45, max_depth=2)
    b.vines(8, max_len=4, y_max=4)
    b.moss_carpets(0.15)
    b.rubble(5, [slab('cobblestone'), slab('stone_brick'), slab('mossy_stone_brick'), stairs('stone_brick', 'east')])
    return b


DESIGNS = [
    ('waystone_a', '1. 낮은 석재 표석 A', lambda: marker(101, False)),
    ('waystone_b', '1. 낮은 석재 표석 B (작은 돌 짝)', lambda: marker(202, True)),
    ('shrine_a', '2. 폐허형 도로 사당 A (폭 7)', lambda: shrine(303, False)),
    ('shrine_b', '2. 폐허형 도로 사당 B (폭 9)', lambda: shrine(404, True)),
    ('watchtower_a', '3. 소형 전망 망루 A (전망대 Y+9)', lambda: tower(505, False)),
    ('watchtower_b', '3. 소형 전망 망루 B (전망대 Y+11, 짙은 참나무 기둥)', lambda: tower(606, True)),
    ('brokenbridge_a', '4. 무너진 다리 표식 A (경간 5)', lambda: bridge(707, False)),
    ('brokenbridge_b', '4. 무너진 다리 표식 B (경간 7)', lambda: bridge(808, True)),
    ('sluice_a', '5. 수로 제어 폐허 A', lambda: sluice(909, False)),
    ('sluice_b', '5. 수로 제어 폐허 B (작은 탑)', lambda: sluice(1010, True)),
]

if __name__ == '__main__':
    jar, props = sys.argv[1], sys.argv[2]
    report = {}
    for key, title, fn in DESIGNS:
        b = fn()
        b.connect()
        fl = b.floating()
        errs = validate(list(b.b.values()), jar, props)
        path = os.path.join(OUT, key + '.schem')
        W, H, L, npal = b.save_schem(path)
        back = read_schem(path)
        same = back == b.b
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        render(b.b, os.path.join(OUT, key + '.png'), title)
        report[key] = {'제목': title, '크기(가로X·높이·세로Z)': [W, H, L], '땅위높이': y1 + 1, '땅속깊이': -y0,
                       '블록수': len(b.b), '팔레트': npal, '뜬블록': fl[:10], '뜬블록수': len(fl),
                       '이름속성오류': errs, '왕복일치': same}
        print(key, [W, H, L], '블록', len(b.b), '뜬', len(fl), '오류', len(errs), '왕복', same)
        for e in errs[:5]:
            print('   ', e)
    json.dump(report, open(os.path.join(OUT, '검사.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
