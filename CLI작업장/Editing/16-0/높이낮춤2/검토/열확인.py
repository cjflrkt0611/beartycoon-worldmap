"""손으로 열 몇 개 꺼내 옛 y 블록 = 새 y-32 블록인지 확인(이름 문자열로)."""
import sys, random
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\높이낮춤2\검토')
import gk
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
cols = [(3800 + 7, 2300 + 3)]  # r.7.4 안
for _ in range(7):
    cols.append((random.randint(7*512, 7*512+511), random.randint(4*512, 4*512+511)))
cols.append((4300, 3700)); cols.append((2700, 4300))  # r.8.7, r.5.8
tot = 0; bad = 0; topbad = 0; botbad = 0
for x, z in cols:
    d = 0; ex = []
    for ny in range(-59, 320 - 32):
        a = gk.block(gk.B, x, ny + 32, z); b = gk.block(gk.S, x, ny, z); tot += 1
        if a != b: d += 1; ex.append((ny, a, b))
    t = sum(1 for ny in range(288, 320) if gk.block(gk.S, x, ny, z) not in ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air'))
    bb = sum(1 for ny in range(-64, -59) if gk.block(gk.S, x, ny, z) not in (gk.block(gk.B, x, ny + 32, z), 'minecraft:bedrock'))
    bad += d; topbad += t; botbad += bb
    # 땅 높이 표본
    top_old = max((y for y in range(-64, 320) if gk.block(gk.B, x, y, z) not in ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air')), default=None)
    top_new = max((y for y in range(-64, 320) if gk.block(gk.S, x, y, z) not in ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air')), default=None)
    print(f'열 {x},{z}: 다름 {d}, 맨위32 비공기 {t}, 밑5층 다름 {bb}, 맨위 비공기 옛 {top_old} → 새 {top_new} ({gk.block(gk.S, x, top_new, z) if top_new is not None else None})', ex[:3])
print('합계 칸', tot, '다름', bad, '맨위', topbad, '밑', botbad)
