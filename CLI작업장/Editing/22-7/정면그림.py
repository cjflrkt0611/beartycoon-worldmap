"""북쪽 정면 음영(빛은 북서 위): 원래 / 지금 정본(튀어나온 판) / 새 목록. python 정면그림.py <구간> <백업리전> [x0 x1 z0 z1]"""
import sys, json, importlib.util, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); sp = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
import b94_lib as L, b31_io as io
nm, bk = sys.argv[1:3]; x0, x1, z0, z1 = map(int, sys.argv[3:7]) if len(sys.argv) > 6 else (4780, 5290, 1500, 1720); Y0, Y1 = -10, 185
A = C.load_box(Path(bk), x0, x1, z0, z1, Y0, Y1); B = C.load_box(Path(L.AR), x0, x1, z0, z1, Y0, Y1); N = A.copy()
for e in json.load(open(WS/f'QA/22-7/{nm}.json', encoding='utf8')):
    if x0 <= e['x'] < x1 and z0 <= e['z'] < z1: N[e['y']-Y0, e['z']-z0, e['x']-x0] = io.REG.idx[e['후']] if hasattr(io.REG, 'idx') and e['후'] in io.REG.idx else io.REG.keys.index(e['후']) if e['후'] in io.REG.keys else io.REG.get(e['후'].split('[')[0].split(':')[-1])
T = C.tables(); col = np.array([C.color_of(n) for n in io.REG.names]+[(0, 0, 0)], np.float32); out = []
for t, V in (('원래', A), ('지금 정본(튀어나온 판)', B), ('새로 만든 것', N)):
    s = ~(T['air'][V] | T['plant'][V] | T['tree'][V]); hit = s.any(1); d = np.where(hit, np.argmax(s, 1), s.shape[1]).astype(float)      # d[y, x] 북에서 첫 단단한 칸
    gy, gx = np.gradient(d); sh = np.clip(.78-gx*.10+np.clip(gy, -3, 3)*.10, .3, 1.25); ao = np.clip(1-(d-ndi.minimum_filter(d, (1, 9)))*.035, .45, 1)
    up = np.zeros_like(hit); up[:-1] = hit[:-1] & (d[1:] > d[:-1]); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; c = col[V[yy, np.clip(d, 0, s.shape[1]-1).astype(int), xx]]*(sh*ao)[..., None]; c[~hit] = (150, 190, 235)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)[::-1, ::-1]).resize((d.shape[1]*2, d.shape[0]*2), 0); ImageDraw.Draw(im).text((8, 6), t, font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 22), fill='black', stroke_width=3, stroke_fill='white'); out.append(im)
im = Image.new('RGB', (out[0].width, (out[0].height+6)*3), 'white'); [im.paste(o, (0, i*(o.height+6))) for i, o in enumerate(out)]; im.save(WS/f'Editing/22-7/{nm}_정면.png')
