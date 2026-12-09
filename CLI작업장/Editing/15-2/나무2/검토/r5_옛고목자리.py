"""독립 검토 5: 09-2 때 고목 원목이었는데 지금 공기인 칸 무리(2,483칸)와 B가 그 자리에 놓는 나무. 세계 쓰기 0.
python -I -X utf8 r5_옛고목자리.py"""
import os, json, collections, importlib.util, glob
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
V0, (OX, OZ) = L.read_box(790, 2640, 1309, 3119); N = io.REG.names; K = S.luts()
E = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\09-2\elder_wood.npy').astype(np.int64)
x, y, z = E[:, 0] - OX, E[:, 1] + 64, E[:, 2] - OZ
air = K['A'][V0[y, z, x]]
M = np.zeros(V0.shape, bool); M[y[air], z[air], x[air]] = True
lab, n = nd.label(M, structure=np.ones((3, 3, 3)))
out = []
Hg = S.ground(V0, K)
for i, s in enumerate(nd.find_objects(lab), 1):
    m = lab[s] == i; c = int(m.sum())
    ys, zs, xs = np.nonzero(m); ys += s[0].start; zs += s[1].start; xs += s[2].start
    gnd = Hg[zs, xs]
    out.append(dict(칸=c, x=(int(xs.min() + OX), int(xs.max() + OX)), z=(int(zs.min() + OZ), int(zs.max() + OZ)), y=(int(ys.min() - 64), int(ys.max() - 64)),
                    땅높이중앙=int(np.median(gnd)) - 64, 위하늘트임=int((~(~K['A'][V0][:, zs, xs] & (np.arange(384)[:, None] > ys)).any(0)).sum())))
out.sort(key=lambda d: -d['칸'])
B = []
for f in sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))): B += json.load(open(f, encoding='utf8'))['칸']
bc = collections.Counter()
for c in B:
    xx, zz = c['x'] - OX, c['z'] - OZ
    if M[c['y'] + 64, zz, xx]: bc[(int(lab[c['y'] + 64, zz, xx]), c['왜'].split(' (')[0] + ' (' + c['왜'].split('(')[-1])] += 1
res = dict(무리수=n, 큰무리=out[:12], B가채운무리=[(k[0], k[1], v, out_ := None) for k, v in bc.items()])
# 무리 번호 → 정보
lab_info = {}
for i, s in enumerate(nd.find_objects(lab), 1):
    m = lab[s] == i; ys, zs, xs = np.nonzero(m)
    lab_info[i] = dict(칸=int(m.sum()), x=(int(xs.min() + s[2].start + OX), int(xs.max() + s[2].start + OX)), z=(int(zs.min() + s[1].start + OZ), int(zs.max() + s[1].start + OZ)), y=(int(ys.min() + s[0].start - 64), int(ys.max() + s[0].start - 64)))
res['B가채운무리'] = [dict(무리=lab_info[k[0]], 나무=k[1], 칸=v) for k, v in bc.items()]
json.dump(res, open(os.path.join(OUT, 'r5_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:5000])
