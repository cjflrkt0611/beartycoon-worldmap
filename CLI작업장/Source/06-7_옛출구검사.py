"""06-7 옛 출구(06-5 계단) 자리 검사(읽기만, 저장 월드): 06-5 계단 칸 중 지금도 빈 칸을 새 계단과 겹친 것 / 원래(06-5 전) 공기 / 그 밖으로 나눔 → QA/06-7_옛출구검사.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
OUT = {}
for p, box in (('1', (4280, 1860, 4540, 2070, 60, 250)), ('2', (5280, 2060, 5640, 2320, 60, 250))):
    x0, z0, x1, z1, y0, y1 = box
    V0 = load_box(*box, src=WS/'백업/06-7'); V1 = load_box(*box, src=REGION, fallback=None)
    P = props()
    e5, o5, Z5 = load_edits(WS/'Editing'/f'06-5_편집_동굴{p}.npz')
    e7, o7, Z7 = load_edits(WS/'Editing'/f'06-7_편집_동굴{p}.npz')
    def emp(V): return ~(P['solid'][V] & ~P['plant'][V]) & ~P['water'][V]
    E0, E1 = emp(V0), emp(V1)
    C = np.array(json.loads((WS/'QA'/f'06-7_동굴{p}_설계.json').read_text(encoding='utf8'))['출구']['중심선'])
    cnt = collections.Counter(); far_old = collections.Counter()
    for (x, y, z, _), o in zip(e5, o5):
        iy, iz, ix = y-y0, z-z0, x-x0
        if not E1[iy, iz, ix]: cnt['메워짐(고체)'] += 1; continue
        d = float(np.min(np.hypot(C[:, 0]-x-0.5, C[:, 1]-z-0.5)))
        if d <= 5.5: cnt['새 계단과 겹쳐 빈 칸'] += 1
        elif not (P['solid'][o] and not P['plant'][o]): cnt['06-5 전부터 빈 칸(되돌림)'] += 1; far_old[REG.names[o]] += 1
        else: cnt['그 밖 빈 칸'] += 1
    OUT[p] = dict(옛계단칸=int(len(e5)), 분류=dict(cnt), 되돌림_빈칸_옛블록=dict(far_old))
    print(p, OUT[p])
(WS/'QA/06-7_옛출구검사.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
