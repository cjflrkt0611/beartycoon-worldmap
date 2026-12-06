"""14-3 위에서 본 전후 그림(읽기만). 실행: python -I -X utf8 Source/14-3_그림.py before=리전 after=리전 out=파일이름"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
ZONES = [('북쪽 마을(돌집·샘·직조·사당)', 5320, 1390, 5530, 1550), ('남쪽 마을(문·대장간·교역소·창고·도자기·관측소)', 5340, 2000, 5570, 2240),
         ('서쪽(사당·뱀 석상·마을 문·활공 발판)', 4420, 1340, 4900, 1990)]
ft = ImageFont.truetype('malgun.ttf', 18)
rows = []
for nm, x0, z0, x1, z1 in ZONES:
    k = 2 if (x1 - x0) < 300 else 1
    pair = []
    for key in ('before', 'after'):
        V, (vx, vz) = L.read_box(x0, z0, x1, z1, base=Path(ARG[key]))
        im = g.top_img(V[:, z0 - vz:z1 - vz, x0 - vx:x1 - vx]); pair.append(im.resize((im.width * k, im.height * k), Image.NEAREST)); del V
    rows.append((f'{nm}  X{x0}–{x1} Z{z0}–{z1}', pair))
W = max(p[0].width for _, p in rows); Ht = sum(p[0].height + 30 for _, p in rows) + 36
cv = Image.new('RGB', (W * 2 + 10, Ht), (250, 250, 250)); d = ImageDraw.Draw(cv)
d.text((8, 6), ARG.get('title', '왼쪽: 전 / 오른쪽: 후 (위 = 북)'), fill=(0, 0, 0), font=ft)
y = 36
for t, (a, b) in rows:
    d.text((8, y), t, fill=(0, 0, 0), font=ft); cv.paste(a, (0, y + 26)); cv.paste(b, (W + 10, y + 26)); y += a.height + 30
(WS/'Preview/14-3').mkdir(parents=True, exist_ok=True); cv.save(WS/'Preview/14-3'/ARG.get('out', '바람걷기_전후.png')); print('저장', cv.size)
