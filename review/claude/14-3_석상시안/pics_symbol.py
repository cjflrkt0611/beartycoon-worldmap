"""14-3 석상 시안 6종(깃털뱀 Q1–Q3, 바람 상징 W1–W3) 1.7배 그림 + 검사. 실행: python -I -X utf8 pics_symbol.py [key...]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage as nd
import wind_symbol as S, rules, check09, scale17
from pipe09 import norm
from kit import render
import schemlib as sl
sl.COL.update({'green_terracotta': (76, 83, 42), 'lime_terracotta': (103, 117, 53), 'green_concrete': (73, 91, 36), 'oxidized_copper': (82, 162, 132),
               'yellow_concrete': (240, 175, 21), 'calcite': (226, 224, 218), 'smooth_stone': (165, 165, 160), 'polished_andesite': (150, 152, 150),
               'polished_andesite_stairs': (150, 152, 150), 'stone_brick_wall': (122, 122, 122), 'end_rod': (240, 236, 220)})
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
only = set(sys.argv[1:])


def floating(B):
    ks = list(B); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
    a = np.zeros([mx[i] - mn[i] + 1 for i in range(3)], bool)
    for k in ks: a[tuple(k[i] - mn[i] for i in range(3))] = True
    lab, n = nd.label(a, nd.generate_binary_structure(3, 1))
    base = set(lab[:, :max(0, -mn[1]) + 1, :].ravel()) - {0}
    return [(int((lab == c).sum()), tuple(int(v) for v in np.argwhere(lab == c)[0] + mn)) for c in range(1, n + 1) if c not in base]


def elev(B, title, px=9):
    """앞(남쪽에서 북쪽을 봄)·옆(동쪽에서 서쪽을 봄) 입면. 가까운 칸일수록 밝게."""
    ks = list(B); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
    ims = []
    for view in ('front', 'side'):
        W = (mx[0] - mn[0] + 1) if view == 'front' else (mx[2] - mn[2] + 1)
        H = mx[1] - mn[1] + 1
        best = {}
        for (x, y, z), v in B.items():
            n = v.split('[')[0]
            if n in ('air', 'cave_air'): continue
            u, dep = ((x - mn[0], z) if view == 'front' else (mn[2] + (mx[2] - z) - mn[2], x))
            if view == 'side': u = mx[2] - z
            k = (u, y - mn[1])
            if k not in best or dep > best[k][0]: best[k] = (dep, n)
        lo = min(d for d, _ in best.values()); hi = max(d for d, _ in best.values())
        im = Image.new('RGB', (W * px, H * px), (236, 238, 240)); dr = ImageDraw.Draw(im)
        for (u, yy), (dep, n) in best.items():
            c = np.array(sl.COL.get(n, sl.COL.get(n.replace('_stairs', '').replace('_slab', ''), (200, 0, 200))), float)
            c = np.clip(c * (0.72 + 0.4 * (dep - lo) / max(hi - lo, 1)), 0, 255).astype(int)
            X0 = u * px; Y0 = (H - 1 - yy) * px
            dr.rectangle([X0, Y0, X0 + px - 1, Y0 + px - 1], fill=tuple(c), outline=tuple((c * 0.8).astype(int)))
        ims.append(im)
    can = Image.new('RGB', (ims[0].width + ims[1].width + 30, max(i.height for i in ims) + 34), (255, 255, 255))
    d = ImageDraw.Draw(can); d.text((6, 6), title + ' — 왼쪽: 앞(남쪽에서 봄) / 오른쪽: 옆(동쪽에서 봄, 왼쪽 = 남)', fill=(0, 0, 0), font=ImageFont.truetype('malgun.ttf', 16))
    can.paste(ims[0], (0, 30 + can.height - 34 - ims[0].height)); can.paste(ims[1], (ims[0].width + 30, 30 + can.height - 34 - ims[1].height))
    return can


res = {}; paths = []; epaths = []
for key, title, fn in S.SAMPLES:
    if only and key not in only: continue
    b = fn(); rules.apply_rules(b, title, key); norm(b)
    b.b = scale17.scale(b.b, 1.7)
    B = dict(b.b)
    c = check09.check(B, key); fl = floating(B)
    xs = [k[0] for k in B]; ys = [k[1] for k in B]; zs = [k[2] for k in B]
    res[key] = dict(제목=title, 블록=len(B), 크기=f'{max(xs)-min(xs)+1}×{max(zs)-min(zs)+1}×{max(ys)-min(ys)+1}', 뜬덩어리=len(fl), 뜬예=fl[:3],
                    빨강=sum(1 for v in B.values() if v.startswith('red_')), 문문제=c.get('문문제'))
    p = os.path.join(OUT, f'{key[-2:].upper()}.png'); render(B, p, title + ' (1.7배)', a=7); paths.append(p)
    ep = os.path.join(OUT, f'{key[-2:].upper()}_입면.png'); elev(B, title).save(ep); epaths.append(ep)
    print(key, res[key], flush=True)
json.dump(res, open(os.path.join(OUT, '검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if not only:
    ims = [Image.open(p) for p in paths]
    w = max(i.width for i in ims)
    can = Image.new('RGB', (w * 2 + 10, sum(ims[i].height + 8 for i in range(0, 6, 2)) + 50), (255, 255, 255))
    d = ImageDraw.Draw(can); d.text((10, 10), '석상 시안 6종 — 왼쪽: 깃털뱀(케찰코아틀) Q1·Q2·Q3 / 오른쪽: 바람 상징 W1·W2·W3 (모두 1.7배, 앞 = 남쪽)', fill=(0, 0, 0), font=ImageFont.truetype('malgun.ttf', 22))
    y = 50
    for r in range(3):
        a_, b_ = ims[r], ims[r + 3]
        can.paste(a_, (0, y)); can.paste(b_, (w + 10, y)); y += max(a_.height, b_.height) + 8
    can.save(os.path.join(OUT, '석상시안6_모음.png'))
    es = [Image.open(p) for p in epaths]
    w = max(i.width for i in es)
    can = Image.new('RGB', (w * 2 + 20, sum(max(es[r].height, es[r + 3].height) + 10 for r in range(3)) + 50), (255, 255, 255))
    d = ImageDraw.Draw(can); d.text((10, 10), '석상 시안 6종 앞·옆 입면 — 왼쪽: 깃털뱀 Q1·Q2·Q3 / 오른쪽: 바람 상징 W1·W2·W3 (1.7배, 1칸 = 9화소)', fill=(0, 0, 0), font=ImageFont.truetype('malgun.ttf', 22))
    y = 50
    for r in range(3):
        can.paste(es[r], (0, y)); can.paste(es[r + 3], (w + 20, y)); y += max(es[r].height, es[r + 3].height) + 10
    can.save(os.path.join(OUT, '석상시안6_입면.png')); print('모음 저장')
