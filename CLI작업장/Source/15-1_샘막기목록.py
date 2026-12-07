"""15-1 E2 물·용암 샐 자리 → 막을 칸 목록(읽기만). E3 걸린 모래·자갈 → 사암·돌로 바꿀 칸도 같이.
python -I -X utf8 15-1_샘막기목록.py <태그> <출력.json> [곳=자연,인공 3칸 안] [최대무리칸=40]
- E2: 유체 칸의 아래·옆 공기 칸(흐를 자리)을 둘레 땅 재질(3×3×3 안 가장 흔한 땅 블록, 없으면 돌)로 채운다. 큰 무리(폭포 등)는 목록만.
- E3: 공기·유체·풀 위에 걸린 모래→사암, 붉은 모래→붉은 사암, 자갈→돌(같은 무리 안 칸 모두)."""
import os, sys, json, collections, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scan151, b31_io as io, b94_lib as L
WS = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
tag, outp = sys.argv[1], sys.argv[2]
WHERE = sys.argv[3].split(',') if len(sys.argv) > 3 else ['자연', '인공 3칸 안']
MAXN = int(sys.argv[4]) if len(sys.argv) > 4 else 40
E2 = [e for e in json.load(open(WS/f'QA/15-1/전체_{tag}_E2.json', encoding='utf8')) if e['곳'] in WHERE]
E3 = [e for e in json.load(open(WS/f'QA/15-1/전체_{tag}_E3.json', encoding='utf8')) if e['곳'] in WHERE]
big = [e for e in E2 if e['n'] > MAXN]; E2 = [e for e in E2 if e['n'] <= MAXN]
print('E2 고를 무리', len(E2), '큰 무리(목록만)', len(big), 'E3 무리', len(E3))
SUB = {'sand': 'minecraft:sandstone', 'red_sand': 'minecraft:red_sandstone', 'gravel': 'minecraft:stone', 'suspicious_sand': 'minecraft:sandstone', 'suspicious_gravel': 'minecraft:stone'}
by = collections.defaultdict(lambda: ([], []))
for e in E2: by[(e['x'] >> 6, e['z'] >> 6)][0].append(e)
for e in E3: by[(e['x'] >> 6, e['z'] >> 6)][1].append(e)
cells = {}; info = collections.Counter()
for (bx, bz), (e2s, e3s) in sorted(by.items()):
    x0 = bx*64-32; z0 = bz*64-32; w = 128
    V, B, have = scan151.load(str(L.AR), x0, z0, w)
    T = scan151.tables(); air = T['air'][V]; fl = T['fluid'][V]; lv = T['lvl'][V]; lava = T['lava'][V]
    nm = io.REG.names; keys = io.REG.keys
    good = T['ground'][V] & ~T['art'][V] & ~T['fall'][V] & ~T['snow'][V]
    def mat(y, z, x):
        s = V[max(0, y-1):y+2, max(0, z-1):z+2, max(0, x-1):x+2][good[max(0, y-1):y+2, max(0, z-1):z+2, max(0, x-1):x+2]]
        if not len(s): return 'minecraft:stone'
        u, c = np.unique(s, return_counts=True); k = keys[u[np.argmax(c)]]
        n = k.split('[')[0]
        if n.endswith(('grass_block', 'mycelium', 'podzol')) and y+1 < 384 and not air[y+1, z, x]: return 'minecraft:dirt'
        return k
    def flowing(y, z, x):
        if not fl[y, z, x]: return False
        l = lv[y, z, x]; below_air = y > 0 and air[y-1, z, x]
        below_solid = y > 0 and not (air[y-1, z, x] or fl[y-1, z, x])
        return below_air, (l == 0 or (1 <= l <= 6 and not lava[y, z, x]) or (lava[y, z, x] and 1 <= l <= 4) or (l >= 8 and below_solid))
    for e in e2s:
        # 무리 둘레를 다시 훑어(시작 칸 둘레 8칸) 샐 자리 공기 칸을 모은다
        cx, cy, cz = e['x']-x0, e['y']+64, e['z']-z0
        for y in range(max(1, cy-8), min(383, cy+9)):
            for z in range(max(1, cz-8), min(w-1, cz+9)):
                for x in range(max(1, cx-8), min(w-1, cx+9)):
                    if not fl[y, z, x]: continue
                    ba, sp = flowing(y, z, x)
                    tg = []
                    if ba: tg.append((y-1, z, x))
                    if sp:
                        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            if air[y, z+dz, x+dx]: tg.append((y, z+dz, x+dx))
                    for (a, b, c) in tg:
                        k = (x0+c, a-64, z0+b)
                        if k not in cells: cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=keys[V[a, b, c]], 후=mat(a, b, c), 왜='E2 막기'); info['E2칸'] += 1
    for e in e3s:
        cx, cy, cz = e['x']-x0, e['y']+64, e['z']-z0
        for y in range(max(1, cy-6), min(383, cy+7)):
            for z in range(max(0, cz-6), min(w, cz+7)):
                for x in range(max(0, cx-6), min(w, cx+7)):
                    if T['fall'][V[y, z, x]] and (air[y-1, z, x] or fl[y-1, z, x] or T['plant'][V[y-1, z, x]]):
                        k = (x0+x, y-64, z0+z)
                        if k not in cells: cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=keys[V[y, z, x]], 후=SUB.get(nm[V[y, z, x]], 'minecraft:stone'), 왜='E3 굳힘'); info['E3칸'] += 1
json.dump({'칸': list(cells.values()), '큰E2': big}, open(outp, 'w', encoding='utf8'), ensure_ascii=False)
print(dict(info), '후 재질', collections.Counter(c['후'].split('[')[0] for c in cells.values()).most_common(10))
