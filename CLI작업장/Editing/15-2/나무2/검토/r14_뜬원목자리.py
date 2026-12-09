"""독립 검토 14: 새로 뜬 원목 전수 자리(A·B·C 얹은 뒤). 창 목록을 인자로(wx,wz ...) 주지 않으면 r1 순서상 뜬 원목이 늘어난 창 후보 전부.
세계 쓰기 0.  python -I -X utf8 r14_뜬원목자리.py"""
import os, sys, json, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
def load(fs):
    out = []
    for f in fs: out += json.load(open(f, encoding='utf8'))['칸']
    return out
LS = [('A', load([os.path.join(H, 'plan_엘프가는나무빼기.json')])), ('B', load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))),
      ('C', load([os.path.join(H, 'plan_황혼가문비.json')]))]
arr = {}
for nm, cs in LS:
    arr[nm] = (np.array([c['x'] for c in cs]), np.array([c['y'] for c in cs]), np.array([c['z'] for c in cs]), np.array([S.pkey(c['후']) for c in cs]), [c['왜'] for c in cs])
wins = set()
for nm in ('B', 'C'):
    x, y, z, _, _ = arr[nm]; wins |= set(zip((x // 256).tolist(), (z // 256).tolist()))
MG = 32; out = []
for wx, wz in sorted(wins):
    V0, (OX, OZ) = L.read_box(wx * 256 - MG, wz * 256 - MG, wx * 256 + 255 + MG, wz * 256 + 255 + MG); HY, HZ, HX = V0.shape
    V1 = V0.copy(); who = {}
    for nm in ('A', 'B', 'C'):
        x, y, z, a, w = arr[nm]; ok = (x >= OX) & (x < OX + HX) & (z >= OZ) & (z < OZ + HZ)
        V1[y[ok] + 64, z[ok] - OZ, x[ok] - OX] = a[ok]
        for i in np.nonzero(ok)[0]: who[(int(x[i]), int(y[i]), int(z[i]))] = (nm, w[i][:40])
    K = S.luts(); N = io.REG.names
    def fl(VV):
        LG = K['LOG'][VV]; lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
        touch = nd.binary_dilation(K['G'][VV], structure=np.ones((3, 3, 3)))
        hk = np.zeros(n + 1, bool); hk[np.unique(lab[touch & LG])] = True; hk[0] = True
        return LG & ~hk[lab]
    core = np.zeros((HZ, HX), bool); core[MG:MG + 256, MG:MG + 256] = True
    nf = fl(V1) & ~fl(V0) & core[None]
    if not nf.any(): continue
    lab, n = nd.label(nf, structure=np.ones((3, 3, 3)))
    for s in nd.find_objects(lab):
        ys, zs, xs = np.nonzero(nf[s]); y, z, x = ys[0] + s[0].start, zs[0] + s[1].start, xs[0] + s[2].start
        X, Y, Z = int(x + OX), int(y - 64), int(z + OZ)
        w = who.get((X, Y, Z))
        if w is None:   # 원목 자체는 그대로, 둘레가 바뀜 → 3칸 안 바뀐 칸의 목록
            near = [who[k] for k in who if abs(k[0] - X) <= 3 and abs(k[1] - Y) <= 3 and abs(k[2] - Z) <= 3]
            w = ('기존원목', collections.Counter(q[0] + ':' + q[1][:16] for q in near).most_common(2))
        out.append(dict(자리=(X, Y, Z), 칸=int(len(ys)), 블록=N[V1[y, z, x]], 목록=w))
    print(wx, wz, len(out), flush=True)
res = dict(뜬원목덩어리=len(out), 칸=sum(o['칸'] for o in out), 목록별=dict(collections.Counter(str(o['목록'][0]) for o in out)), 자리=out)
json.dump(res, open(os.path.join(OUT, 'r14_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:6000])
