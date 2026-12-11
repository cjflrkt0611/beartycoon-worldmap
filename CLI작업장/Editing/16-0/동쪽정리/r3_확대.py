"""동해안 전후 지도에서 만·곶 자리 확대(읽기만, 동해안_전후지도.npz)."""
import sys, numpy as np, importlib.util
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
spec = importlib.util.spec_from_file_location('r2', HERE/'r2_동해안그림.py'); r2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r2)
FT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 14)
d = np.load(HERE/'동해안_전후지도.npz'); XA, ZA = [int(v) for v in d['origin']]
I0 = r2.shade(d['H0'], d['C0'], d['W0'] >= d['H0'], None); I1 = r2.shade(d['H1'], d['C1'], d['W1'] >= d['H1'], None)
boxes = [('만A', 5670, 5830, 1320, 1460), ('곶A', 5820, 5960, 1730, 1850), ('만B', 5680, 5860, 1950, 2135), ('곶B·만C', 5730, 5880, 2350, 2600)]
rows = []
for nm, x0, x1, z0, z1 in boxes:
    sc = 3 if (x1-x0) < 170 else 2
    pair = []
    for I, lab in ((I0, '전'), (I1, '후')):
        im = Image.fromarray(I[z0-ZA:z1-ZA, x0-XA:x1-XA]).resize(((x1-x0)*sc, (z1-z0)*sc), Image.NEAREST); dr = ImageDraw.Draw(im)
        dr.text((4, 2), f'{nm} {lab}  x{x0}-{x1} z{z0}-{z1}', fill=(0, 0, 0), font=FT); pair.append(im)
    r = Image.new('RGB', (pair[0].width*2+8, pair[0].height), (255, 255, 255)); r.paste(pair[0], (0, 0)); r.paste(pair[1], (pair[0].width+8, 0))
    r.save(PV/f'동쪽정리_동해안_확대_{nm}.png')
print('확대 끝')
