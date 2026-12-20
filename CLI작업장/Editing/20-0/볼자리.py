import sys, math; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
for x, y, z in ((901,-10,2684), (1211,54,3248), (1497,14,3369), (4891,38,1540), (3276,None,1858), (2728,-2,3700)):
    if y is None:
        import json; h = [q for o in json.load(open(WS/'QA/20-0/뻗은뿌리.json', encoding='utf8')) if (o['x'], o['z']) == (3278, 1856) for q in o['뻗음']][0]; x, y, z = h['x'], h['y'], h['z']
    V, (ox, oz) = L.read_box(x-20, z-20, x+20, z+20); T = scan151.tables(); em = T['air'][V] | T['plant'][V]; best = None
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            r = math.hypot(dx, dz)
            if not 7 <= r <= 14: continue
            for Y in range(y-4, y+7):
                i, a, c = Y+64, z+dz-oz, x+dx-ox
                if not (em[i, a, c] and em[i+1, a, c] and T['ground'][V[i-1, a, c]]): continue
                tx, ty, tz = x+.5, y-1, z+.5; ex, ey, ez = x+dx+.5, Y+1.6, z+dz+.5; n = int(r*4)      # 눈에서 틈까지 막힌 칸
                bl = sum(not em[int(math.floor(ey+(ty-ey)*k/n))+64, int(math.floor(ez+(tz-ez)*k/n))-oz, int(math.floor(ex+(tx-ex)*k/n))-ox] for k in range(1, n-8)); s = bl*10+abs(r-9)+abs(Y-y)
                if best is None or s < best[0]: yaw = math.degrees(math.atan2(-(tx-ex), tz-ez)); pit = math.degrees(math.atan2(ey-ty, math.hypot(tx-ex, tz-ez))); best = (s, bl, f'/tp @s {ex} {Y} {ez} {yaw:.0f} {pit:.0f}')
    print((x, y, z), best)
