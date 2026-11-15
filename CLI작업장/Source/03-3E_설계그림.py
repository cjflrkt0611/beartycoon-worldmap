"""03-3E 설계 확인 그림(읽기만): 설계 npz + 판독으로 전/후 높이 음영 + 물. 인자: x0 z0 x1 z1 [축척 정수(확대)] [이름]
실행: python -I Source/03-3E_설계그림.py 1250 2650 1750 3500 1 호수본류"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
x0, z0, x1, z1 = map(int, sys.argv[1:5]); up = int(sys.argv[5]) if len(sys.argv) > 5 else 1; nm = sys.argv[6] if len(sys.argv) > 6 else f'{x0}_{z0}'
A = np.load(ED/'03-3E_전판독.npz'); D = np.load(ED/'03-3E_설계.npz'); L = np.load(ED/'03-3E_잠금.npz')
X0, Z0 = [int(v) for v in A['창'][:2]]
sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
g0 = A['g'][sl].astype(float); w0 = (A['fl'] > A['g'])[sl]
MOD = D['MOD'][sl]; GT = D['GT'][sl]; WTR = D['WTR'][sl]; FILL = D['FILL'][sl]
g1 = np.where(MOD, GT, g0); w1 = (w0 & ~FILL & ~(MOD & ~WTR)) | WTR
feat = (L['art'] | L['hlog'] | L['mush'])[sl]; road = D['road'][sl]
def img(gg, ww, mark):
    gx = np.gradient(gg, axis=1); gz = np.gradient(gg, axis=0)
    sh = np.clip(0.8+0.28*(-gx-gz), 0.25, 1.35)
    hn = np.clip((gg-58)/40, 0, 1)
    band = (np.floor(gg) % 2 == 0)*0.04
    rgb = np.stack([0.30+0.55*hn, 0.48+0.42*hn, 0.25+0.5*hn], -1)*(sh-band)[..., None]
    dep = np.clip(66-gg, 0, 12)
    rgb[ww] = np.stack([0.08+0.12*(1-dep[ww]/12), 0.25+0.35*(1-dep[ww]/12), 0.55+0.35*(1-dep[ww]/12)], -1)
    rgb[road] = (0.95, 0.85, 0.2); rgb[feat & ~road] = (1, 0.3, 0.3)
    if mark is not None: rgb[mark] = rgb[mark]*0.5+np.array([0.5, 0.0, 0.5])
    return (np.clip(rgb, 0, 1)*255).astype(np.uint8)
a = img(g0, w0, None); b = img(g1, w1, D['ARCH'][sl] | D['FORD'][sl])
h, w = a.shape[:2]
im = Image.new('RGB', (w*2+8, h), (0, 0, 0)); im.paste(Image.fromarray(a), (0, 0)); im.paste(Image.fromarray(b), (w+8, 0))
if up != 1: im = im.resize((im.width*up, im.height*up), Image.NEAREST)
dr = ImageDraw.Draw(im); ft = ImageFont.truetype('malgun.ttf', 11)
step = 50 if (x1-x0) <= 700 else 100
for off in (0, (w+8)*up):
    for x in range((x0//step+1)*step, x1, step): dr.text((off+(x-x0)*up+1, 1), str(x), fill=(255, 255, 255), font=ft); dr.line([(off+(x-x0)*up, 12), (off+(x-x0)*up, 16)], fill=(255, 255, 255))
for z in range((z0//step+1)*step, z1, step): dr.text((1, (z-z0)*up+1), str(z), fill=(255, 255, 255), font=ft)
dr.text((4, h*up-16), '전', fill=(255, 255, 255), font=ft); dr.text(((w+8)*up+4, h*up-16), '후(설계)', fill=(255, 255, 255), font=ft)
im.save(PV/f'03-3E_설계_{nm}.png'); print(PV/f'03-3E_설계_{nm}.png', im.size)
