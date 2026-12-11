# 분화구 가운데에서 바깥으로 각도별 지면 높이 단면 (읽기만) → 그림
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); X0, Z0 = [int(v) for v in D['origin']]
HG = D['HG'].astype(float); LN = D['LN']
cx, cz = 1060, 1100
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
angs = list(range(0, 360, 30))
W, Hh = 700, 230
im = Image.new('RGB', (W*3, Hh*4), 'white'); d = ImageDraw.Draw(im)
for k, a in enumerate(angs):
    r = np.arange(0, 650)
    xs = (cx+np.cos(np.radians(a))*r).astype(int); zs = (cz+np.sin(np.radians(a))*r).astype(int)
    ok = (xs-X0 >= 0) & (xs-X0 < HG.shape[1]) & (zs-Z0 >= 0) & (zs-Z0 < HG.shape[0])
    h = np.where(ok, HG[np.clip(zs-Z0, 0, HG.shape[0]-1), np.clip(xs-X0, 0, HG.shape[1]-1)], np.nan)
    lv = LN[np.clip(zs-Z0, 0, HG.shape[0]-1), np.clip(xs-X0, 0, HG.shape[1]-1)] > 0
    ox, oy = (k % 3)*W, (k//3)*Hh
    P = lambda i, y: (ox+10+i*(W-20)/650, oy+Hh-15-(y-55)*(Hh-35)/260)
    for i in range(len(r)-1):
        if np.isnan(h[i]) or np.isnan(h[i+1]): continue
        d.line([P(i, h[i]), P(i+1, h[i+1])], fill=(230, 100, 0) if lv[i] else (40, 40, 40), width=2)
    for y in range(60, 320, 40): d.text((ox+W-40, P(0, y)[1]-8), str(y), fill='gray', font=FS)
    for i in range(0, 650, 100): d.line([P(i, 55), P(i, 60)], fill='gray'); d.text((P(i, 55)[0], P(i, 55)[1]-14), str(i), fill='gray', font=FS)
    d.text((ox+10, oy+3), f'{a}° (동=0, 남=90) 가운데(1060,1100)에서 거리', fill='black', font=FS)
im.save(hc.HERE/'_단면_방사.png')
