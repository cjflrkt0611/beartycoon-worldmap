"""plan_둑턱.json 자체 검사: 길 칸·흙길 목록 겹침, 설치 상자 안, 물·줄기·잎 칸, 동굴① 입구 거리, 재질 분포"""
import json, collections, math
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
P = json.load(open(OUT/'plan_둑턱.json', encoding='utf8'))['칸']
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
nm = lambda k: k.split('[')[0].split(':')[-1]
cols = {(c['x'], c['z']) for c in P}
road = sum(1 for (x, z) in cols if 0 <= z-OZ < ROAD.shape[0] and 0 <= x-OX < ROAD.shape[1] and ROAD[z-OZ, x-OX])
R4 = np.load(WS/'Editing/15-1/R4끝_길칸.npz'); print('R4끝 npz', R4.files)
T = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
tc = {(c['x'], c['z']) for c in T}; tb = {(c['x'], c['y'], c['z']) for c in T}
pb = {(c['x'], c['y'], c['z']) for c in P}
B = json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8'))
inbox = [c for c in P if any(b['box'][0] <= c['x'] <= b['box'][2] and b['box'][1] <= c['z'] <= b['box'][3] for b in B)]
bad = collections.Counter()
for c in P:
    a, b = nm(c['전']), nm(c['후'])
    for t in (a, b):
        if t in ('water', 'lava', 'ice', 'packed_ice', 'blue_ice') or t.endswith(('_log', '_wood', '_leaves')) or 'lantern' in t or t.endswith(('_fence', '_wall', '_slab', '_stairs')): bad[t] += 1
cave = min(math.hypot(c['x']-4314, c['z']-1978) for c in P)
R = dict(칸=len(P), 열=len(cols), 길칸열=road, 흙길목록과_같은열=len(cols & tc), 흙길목록과_같은칸=len(pb & tb), 설치상자안=len(inbox), 물줄기잎인공=dict(bad),
         동굴1입구까지=round(cave, 1), 전재질=collections.Counter(nm(c['전']) for c in P).most_common(12), 후재질=collections.Counter(nm(c['후']) for c in P).most_common(12),
         y범위=[min(c['y'] for c in P), max(c['y'] for c in P)], 왜=collections.Counter(c['왜'] for c in P))
print(json.dumps(R, ensure_ascii=False, indent=0))
json.dump(R, open(OUT/'check_A.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
