"""경유 구조물 3차(15-0 4번 삼각형 배치, 12/07 사용자 "권장안대로 설치" — B9 새 설계도).
7번 자리(1575,2228, 가운데 빈 띠 언덕 꼭대기)용 무너진 봉화탑. 남쪽(+Z)이 길 쪽, 원점 = 앞 가운데 땅 위.
"""
import math
from kit2 import Build, st, stairs, lantern, fill, clear, disk, ring, M
from waystone2 import ground, done, MOSS


def w16_beacon_tower(seed=716):
    """무너진 봉화탑: 둥근 돌탑(지름 9, 높이 24), 동남동 윗부분이 무너져(길에서 보임) 잔해가 흩어짐. 안쪽 북벽 사다리로
    중간 층(Y10)·봉화 마루(Y20)까지 오름. 마루 가운데 건초 위 봉화(신호 모닥불), 둘레 낮은 성가퀴, 마루 구석 상자 자리."""
    b = Build('무너진 봉화탑', seed)
    ground(b, -7, -7, 7, 7, {'coarse_dirt': 2, 'gravel': 1, 'cobblestone': 1, 'grass_block[snowy=false]': 2})
    R = 4
    def broken(x, y, z):          # 북동(+x, -z) 쪽 위가 무너짐: 각도가 북동에 가까울수록 낮게 끊김
        a = math.degrees(math.atan2(-z, x))          # 0 = 동, 90 = 북
        da = abs(((a + 25) + 180) % 360 - 180)       # 동남동(길에서 보이는 쪽)에서 떨어진 각
        cut = 8 + da / 4 + b.rng.random() * 2
        if x * x + z * z <= 2: cut = 99                       # 마루 가운데(봉화 자리)는 남김
        if abs(x) <= 1 and z <= -R + 1: cut = max(cut, 23)   # 사다리 뒤 북벽은 마루 위까지 남김
        return y > cut
    for y in range(0, 24):
        for (x, z) in ring(0, 0, R):
            if not broken(x, y, z):
                b.set(x, y, z, M(b, MOSS)())
    # 바닥 띠·허리 띠
    for (x, z) in ring(0, 0, R + 1):
        b.set(x, 0, z, M(b, {'cobblestone': 2, 'mossy_cobblestone': 1})())
    # 입구(남): 폭 1·높이 3, 위 반 아치
    clear(b, 0, 0, R, 0, 2, R); clear(b, 0, 0, R + 1, 0, 1, R + 1)
    b.set(-1, 3, R, stairs('stone_brick', 'east', 'top')); b.set(1, 3, R, stairs('stone_brick', 'west', 'top'))
    # 안쪽 바닥
    for (x, z) in disk(0, 0, R - 1):
        b.set(x, -1, z, M(b, {'cobblestone': 2, 'gravel': 1})())
    # 층: Y10 중간 층, Y20 봉화 마루 (사다리 구멍 0,-3)
    for fy, mat in ((10, 'spruce_planks'), (20, 'stone_bricks')):
        for (x, z) in disk(0, 0, R - 1):
            if (x, z) != (0, -(R - 1)) and not broken(x, fy, z):
                b.set(x, fy, z, mat)
    # 사다리(북벽 안쪽)
    for y in range(0, 21):
        b.set(0, y, -(R - 1), st('ladder', facing='south', waterlogged=False))
    # 화살 틈 창(빈칸)
    for y, pts in ((6, ((R, 0), (-R, 0))), (14, ((0, R), (R, 0))), (16, ((-R, 0),))):
        for (x, z) in pts:
            if b.get(x, y, z): b.set(x, y, z, None); b.set(x, y + 1, z, None)
    # 봉화: 건초 위 신호 모닥불, 둘레 사슬 등
    b.set(0, 20, 0, 'hay_block[axis=y]'); b.set(0, 21, 0, 'campfire[facing=south,lit=true,signal_fire=true,waterlogged=false]')
    for (x, z) in ((-1, -1), (1, 1)):
        b.set(x, 21, z, 'stone_brick_wall'); b.set(x, 22, z, lantern(False))
    # 성가퀴(남은 벽 꼭대기 한 칸 건너)
    for (x, z) in ring(0, 0, R):
        if not broken(x, 24, z) and (x + z) % 2 == 0:
            b.set(x, 24, z, M(b, MOSS)())
    # 상자 자리(마루 남서 구석) — 속은 비움(RPG 단계)
    b.set(-2, 21, 1, 'chest[facing=east,type=single,waterlogged=false]')
    # 안 등불
    b.set(2, 0, 0, 'lantern[hanging=false,waterlogged=false]'); b.set(-2, 11, 0, 'lantern[hanging=false,waterlogged=false]')
    b.set(0, 9, 0, 'lantern[hanging=true,waterlogged=false]')
    # 무너진 잔해(동남동 바깥 땅 위)
    for _ in range(26):
        r = 5 + b.rng.random() * 2.5; a = math.radians(-65 + b.rng.random() * 80)
        x, z = int(round(r * math.cos(a))), int(round(-r * math.sin(a)))
        if abs(x) <= 7 and abs(z) <= 7 and not b.get(x, 0, z):
            b.set(x, 0, z, b.rng.choice(['mossy_cobblestone', 'cracked_stone_bricks', 'stone_bricks', 'stone_brick_slab[type=bottom,waterlogged=false]', 'mossy_stone_bricks']))
            if b.rng.random() < 0.3 and abs(x) <= 6 and abs(z) <= 6: b.set(x, 1, z, 'stone_brick_slab[type=bottom,waterlogged=false]')
    b.vines(10, max_len=5, y_min=3, y_max=16)
    return done(b, 0, 7)


DESIGNS = [('way3_beacon_tower', '경유 3차 16. 무너진 봉화탑', w16_beacon_tower)]
