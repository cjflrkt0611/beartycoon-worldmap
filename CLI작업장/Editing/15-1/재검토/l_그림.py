"""재검토 그림: 전(첫 백업)/후(정본) 위에서 본 그림 나란히. python l_그림.py 이름 x0 z0 x1 z1 배율 [top|bed] [표시목록json]
bed = 물·식물을 지우고 바닥을 그림. 표시목록 = [[x,z],...] 후 그림에 빨간 테두리"""
import sys, json, importlib.util
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
from PIL import Image, ImageDraw
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
name = sys.argv[1]; x0, z0, x1, z1, sc = map(int, sys.argv[2:7]); mode = sys.argv[7] if len(sys.argv) > 7 else 'top'
marks = json.load(open(sys.argv[8], encoding='utf8')) if len(sys.argv) > 8 else []
ims = []
for w in ('before', 'after'):
    V, (X0, Z0) = read_box(x0, z0, x1, z1, w); T = S.tables()
    V = V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
    if mode == 'bed':
        V = V.copy(); V[T['fluid'][V] | T['plant'][V]] = io.AIR
    im = G.top_img(V).resize(((x1-x0+1)*sc, (z1-z0+1)*sc), Image.NEAREST)
    if w == 'after' and marks:
        d = ImageDraw.Draw(im)
        for x, z in marks:
            if x0 <= x <= x1 and z0 <= z <= z1:
                px, pz = (x-x0)*sc, (z-z0)*sc; d.rectangle([px, pz, px+sc-1, pz+sc-1], outline=(255, 0, 0))
    ims.append(im)
W = ims[0].width; H = ims[0].height
vert = W > H*1.6
out = Image.new('RGB', (W, H*2+40) if vert else (W*2+10, H+20), (255, 255, 255)); d = ImageDraw.Draw(out)
if vert:
    out.paste(ims[0], (0, 20)); out.paste(ims[1], (0, H+40)); d.text((4, 4), f'before  x{x0}-{x1} z{z0}-{z1} {mode}', fill=(0, 0, 0)); d.text((4, H+24), 'after (정본)', fill=(0, 0, 0))
else:
    out.paste(ims[0], (0, 20)); out.paste(ims[1], (W+10, 20)); d.text((4, 4), f'before | after  x{x0}-{x1} z{z0}-{z1} {mode}', fill=(0, 0, 0))
P = WS/'Preview/15-1'; P.mkdir(parents=True, exist_ok=True)
fn = P/f'재검토_{name}.png'; out.save(fn); print(fn, out.size)
