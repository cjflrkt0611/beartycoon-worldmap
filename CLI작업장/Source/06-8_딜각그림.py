"""06-8 딜각 그림: 높이 음영 위에 '바닥이 보이는 바깥 칸'(높은 칸 빨강, 낮은 통로 칸 파랑) 표시.
실행: python -I Source/06-8_딜각그림.py <출력이름> <이름1>:<원본1> [<이름2>:<원본2> ...]  (원본 = 백업폴더|world|편집npz)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b68 import *
from b65_img import shade, font
from b41_vol import load_box, REGION
from b41_lib import load_edits, props

def loadV(src):
    if src == 'world': return load_box(X0, Z0, X1, Z1, Y0, Y1, src=REGION)
    if src.endswith('.npz'):
        V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-8')
        e, old, _ = load_edits(Path(src))
        m = (e[:, 0] >= X0) & (e[:, 0] < X1) & (e[:, 2] >= Z0) & (e[:, 2] < Z1) & (e[:, 1] >= Y0) & (e[:, 1] < Y1)
        e = e[m]; V[e[:, 1]-Y0, e[:, 2]-Z0, e[:, 0]-X0] = e[:, 3]
        return V
    return load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업'/src)

out = sys.argv[1]
panels = []
SC = 2
for arg in sys.argv[2:]:
    name, src = arg.split(':', 1)
    V = loadV(src)
    P_ = props()
    sol = P_['solid'][V] & ~P_['plant'][V]
    H = (V.shape[0]-1-np.argmax(sol[::-1], 0)+Y0).astype(float)
    rgb = shade(H, 60, 250)
    D = np.load(WS/f'Editing/06-8_딜각_{name}.npz')
    P = D['P']; cnt = D['cnt']; high = D['high']
    ix = (P[:, 0]-X0).astype(int); iz = (P[:, 2]-Z0).astype(int)
    for m, col in ((high & (cnt > 0), (230, 20, 20)), (~high & (cnt > 0), (40, 90, 230))):
        rgb[iz[m], ix[m]] = col
    im = Image.fromarray(rgb.astype(np.uint8)).resize((rgb.shape[1]*SC, rgb.shape[0]*SC), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for gx in range(1620, X1, 40): d.line([((gx-X0)*SC, 0), ((gx-X0)*SC, im.height)], fill=(255, 255, 255), width=1); d.text(((gx-X0)*SC+2, 2), str(gx), fill=(0, 0, 0), font=font(12))
    for gz in range(3720, Z1, 40): d.line([(0, (gz-Z0)*SC), (im.width, (gz-Z0)*SC)], fill=(255, 255, 255), width=1); d.text((2, (gz-Z0)*SC+2), str(gz), fill=(0, 0, 0), font=font(12))
    cx, cz = (C[0]-X0)*SC, (C[1]-Z0)*SC
    d.ellipse([cx-160*SC, cz-160*SC, cx+160*SC, cz+160*SC], outline=(255, 255, 0), width=2)
    import json
    J = json.loads((WS/f'QA/06-8_딜각_{name}.json').read_text(encoding='utf8'))
    t = f"{name}: 높은 바깥 칸에서 보이는 쌍 {J['둘중하나']['높은바깥_보이는쌍']:,} / 칸 {J['둘중하나']['높은바깥_보이는칸']:,} (빨강), 낮은 칸(파랑)"
    canvas = Image.new('RGB', (im.width, im.height+24), (255, 255, 255))
    canvas.paste(im, (0, 24)); ImageDraw.Draw(canvas).text((4, 4), t, fill=(0, 0, 0), font=font(15))
    panels.append(canvas)
W = sum(p.width for p in panels)+6*(len(panels)-1)
img = Image.new('RGB', (W, max(p.height for p in panels)), (255, 255, 255))
x = 0
for p in panels: img.paste(p, (x, 0)); x += p.width+6
img.save(WS/f'Preview/{out}.png')
print('저장', out)
