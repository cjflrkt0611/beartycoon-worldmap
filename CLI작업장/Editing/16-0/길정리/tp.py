"""보고서 /tp: 지금 세계와 계획(★ 부분) 뒤의 설 수 있는 y. yaw 는 마인크래프트(0=남,90=서,180=북,-90=동)."""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
PARTS = ['진입로_서', '진입로_북동', '둑_황혼_분지길', '둑_늪북_곧은길', '둑_동북_작은둑', '흙길재질']
CH = {}
for p in PARTS:
    Q = np.load(HERE/f'바뀐칸_{p}.npz')
    for x, y, z, a in zip(Q['x'].tolist(), Q['y'].tolist(), Q['z'].tolist(), Q['after'].tolist()): CH.setdefault((x, z), {})[y] = a
PTS = [('2 서 눈1 경사로 위', 2562, 3306, 180), ('2 서 눈2 경사로 아래', 2438, 3300, 0), ('2 북동 눈1 망루 단 북쪽 끝', 3590, 2846, 270), ('2 북동 눈2 착지', 3612, 2778, 100),
       ('13 쌍둥이산 동쪽 돌 비탈', 1984, 3857, -88), ('13 북동 안산암 비탈', 4069, 1697, 45), ('13 늪 남쪽 진흙', 1833, 4324, -53), ('13 황혼 북쪽 점토', 2774, 1459, 118),
       ('16 황혼 분지길 옆(남서)', 2878, 1652, -47), ('16 황혼 분지길 옆(북동)', 2916, 1611, 133), ('16 황혼 분지길 길 위', 2889, 1630, -90),
       ('16 늪북 곧은길 옆(서)', 1875, 4160, 5), ('16 늪북 곧은길 길 위', 1906, 4110, 90), ('16 동북 작은둑 옆(남)', 3860, 1452, -57)]
out = []
for t, x, z, yaw in PTS:
    V, o = C.read(x-1, z-1, x+1, z+1); gy, top = C.surface(V); i, j = z-o[1], x-o[0]
    y0 = int(gy[i, j])-64; n0 = C.nm(top[i, j])
    for y, a in CH.get((x, z), {}).items(): V[y+64, i, j] = C.kid(a)
    gy2, top2 = C.surface(V); y1 = int(gy2[i, j])-64; n1 = C.nm(top2[i, j])
    head = [C.nm(V[gy2[i, j]+k, i, j]) for k in (1, 2)]
    mc = ((yaw-90+180) % 360)-180
    out.append(dict(곳=t, tp=f'/tp @s {x} {y1+1} {z} {mc:.0f} 10', 지금땅=[y0, n0], 계획뒤땅=[y1, n1], 머리공간=head))
    print(out[-1])
json.dump(out, open(HERE/'tp.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
