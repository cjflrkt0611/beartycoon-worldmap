"""09-1 전/후 그림: 건물마다 4면 정면도(전·후 두 줄) + 45° 등각(후).
python -I pics09.py <전 스냅숏> <후 스냅숏> <출력 폴더> [key...]
"""
import os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
import render09  # noqa: E402
from schemlib import render  # noqa: E402

src0, src1, out = sys.argv[1:4]
only = set(sys.argv[4:])
os.makedirs(out, exist_ok=True)
for f in sorted(os.listdir(src1)):
    k = f[:-4]
    if not f.endswith('.pkl') or (only and k not in only):
        continue
    d1 = pickle.load(open(os.path.join(src1, f), 'rb'))
    p0 = os.path.join(src0, f)
    B0 = pickle.load(open(p0, 'rb'))['b'] if os.path.exists(p0) else None
    B1 = d1['b']
    xs = [p[0] for p in B1]; zs = [p[2] for p in B1]
    if max(max(xs) - min(xs), max(zs) - min(zs)) > 140:
        continue                                                    # 시가지·피라미드 등 큰 배치는 건너뜀
    render09.elev_sheet(B1, os.path.join(out, k + '_면.png'), d1['title'], before=B0)
    big = max(max(xs) - min(xs), max(zs) - min(zs))
    a = 13 if big <= 24 else 10 if big <= 40 else 7 if big <= 70 else 4
    render(B1, os.path.join(out, k + '_45.png'), d1['title'] + ' (09-1 후)', a=a)
    print(k, flush=True)
