"""16-0 나무섬흙 14: 쌍둥이 산 지금 모습 그림(읽기만): 위(음영+등고선 10칸), 네 방향 먼 눈높이, 단면.
python -I -X utf8 d2_쌍둥이보기.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
V, (X0, Z0) = L.read_box(1540, 3540, 2079, 4079)
P = vox.surface(V, (X0, Z0), y_lo=40)
keys = np.array(io.REG.keys)
np.savez_compressed(HERE/'d2_쌍둥이겉.npz', xs=P[0], ys=P[1], zs=P[2], keys=keys[P[3]], top=P[4], origin=np.array([X0, Z0]))
tv, ht = vox.topview(V, (X0, Z0))
d = np.load(HERE/'d1_쌍둥이.npz'); H = d['H']
im = tv.resize((tv.width*2, tv.height*2), Image.NEAREST); dr = ImageDraw.Draw(im)
# 등고선 10칸
Hc = H//10
edge = (Hc[1:, :-1] != Hc[:-1, :-1]) | (Hc[:-1, 1:] != Hc[:-1, :-1])
zz, xx = np.nonzero(edge)
for z, x in zip(zz, xx): dr.point((x*2, z*2), fill=(30, 30, 30))
for nm, (x, z) in (('서봉 Y246', (1749, 3775)), ('동봉 Y235', (1838, 3787)), ('연못 분기', (1844, 3865)), ('보스 중심', (1785, 3800))):
    p = ((x-X0)*2, (z-Z0)*2); dr.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], outline='red', width=3); dr.text((p[0]+8, p[1]-8), nm, fill='red', font=FB)
dr.rectangle([((1836-X0)*2, (3828-Z0)*2), ((1952-X0)*2, (3906-Z0)*2)], outline='magenta', width=2); dr.text(((1836-X0)*2, (3906-Z0)*2+2), '사토리 중턱 선반(설정집)', fill='magenta', font=FS)
for g in range(1600, 2080, 100): dr.text(((g-X0)*2, 4), str(g), fill='black', font=FS)
for g in range(3600, 4080, 100): dr.text((4, (g-Z0)*2), str(g), fill='black', font=FS)
dr.text((60, 30), '쌍둥이 산 지금(위에서 봄, 검은 선 = 등고선 10칸)', fill='black', font=FB)
im.save(WS/'Preview/16-0/나무섬흙_쌍둥이_지금_위.png')
rows = []
for yaw, t, cam in ((90, '북(엘프 쪽)에서 남쪽을 봄', (1795, 150, 3420)), (270, '남(늪 쪽)에서 북쪽을 봄', (1795, 150, 4230)),
                    (180, '동에서 서쪽을 봄', (2250, 150, 3800)), (0, '서에서 동쪽을 봄', (1350, 150, 3800))):
    rows.append((t, cam, vox.render(P, cam, yaw, pitch=4, fov=60, W=800, H=480, far=1100)))
out = Image.new('RGB', (1600, 1000), 'white'); dd = ImageDraw.Draw(out)
for i, (t, cam, r) in enumerate(rows):
    out.paste(r, ((i % 2)*800, (i//2)*500+20)); dd.text(((i % 2)*800+5, (i//2)*500), f'{t} (눈 {cam[0]},{cam[1]},{cam[2]})', fill='black', font=FS)
out.save(WS/'Preview/16-0/나무섬흙_쌍둥이_지금_네방향.png'); print('저장')
