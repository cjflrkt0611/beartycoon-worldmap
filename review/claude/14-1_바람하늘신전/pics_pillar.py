"""14-1 기둥 신전 샘플 3차 3종 그림. 실행: python -I -X utf8 pics_pillar.py"""
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import pics as P
import wind_sky_pillar as K, pipe09
from kit import render
OUT = os.path.join(HERE, 'out_샘플3'); os.makedirs(OUT, exist_ok=True)
P.sl.COL.update({'polished_andesite': (150, 152, 150), 'andesite': (136, 136, 136), 'stone_bricks': (124, 122, 120), 'grass_block': (110, 150, 70),
                 'moss_block': (90, 120, 50), 'smooth_stone': (165, 165, 160), 'calcite': (226, 224, 218), 'water': (60, 110, 200),
                 'hay_block': (200, 170, 50), 'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (112, 110, 108),
                 'gold_block': (240, 200, 60), 'waxed_oxidized_cut_copper': (80, 160, 130), 'lapis_block': (40, 70, 170),
                 'blue_terracotta': (74, 60, 92), 'light_blue_terracotta': (114, 108, 138), 'yellow_terracotta': (186, 133, 35),
                 'orange_terracotta': (162, 84, 38), 'sea_lantern': (200, 225, 220), 'shroomlight': (240, 150, 70), 'polished_diorite': (200, 200, 202),
                 'chiseled_stone_bricks': (118, 118, 118), 'dirt': (134, 96, 67), 'mud': (60, 57, 60), 'stone': (125, 125, 125), 'dark_oak_planks': (66, 43, 20)})
P.sl.COL.update({'tuff': (108, 109, 102), 'cobblestone': (122, 122, 122), 'mossy_cobblestone': (100, 118, 92), 'short_grass': (110, 150, 70)})
CEN = {'qa': (12, -12), 'qb': (4, -16), 'qc': (8, -14)}
tops = []
for key, title, fn in K.SAMPLES:
    b, _ = pipe09.build(('바람(마야)', key, title, fn))
    B = b.b
    ys = [k[1] for k in B]
    tag = key[-1].upper()
    tops.append(P.top_img(B, 1, f'{title} (꼭대기 세계 Y{241 + max(ys)})'))
    near = P.shell({k: v for k, v in B.items() if abs(k[0]) <= 140 and abs(k[2]) <= 95 and k[1] >= 20})
    render(near, os.path.join(OUT, f'{tag}_전체_등각.png'), b.name, a=4)
    c = CEN[key[-2:]]
    if c is None:
        top = max(ys)
        alt = [k for k, v in B.items() if v.startswith('lantern') and k[1] >= 60]
        c = (alt[0][0], alt[0][2]) if alt else (50, -20)
    cx, cz = c
    pk = P.shell({k: v for k, v in B.items() if abs(k[0] - cx) <= 62 and abs(k[2] - cz) <= 62 and k[1] >= 20})
    render(pk, os.path.join(OUT, f'{tag}_신전_가까이.png'), b.name + ' — 신전 가까이', a=6)
    print(key, flush=True)
can = Image.new('RGB', (max(i.width for i in tops), sum(i.height + 10 for i in tops)), (255, 255, 255))
y = 0
for im in tops:
    can.paste(im, (0, y)); y += im.height + 10
can.save(os.path.join(OUT, '0_위에서_샘플3.png'))
print('끝')
