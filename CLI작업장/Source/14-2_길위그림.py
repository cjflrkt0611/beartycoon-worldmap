"""14-2 길 위에서 본 전후(읽기만). 실행: python -I -X utf8 Source/14-2_길위그림.py after=리전 before=리전"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); TREES = ARG.get('trees') == '1'
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
ZONES = [('황혼 진입로', 2560, 1780, 2760, 1950), ('운석호 서쪽·호숫가 사당', 2660, 1440, 2860, 1610), ('황혼 가운데 큰길', 2980, 1250, 3180, 1420),
         ('사이 고개(황혼→툰드라)', 3580, 1380, 3780, 1550), ('툰드라 성채 남문', 4350, 700, 4550, 870), ('툰드라 결빙 협곡 쪽', 3880, 820, 4080, 990)]
ft = ImageFont.truetype('malgun.ttf', 18)
tiles = []
for nm, x0, z0, x1, z1 in ZONES:
    pair = []
    for k in ('before', 'after'):
        V, (vx, vz) = L.read_box(x0, z0, x1, z1, base=Path(ARG[k]))
        hide = np.array([n.endswith('_leaves') or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) for n in io.REG.names])
        if not TREES: V[hide[V]] = io.AIR
        im = g.top_img(V[:, z0 - vz:z1 - vz, x0 - vx:x1 - vx]); pair.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST))
    tiles.append((f'{nm}  X{x0}–{x1} Z{z0}–{z1}', pair))
w, h = tiles[0][1][0].size
cv = Image.new('RGB', (w * 2 + 10, len(tiles) * (h + 30) + 36), (250, 250, 250)); d = ImageDraw.Draw(cv)
d.text((8, 6), ('위에서 본 길·나무(위 = 북, 1칸 = 2화소, 잎 색은 그림에선 한 가지 — 게임에선 바이옴 단풍색) — 왼쪽: 지금 정본 / 오른쪽: 길·나무 뒤' if TREES else '위에서 본 길(나무 뺌, 위 = 북, 1칸 = 2화소) — 왼쪽: 지금 정본 / 오른쪽: 길 깐 뒤'), fill=(0, 0, 0), font=ft)
for k, (t, (a, b)) in enumerate(tiles):
    y0 = 36 + k * (h + 30); d.text((8, y0), t, fill=(0, 0, 0), font=ft); cv.paste(a, (0, y0 + 26)); cv.paste(b, (w + 10, y0 + 26))
cv.save(WS/f'Preview/14-2/{"나무" if TREES else "길"}_위에서_전후.png'); print('저장', cv.size)
