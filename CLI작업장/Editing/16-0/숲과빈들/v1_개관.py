"""판독 개관 그림(읽기만, 스크래치 확인용). python -I -X utf8 v1_개관.py <이름> <출력png>"""
import sys
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\숲과빈들')
import c0_공통 as C
nm, out = sys.argv[1], sys.argv[2]
d = C.load(nm); SZ, SX = d['G'].shape
B, n = C.box_mask(d['X0'], d['Z0'], SZ, SX, 0)
ex = [(B, (1, 0, 1))]
if nm == '바람':
    A, cnt = C.abcd_mask(d['X0'], d['Z0'], SZ, SX); ex.append((A, (1, 0.5, 0))); print(cnt)
    ex.append((d['G'] >= 175, (0.9, 0.8, 0.5)))
ex.append((d['SNOW'], (1, 1, 1)))
im = C.hill(d['G'], d['WAT'], d['TREE'], d['ART'], d['PATH'], ex)
k = 0.6 if max(SX, SZ) > 1000 else 1.0
im = im.resize((int(SX*k), int(SZ*k)))
C.grid(im, d['X0'], d['Z0'], k)
im.save(out); print('상자', n, '높이', int(d['G'].min()), int(d['G'].max()))
