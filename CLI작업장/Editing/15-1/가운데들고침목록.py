"""15-1 가운데 들 독립 검토 결함 → 고칠 칸 목록(읽기만). 출력 Editing/15-1/고침_가운데들.json
1 영묘 계단 끝 벽, 5 묻힌 랜턴 옮김, 2 그루터기 나선길 끝 ↔ 전망대 판자 다리, 4 옛 이름 chain → iron_chain(설계도 칸),
7·14 막힌 어두운 빈칸 메움, 10 기계1 걸린 모래, 11 샘 기둥 다리(상자 양옆), 12·뼈3 상자 안 뜬 잎(26방으로도 안 닿는 무리)"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151
spec = importlib.util.spec_from_file_location('inst', WS/'Source/15-0_가운데들설치.py')
sys.argv = ['x', 'none', '__nothing__']; inst = importlib.util.module_from_spec(spec); spec.loader.exec_module(inst)
cells = {}; note = collections.Counter()
def cur(x, y, z):
    V, (X0, Z0) = L.read_box(x, z, x, z); return io.REG.keys[V[y+64, z-Z0, x-X0]]
def put(x, y, z, new, why, want=None):
    c = cur(x, y, z)
    if c == new: return
    if want and not want(c): note['건너뜀 '+why] += 1; return
    cells[(x, y, z)] = dict(x=x, y=y, z=z, 전=c, 후=new, 왜=why); note[why] += 1
solid = lambda c: c.split('[')[0] not in ('minecraft:air', 'minecraft:cave_air', 'minecraft:water')
isair = lambda c: c.split('[')[0] in ('minecraft:air', 'minecraft:cave_air')
# 1 영묘 계단 끝 벽
for z in (2721, 2722, 2723):
    for y in range(59, 63): put(2145, y, z, 'minecraft:cave_air', '1 영묘 계단 끝 벽 걷기', solid)
# 5 묻힌 랜턴 → 흙, 굴 천장 밑 매단 랜턴
put(2140, 69, 2722, 'minecraft:dirt', '5 묻힌 랜턴 걷기'); put(2141, 70, 2722, 'minecraft:dirt', '5 묻힌 랜턴 걷기')
put(2140, 67, 2722, 'minecraft:lantern[hanging=true,waterlogged=false]', '5 계단굴 매단 랜턴', isair)
put(2146, 62, 2722, 'minecraft:lantern[hanging=true,waterlogged=false]', '5 지하 통로 매단 랜턴', isair)
# 2 그루터기 판자 다리 (나선길 끝 y104 판자 x1850-1851 z2356 → 전망대 y105 z2340)
for x in (1850, 1851):
    for z in range(2341, 2356): put(x, 104, z, 'minecraft:spruce_planks', '2 그루터기 판자 다리', isair)
    put(x, 105, 2341, 'minecraft:spruce_slab[type=bottom,waterlogged=false]', '2 그루터기 다리 끝 반블록', isair)
# 4 chain → iron_chain (설계도 칸)
R = json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']
for rec in R:
    key = rec['자리'].rsplit('_', 1)[0] if rec['자리'][-1].isdigit() else rec['자리']
    if key == 'cen_giant_bones': continue
    try: cs = inst.design(key, rec['돌림'])
    except Exception as e: note['설계 못 읽음 '+key] += 1; continue
    foot = rec['발Y']
    for (dx, dy, dz, n, v) in cs:
        if n != 'chain': continue
        k = io.REG.keys[v].replace('minecraft:chain', 'minecraft:iron_chain')
        put(rec['x']+dx, foot+dy, rec['z']+dz, k, '4 사슬 iron_chain', lambda c: isair(c) or c.startswith('minecraft:chain'))
# 7·14 막힌 빈칸 메움(공기 무리가 120칸 안에서 닫히면 둘레 벽 재질로)
def seal(x, y, z, why):
    V, (X0, Z0) = L.read_box(x-12, z-12, x+12, z+12)
    T = scan151.tables(); a = T['air'][V] | T['plant'][V]
    lab, n = ndi.label(a); c = lab[y+64, z-Z0, x-X0]
    if c == 0: note['빈칸 아님 '+why] += 1; return
    m = lab == c
    if m.sum() > 120 or m[:, 0].any() or m[:, -1].any() or m[:, :, 0].any() or m[:, :, -1].any(): note['열린 공간 '+why] += 1; return
    ring = ndi.binary_dilation(m) & ~m; u, k = np.unique(V[ring], return_counts=True)
    ok = [(kk, uu) for uu, kk in zip(u, k) if not T['air'][uu] and not T['plant'][uu] and not T['fluid'][uu]]
    mat = io.REG.keys[max(ok)[1]] if ok else 'minecraft:stone'
    for a_, b_, c_ in zip(*np.nonzero(m)): put(int(X0+c_), int(a_-64), int(Z0+b_), mat, why)
seal(2413, 72, 2557, '7 성문 탑 막힌 방 메움'); seal(1446, 91, 2634, '14 거상 손 속 빈칸 메움')
# 10 기계1 걸린 모래 → 사암
V, (X0, Z0) = L.read_box(4730, 3134, 4750, 3152); T = scan151.tables(); nm = io.REG.names
for y in range(55, 75):
    for z in range(3134, 3153):
        for x in range(4730, 4751):
            b = V[y+64, z-Z0, x-X0]; d = V[y+63, z-Z0, x-X0]
            if nm[b] in ('sand', 'red_sand', 'gravel') and (T['air'][d] or T['fluid'][d] or T['plant'][d]):
                put(x, y, z, {'sand': 'minecraft:sandstone', 'red_sand': 'minecraft:red_sandstone'}.get(nm[b], 'minecraft:stone'), '10 걸린 모래 굳힘')
# 11 샘 기둥 다리: 상자 위 물 칸 양옆으로 이끼 돌벽돌
for (cx, cz) in ((2498, 1410), (2906, 1274), (2505, 1873)):
    V, (X0, Z0) = L.read_box(cx-3, cz-3, cx+3, cz+3); T = scan151.tables(); nm = io.REG.names
    col = [nm[V[y+64, cz-Z0, cx-X0]] for y in range(40, 140)]
    ys = [40+i for i, n in enumerate(col) if n == 'mossy_stone_bricks']; chest = [40+i for i, n in enumerate(col) if n == 'chest']
    if not ys or not chest: note['샘 기둥 못 찾음'] += 1; continue
    bot = min(y for y in ys if y > chest[0]);
    for (dx, dz) in ((0, -1), (0, 1)):
        for y in range(chest[0], bot):
            n_ = nm[V[y+64, cz+dz-Z0, cx+dx-X0]]
            if n_ in ('water', 'air'): put(cx+dx, y, cz+dz, 'minecraft:mossy_stone_bricks', '11 샘 기둥 다리')
# 12·뼈3 상자 안 뜬 잎
E1 = json.load(open(WS/'QA/15-1/전체_전_E1.json', encoding='utf8'))
AREAS = [(2498, 1410, 60), (2906, 1274, 60), (2505, 1873, 60)]
box = lambda e: any(abs(e['x']-a) <= r and abs(e['z']-b) <= r for a, b, r in AREAS) or (2640 <= e['x'] <= 2840 and 1840 <= e['z'] <= 2330)
sel = [e for e in E1 if box(e) and e['종류'] in ('잎만', '나무(줄기 포함)', '풀·꽃만') and e['n'] <= 300]
by = collections.defaultdict(list)
for e in sel: by[(e['x'] >> 6, e['z'] >> 6)].append(e)
for (bx, bz), es in by.items():
    x0 = bx*64-16; z0 = bz*64-16; V, B, h = scan151.load(str(L.AR), x0, z0, 96); T = scan151.tables(); air = T['air'][V]; plant = T['plant'][V]
    lab, n = ndi.label(~air & ~plant, np.ones((3, 3, 3))); edge = np.zeros(n+1, bool)
    for s in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1], lab[0]): edge[np.unique(s)] = True
    seen = set()
    for e in es:
        c = lab[e['y']+64, e['z']-z0, e['x']-x0]
        if c == 0 or edge[c] or c in seen: continue
        seen.add(c); m = lab == c
        if m.sum() > 300: continue
        if not all(T['leaf'][V[m]] | T['tree'][V[m]]): continue
        up = np.zeros_like(m); up[1:] = m[:-1]; m |= up & plant
        for a_, b_, c_ in zip(*np.nonzero(m)):
            k = (int(x0+c_), int(a_-64), int(z0+b_)); cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=io.REG.keys[V[a_, b_, c_]], 후='minecraft:air', 왜='12 샘·뼈 둘레 뜬 잎'); note['12 샘·뼈 둘레 뜬 잎'] += 1
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-1/고침_가운데들.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(note))
