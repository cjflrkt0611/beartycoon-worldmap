"""B16 비교 한 장: 통째로 키운 6종(나무 망루 1·2, 순례자 제단, 거석 고리, 기사 성상, 돌무덤) 1배 / 2배(같은 그림 크기로 맞춤 = 디테일 비교)"""
import sys, gzip
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import importlib.util
spec = importlib.util.spec_from_file_location('g2', WS/'Source/09-4_경유2배.py'); g2 = importlib.util.module_from_spec(spec)
sys.argv = ['x', 'plan']; spec.loader.exec_module(g2)
import b31_io as io, b94_render as BR
def ld(p):
    n, r = io.parse(gzip.decompress(Path(p).read_bytes()))
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}; keys = np.array([pal[i] for i in range(max(pal)+1)], object)
    return keys[g2.varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W)]
ITEMS = [('bt_watchtower_a', '전망 망루 1'), ('bt_watchtower_b', '전망 망루 2'), ('bt_way2_w11_pilgrim_altar', '순례자 제단'),
         ('bt_way2_w13_stone_circle', '거석 고리'), ('bt_way2_w7_statue', '기사 성상'), ('bt_way2_w8_cairn', '돌무덤')]
try: F = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
except Exception: F = FS = ImageFont.load_default()
rows = []
for stem, title in ITEMS:
    A = ld(g2.BK/f'{stem}.schem'); B = ld(WS/f'Editing/09-3d/schem/{stem}.schem')
    a = BR.render_iso(A, 8); b = BR.render_iso(B, 4)
    h = max(a.height, b.height) + 36
    cv = Image.new('RGB', (max(a.width + b.width + 60, a.width + 420), h), (255, 255, 255))
    cv.paste(a, (10, 32)); cv.paste(b, (a.width + 50, 32))
    d = ImageDraw.Draw(cv)
    H, L, W = A.shape
    d.text((10, 4), f'{title}  1배 {W}×{L}×{H}', fill=(0, 0, 0), font=F)
    d.text((a.width + 50, 4), f'2배 {2*W}×{2*L}×{2*H} (칸 크기 절반으로 맞춤)', fill=(0, 0, 0), font=F)
    rows.append(cv)
Wt = max(r.width for r in rows)
sheet = Image.new('RGB', (Wt, sum(r.height for r in rows) + 50), (255, 255, 255))
ImageDraw.Draw(sheet).text((10, 10), 'B16 비교: 통째로 키운 6종 — 왼쪽 1배, 오른쪽 2배(같은 크기로 그림, 디테일 차이를 보기 위함). 그림 도구는 울타리·꽃을 네모로 그림', fill=(0, 0, 0), font=FS)
y = 50
for r in rows: sheet.paste(r, (0, y)); y += r.height
out = WS/'Preview/09-3d/B16_1배2배_비교.png'; out.parent.mkdir(parents=True, exist_ok=True)
sheet.save(out); print(out, sheet.size)
