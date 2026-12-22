"""22-7 두 고원 외벽 조사 그림: 높이 음영 + 급경사(외벽) 칸 빨강, 높이 띠. 세계 안 건드림(모자이크 12/18 자료)."""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; d = np.load(WS/'Editing/15-1/모자이크_1218.npz', allow_pickle=True)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
def pic(name, X0, X1, Z0, Z1, S):
    h = d['hg'][Z0:Z1, X0:X1].astype(float); art = d['art'][Z0:Z1, X0:X1] > 0; tr = d['tree'][Z0:Z1, X0:X1]
    hs = ndi.gaussian_filter(h, 1); gy, gx = np.gradient(hs); sl = np.hypot(gx, gy)
    sh = np.clip(.85+(gx-gy)*.04, .35, 1.25); c = np.clip((h+10)/220, 0, 1)
    rgb = np.stack([110+120*c, 150+80*c, 95+90*c], -1)*sh[..., None]; rgb[tr] *= .75; rgb[art] = [150, 115, 105]
    cl = sl > 2.2; rgb[cl] = rgb[cl]*.4+np.array([230, 40, 40])*.6
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((int((X1-X0)*S), int((Z1-Z0)*S))); dr = ImageDraw.Draw(im)
    for x in range((X0//100+1)*100, X1, 100):
        dr.line([((x-X0)*S, 0), ((x-X0)*S, 10)], fill='black'); dr.text(((x-X0)*S+2, 10), str(x), font=F(12), fill='black')
    for z in range((Z0//100+1)*100, Z1, 100):
        dr.line([(0, (z-Z0)*S), (10, (z-Z0)*S)], fill='black'); dr.text((12, (z-Z0)*S-7), str(z), font=F(12), fill='black')
    dr.text((14, 24), name+'  (빨강 = 기울기 2.2 넘는 외벽, 갈색 = 건물·인공, 12/18 높이 자료)', font=F(20), fill='black', stroke_width=3, stroke_fill='white')
    im.save(WS/f'Editing/22-7/{name}.png'); print(name, int(cl.sum()))
pic("새벽녘_외벽", 2200, 4200, 2500, 4100, .5)

