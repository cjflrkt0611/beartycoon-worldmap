"""재검토 19: B 새 칸 위 1–3칸(대각 포함)에 있는 고목 덩어리 칸이 무슨 블록인지. 세계 쓰기 0."""
import os, json, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
B = []
for f in sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))): B += json.load(open(f, encoding='utf8'))['칸']
V0, (OX, OZ) = L.read_box(790, 2640, 1309, 3119); K = S.luts(); N = io.REG.names
E = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\09-2\elder_wood.npy').astype(np.int64)
VI = np.array([n in ('vine', 'cocoa', 'glow_lichen', 'moss_carpet') for n in N])
lab, n = nd.label(K['LOG'][V0] | K['LF'][V0] | VI[V0], structure=np.ones((3, 3, 3)))
el = np.unique(lab[E[:, 1] + 64, E[:, 2] - OZ, E[:, 0] - OX]); ELD = np.isin(lab, el[el > 0]); del lab
cnt = collections.Counter(); ex = []
for c in B:
    if c['후'].endswith(':air'): continue
    x, y, z = c['x'] - OX, c['y'] + 64, c['z'] - OZ
    for dy in (1, 2, 3):
        sub = ELD[y + dy, z - 1:z + 2, x - 1:x + 2]
        if sub.any():
            vv = V0[y + dy, z - 1:z + 2, x - 1:x + 2][sub]
            for q in vv: cnt[N[q]] += 1
            if len(ex) < 5: ex.append((c['x'], c['y'], c['z'], c['후'].split('[')[0], dy, sorted({N[q] for q in vv})))
print(json.dumps(dict(종류=dict(cnt), 예=ex), ensure_ascii=False))
json.dump(dict(종류=dict(cnt), 예=ex), open(os.path.join(OUT, 'r19_결과.json'), 'w', encoding='utf8'), ensure_ascii=False)
