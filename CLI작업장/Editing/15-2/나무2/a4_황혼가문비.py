"""황혼 일대 정본의 가문비 블록·가문비 나무 덩어리 세기(읽기만). python -I -X utf8 a4_황혼가문비.py
범위: x1950–3620 z780–2060 (설정집 황혼 [2066,890,3492,1950] + 여유). 결과 가문비_황혼.json, 덩어리 목록 가문비덩어리_황혼.npz"""
import sys, os, json, time, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, scipy.ndimage as nd
import b31_io as io, b94_lib as L
X0, Z0, X1, Z1 = 1950, 780, 3620, 2060
M = np.load(os.path.join(H, '..', '나무', '마스크_황혼.npz')); MO = M['origin']; TW = M['TW']; MM = M['M']; BAS = M['BASIN']
rows = []; tot = collections.Counter(); t0 = time.time()
for zz in range(Z0, Z1, 256):
    for xx in range(X0, X1, 256):
        V, (OX, OZ) = L.read_box(xx, zz, min(xx + 255, X1), min(zz + 255, Z1))
        names = io.REG.names
        sp = np.array(['spruce' in n and any(k in n for k in ('log', 'wood', 'leaves')) for n in names])
        lg = np.array(['spruce' in n and any(k in n for k in ('log', 'wood')) for n in names])
        S = sp[V]
        if not S.any(): continue
        for n, c in zip(*np.unique(V[S], return_counts=True)): tot[names[n].split('[')[0]] += int(c)
        lab, k = nd.label(S, structure=np.ones((3, 3, 3)))
        if k == 0: continue
        obj = nd.find_objects(lab)
        for i, sl in enumerate(obj, 1):
            m = lab[sl] == i; nlog = int((lg[V[sl]] & m).sum()); nall = int(m.sum())
            ys, zs, xs = np.nonzero(m)
            cx = int(xs.mean() + sl[2].start + OX); cz = int(zs.mean() + sl[1].start + OZ)
            if not (xx <= cx < xx + 256 and zz <= cz < zz + 256): continue
            mi, mj = cz - MO[1], cx - MO[0]; inm = bool(0 <= mi < TW.shape[0] and 0 <= mj < TW.shape[1])
            rows.append(dict(x=cx, z=cz, ymin=int(ys.min() + sl[0].start - 64), ymax=int(ys.max() + sl[0].start - 64), 칸=nall, 줄기=nlog,
                             황혼=bool(inm and TW[mi, mj]), 범위=bool(inm and MM[mi, mj] > 0), 분지=bool(inm and BAS[mi, mj])))
        print('창', xx, zz, '덩어리 누적', len(rows), round(time.time() - t0), '초', flush=True)
big = [r for r in rows if r['줄기'] > 0]
res = dict(블록=dict(tot), 덩어리=len(rows), 줄기있는덩어리=len(big), 잎만덩어리=len(rows) - len(big),
           줄기있는_황혼바이옴=sum(r['황혼'] for r in big), 줄기있는_배정범위=sum(r['범위'] for r in big), 줄기있는_분지=sum(r['분지'] for r in big),
           잎만_칸합=sum(r['칸'] for r in rows if r['줄기'] == 0))
json.dump(dict(요약=res, 덩어리=rows), open(os.path.join(H, '가문비_황혼.json'), 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False))
