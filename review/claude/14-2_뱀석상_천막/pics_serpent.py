"""14-2 뱀 석상 샘플 3종 그림 + 검사. 실행: python -I -X utf8 pics_serpent.py"""
import os, sys, json
from PIL import Image
from scipy import ndimage as nd
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import wind_serpent as S, pipe09, check09
from kit import render
import schemlib as sl
sl.COL.update({'green_terracotta': (76, 83, 42), 'lime_terracotta': (103, 117, 53), 'green_concrete': (73, 91, 36),
               'yellow_concrete': (240, 175, 21), 'calcite': (226, 224, 218), 'smooth_stone': (165, 165, 160), 'polished_andesite': (150, 152, 150)})
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
def comps(B):
    ks = list(B); xs = [k[0] for k in ks]; ys = [k[1] for k in ks]; zs = [k[2] for k in ks]
    a = np.zeros((max(xs)-min(xs)+1, max(ys)-min(ys)+1, max(zs)-min(zs)+1), bool)
    for x, y, z in ks: a[x-min(xs), y-min(ys), z-min(zs)] = True
    lab, n = nd.label(a, nd.generate_binary_structure(3, 1))
    base = set(lab[:, 0, :].ravel()) - {0}
    return n, n - len(base)
res = {}; paths = []
for key, title, fn in S.SAMPLES:
    b, _ = pipe09.build(('바람(마야)', key, title, fn))
    B = dict(b.b)
    c = check09.check(B, key); n, fl = comps(B)
    xs = [k[0] for k in B]; ys = [k[1] for k in B]; zs = [k[2] for k in B]
    res[key] = dict(제목=title, 블록=len(B), 크기=f'{max(xs)-min(xs)+1}×{max(zs)-min(zs)+1}×{max(ys)-min(ys)+1}', 덩어리=n, 바닥안닿는덩어리=fl,
                    문문제=c.get('문문제'), 유리판=c.get('유리판'), 사다리=c.get('사다리'))
    p = os.path.join(OUT, f'뱀_{key[-1].upper()}.png'); render(B, p, title, a=9); paths.append(p)
    print(key, res[key], flush=True)
json.dump(res, open(os.path.join(OUT, '뱀_검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
ims = [Image.open(p) for p in paths]
can = Image.new('RGB', (max(i.width for i in ims), sum(i.height + 8 for i in ims)), (255, 255, 255)); y = 0
for im in ims: can.paste(im, (0, y)); y += im.height + 8
can.save(os.path.join(OUT, '뱀석상_샘플3_모음.png')); print('끝')
