"""22-5 독립 검토 3: 종 틀 단면, 뺀 버섯·사탕수수 자리(읽기만)."""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
K = io.REG.keys
D = json.load(open(WS/'Editing/22-5/빠진칸.json', encoding='utf8'))
cache = {}
def W(x, y, z):
    key = (x >> 4, z >> 4)
    if key not in cache: cache[key] = L.read_box(x & ~15, z & ~15, (x & ~15)+15, (z & ~15)+15)
    V, (ox, oz) = cache[key]; return K[V[y+64, z-oz, x-ox]]
def nm(s): return s.split('[')[0].split(':')[-1]
def ab(s):
    n = nm(s); a = s.split('axis=')[1][0] if 'axis=' in s else ''
    return {'air': '.', 'stripped_spruce_log': 'L'+a, 'bell': 'B', 'white_wool': 'w', 'snow': 's'}.get(n, n[:4])
print('== 종 틀 단면 (행 z, 열 x 4472..4482)')
for y in range(150, 139, -1):
    print('y', y)
    for z in range(1944, 1953):
        print(' ', z, ' '.join(f'{ab(W(x, y, z)):>5}' for x in range(4472, 4483)))
print('종 틀 설계 칸', [(e['x'], e['y'], e['z'], e['설계']) for e in D['88']['다른칸']])
LIGHT = ('torch', 'lantern', 'glowstone', 'shroomlight', 'sea_lantern', 'campfire', 'froglight', 'candle', 'jack_o_lantern', 'lamp', 'glow_berries', 'end_rod', 'fire')
def sky(x, y, z):
    for yy in range(y+1, 320):
        n = nm(W(x, yy, z))
        if n not in ('air', 'cave_air', 'snow', 'short_grass', 'vine') and not n.endswith(('_carpet',)): return yy, n
    return None
print('== 버섯')
for i in ('30', '31', '32', '33', '37', '44'):
    for e in D[i]['다른칸']:
        if 'mushroom' not in e['설계']: continue
        x, y, z = e['x'], e['y'], e['z']
        lights = [(a, b, c, nm(W(x+a, y+b, z+c))) for a in range(-6, 7) for b in range(-3, 4) for c in range(-6, 7)
                  if any(t in nm(W(x+a, y+b, z+c)) for t in LIGHT) or 'berries=true' in W(x+a, y+b, z+c)]
        print(i, (x, y, z), nm(e['설계']), '지금', nm(W(x, y, z)), '아래', nm(W(x, y-1, z)), '하늘막음', sky(x, y, z), '빛 6칸 안', len(lights), lights[:3])
print('== 사탕수수')
cols = collections.defaultdict(list)
for e in D['43']['다른칸']:
    if nm(e['설계']) == 'sugar_cane': cols[(e['x'], e['z'])].append(e['y'])
res = collections.Counter()
for (x, z), ys in sorted(cols.items()):
    y0 = min(ys); base = W(x, y0-1, z)
    water = [nm(W(x+a, y0-1, z+b)) for a, b in ((1,0),(-1,0),(0,1),(0,-1))]
    hw = any(w == 'water' or 'waterlogged=true' in W(x+a, y0-1, z+b) for w, (a, b) in zip(water, ((1,0),(-1,0),(0,1),(0,-1))))
    k = (nm(base), hw); res[k] += 1
    if len(res) < 40 and res[k] <= 2: print((x, y0, z), sorted(ys), '받침', nm(base), '옆물', hw, water, '지금', nm(W(x, y0, z)))
print('사탕수수 열', len(cols), res)
