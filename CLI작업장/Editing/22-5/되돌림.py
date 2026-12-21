"""22-5 작은 손질 목록: 케른(길 칸·둘레 1칸 빼고), 종 틀 들보, 엘프 집 덩굴·이끼(받침 있는 것만). 버섯·오아시스 사탕수수는 받침 규칙에 안 맞아 뺌.
python -I -X utf8 되돌림.py → QA/22-5/되돌림.json"""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[1]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io, scan151
D = json.load(open(HERE/'빠진칸.json', encoding='utf8')); K = io.REG.keys
def nm(s): return s.split('[')[0].split(':')[-1]
cache = {}
def world(x, y, z):
    key = (x >> 4, z >> 4)
    if key not in cache: cache[key] = L.read_box(x & ~15, z & ~15, (x & ~15) + 15, (z & ~15) + 15)
    V, (ox, oz) = cache[key]; return K[V[y + 64, z - oz, x - ox]]
SOLIDX = ('air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'snow', 'vine', 'cave_vines', 'cave_vines_plant', 'red_mushroom', 'brown_mushroom', 'moss_carpet', 'pink_petals', 'sugar_cane', 'dead_bush')
fix = {}
def final(x, y, z): return fix.get((x, y, z)) or world(x, y, z)
def solid(s): return nm(s) not in SOLIDX and not nm(s).endswith(('_carpet', '_slab', 'torch', 'lantern', 'chain', '_button', 'pressure_plate', '_sign', '_banner', 'flower_pot', '_fence', '_wall', 'bars', 'pane', 'ladder', 'trapdoor', '_door'))
why = collections.Counter()
# 1 케른: 빈 칸만, 길 둘레 1칸 빼고, 받침 있게 아래부터
pathcol = set()
for x in range(2280, 2311):
    for z in range(2890, 2941):
        for y in range(-14, 2):
            if nm(world(x, y, z)) == 'dirt_path': pathcol.add((x, z))
near = {(x + a, z + b) for x, z in pathcol for a in (-1, 0, 1) for b in (-1, 0, 1)}
cand = sorted([e for e in D['40']['다른칸'] if nm(e['지금']) in ('air', 'cave_air')], key=lambda e: e['y'])
for _ in range(3):
    for e in cand:
        k = (e['x'], e['y'], e['z'])
        if k in fix: continue
        if (e['x'], e['z']) in near: why['케른 길 둘레 뺌'] += 0; continue
        if solid(final(e['x'], e['y'] - 1, e['z'])): fix[k] = e['설계']
why['케른 되돌림'] = sum(1 for k in fix); why['케른 길 둘레라 뺌'] = sum(1 for e in cand if (e['x'], e['z']) in near)
why['케른 받침 없어 뺌'] = len(cand) - why['케른 되돌림'] - why['케른 길 둘레라 뺌']
# 2 종 틀: 들보 4칸, 축은 옆 들보에서
for e in D['88']['다른칸']:
    x, y, z = e['x'], e['y'], e['z']; st = e['설계']
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 0), (-3, 0), (0, 3), (0, -3)):
        w = world(x + a, y, z + b)
        if nm(w) == nm(st): st = w; break
    fix[(x, y, z)] = st; why['종 틀 들보'] += 1
# 3 엘프 집
for i in ('30', '31', '32', '33', '34', '37', '44'):
    es = D[i]['다른칸']
    for e in sorted(es, key=lambda e: (nm(e['설계']) not in ('moss_block', 'dark_oak_wood'), -e['y'])):
        x, y, z = e['x'], e['y'], e['z']; n = nm(e['설계'])
        if nm(e['지금']) not in ('air', 'cave_air'): why[f'{n} 자리 막힘'] += 1; continue
        if n in ('red_mushroom', 'brown_mushroom'): why['버섯 뺌(밝아서 다시 떨어짐)'] += 1; continue
        if n in ('cave_vines', 'cave_vines_plant'):
            up = final(x, y + 1, z)
            if solid(up) or nm(up) == 'cave_vines_plant': fix[(x, y, z)] = e['설계']; why['열매 덩굴'] += 1
            else: why['덩굴 받침 없어 뺌'] += 1
            continue
        if n in ('moss_carpet', 'pink_petals'):
            if solid(final(x, y - 1, z)): fix[(x, y, z)] = e['설계']; why[n] += 1
            else: why[n + ' 받침 없어 뺌'] += 1
            continue
        fix[(x, y, z)] = e['설계']; why[n] += 1
# 덩굴 끝 정리: 아래가 덩굴인 cave_vines 는 cave_vines_plant 로(이어진 줄기)
for (x, y, z), s in list(fix.items()):
    if nm(s) == 'cave_vines' and nm(fix.get((x, y - 1, z), '')) in ('cave_vines', 'cave_vines_plant'):
        fix[(x, y, z)] = s.replace('cave_vines[', 'cave_vines_plant[').replace(',age=' , ',_a=').split(',_a=')[0] + (']' if 'age=' in s else '')
out = [dict(x=x, y=y, z=z, 전=world(x, y, z), 후=s) for (x, y, z), s in sorted(fix.items())]
for e in out:
    if nm(e['후']) == 'cave_vines_plant' and 'age=' in e['후']: e['후'] = e['후'].replace(',age=25', '').replace('age=25,', '')
(WS/'QA/22-5').mkdir(parents=True, exist_ok=True)
json.dump(out, open(WS/'QA/22-5/되돌림.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), dict(why)); print(collections.Counter(nm(e['후']) for e in out)); print([e['후'] for e in out if 'vines' in e['후']][:4])
