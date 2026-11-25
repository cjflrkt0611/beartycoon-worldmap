"""09-4c: 09-4b 결함 9종을 같은 시점(남동·북서, 축척 4)으로 다시 그림. 위 = 09-4b 결함 그림(빨강), 아래 = 지금 2배.
실행: python -I -X utf8 fixview.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], 'none']
import check_schem as C
from PIL import Image, ImageDraw
OLD = C.WS/'Preview/09-4b'
for p in sorted(OLD.glob('결함_*.png')):
    stem = p.stem[3:]
    _, O, s2 = C.loadp(C.SCH/f'{stem}.schem')
    a, b = C.BR.render_iso(O, 4, 0), C.BR.render_iso(O, 4, 2)
    old = Image.open(p).convert('RGB')
    w = max(old.width, a.width + b.width + 20)
    cv = Image.new('RGB', (w, old.height + max(a.height, b.height) + 48), (255, 255, 255))
    cv.paste(old, (0, 0))
    y0 = old.height + 24
    cv.paste(a, (0, y0)); cv.paste(b, (a.width + 20, y0))
    ImageDraw.Draw(cv).text((4, old.height + 4), f'{stem} 2x NOW (09-4c)  left: from SE, right: from NW  (top = 09-4b defects in red)', fill=(0, 0, 0))
    cv.save(C.PV/f'고친뒤_{stem}.png'); print('그림', stem)
