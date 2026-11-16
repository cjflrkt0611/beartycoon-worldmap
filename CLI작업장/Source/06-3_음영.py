"""06-3 높이 음영 자르기(읽기만). 인자: 태그(전|후|설계) 이름 x0 z0 x1 z1 배율 [over]
겹침(over): 인공 빨강, 가로 통나무 주황, 뼈 흰색, 길 보라. 출력 Preview/06-3_조사_<이름>_<태그>.png
실행: python -I Source/06-3_음영.py 전 T9넓게 5200 3100 5750 3650 1.5 over"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
X0, Z0 = 3072, 0
def load(tag):
    A = np.load(ED/f'06-3_{tag}판독.npz'); NM = json.loads((ED/f'06-3_{tag}이름.json').read_text(encoding='utf8'))
    g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
    return g, (fl > g) & ~A['flv'], np.array(NM['블록'])[A['gid']]
def crop(g, water, gname, nm, x0, z0, x1, z1, sc=1.0, over=False, L=None):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    rgb = SH.shade(g[sl], water[sl]).copy()
    if over and L is not None:
        rgb[L['art'][sl]] = (255, 0, 0); rgb[L['hlog'][sl]] = (255, 160, 0); rgb[L['bone'][sl]] = (255, 255, 255)
        if gname is not None: rgb[gname[sl] == 'dirt_path'] = (200, 0, 200)
    im = Image.fromarray(rgb)
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im); f = SH.font(14)
    d.text((4, 4), f'{nm} X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    step = 50 if (x1-x0) <= 800 else 250
    for k in range((x0//step+1)*step, x1, step): d.line([((k-x0)*sc, 0), ((k-x0)*sc, 8)], fill=(255, 255, 0)); d.text(((k-x0)*sc+2, 10), str(k), fill=(255, 255, 0), font=SH.font(10))
    for k in range((z0//step+1)*step, z1, step): d.line([(0, (k-z0)*sc), (8, (k-z0)*sc)], fill=(255, 255, 0)); d.text((10, (k-z0)*sc-6), str(k), fill=(255, 255, 0), font=SH.font(10))
    return im
if __name__ == '__main__':
    tag, nm = sys.argv[1], sys.argv[2]; x0, z0, x1, z1 = map(int, sys.argv[3:7]); sc = float(sys.argv[7]); over = 'over' in sys.argv
    g, w, gn = load(tag)
    L = np.load(ED/'06-3_잠금.npz') if over else None
    crop(g, w, gn, nm, x0, z0, x1, z1, sc, over, L).save(PV/f'06-3_조사_{nm}_{tag}.png')
