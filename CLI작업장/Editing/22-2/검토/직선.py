"""오솔길 곧은 정도: z 줄마다 길 칸 x 평균 → 창(행 수)마다 1차 맞춤 최대 벗어남."""
import json, collections
import numpy as np
from pathlib import Path
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2')
nm = lambda s: s.split('[')[0].split(':')[-1]
TR = ('coarse_dirt', 'dirt_path', 'podzol', 'packed_mud')
tc = [(e['x'], e['z']) for e in json.load(open(QA/'설원.json', encoding='utf8')) if nm(e['후']) in TR]
# 북동 갈래(z 330~395)
rows = collections.defaultdict(list)
for x, z in tc:
    if 330 <= z <= 395 and x >= 3736: rows[z].append(x)
zs = sorted(rows); xs = [np.mean(rows[z]) for z in zs]
for win in (16, 24):
    worst = []
    for i in range(len(zs) - win + 1):
        Z = np.array(zs[i:i + win]); X = np.array(xs[i:i + win])
        if Z[-1] - Z[0] != win - 1: continue
        p = np.polyfit(Z, X, 1); r = np.abs(X - np.polyval(p, Z)).max()
        worst.append((round(r, 2), int(Z[0]), int(Z[-1]), round(p[0], 2)))
    worst.sort()
    print('창', win, '가장 곧은 5:', worst[:5])
