"""15-2 엘프 가지 정본 검토 3 (읽기만): k2 에서 새로 생긴 '원목 없는 잎 덩어리'(땅·벽에는 기댐)·뜬 땅·묻힌 나무 칸을 자세히.
- 덩어리마다: 영구 잎 여부, 무엇에 기댔나(밑 땅/옆 벽), 지면 위 높이, 전에는 그 자리가 무엇이었나, 둘레 6칸 안 원목.
- 새로 묻힌 나무 칸 중 겉으로 드러난(옆·위가 공기·풀) 칸 수."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프가지_전/region'
src = open(HERE/'k2_타일검사.py', encoding='utf8').read()
exec(src.split("R = collections.Counter()")[0])
CE = json.load(open(HERE/'k2_칸.json', encoding='utf8'))
out = {}
# 1) 원목 없는 새 덩어리
grp = collections.defaultdict(list)
for c in CE.get('nolog', []): grp[c['무리']].append(c)
seen = set(); rows = []
for g, cs in grp.items():
    key = tuple(sorted((c['x'], c['y'], c['z']) for c in cs))
    if key in seen: continue
    seen.add(key)
    xs = [c['x'] for c in cs]; zs_ = [c['z'] for c in cs]; ys = [c['y'] for c in cs]
    x0, x1, z0, z1 = min(xs)-3, max(xs)+3, min(zs_)-3, max(zs_)+3
    Vb, (X0, Z0) = L.read_box(x0, z0, x1, z1); Va, _ = L.read_box(x0, z0, x1, z1, base=BK); lu = luts(); nm = io.REG.names
    pers = sum('persistent=true' in c['지금'] for c in cs)
    onground = 0; onwall = 0; hang = 0
    for c in cs:
        x, y, z = c['x']-X0, c['y']+64, c['z']-Z0
        if lu['sup'][Vb[y-1, z, x]]: onground += 1
        if any(lu['sup'][Vb[y, z+a, x+b]] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): onwall += 1
        if lu['sup'][Vb[y+1, z, x]]: hang += 1
    nat = lu['nat'][Vb]; top = 383-np.argmax(nat[::-1], 0)-64
    hgt = [c['y']-int(top[c['z']-Z0, c['x']-X0]) for c in cs]
    before = collections.Counter(nm[Va[c['y']+64, c['z']-Z0, c['x']-X0]] for c in cs)
    logs_near = int(lu['log'][Vb[min(ys)+64-6:max(ys)+64+7]].sum())
    logs_near0 = int(lu['log'][Va[min(ys)+64-6:max(ys)+64+7]].sum())
    rows.append(dict(중심=[int(np.mean(xs)), int(np.mean(ys)), int(np.mean(zs_))], 칸=len(cs), 영구잎=pers, 밑이땅=onground, 옆이벽=onwall, 천장=hang,
                     지면위높이=[min(hgt), max(hgt)], 전에그자리=dict(before), 둘레원목_후=logs_near, 둘레원목_전=logs_near0))
rows.sort(key=lambda r: -r['칸']); out['원목없는새덩어리'] = rows
# 2) 뜬 땅 새 칸
out['뜬땅'] = [c for c in CE.get('fland', [])][:80]
fl = CE.get('fland', [])
if fl:
    Vb, (X0, Z0) = L.read_box(1245, 2576, 1265, 2596); Va, _ = L.read_box(1245, 2576, 1265, 2596, base=BK); nm = io.REG.names
    diff = [(int(x+X0), int(y-64), int(z+Z0), nm[Va[y, z, x]], nm[Vb[y, z, x]]) for y, z, x in zip(*np.nonzero(Va != Vb))]
    out['뜬땅_둘레바뀐칸'] = diff[:60]; out['뜬땅_둘레바뀐칸수'] = len(diff)
print(json.dumps(out, ensure_ascii=False, indent=1)[:9000])
json.dump(out, open(HERE/'k3_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
