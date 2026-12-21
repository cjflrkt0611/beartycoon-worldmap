"""22-6 물 넘침: 분수 물줄기가 닿는 돌 턱(y89)을 물웅덩이로, 턱 위로 번진 물(y90, level 1–7)은 걷음. 길가 우물 두 곳은 바닥 돌 되돌리고 샌 물은 둘레 땅으로 메움.
python -I -X utf8 물고침.py → QA/22-6/물고침.json"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io, scan151
K = io.REG.keys; F = []
LEAK = {(e['x'], e['y'], e['z']) for i in (17, 19) for e in json.load(open(Path(__file__).parent/f'물_{i}.json', encoding='utf8'))['넘침']}
x0, x1, z0, z1 = 3083, 3151, 3185, 3253
V, (ox, oz) = L.read_box(x0, z0, x1, z1); T = scan151.tables()
def s(x, y, z): return K[V[y + 64, z - oz, x - ox]]
for x in range(x0, x1 + 1):
    for z in range(z0, z1 + 1):
        y = 90; w = s(x, y, z); b = s(x, y - 1, z)
        if not w.startswith('minecraft:water[') or 'level=0' in w or b.startswith('minecraft:water') or T['air'][V[y + 63, z - oz, x - ox]]: continue
        if 'level=8' in w: F.append(dict(x=x, y=89, z=z, 전=b, 후='minecraft:water[level=0]'))     # 물줄기 닿는 턱 → 웅덩이
        else: F.append(dict(x=x, y=90, z=z, 전=w, 후='minecraft:air'))                              # 턱 위로 번진 물
for (fx, fy, fz) in ((3533, 87, 3086), (3228, 121, 3231)):
    R = 40; V2, (o2x, o2z) = L.read_box(fx - R, fz - R, fx + R, fz + R)
    def s2(x, y, z): return K[V2[y + 64, z - o2z, x - o2x]]
    F.append(dict(x=fx, y=fy, z=fz, 전=s2(fx, fy, fz), 후='minecraft:stone_bricks'))
    def sheet(x, y, z):   # 둘레 8칸 중 물 원천이 5칸 이상이면 원래 있던 물(지하 호수 등)
        return sum('water[level=0' in s2(x + a, y, z + b_) for a in (-1, 0, 1) for b_ in (-1, 0, 1) if a or b_) >= 5
    seen = {(fx, fy, fz)}; q = [(fx, fy - 1, fz)]; n = 0
    while q:
        x, y, z = q.pop()
        if (x, y, z) in seen or abs(x - fx) >= R or abs(z - fz) >= R or y < -63: continue
        seen.add((x, y, z)); w = s2(x, y, z)
        if not w.startswith('minecraft:water') or ('level=0' in w and sheet(x, y, z)): continue
        F.append(dict(x=x, y=y, z=z, 전=w, 후='minecraft:air')); n += 1   # 물은 빈 칸에만 흘러듦 → 원래 공기
        for a, b_, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)): q.append((x + a, y + b_, z + c))
    print('우물', fx, fz, '샌 물', n)
(WS/'QA/22-6').mkdir(parents=True, exist_ok=True)
json.dump(F, open(WS/'QA/22-6/물고침.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(F), collections.Counter((e['전'].split('[')[0][10:], e['후'].split('[')[0][10:]) for e in F))
