"""14-0 길 희미함 확인 그림(읽기만): C 시안을 희미함 없이 / 있게, 위에서 가까이(4배) + 눈높이(풀·꽃은 그림에서 뺌). 출력 Preview/14-0/희미함_*.png"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('r', WS/'Source/14-0_길시안.py'); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
ft = ImageFont.truetype('malgun.ttf', 18)
print('풀 틈', round(r.GAP.sum()/r.ROAD.sum()*100, 1), '% 닳은 땅', round(r.WORN.sum()/r.ROAD.sum()*100, 1), '%')
base, (X0, Z0) = L.read_box(2900, 3080, 3260, 3360)
def hideplants(V):
    pl = np.array([n in r.OPENSET and n not in ('air', 'cave_air') or n.endswith('tulip') for n in io.REG.names])
    V[pl[V]] = io.AIR; return V
GAP0, WORN0 = r.GAP.copy(), r.WORN.copy()
out = []
for lab, on in (('희미함 없음', False), ('희미함 있음', True)):
    r.GAP[:] = GAP0 if on else False; r.WORN[:] = WORN0 if on else False
    V = base.copy(); r.apply(V, (X0, Z0), 'C', tree=False); hideplants(V)
    hide = np.array([n.endswith('_leaves') or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) for n in io.REG.names])
    Vt = V.copy(); Vt[hide[Vt]] = io.AIR
    top = g.top_img(Vt[:, 3219-Z0-45:3219-Z0+75, 3070-X0-70:3070-X0+60]); top = top.resize((top.width*4, top.height*4), Image.NEAREST)
    Ve = base.copy(); r.apply(Ve, (X0, Z0), 'C', tree=True); hideplants(Ve)
    zs, xs = np.nonzero(r.ROAD & ~r.RING); k = np.argmin((xs + r.RX0 - 3066)**2 + (zs + r.RZ0 - 3262)**2); cx, cz = int(xs[k] + r.RX0), int(zs[k] + r.RZ0)
    gy = int(r.GR[cz - r.RZ0, cx - r.RX0])
    eye = g.eye_img(Ve, X0, -64, Z0, (cx+0.5, gy+2.6, cz+0.5), 175, -8, W=520, H=320, fov=80, far=200)
    out.append((lab, top, eye))
W_ = out[0][1].width; H_ = out[0][1].height
cv = Image.new('RGB', (W_*2+10, H_+330+60), (250, 250, 250)); d = ImageDraw.Draw(cv)
for k, (lab, top, eye) in enumerate(out):
    d.text((k*(W_+10)+6, 4), lab, fill=(0, 0, 0), font=ft)
    cv.paste(top, (k*(W_+10), 30)); cv.paste(eye, (k*(W_+10), 40+H_))
cv.save(WS/'Preview/14-0/희미함_비교.png'); print(cv.size)
