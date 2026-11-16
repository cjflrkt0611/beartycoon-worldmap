"""06-6 물 변경 조사(읽기만): 백업과 지금 월드에서 물 블록이 바뀐 칸을 모두 찾아 종류(사라짐·생김, 옛/새 블록, 지면과의 높이차) 분류 → QA/06-6_물조사.json
실행: python -I Source/06-6_물조사.py"""
import sys, json
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, payload, parse, chunk_volume
QA = WS/'QA'; BK = WS/'백업/06-6'; ED = WS/'Editing'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
A = np.load(ED/'06-6_전판독.npz'); X0 = 2048
chg = (WS/'산출물/06-6_변경리전.txt').read_text(encoding='utf8').split()
kinds = Counter(); ex = []
for rn in chg:
    ra = (BK/rn).read_bytes(); rb = (REGION/rn).read_bytes(); rx, rz = map(int, rn.split('.')[1:3])
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None or pa == pb: continue
        va = chunk_volume(parse(pa)[1]); vb = chunk_volume(parse(pb)[1])
        wa = np.isin(va, [REG.get('water', level=str(l)) for l in range(16)]); wb = np.isin(vb, [REG.get('water', level=str(l)) for l in range(16)])
        d = wa != wb
        if not d.any(): continue
        for y, z, x in zip(*np.nonzero(d)):
            X, Z = rx*512+(i % 32)*16+x, rz*512+(i//32)*16+z
            gy = int(A['g'][Z, X-X0]) if X-X0 < A['g'].shape[1] else -999
            k = ('사라짐' if wa[y, z, x] else '생김', REG.names[va[y, z, x]], REG.names[vb[y, z, x]], '지면위' if y-64 > gy else '지면아래')
            kinds[k] += 1
            if len(ex) < 40: ex.append([int(X), int(y-64), int(Z), gy, *k])
out = dict(종류=[[list(k), v] for k, v in kinds.most_common()], 예=ex)
(QA/'06-6_물조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(out['종류'][:20]); print(ex[:15])
