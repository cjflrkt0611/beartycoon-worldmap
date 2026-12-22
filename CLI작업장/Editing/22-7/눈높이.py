"""외벽 눈높이 그림: 바깥 들에서 벽을 봄 + 벽 위 비스듬히. 세계 읽기만."""
import sys, importlib.util, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('C', WS/'Source/12-13_공통.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import b94_lib as L
AR = Path(L.AR); H = np.load(WS/'Editing/15-1/모자이크_1218.npz', allow_pickle=True)['hg']
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
S0 = [('새벽녘 남벽', (3000, 3790), (3000, 3660)), ('새벽녘 동벽', (3900, 3300), (3770, 3300)), ('새벽녘 북벽', (3000, 2620), (3000, 2740)), ('새벽녘 서벽', (2380, 3300), (2520, 3300))]
S_ = [
     ('바람 남 고원 남벽', (5050, 2480), (5050, 2370)), ('바람 북동 고원 동벽', (5760, 1500), (5640, 1500)), ('바람 서 고원 서벽', (4110, 1920), (4230, 1920)), ('바람 가운데 고원 북벽', (5000, 1520), (5000, 1640))]
S = [('바람 남 고원 남벽', (5050, 2520), (5050, 2370)), ('바람 북동 고원 동벽', (5800, 1500), (5640, 1500)), ('바람 서 고원 서벽', (4060, 1920), (4230, 1920)), ('바람 가운데 고원 북벽', (5000, 1480), (5000, 1640)), ('바람 남동 고원 동벽', (5650, 2150), (5520, 2150)), ('바람 북서 고원 서벽', (4420, 1460), (4560, 1460))]
if len(sys.argv) > 1 and sys.argv[1] == '새벽녘': S = S0
UP = int(sys.argv[2]) if len(sys.argv) > 2 else 0
out = []
for name, (ex, ez), (tx, tz) in S:
    gy = int(H[ez, ex]); ty = int(H[tz, tx])
    x0, x1 = min(ex, tx)-170, max(ex, tx)+170; z0, z1 = min(ez, tz)-170, max(ez, tz)+170
    V = C.load_box(AR, x0, x1, z0, z1, -20, 300)
    im = C.eye_img(V, (x0, -20, z0), (ex+.5, gy+1.7+UP, ez+.5), (tx, (gy+ty)/2+10, tz), size=(640, 360), fov=80, maxd=300)
    d = ImageDraw.Draw(im); d.text((8, 6), f'{name}  눈 {ex},{gy},{ez}', font=F(18), fill='black', stroke_width=3, stroke_fill='white'); out.append(im); print(name, gy, ty, flush=True)
W = Image.new('RGB', (640*2+8, (360+8)*((len(out)+1)//2)), 'white')
for i, im in enumerate(out): W.paste(im, ((i % 2)*648, (i//2)*368))
W.save(WS/f'Editing/22-7/외벽_눈높이_{sys.argv[1] if len(sys.argv)>1 else "바람"}.png')
