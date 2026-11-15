"""05-0B1 조사(읽기만): 후보 리전(r.0.4–0.7, r.1.4–1.8, r.2.4–2.9, r.3.4–3.9)의 해시 대조, 지역 구성, 육지 비율, 설계 바이옴 변화량.
실행: python -I Source/05-0B1_조사.py"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
CAND = [f'r.0.{z}' for z in range(4, 8)] + [f'r.1.{z}' for z in range(4, 9)] + [f'r.2.{z}' for z in range(4, 10)] + [f'r.3.{z}' for z in range(4, 10)]
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
S, names, bnames = load_read('05-0A3_적용후')
RM = region_map()[0]
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNEW = BZ['new']; BCUR = BZ['cur']; BN = list(BZ['names'])
BNOW = np.array(bnames, dtype=object)[S['bio']]
g = S['g']; fl = S['fl']; land = (g > -64) & (fl <= g)
exp_ = (WS/'산출물/05-0A_예상변경리전.txt').read_text(encoding='utf8').split()
out = {}
for r in CAND:
    f = r+'.mca'; p = REGION/f
    rx, rz = map(int, r.split('.')[1:3]); sl = (slice(rz*512, rz*512+512), slice(rx*512, rx*512+512))
    h = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    rm = RM[sl]; ld = land[sl]
    v, c = np.unique(rm[ld], return_counts=True)
    comp = {RNAME.get(int(a), str(a)): round(100*b/max(ld.sum(), 1), 1) for a, b in sorted(zip(v, c), key=lambda q: -q[1]) if b/max(ld.sum(), 1) > 0.01}
    bc = BCUR[rz*128:rz*128+128, rx*128:rx*128+128]; bn = BNEW[rz*128:rz*128+128, rx*128:rx*128+128]
    bv, bc_ = np.unique(BNOW[sl][ld], return_counts=True)
    out[r] = dict(있음=p.exists(), 해시같음=(h == REF.get(f)), 육지=round(float(ld.mean()), 3), 지역=comp, 예상변경목록=f in exp_,
                  설계바이옴변경칸=int((bc != bn).sum()), 지금바이옴={a: round(100*b/max(ld.sum(), 1), 1) for a, b in sorted(zip(bv, bc_), key=lambda q: -q[1])[:5]})
    print(r, json.dumps(out[r], ensure_ascii=False))
(QA/'05-0B1_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
