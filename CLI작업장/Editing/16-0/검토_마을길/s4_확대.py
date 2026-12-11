"""확대 그림(읽기만): python -I -X utf8 s4_확대.py <마을> x0 z0 x1 z1 <이름>  → Preview/16-0/검토_마을길_확대_<이름>.png
전(백업) / 후(정본) / 진단, 각 칸에 높이 숫자(후 길 칸 윗면)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], sys.argv[1], '위'] + sys.argv[2:]
VIL = sys.argv[1]; bx0, bz0, bx1, bz1 = [int(v) for v in sys.argv[3:7]]; NAME = sys.argv[7]
import importlib.util
spec = importlib.util.spec_from_file_location('s3', HERE/'s3_그림.py')
src = (HERE/'s3_그림.py').read_text(encoding='utf8').split("if WHAT == '위':")[0]
g = {'__file__': str(HERE/'s3_그림.py'), '__name__': 's3x'}; exec(compile(src, 's3', 'exec'), g)
X0, Z0, P, D, top, label, hstack, vstack, FN = g['X0'], g['Z0'], g['P'], g['D'], g['top'], g['label'], g['hstack'], g['vstack'], g['FN']
bx = (bx0-X0, bz0-Z0, bx1-X0, bz1-Z0); W = bx[2]-bx[0]; Hh = bx[3]-bx[1]; sc = max(4, min(1100//W, 900//Hh))
def crop(arr):
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255))).crop(bx).resize((W*sc, Hh*sc), Image.NEAREST)
a = crop(top('B')); b = crop(top('C'))
dg = top('C')*0.6+80*0.4; dg[P & D['GC']] = (40, 200, 60); dg[P & ~D['GC']] = (230, 30, 30); dg[D['B32']] = (255, 0, 255); dg[D['THIN']] = (0, 120, 255)
if (HERE/f's6_{VIL}.npz').exists(): dg[np.load(HERE/f's6_{VIL}.npz')['GAP']] = (255, 120, 0)
c = crop(dg); dd = ImageDraw.Draw(c); f = FN(max(8, sc-3))
H = D['H']; gC = D['gC']
for zi in range(bx[1], bx[3]):
    for xi in range(bx[0], bx[2]):
        if sc >= 9:
            v = H[zi, xi] if P[zi, xi] else gC[zi, xi]+1
            if not np.isnan(v): dd.text(((xi-bx[0])*sc+1, (zi-bx[1])*sc), (f'{v:.1f}'[-4:] if P[zi, xi] else str(int(v))[-2:]), fill=(255, 255, 255) if P[zi, xi] else (40, 40, 40), font=f)
for im in (a, b, c):
    d_ = ImageDraw.Draw(im); ft = FN(12)
    for v in range((bx0//10+1)*10, bx1, 10): d_.text(((v-bx0)*sc, 0), str(v), fill=(255, 255, 0), font=ft, stroke_width=1, stroke_fill=(0, 0, 0))
    for v in range((bz0//10+1)*10, bz1, 10): d_.text((0, (v-bz0)*sc), str(v), fill=(255, 255, 0), font=ft, stroke_width=1, stroke_fill=(0, 0, 0))
im = vstack([hstack([label(a, f'{NAME} 전', 14), label(b, '후', 14)]), label(c, '진단(초록 이어진 길, 빨강 끊긴 길, 파랑 가는 칸, 자홍 B32, 주황 문→모임 걸음이 길 밖) 숫자 = 길 윗면 높이(흰), 지면 윗면 끝 두 자리(검정)', 13)])
p = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/f'검토_마을길_확대_{NAME}.png'; im.save(p); print(p)
