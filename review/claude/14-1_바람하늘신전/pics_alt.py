"""14-1 하늘 신전 교체 샘플 3종 그림. 실행: python -I -X utf8 pics_alt.py"""
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import pics as P
import wind_sky as W, wind_sky_alt as A, pipe09, check09, passcheck
from kit import render
OUT = os.path.join(HERE, 'out_샘플'); os.makedirs(OUT, exist_ok=True)
P.sl.COL.update({'polished_andesite': (150, 152, 150), 'andesite': (136, 136, 136), 'stone_bricks': (124, 122, 120), 'grass_block': (110, 150, 70),
                 'moss_block': (90, 120, 50), 'smooth_stone': (165, 165, 160), 'calcite': (226, 224, 218), 'water': (60, 110, 200),
                 'hay_block': (200, 170, 50), 'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (112, 110, 108),
                 'gold_block': (240, 200, 60), 'waxed_oxidized_cut_copper': (80, 160, 130), 'lapis_block': (40, 70, 170),
                 'blue_terracotta': (74, 60, 92), 'light_blue_terracotta': (114, 108, 138), 'yellow_terracotta': (186, 133, 35),
                 'orange_terracotta': (162, 84, 38), 'sea_lantern': (200, 225, 220), 'shroomlight': (240, 150, 70), 'polished_diorite': (200, 200, 202),
                 'chiseled_stone_bricks': (118, 118, 118), 'dirt': (134, 96, 67), 'mud': (60, 57, 60), 'stone': (125, 125, 125), 'dark_oak_planks': (66, 43, 20)})
only = sys.argv[1:]
tops = []
for key, title, fn in [('maya_sky_temple', '지금 신전', W.wind_sky_temple)] + A.SAMPLES:
    if only and key not in only and key != 'maya_sky_temple':
        continue
    b, _ = pipe09.build(('바람(마야)', key, title, fn))
    B = b.b
    ys = [k[1] for k in B]
    c = check09.check(B, key)
    print(key, len(B), 'y', min(ys), max(ys), {k: v for k, v in c.items() if k in ('문문제', '유리판', '사다리')}, flush=True)
    tops.append(P.top_img(B, 1, f'{title} (높이 {max(ys) - min(ys) + 1}, 꼭대기 세계 Y{241 + max(ys)})'))
    if key == 'maya_sky_temple':
        continue
    near = P.shell({k: v for k, v in B.items() if abs(k[0]) <= 135 and abs(k[2]) <= 50 and k[1] >= 20})
    render(near, os.path.join(OUT, f'{key[-1].upper()}_가운데_등각.png'), b.name, a=5)
    mid = P.shell({k: v for k, v in B.items() if abs(k[0]) <= 45 and abs(k[2]) <= 45 and k[1] >= 22})
    render(mid, os.path.join(OUT, f'{key[-1].upper()}_가운데_가까이.png'), b.name + ' — 가운데 가까이', a=9)
can = Image.new('RGB', (max(i.width for i in tops), sum(i.height + 10 for i in tops)), (255, 255, 255))
y = 0
for im in tops:
    can.paste(im, (0, y)); y += im.height + 10
can.save(os.path.join(OUT, '0_위에서_지금과_샘플3.png'))
print('끝')
