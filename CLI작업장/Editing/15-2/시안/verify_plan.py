"""목록의 '전'이 지금 정본과 같은지 칸마다 대조(읽기만): python -I -X utf8 verify_plan.py <plan.json>"""
import sys, json, collections, time
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
P = json.load(open(sys.argv[1], encoding='utf8'))['칸']
by = collections.defaultdict(list)
for c in P: by[(c['x']//256, c['z']//256)].append(c)
bad = []; n = 0
for (bx, bz), cs in by.items():
    xs = [c['x'] for c in cs]; zs = [c['z'] for c in cs]
    V, (X0, Z0) = L.read_box(min(xs), min(zs), max(xs), max(zs))
    for c in cs:
        k = io.REG.keys[V[c['y']+64, c['z']-Z0, c['x']-X0]]; n += 1
        if k != c['전']: bad.append((c['x'], c['y'], c['z'], c['전'], k))
print(time.strftime('%H:%M'), '대조', n, '다름', len(bad), bad[:8])
