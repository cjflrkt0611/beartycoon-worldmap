"""15-2 독립검토 12: 바꾼 길 칸 바로 위 칸(발 높이) 옆에 용암·물이 닿는 곳(읽기만, 정본·백업 둘 다)."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
FX = json.load(open(WS/'Editing/15-2/고침_흙길.json', encoding='utf8'))['칸']
by = collections.defaultdict(list)
for c in FX:
    if c['후'].split('[')[0] in ('minecraft:dirt_path', 'minecraft:sand', 'minecraft:mud_brick_slab', 'minecraft:snow_block', 'minecraft:snow'): by[(c['x']//512, c['z']//512)].append(c)
R = collections.Counter(); S = collections.defaultdict(list)
for (rx, rz), cs in sorted(by.items()):
    xs = [c['x'] for c in cs]; zs = [c['z'] for c in cs]
    V, (X0, Z0) = L.read_box(min(xs)-1, min(zs)-1, max(xs)+1, max(zs)+1); nm = io.REG.names
    for c in cs:
        x, y, z = c['x']-X0, c['y']+65, c['z']-Z0
        if nm[V[y, z, x]] not in ('air', 'cave_air'): continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = nm[V[y, z+dz, x+dx]]
            if n in ('lava', 'water'):
                k = io.REG.keys[V[y, z+dz, x+dx]]; R[n] += 1
                if len(S[n]) < 40: S[n].append((c['x'], c['y']+1, c['z'], k)); break
json.dump(dict(통계=dict(R), 표본=dict(S)), open(Path(__file__).with_name('d12_길옆용암물.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(dict(R)); [print(k, v[:8]) for k, v in S.items()]
