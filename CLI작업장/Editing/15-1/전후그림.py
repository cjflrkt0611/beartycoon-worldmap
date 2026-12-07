"""15-1 전/후 위에서 본 그림(읽기만): 고침 목록 json 에서 칸이 몰린 자리를 골라 백업 vs 정본을 나란히. 바뀐 칸은 빨간 테두리.
python -I -X utf8 전후그림.py <고침.json> <백업 region> <출력.png> [자리 수=6] [창=48]"""
import sys, json, importlib.util, collections
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
fx, bk, outp = sys.argv[1], Path(sys.argv[2]), sys.argv[3]; K = int(sys.argv[4]) if len(sys.argv) > 4 else 6; W = int(sys.argv[5]) if len(sys.argv) > 5 else 48
cells = json.load(open(fx, encoding='utf8'))['칸']
c = collections.Counter((x['x']//W, x['z']//W) for x in cells)
picks = [k for k, _ in c.most_common(K*4)][::4][:K]
rows = []
for (bx, bz) in picks:
    x0, z0 = bx*W-8, bz*W-8; w = W+16
    A, ax, az = G.load(bk, x0, z0, w, w); B, _, _ = G.load(G.AR, x0, z0, w, w)
    s = 6
    ia = G.top_img(A).resize((A.shape[2]*s, A.shape[1]*s), Image.NEAREST); ib = G.top_img(B).resize((B.shape[2]*s, B.shape[1]*s), Image.NEAREST)
    d = ImageDraw.Draw(ib)
    for x in cells:
        if ax <= x['x'] < ax+A.shape[2] and az <= x['z'] < az+A.shape[1]:
            px, pz = (x['x']-ax)*s, (x['z']-az)*s; d.rectangle([px, pz, px+s-1, pz+s-1], outline=(255, 0, 0))
    row = Image.new('RGB', (ia.width*2+10, ia.height+16), (255, 255, 255)); row.paste(ia, (0, 16)); row.paste(ib, (ia.width+10, 16))
    ImageDraw.Draw(row).text((4, 2), f'before / after  x{ax}-{ax+A.shape[2]} z{az}-{az+A.shape[1]}', fill=(0, 0, 0)); rows.append(row)
im = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), (255, 255, 255)); y = 0
for r in rows: im.paste(r, (0, y)); y += r.height
im.save(outp); print(outp, picks)
