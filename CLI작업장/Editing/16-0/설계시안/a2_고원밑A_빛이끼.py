"""16-0 고원 밑 A 흙 탑 군락에 빛 이끼를 조금 더함(체크리스트 9-2 '벽에 빛 이끼를 조금', 12/11).
python -I -X utf8 a2_고원밑A_빛이끼.py
 - 원래 칸 목록을 고원밑A_칸_이끼전.json 으로 한 번만 복사(있으면 덮지 않음)하고, 그것을 읽어 고원밑A_칸.json 을 새로 씀
 - 파낸 공기 칸(방·들머리·굴) 중 옆·천장이 막힌 칸에, 씨앗 몇 개에서 1–2칸 번진 작은 무리로 빛 이끼(바닥 면은 붙이지 않음)
 - 세계 쓰기 0. 칸 수·무리 수는 고원밑A_이끼수치.json"""
import json, random, shutil, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
io, L = w.io, w.L
src = HERE/'고원밑A_칸_이끼전.json'
if not src.exists(): shutil.copy2(HERE/'고원밑A_칸.json', src)
cells = json.load(open(src, encoding='utf8'))['칸']
PLAN = {(c['x'], c['y'], c['z']): c for c in cells}
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
V, (X0, Z0) = L.read_box(min(xs)-1, min(zs)-1, max(xs)+1, max(zs)+1)
NOTSOLID = ('air', 'cave_air', 'water', 'lava', 'vine', 'hanging_roots', 'glow_lichen', 'short_grass', 'tall_grass', 'fern')
def solid(x, y, z):
    c = PLAN.get((x, y, z))
    nm = c['후'].split('[')[0].replace('minecraft:', '') if c else io.REG.names[int(V[y+64, z-Z0, x-X0])]
    return not any(nm == s or nm.endswith(s) for s in NOTSOLID) and 'leaves' not in nm and 'chest' not in nm
def fluid(x, y, z):
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        q = (x+dx, y+dy, z+dz)
        c = PLAN.get(q); nm = c['후'] if c else io.REG.names[int(V[q[1]+64, q[2]-Z0, q[0]-X0])]
        if 'water' in nm or 'lava' in nm: return True
    return False
FACES = dict(north=(0, 0, -1), south=(0, 0, 1), east=(1, 0, 0), west=(-1, 0, 0), up=(0, 1, 0))
cand = {}
for c in cells:
    if c['후'] != 'minecraft:air' or not c['왜'].startswith('파냄'): continue
    x, y, z = c['x'], c['y'], c['z']
    f = [k for k, (dx, dy, dz) in FACES.items() if solid(x+dx, y+dy, z+dz)]
    if f and not fluid(x, y, z): cand[(x, y, z)] = f
rr = random.Random(1211)
keys = sorted(cand)
seeds = rr.sample(keys, max(1, len(keys)//60))
pick = set()
for s in seeds:
    pick.add(s)
    for k in keys:
        if k not in pick and max(abs(k[0]-s[0]), abs(k[1]-s[1]), abs(k[2]-s[2])) <= 2 and rr.random() < 0.35: pick.add(k)
n = 0
for k in sorted(pick):
    f = cand[k]
    on = set(rr.sample(f, min(len(f), 1 + (len(f) > 2 and rr.random() < 0.3))))
    props = dict(down='false', east='false', north='false', south='false', up='false', waterlogged='false', west='false')
    for q in on: props[q] = 'true'
    PLAN[k]['후'] = 'minecraft:glow_lichen['+','.join(f'{a}={b}' for a, b in sorted(props.items()))+']'
    PLAN[k]['왜'] = '빛 이끼'; n += 1
json.dump(dict(칸=list(PLAN.values())), open(HERE/'고원밑A_칸.json', 'w', encoding='utf8'), ensure_ascii=False)
st = dict(후보=len(cand), 씨앗=len(seeds), 빛이끼=n, 파낸칸=sum(1 for c in cells if c['왜'].startswith('파냄')))
json.dump(st, open(HERE/'고원밑A_이끼수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(st, ensure_ascii=False))
