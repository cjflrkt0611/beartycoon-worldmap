"""흔적·틈 검사·그림 공용(읽기만): 정본 상자를 읽고 구역 칠 목록 → 흔적·틈 목록 순서로 얹은 '후' 상자를 만든다."""
import sys, json
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent; ZO = OUT.parent / '구역칠'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
import h_read as HR
def load_plan(p):
    c = json.load(open(p, encoding='utf8'))['칸']
    return np.array([a['x'] for a in c]), np.array([a['y'] for a in c]), np.array([a['z'] for a in c]), [a['후'] for a in c], c
class After:
    def __init__(self, ver, zver):
        self.Z = load_plan(ZO / f'plan_구역칠_{zver}.json'); self.T = load_plan(OUT / f'plan_흔적틈_{ver}.json')
    def crop(self, x0, z0, x1, z1, y0, y1, with_zone=True, with_trace=True):
        A0 = HR.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32)
        keys = list(HR.keys()); idx = {k: i for i, k in enumerate(keys)}
        def kid(s):
            if s not in idx: idx[s] = len(keys); keys.append(s)
            return idx[s]
        A1 = A0.copy()
        for on, (X, Y, Zc, S, _) in ((with_zone, self.Z), (with_trace, self.T)):
            if not on: continue
            m = (X >= x0) & (X <= x1) & (Zc >= z0) & (Zc <= z1) & (Y >= y0) & (Y <= y1)
            ii = np.nonzero(m)[0]
            if len(ii): A1[Y[ii] - y0, Zc[ii] - z0, X[ii] - x0] = np.array([kid(S[i]) for i in ii])
        return A0, A1, keys
