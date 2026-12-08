"""15-2 독립검토 9: 길이 사막·툰드라 바이옴 경계에서 흙길 → 모래/둘레 지면으로 바뀌는 자리 묶음(읽기만)."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC'] > 0; BIO = D['BIO']
BN = json.load(open(WS/'QA/15-2/길재질조사.json', encoding='utf8'))['바이옴이름']
SN = [i for i, n in enumerate(BN) if n.split(':')[1] in ('snowy_plains', 'snowy_taiga', 'snowy_slopes', 'frozen_peaks', 'frozen_river')]
DE = [i for i, n in enumerate(BN) if n.split(':')[1] == 'desert']
Dm = SRC & np.isin(BIO, DE); Tm = SRC & np.isin(BIO, SN); Pm = SRC & ~Dm & ~Tm
res = {}
for nm_, M in (('사막', Dm), ('툰드라', Tm)):
    edge = Pm & ndi.binary_dilation(M, np.ones((3, 3), bool))
    lab, n = ndi.label(ndi.binary_dilation(edge, np.ones((9, 9), bool)) & SRC)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        zz, xx = np.nonzero((lab[sl] == i) & edge[sl])
        if not len(zz): continue
        z, x = int(zz.mean())+sl[0].start, int(xx.mean())+sl[1].start
        # 흙길 쪽 둘레 바이옴
        bp = collections.Counter(BN[BIO[a+sl[0].start, b+sl[1].start]] for a, b in zip(zz, xx))
        out.append(dict(x=x, z=z, 칸=len(zz), 흙길쪽바이옴=bp.most_common(1)[0][0]))
    res[nm_] = sorted(out, key=lambda t: -t['칸'])
json.dump(res, open(Path(__file__).with_name('d9_경계.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, len(v), v[:12])
