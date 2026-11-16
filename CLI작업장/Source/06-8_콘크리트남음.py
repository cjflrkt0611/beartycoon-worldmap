"""06-8 진단(읽기만): 백업에 있던 green_concrete 칸 중 저장 월드에 그대로 남은 칸(새 편집 아님)의 자리, 잠금 구역 변경 칸의 종류.
실행: python -I Source/06-8_콘크리트남음.py"""
import sys, json
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import load_box, clear_cache
from b41_lib import load_edits
from b31_io import REG
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
CJ = json.loads((WS/'QA/06-8_콘크리트조사.json').read_text(encoding='utf8'))['green_concrete']['목록']
e, old, _ = load_edits(WS/'Editing/06-8_편집_선인장조형.npz')
ed = {(int(x), int(y), int(z)): (int(s), int(o)) for (x, y, z, s), o in zip(e, old)}
nm = np.array(REG.names)
left = Counter()
for c in CJ:
    bx = (c['x'][0], c['z'][0], c['x'][1]+1, c['z'][1]+1, c['y'][0], c['y'][1]+1)
    A = load_box(*bx, src=WS/'백업/06-8'); clear_cache(); B = load_box(*bx, src=REGION, fallback=None); clear_cache()
    m = (nm[A] == 'green_concrete') & (nm[B] == 'green_concrete')
    for y, z, x in zip(*np.nonzero(m)):
        k = (x+bx[0], y+bx[4], z+bx[1])
        if k not in ed: left[(c['x'][0]//10*10, c['z'][0]//10*10)] += 1
print('남은 옛 콘크리트(10칸 묶음 자리별)', dict(left))
# 잠금 변경 종류
D5 = np.load(WS/'Editing/05-0B5_설계.npz'); X5, Z5 = 1456, 1968
LK = D5['WALL'] | D5['TZ']
kinds = Counter()
for (x, y, z), (s, o) in ed.items():
    if LK[z-Z5, x-X5]: kinds[('외벽·시험', nm[o], nm[s])] += 1
print('외벽·시험구역 안 변경', kinds.most_common(10))
