"""보정 전/후 위에서 본 그림(사막). python -I -X utf8 m6b_보정그림.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
import mg_lib as M
S = np.load(M.HERE/'보정2d_사막.npz', allow_pickle=True); X0, Z0 = [int(v) for v in S['origin']]
T = S['T']; TB = S['TB']; ADD = S['ADD']; REV = S['REV']
nmz = np.vectorize(lambda k: k.split('[')[0].replace('minecraft:', ''))(TB)
def col(n): return M.COL2.get(n) or M.color_of(n)
U = {n: col(n) for n in np.unique(nmz)}
def img(names, hl):
    rgb = np.zeros(names.shape+(3,), np.float32)
    for n, c in U.items(): rgb[names == n] = c
    rgb[names == 'cut_red_sandstone'] = M.COL2['cut_red_sandstone']; rgb[names == 'sand'] = M.COL2['sand']
    s = M.shade(T)[..., None]; out = rgb*(0.55+0.6*s)
    for m, c, a in hl: out = np.where(m[..., None], out*(1-a)+np.array(c, np.float32)*a, out)
    im = Image.fromarray(np.uint8(np.clip(out, 0, 255))); sc = 3.6
    im = im.resize((int(im.width*sc), int(im.height*sc)), Image.NEAREST); d = ImageDraw.Draw(im); f = M.FN(13, True)
    for r in M.records():
        if 50 <= r['i'] <= 60: d.text(((r['x0']-X0)*sc, (r['z0']-Z0)*sc-16), f"{r['i']} {r['이름']}", fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    M.ticks(im, X0, Z0, sc, 50); return im
before = img(nmz, [])
after_n = nmz.copy(); after_n[ADD] = 'cut_red_sandstone'; after_n[REV] = 'sand'
edge = lambda m: nd.binary_dilation(m) & ~m
after = img(after_n, [(edge(ADD), (255, 120, 0), 0.9), (edge(REV), (0, 200, 255), 0.9)])
a = M.label(before, '사막 보정 전(지금 정본) — 붉은 사암 = 1차에 쓴 길')
b = M.label(after, '보정 후 — 주황 테 = 더한 길(잇기 셋·폭 2·굽이), 하늘색 테 = 굽이 밖 옛 칸을 모래로', size=15)
im = M.vstack([a, b]); p = M.PV/'마을길보정_위_사막.png'; im.save(p); print(p, im.size)
