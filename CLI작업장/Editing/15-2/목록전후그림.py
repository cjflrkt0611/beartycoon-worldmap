"""15-2 고칠 칸 목록을 세계에 쓰지 않고 메모리에서 얹어 위에서 본 전/후 그림(읽기만).
python -I -X utf8 목록전후그림.py <고침.json> <출력.png> <x,z,창>;<x,z,창>;...  (자리 = 창 가운데)"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
import b31_io as io
cells = json.load(open(sys.argv[1], encoding='utf8'))['칸']; outp = sys.argv[2]
spots = [tuple(int(v) for v in s.split(',')) for s in sys.argv[3].split(';')]
def ps(s):
    if '[' in s: n, p = s[:-1].split('[', 1); return io.REG.get(n, **dict(kv.split('=') for kv in p.split(',')))
    return io.REG.get(s)
rows = []
for cx, cz, w in spots:
    x0, z0 = cx-w//2, cz-w//2
    A, ax, az = G.load(G.AR, x0, z0, w, w); B = A.copy()
    for c in cells:
        if ax <= c['x'] < ax+A.shape[2] and az <= c['z'] < az+A.shape[1]: B[c['y']+64, c['z']-az, c['x']-ax] = ps(c['후'])
    s = max(2, 480//A.shape[2])
    ia = G.top_img(A).resize((A.shape[2]*s, A.shape[1]*s), Image.NEAREST); ib = G.top_img(B).resize((B.shape[2]*s, B.shape[1]*s), Image.NEAREST)
    row = Image.new('RGB', (ia.width*2+10, ia.height+16), (255, 255, 255)); row.paste(ia, (0, 16)); row.paste(ib, (ia.width+10, 16))
    ImageDraw.Draw(row).text((4, 2), f'before / after  x{ax}-{ax+A.shape[2]} z{az}-{az+A.shape[1]}', fill=(0, 0, 0)); rows.append(row)
im = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (255, 255, 255)); y = 0
for r in rows: im.paste(r, (0, y)); y += r.height
im.save(outp); print(outp)
