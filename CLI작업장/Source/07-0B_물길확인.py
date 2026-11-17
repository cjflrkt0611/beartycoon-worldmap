"""07-0B 늪 물길 연결 확인(읽기만): 학원 상자(X1500–2047 Z4100–4607)의 수면(Y66) 물 칸을 전(백업)·후(작업장)로 묶어
큰 물 덩어리(200칸↑) 수와 각 덩어리 넓이, 전에 한 덩어리였던 물이 후에 둘 이상으로 갈라졌는지 본다. 출력 QA/07-0B_물길.json"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG
from b41_vol import load_box
BK = WS/'백업/07-0B'; REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
x0, z0, x1, z1 = 1536, 4096, 2048, 4608
out = {}
labs = {}
for tag, src in (('전', BK), ('후', REGION)):
    V = load_box(x0, z0, x1, z1, 66, 67, src=src, fallback=None)[0]
    w = np.isin(np.array(REG.names, dtype=object)[V], ['water', 'bubble_column']) | np.array(['waterlogged=true' in k for k in REG.keys])[V]
    lab, n = ndi.label(w)
    s = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
    big = sorted([int(v) for v in s if v >= 200], reverse=True)
    out[tag] = dict(물칸=int(w.sum()), 덩어리200칸이상=len(big), 넓이=big[:15])
    labs[tag] = (lab, w)
# 전 덩어리 → 후 덩어리 갈라짐
la, wa = labs['전']; lb, wb = labs['후']
split = []
for i in np.unique(la[wa]):
    m = (la == i) & wb
    if m.sum() < 200: continue
    parts = np.unique(lb[m]); parts = parts[parts > 0]
    sizes = sorted([int(((lb == p) & m).sum()) for p in parts], reverse=True)
    big = [s for s in sizes if s >= 50]
    if len(big) >= 2:
        zz, xx = np.nonzero(la == i)
        split.append(dict(전넓이=int((la == i).sum()), 후조각=big[:6], x=[int(xx.min()+x0), int(xx.max()+x0)], z=[int(zz.min()+z0), int(zz.max()+z0)]))
out['갈라진덩어리(50칸↑ 조각 2개↑)'] = split
(WS/'QA/07-0B_물길.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False))
