"""바람 큰 수도원 지면형(11/20 사용자 "수도원이 부유섬 형식인데, 섬 형태를 띄지 않고 지면에 설치할 수 있도록").

원본(wind_original = 사용자 세이브 그대로)은 고치지 않고, 읽은 블록을 다음처럼 바꾼 새 설계도를 만든다.
1) 주 섬 윗면(y=−1) 아래(섬 밑바닥 바위와 밑에 매달린 것)는 모두 걷어 냄 → 윗면 아래 흙 2단으로 땅에 묻힘.
2) 따로 떠 있는 조각: 자연 블록뿐이거나 건물이 10개 이하(매단 등)인 조각은 지움. 정자가 있는 조각(건물 50개 이상)은 남김.
3) 윗면보다 높이 떠 있던 정자 섬: 바위째 땅(y=−1)까지 이어 내리고, 둘레를 완만한 비탈(한 칸에 1.5칸씩)로 깔아
   '섬'이 아니라 '바위 언덕 위 정자'가 되게 함. 다리 밑(건물 블록이 맨 아래인 열)은 채우지 않아 다리는 그대로 건너감.
"""
import math
from collections import deque
from kit2 import Build, name_of
import wind_original as WO
from ruins3 import nz

NAT = ('stone', 'dirt', 'grass_block', 'andesite', 'tuff', 'deepslate', 'cobbled', 'moss', 'gravel', 'diorite', 'granite', 'calcite',
       'leaves', '_log', 'coarse', 'rooted', 'podzol', 'short_grass', 'fern', 'vine', 'azalea', 'flower', 'mud', 'clay', 'snow',
       'tall_grass', 'large_fern', 'sweet_berry', 'dandelion', 'poppy', 'allium', 'cornflower', 'oxeye', 'lily', 'tulip', 'bush')
ROCKY = ('stone', 'andesite', 'tuff', 'deepslate', 'cobbled', 'diorite', 'granite', 'calcite', 'dirt', 'grass_block', 'moss', 'gravel', 'coarse', 'rooted', 'podzol')


def is_nat(s):
    n = name_of(s)
    return any(t in n for t in NAT)


def components(cells):
    seen = set(); out = []
    for c in cells:
        if c in seen:
            continue
        q = deque([c]); seen.add(c); comp = []
        while q:
            p = q.popleft(); comp.append(p)
            x, y, z = p
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        n = (x + dx, y + dy, z + dz)
                        if n in cells and n not in seen:
                            seen.add(n); q.append(n)
        out.append(comp)
    return out


def monastery_ground(seed=0):
    src = WO.wind_original()
    blocks = dict(src.b)
    # 1) 윗면 아래 걷기
    blocks = {p: s for p, s in blocks.items() if p[1] >= -1}
    # 2) 떠 있는 조각 정리
    comps = components(set(blocks))
    comps.sort(key=len, reverse=True)
    keep = set(comps[0])
    for comp in comps[1:]:
        built = sum(1 for p in comp if not is_nat(blocks[p]))
        if built >= 50:
            keep.update(comp)
    blocks = {p: s for p, s in blocks.items() if p in keep}
    b = Build('바람 큰 수도원(지면형)', seed)
    b.b = blocks
    rng = b.rng
    # 3) 열마다 맨 아래 블록: 자연 바위면 땅까지 채움(바위 언덕), 건물(다리·기둥)이면 그대로
    low = {}
    for (x, y, z), s in blocks.items():
        if y < low.get((x, z), (999,))[0]:
            low[(x, z)] = (y, s)
    H = {}
    for (x, z), (y, s) in low.items():
        if y > -1 and any(t in name_of(s) for t in ROCKY):
            H[(x, z)] = y                                 # 이 높이 아래를 채울 기둥
    # 비탈: 채운 기둥 둘레로 한 칸에 1.5칸씩 낮아지는 언덕(노이즈로 들쭉날쭉)
    T = dict(H)
    frontier = list(H.items())
    for _ in range(40):
        nxt = []
        for (x, z), h in frontier:
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, z + dz)
                nh = h - 1.5 + 0.6 * nz(b, q[0] * 1.0, q[1] * 1.0, 5, 60)
                if nh <= -1 or T.get(q, -99) >= nh:
                    continue
                if q in low and low[q][0] <= -1:
                    continue                              # 이미 땅(주 섬 윗면) 위
                T[q] = nh
                nxt.append((q, nh))
        frontier = nxt
        if not frontier:
            break
    filled = 0
    for (x, z), h in T.items():
        top_y = int(h) - (0 if (x, z) in H else 0)
        lim = low[(x, z)][0] if (x, z) in low else top_y + 1
        for y in range(-1, min(top_y + 1, lim)):
            if (x, y, z) in b.b:
                continue
            surf = (x, y + 1, z) not in b.b and y == min(top_y, lim - 1)
            n = nz(b, x * 1.0 + y, z * 1.0, 6, 61)
            b.b[(x, y, z)] = ('grass_block[snowy=false]' if n > -0.3 else 'coarse_dirt') if surf else \
                ('stone' if n > 0.1 else 'andesite' if n > -0.4 else 'tuff')
            filled += 1
    # 윗면 아래 흙 2단(땅에 묻힘)
    cols = {(x, z) for (x, y, z) in b.b}
    for (x, z) in cols:
        for y in (-2, -3):
            b.b[(x, y, z)] = 'dirt' if y == -2 else 'stone'
    print('  채운 언덕 블록', filled, '정자 언덕 기둥', len(H))
    b.connect()
    return b


DESIGNS = [('wind_monastery_ground', '바람 큰 수도원 지면형(부유섬 밑바닥 걷고 정자 섬은 바위 언덕으로)', monastery_ground)]
