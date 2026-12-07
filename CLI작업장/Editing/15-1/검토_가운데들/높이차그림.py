"""높이차그림 <자리...> : 설치 전(백업)→지금 땅 높이 차를 위에서 본 그림(빨강=높아짐, 파랑=낮아짐), 한 장에 붙임"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.argv_ = sys.argv[:]
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(Path(__file__).parent))
import b31_io as io, b94_lib as L
R = {r['자리']: r for r in json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']}
BK = WS/'백업/15-0/가운데들_전/region'
def H(V):
    K = [k.split(':')[-1].split('[')[0] for k in io.REG.keys]
    skip = np.array([n in ('air', 'cave_air', 'water') or n.endswith(('_leaves', '_log', '_wood', 'grass', 'fern', 'flower', 'bush', 'litter', 'petals', 'snow')) for n in K])
    s = ~skip[V]; return (383 - np.argmax(s[::-1], 0))
tiles = []
for tag in sys.argv_[1:]:
    r = R[tag]; cx, cz = r['x'], r['z']; rad = 32
    V, (X0, Z0) = L.read_box(cx - rad, cz - rad, cx + rad, cz + rad); B, _ = L.read_box(cx - rad, cz - rad, cx + rad, cz + rad, base=BK)
    sl = (slice(cz - rad - Z0, cz + rad + 1 - Z0), slice(cx - rad - X0, cx + rad + 1 - X0))
    d = (H(V) - H(B))[sl].astype(float)
    img = np.full(d.shape + (3,), 230, np.uint8)
    img[d > 0] = np.stack([np.full((d > 0).sum(), 255), 200 - np.clip(d[d > 0], 0, 4) * 45, 200 - np.clip(d[d > 0], 0, 4) * 45], 1).astype(np.uint8)
    img[d < 0] = np.stack([200 - np.clip(-d[d < 0], 0, 4) * 45, 200 - np.clip(-d[d < 0], 0, 4) * 45, np.full((d < 0).sum(), 255)], 1).astype(np.uint8)
    im = Image.fromarray(img).resize((d.shape[1] * 5, d.shape[0] * 5), Image.NEAREST); ImageDraw.Draw(im).text((3, 3), tag, fill=(0, 0, 0)); tiles.append(im)
W = sum(t.width for t in tiles) + 10 * len(tiles); out = Image.new('RGB', (W, max(t.height for t in tiles)), (255, 255, 255)); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width + 10
fn = WS/'Preview/15-1/검토_가운데들_기계둔덕_높이차.png'; out.save(fn); print(fn)
