"""독립 검토 8: B 새 나무 밑동↔길(15-0·14-2 길칸 + 흙길 지면) 거리, 밑동↔물 거리, 길 위(높이 무관) 새 칸 수. 세계 쓰기 0.
python -I -X utf8 r8_길물거리.py"""
import os, json, re, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
B = []
for f in sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))): B += json.load(open(f, encoding='utf8'))['칸']
V0, (OX, OZ) = L.read_box(790, 2640, 1309, 3119); HY, HZ, HX = V0.shape; K = S.luts(); N = io.REG.names
Hg = S.ground(V0, K)
ROAD = S.road_box(OX, OZ, HZ, HX)
pid = [i for i, n in enumerate(N) if n == 'dirt_path']
ROAD |= np.isin(np.take_along_axis(V0, Hg[None], 0)[0], pid)
top = np.take_along_axis(V0, (Hg + 1)[None].clip(0, HY - 1), 0)[0]; gt = np.take_along_axis(V0, Hg[None], 0)[0]
WAT = K['WAT'][top] | K['WAT'][gt]
dR = nd.distance_transform_edt(~ROAD); dW = nd.distance_transform_edt(~WAT)
rx = re.compile(r'심음 (t\d+) [0-9]+° \((-?\d+),(-?\d+)\)')
pts = {}
for c in B:
    m = rx.match(c['왜'])
    if m: pts[(m.group(1), int(m.group(2)), int(m.group(3)))] = 1
d = [(float(dR[z - OZ, x - OX]), float(dW[z - OZ, x - OX]), t, x, z) for (t, x, z) in pts]
res = dict(그루=len(d), 밑동길거리_최소=min(q[0] for q in d), 밑동길_4칸안=sum(1 for q in d if q[0] < 4), 밑동물거리_최소=min(q[1] for q in d),
           밑동물_4칸안=sum(1 for q in d if q[1] < 4), 가까운길예=sorted(d)[:3])
on = collections.Counter()
for c in B:
    x, z = c['x'] - OX, c['z'] - OZ
    if ROAD[z, x] and not c['후'].endswith(':air'):
        on['길위_새칸(높이무관)'] += 1
        if c['y'] + 64 <= Hg[z, x] + 6: on['길위_땅+6칸안'] += 1
        else: on['길위_땅+7칸위'] += 1
res.update(on)
res['길칸_수(상자안)'] = int(ROAD.sum())
json.dump(res, open(os.path.join(OUT, 'r8_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
