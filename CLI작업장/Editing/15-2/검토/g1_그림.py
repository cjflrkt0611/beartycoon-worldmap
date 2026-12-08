"""15-2 독립검토 그림(읽기만): 자리마다 전(흙길_전 백업)/후(정본) 위에서 본 그림. 노란 점 = 길 지도 칸 가장자리, 빨간 테두리 = 지정 표시.
python g1_그림.py <출력.png> name:x:z:w[:mark] ..."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
import b31_io as io
BK = WS/'백업/15-2/흙길_전/region'
D = np.load(WS/'Editing/15-2/길지도.npz'); SRC = D['SRC'] > 0
def load(base, x0, z0, w, h):
    x0 -= x0 % 16; z0 -= z0 % 16; w += (-w) % 16; h += (-h) % 16
    V = np.full((384, h, w), io.AIR, np.int32); cache = {}
    for cz in range(h//16):
        for cx in range(w//16):
            X, Z = x0+cx*16, z0+cz*16; fn = f'r.{X//512}.{Z//512}.mca'; f = base/fn
            if not f.exists(): f = G.AR/fn
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
    return V, x0, z0
try: ft = ImageFont.truetype('malgun.ttf', 16)
except Exception: ft = None
out = sys.argv[1]; rows = []
for spec in sys.argv[2:]:
    p = spec.split(':'); name, cx, cz, w = p[0], int(p[1]), int(p[2]), int(p[3]); outline = len(p) > 4
    A, ax, az = load(BK, cx-w//2, cz-w//2, w, w); B, _, _ = load(G.AR, cx-w//2, cz-w//2, w, w)
    s = max(3, 480//A.shape[2])
    ims = []
    for V in (A, B):
        im = G.top_img(V).resize((V.shape[2]*s, V.shape[1]*s), Image.NEAREST); d = ImageDraw.Draw(im)
        if outline:
            sub = SRC[az:az+V.shape[1], ax:ax+V.shape[2]]
            e = sub & ~(np.roll(sub, 1, 0) & np.roll(sub, -1, 0) & np.roll(sub, 1, 1) & np.roll(sub, -1, 1))
            for z, x in zip(*np.nonzero(e)): d.point((x*s+s//2, z*s+s//2), fill=(255, 230, 0))
        # 가운데 표시
        m = (cx-ax)*s, (cz-az)*s; d.rectangle([m[0]-s*2, m[1]-s*2, m[0]+s*3, m[1]+s*3], outline=(255, 0, 0))
        ims.append(im)
    row = Image.new('RGB', (ims[0].width*2+10, ims[0].height+24), (255, 255, 255)); row.paste(ims[0], (0, 24)); row.paste(ims[1], (ims[0].width+10, 24))
    ImageDraw.Draw(row).text((4, 2), f'{name}  x{ax}-{ax+A.shape[2]} z{az}-{az+A.shape[1]}  왼쪽 전 / 오른쪽 후  (빨간 네모 = {cx},{cz})', fill=(0, 0, 0), font=ft)
    rows.append(row); print(name, flush=True)
W = max(r.width for r in rows); im = Image.new('RGB', (W, sum(r.height+8 for r in rows)), (255, 255, 255)); y = 0
for r in rows: im.paste(r, (0, y)); y += r.height+8
im.save(out); print(out)
