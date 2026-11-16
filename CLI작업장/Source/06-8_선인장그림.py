"""06-8 선인장 조형 눈높이 그림(전 = 백업/06-8, 후 = 설계 편집 또는 저장 월드).
실행: python -I Source/06-8_선인장그림.py [world]  → Preview/06-8_선인장_눈높이{_설계}.png"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b68_img import colors, box
from b41_render import render, label, grid
colors()
WORLD = 'world' in sys.argv
J = json.loads((WS/'QA/06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록']
ims = []
sel = [c for c in J if '새중심' in c]
pick = sys.argv[2:] if len(sys.argv) > 2 else None
for c in sel:
    if pick and str(c['번호']) not in pick: continue
    x, y, z = c['새중심']
    bx = (x-50, z-50, x+51, z+51, y-12, y+30)
    after = 'world' if WORLD else ('06-8', [str(WS/'Editing/06-8_편집_선인장조형.npz')])
    d = 14+0.6*c.get('높이', 10)
    Vb = box(bx, '06-8')
    from b41_lib import props
    PP = props()
    for k in range(16):
        a = math.radians((c['번호']*67+k*45) % 360)
        cx_, cz_ = x+math.cos(a)*d, z+math.sin(a)*d
        ix, iz = int(cx_)-bx[0], int(cz_)-bx[1]
        col = PP['solid'][Vb[:, iz, ix]] & ~PP['plant'][Vb[:, iz, ix]]
        gtop = int(np.nonzero(col)[0].max())+bx[4] if col.any() else y
        if gtop <= y+2: break
    cam = (cx_+0.5, max(y, gtop+1)+1.62+0.5, cz_+0.5)
    look = (x+0.5, y+0.45*c.get('높이', 10), z+0.5)
    for nm_, src in (('전', '06-8'), ('후', after)):
        V = box(bx, src)
        t = f"{nm_}: {c['번호']}번 ({x},{z}) {c.get('종류','')} 높이 {c.get('높이','')} 팔 {c.get('팔수','')}"
        ims.append(label(render(V, (bx[0], bx[4], bx[1]), cam, look, W=440, H=330, fov=70, maxd=90), t))
out = WS/'Preview'/('06-8_선인장_눈높이.png' if WORLD else '06-8_선인장_눈높이_설계.png')
grid(ims, 4).save(out)
print('저장', out)
