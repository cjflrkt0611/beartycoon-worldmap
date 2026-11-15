"""04-1E 검수 모음: 리전 해시(대상 밖 변경 0), 저장 대조(동굴 검사 world 결과), T11 저장 후 대조·자연스러움, 원본 W07 불변 참고.
실행: python -I Source/04-1E_검수.py"""
import sys, json, hashlib, time
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import clear_cache
from b41_restore import ground
QA = WS/'QA'; ED = WS/'Editing'; BKE = WS/'백업/04-1E'
R = {}
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
b3 = set((WS/'산출물/05-0B3_변경리전.txt').read_text(encoding='utf8').split())
diff = []
for f in sorted(REGION.glob('r.*.mca')):
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    if REF.get(f.name) != h: diff.append(f.name)
ours = (WS/'산출물/04-1E_변경리전.txt').read_text(encoding='utf8').split()
R['리전'] = dict(기준목록과다른리전=len(diff), 그중_05_0B3=sorted(set(diff) & b3), 그밖=sorted(set(diff)-b3),
               이번변경=ours, 대상밖변경=sorted(set(diff)-b3-set(ours)), r9_3_바뀜=('r.9.3.mca' in set(diff)))
# T11 저장 대조
e, old, Z = load_edits(ED/'04-1E_편집_T11.npz')
x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
V0 = load_box(x0, z0, x1, z1, y0, y1, src=BKE); clear_cache(); V = load_box(x0, z0, x1, z1, y0, y1, src=REGION)
d = V != V0
E = {(int(a), int(b_), int(c)): int(v) for a, b_, c, v in e}
yy, zz, xx = np.nonzero(d)
mism = sum(1 for y, z, x in zip(yy, zz, xx) if E.get((int(x+x0), int(y+y0), int(z+z0))) != int(V[y, z, x]))
R['T11'] = dict(바뀐칸=int(d.sum()), 편집=len(E), 불일치=mism, 설계=json.loads((QA/'04-1E_설계_T11.json').read_text(encoding='utf8')))
# 뜬 블록(T11 작업열): 고체 덩어리 중 땅과 안 붙은 것
from scipy import ndimage as nd
P = props()
sol = P['solid'][V] & ~P['plant'][V]
lab, n = nd.label(sol); big = np.zeros(n+1, bool); big[np.unique(lab[0])] = True
R['T11']['뜬고체덩어리칸'] = int(((lab > 0) & ~big[lab]).sum())
log_ = lambda *a: print(*a, flush=True)
(QA/'04-1E_검수.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf8')
print(json.dumps({k: (v if k != 'T11' else {kk: vv for kk, vv in v.items() if kk != '설계'}) for k, v in R.items()}, ensure_ascii=False))
