"""03-2A 직선 벽 조사(읽기만): 진단에서 잡힌 W 안 직선 단차(이웃 ≥4, 같은 선 16칸 이상) 조각의 방향·길이·높이·위치 성격.
성격: 지역 캔버스(owner bbox) 가장자리와 같은 선인지, 흙길·구조물 옆인지, 설산 9차 변경 열인지.
출력: QA/03-2A_벽조사.json
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid']; fl = d['fl']
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); own = M['own']
D = np.load(ED/'03-2A_진단.npz'); chg9 = D['chg9']; core = D['core31']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
land = fl <= g
struct = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'fence')) or n == 'dirt_path' for n in names])[gid]
items = []
for axis in (1, 0):
    dh = np.diff(g, axis=axis)
    big = (np.abs(dh) >= 4)
    if axis == 1: big &= land[:, :-1] & land[:, 1:]; st = np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]])
    else: big &= land[:-1] & land[1:]; st = np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]])
    lab, n = ndi.label(big, structure=st)
    sl = ndi.find_objects(lab)
    for k, s in enumerate(sl):
        m = lab[s] == k+1; L = int(m.sum())
        if L < 16: continue
        zz, xx = np.nonzero(m); zz += s[0].start; xx += s[1].start
        w = np.bincount(wz[zz, xx], minlength=12).argmax()
        if w == 0: continue
        line = int(xx[0]) if axis == 1 else int(zz[0])
        hd = np.abs(dh[zz, xx])
        # owner 경계선과 같은 줄?
        o1 = own[zz, xx]; o2 = own[zz, xx+1] if axis == 1 else own[zz+1, xx]
        edge = float(np.mean(o1 != o2))
        near_owner = float(np.mean((o1 > 0) | (o2 > 0)))
        stc = float(np.mean(struct[zz, xx] | (struct[zz, xx+1] if axis == 1 else struct[zz+1, xx])))
        items.append(dict(W=int(w), 방향='세로(남북으로 뻗음)' if axis == 1 else '가로(동서로 뻗음)', 선=line, 범위=[int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())], 길이=L,
                          단차중앙=int(np.median(hd)), 단차최대=int(hd.max()), 지역경계선비율=round(edge, 2), 지역owner인접=round(near_owner, 2), 구조물_길비율=round(stc, 2),
                          설산9차=round(float(chg9[zz, xx].mean()), 2), 설산핵심=round(float(core[zz, xx].mean()), 2)))
items.sort(key=lambda t: -t['길이'])
(QA/'03-2A_벽조사.json').write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding='utf8')
for it in items[:45]: print(it)
print(len(items))
