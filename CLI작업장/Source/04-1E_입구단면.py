"""04-1E 입구 단면: M1·M2에서 굴 방향으로 2–10칸 안 '판 공기 칸'(04-1B carved / 04-1E carved, 저장 월드에서 지금 공기인 칸)의 폭(굴 방향에 수직)·높이 최대, 그리고 입구에서 첫 방(홀·R1)까지 굴 길이.
출력 QA/04-1E_입구단면.json. 실행: python -I Source/04-1E_입구단면.py"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
ED = WS/'Editing'; QA = WS/'QA'; BKE = WS/'백업/04-1E'
OUT = {}
def carved_of(tag, nm, box):
    c = np.unpackbits(np.load(ED/f'{tag}_{nm}_carved.npy'))
    x0, z0, x1, z1, y0, y1 = box
    return c[:(y1-y0)*(z1-z0)*(x1-x0)].reshape(y1-y0, z1-z0, x1-x0).astype(bool)
for nm, M_, dirv in (('동굴1', (4314, 1977), (1.0, -0.12)), ('동굴2', (5350, 2252), (0.45, -0.89))):
    res = {}
    for tag, src in (('04-1B', BKE), ('04-1E', REGION)):
        meta = json.loads((ED/f'{tag}_{nm}_meta.json').read_text(encoding='utf8')); box = meta['box']
        C = carved_of(tag, nm, box)
        V = load_box(*box, src=src); P = props()
        air = C & ~P['solid'][V]
        x0, z0, x1, z1, y0, y1 = box
        Yg, Zg, Xg = np.meshgrid(np.arange(y0, y1), np.arange(z0, z1), np.arange(x0, x1), indexing='ij')
        dx, dz = dirv; n = math.hypot(dx, dz); dx /= n; dz /= n
        along = (Xg-M_[0])*dx+(Zg-M_[1])*dz; across = -(Xg-M_[0])*dz+(Zg-M_[1])*dx
        m = air & (along >= 2) & (along <= 10) & (np.abs(across) <= 16) & (Yg <= 110)
        ws = []; hs = []
        for a in range(2, 11):
            mm = m & (np.round(along) == a)
            if not mm.any(): continue
            ws.append(int(np.round(across[mm]).max()-np.round(across[mm]).min()+1))
            hs.append(int(Yg[mm].max()-Yg[mm].min()+1))
        res[tag] = dict(폭_최대=max(ws) if ws else 0, 폭_중앙=int(np.median(ws)) if ws else 0, 높이_최대=max(hs) if hs else 0, 높이_중앙=int(np.median(hs)) if hs else 0)
    a, b = res['04-1B'], res['04-1E']
    res['배율'] = dict(폭=round(b['폭_중앙']/max(a['폭_중앙'], 1), 2), 높이=round(b['높이_중앙']/max(a['높이_중앙'], 1), 2))
    OUT[nm] = res
(QA/'04-1E_입구단면.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(OUT, ensure_ascii=False))
