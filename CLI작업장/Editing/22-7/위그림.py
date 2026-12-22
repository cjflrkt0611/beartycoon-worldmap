"""목록을 지금 세계에 얹어 위에서 본 전후 음영(높이) + 바뀐 칸 수 지도."""
import sys, json, importlib.util, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L, b31_io as io
name = sys.argv[1]; x0, x1, z0, z1 = map(int, sys.argv[2:6]); Y0, Y1 = -10, 205
V = C.load_box(Path(sys.argv[6]) if len(sys.argv) > 6 else Path(L.AR), x0, x1, z0, z1, Y0, Y1); N = V.copy()
for e in json.load(open(WS/f'QA/22-7/{name}.json', encoding='utf8')):
    if x0 <= e['x'] < x1 and z0 <= e['z'] < z1: N[e['y']-Y0, e['z']-z0, e['x']-x0] = C.parse(e['후']) if hasattr(C, 'parse') else io.REG.idx.get(e['후']) if e['후'] in io.REG.idx else io.REG.get(e['후'].split('[')[0])
T = C.tables()
def shade(VV):
    s = ~(T['air'][VV] | T['plant'][VV]); hg = np.where(s.any(0), s.shape[0]-1-np.argmax(s[::-1], 0), 0).astype(float)
    gy, gx = np.gradient(hg); c = np.clip(hg/215, 0, 1); sh = np.clip(.8+(gx-gy)*.06, .3, 1.3)
    top = VV[np.clip(hg.astype(int), 0, VV.shape[0]-1), np.arange(VV.shape[1])[:, None], np.arange(VV.shape[2])[None]]
    rgb = np.array([C.color_of(n) for n in io.REG.names]+[(0, 0, 0)], np.float32)[top]*sh[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
a, b = shade(V), shade(N); W = a.width; im = Image.new('RGB', (W*2+8, a.height), 'white'); im.paste(a, (0, 0)); im.paste(b, (W+8, 0))
dr = ImageDraw.Draw(im); F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 20)
dr.text((8, 8), f'지금 ({x0},{z0} 북서 모서리)', font=F, fill='black', stroke_width=3, stroke_fill='white'); dr.text((W+16, 8), '다듬은 뒤', font=F, fill='black', stroke_width=3, stroke_fill='white')
im.save(WS/f'Editing/22-7/{name}_위.png')
