"""18-0: 검수 항목마다 설 수 있는 관찰 자리(/tp)를 찾는다(읽기만). 대상 둘레 6–20칸 고리에서 발밑이 단단한 땅(잎·물·풀 아님)이고 위 2칸이 빈 칸,
대상 높이에 가까운 곳. 고개는 대상 쪽. 입력·출력 QA/18-0/항목.json"""
import sys, json, math
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, scan151
P = WS/'QA/18-0/항목.json'; items = json.load(open(P, encoding='utf8'))
for it in items:
    x, y, z = it['대상']; V, (ox, oz) = L.read_box(x-22, z-22, x+22, z+22); T = scan151.tables()
    good = ~(T['air'] | T['plant'] | T['fluid'] | T['leaf'])
    best = None
    for r in range(it.get('거리', 6), 21, 2):
        for k in range(24):
            a = k*math.pi/12; px, pz = int(round(x+r*math.cos(a))), int(round(z+r*math.sin(a)))
            col = V[:, pz-oz, px-ox]
            for yy in range(383, 1, -1):
                if good[col[yy-1]] and T['air'][col[yy]] and T['air'][col[yy+1]] if yy+1 < 384 else False:
                    fy = yy-64
                    if abs(fy-y) <= 30:
                        sc = abs(fy-(y-2)) + r*0.3
                        if best is None or sc < best[0]: best = (sc, px, fy, pz)
        if best and best[0] < 12: break
    if best:
        _, px, fy, pz = best; yaw = math.degrees(math.atan2(-(x-px), z-pz)); dist = math.hypot(x-px, z-pz); pitch = -math.degrees(math.atan2(y-fy-1.6, dist))
        it['tp'] = f'/tp @s {px}.5 {fy} {pz}.5 {yaw:.0f} {pitch:.0f}'
    else: it['tp'] = '(설 자리 못 찾음)'
    print(it['번호'], it['tp'])
json.dump(items, open(P, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
