"""스팀 11. 증기 대장간 4차(11/21 사용자 "대장간처럼 개방적인 형태로 제작하되, 같은 방식으로 짓지는 말 것").

다른 마을 대장간(박공 헛간·차양 노점·돌 화덕 마당)과 다른 짓는 방식:
- 철골 기둥(대못 박은 짙은 쇠) + 구리 원통 지붕(배럴 볼트), 가운데 유리 채광 띠, 양 끝 반원 면은 구리 격자
- 세 면(앞·동·서 일부)이 트인 작업장, 뒤만 벽돌 방화벽 — 벽에 붙은 화덕 둘(구리 후드) + 굴뚝 둘
- 서쪽 밖 세로 보일러(구리 탱크) + 큰 플라이휠 → 사슬 벨트로 트립 해머를 돌림
- 지붕 밑 천장 크레인(레일·도르래·추), 담금질 물길, 석탄 더미, 모루 작업대 둘
"""
import math
from kit2 import Build, st, stairs, slab, fill, forge, smith_tools, hang_sign, M
from steampunk import BR, TRIM, CU, clantern, cchain, gear, stack, tank

WATER = st('water', level=0)


def p12_smithy4(seed=212):
    b = Build('스팀 증기 대장간 4차', seed)
    X0, X1, Z0, Z1 = 0, 24, 0, 17                         # 기둥 6칸 간격(이어 붙일 때 빈 칸만 되풀이)
    zc, R, H = (Z0 + Z1) / 2, (Z1 - Z0) / 2 + 1.5, 7       # 원통 지붕 가운데·반지름·높이
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 5):
            b.set(x, -2, z, 'cobblestone')
            b.set(x, -1, z, 'polished_deepslate' if (x % 6 == 0 or z in (Z0 - 1, Z1 + 4)) else 'polished_andesite')
    # 뒤 방화벽(벽돌) + 화덕 둘(구리 후드) + 굴뚝
    for x in range(X0, X1 + 1):
        for y in range(0, 9):
            b.set(x, y, Z0, M(b, BR)())
    for cx in (6, 18):
        forge(b, cx, 0, Z0 + 2, mat='polished_deepslate', fire='magma_block')
        for (y, w) in ((3, 2), (4, 2), (5, 1), (6, 1)):                        # 계단식 구리 후드
            for dx in range(-w, w + 1):
                for dz in range(1, 3 if y < 5 else 2):
                    b.set(cx + dx, y, Z0 + dz, 'waxed_cut_copper' if y < 6 else 'waxed_copper_block')
        stack(b, cx, Z0, 1, 7, 26)
    # 철골 기둥(둘레) + 처마 들보
    cols = [(x, z) for x in (X0, 6, 12, 18, X1) for z in (Z0, Z1)] + [(x, z) for x in (X0, X1) for z in (6, 11)]
    for (x, z) in cols:
        for y in range(0, 8):
            b.set(x, y, z, TRIM if y % 3 else 'chiseled_deepslate')
        b.set(x, 7, z, 'waxed_copper_block')
    for x in range(X0, X1 + 1):
        for z in (Z0, Z1):
            b.set(x, 8, z, TRIM)
    for z in range(Z0, Z1 + 1):
        for x in (X0, X1):
            b.set(x, 8, z, TRIM)
    # 원통 지붕(가로 x 방향) + 채광 띠 + 6칸마다 쇠 서까래 + 가로 묶음 들보와 매단 등
    prof = {}
    for z in range(Z0 - 1, Z1 + 2):
        t = (z - zc) / R
        prof[z] = 8 + int(round(H * math.sqrt(max(0.0, 1 - t * t))))
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            y = prof[z]
            lo = min(y, prof.get(z - 1, y), prof.get(z + 1, y))
            for yy in range(lo, y + 1):
                rib = x % 6 == 0 or x in (X0 - 1, X1 + 1)
                sky = abs(z - zc) <= 2 and not rib
                b.set(x, yy, z, TRIM if rib else 'glass' if sky else CU)
    for x in range(6, X1, 6):
        for z in range(Z0 + 1, Z1):
            b.set(x, 8, z, TRIM)
        for z in (5, 12):
            b.set(x, 7, z, cchain()); b.set(x, 6, z, clantern(True))
    # 양 끝 반원 면: 구리 격자
    for x in (X0 - 1, X1 + 1):
        for z in range(Z0 - 1, Z1 + 2):
            for y in range(9, prof[z]):
                b.set(x, y, z, 'waxed_copper_grate')
    # 서쪽 밖 세로 보일러 + 플라이휠 + 사슬 벨트 → 트립 해머
    tank(b, X0 - 5, 9, 3, 0, 13)
    for (dz, y) in ((-1, 4), (1, 4)):
        b.set(X0 - 1, y, 9 + dz, 'waxed_copper_block')                      # 보일러 → 벽 관
    gear(b, 9, 5, X0 + 1, 3, plane='x')
    for y in range(0, 9):
        b.set(X0 + 1, y, 9, TRIM)                                             # 플라이휠 축 기둥
    for x in range(X0 + 2, 10):
        b.set(x, 6, 9, cchain('x'))                                            # 사슬 벨트
    for (x, z) in ((10, 8), (10, 10)):
        for y in range(0, 7):
            b.set(x, y, z, TRIM)
    fill(b, 10, 7, 8, 10, 7, 10, 'waxed_copper_block')
    b.set(10, 6, 9, cchain()); b.set(10, 5, 9, cchain()); b.set(10, 4, 9, 'iron_block')   # 해머 머리
    b.set(10, 0, 9, 'anvil[facing=north]')
    # 천장 크레인: 레일(가운데 줄) + 도르래 + 추
    for x in range(X0 + 2, X1 - 1):
        b.set(x, prof[int(zc)] - 1, int(zc), TRIM)                          # 지붕 밑면에 붙은 레일
    cx = 9
    b.set(cx, prof[int(zc)] - 2, int(zc), 'waxed_copper_block')
    for y in range(prof[int(zc)] - 3, 4, -1):
        b.set(cx, y, int(zc), cchain())
    b.set(cx, 4, int(zc), 'heavy_core[waterlogged=false]')
    # 작업대·담금질 물길·석탄 더미
    smith_tools(b, 3, 0, 12); smith_tools(b, 21, 0, 10, face='south')
    for x in range(13, 18):
        b.set(x, -1, 14, WATER); b.set(x, -2, 14, 'polished_deepslate')
        b.set(x, -1, 13, 'polished_deepslate'); b.set(x, -1, 15, 'polished_deepslate')
    for (x, z, y) in ((2, 3, 0), (3, 3, 0), (2, 4, 0), (2, 3, 1)):
        b.set(x, y, z, 'coal_block')
    for (x, z, s_) in ((23, 3, 'raw_iron_block'), (23, 4, 'iron_block'), (22, 3, 'raw_copper_block')):
        b.set(x, 0, z, s_)
    # 입구 간판
    hang_sign(b, 9, 7, Z1, 'south', 'dark_oak')              # 정문 위 처마 들보에 매단 간판(입구 표시)
    b.connect()
    b.shift(-12, -(Z1 + 5))
    return b
