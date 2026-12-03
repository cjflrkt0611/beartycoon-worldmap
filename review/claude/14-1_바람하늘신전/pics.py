"""14-1 바람 하늘 신전 그림: 위에서 본 전체(옛 대신전과 나란히), 가운데 등각, 탑 단면, 해·달 제단, 설원 성소·교회.
실행: python -I -X utf8 pics.py"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import wind_sky as W
import maya
from kit import render
import schemlib as sl
from schemlib import name_of, color
OUT = os.path.join(HERE, 'out')
FONT = ImageFont.truetype('malgun.ttf', 22)


def top_img(B, scale=2, title=''):
    tops = {}
    for (x, y, z), s in B.items():
        if y > tops.get((x, z), (-99, ''))[0]:
            tops[(x, z)] = (y, s)
    xs = [k[0] for k in tops]; zs = [k[1] for k in tops]
    X0, Z0 = min(xs), min(zs)
    w, h = max(xs) - X0 + 1, max(zs) - Z0 + 1
    a = np.full((h, w, 3), 236, np.uint8)
    hy = np.full((h, w), -10.0)
    for (x, z), (y, s) in tops.items():
        a[z - Z0, x - X0] = color(name_of(s))
        hy[z - Z0, x - X0] = y
    gy, gx = np.gradient(hy)
    shade = np.clip(1 - 0.08 * (gx + gy), 0.6, 1.3)[..., None]
    a = np.clip(a * shade * (0.75 + 0.35 * np.clip(hy, 0, 95)[..., None] / 95), 0, 255).astype(np.uint8)
    im = Image.fromarray(a).resize((w * scale, h * scale), Image.NEAREST)
    can = Image.new('RGB', (im.width, im.height + 40), (255, 255, 255)); can.paste(im, (0, 40))
    ImageDraw.Draw(can).text((10, 8), title, fill=(0, 0, 0), font=FONT)
    return can


def shell(B):
    S = set(B)
    out = {}
    for (x, y, z), s in B.items():
        if any((x + dx, y + dy, z + dz) not in S for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            out[(x, y, z)] = s
    return out


if __name__ == '__main__':
    sl.COL.update({'polished_andesite': (150, 152, 150), 'andesite': (136, 136, 136), 'stone_bricks': (124, 122, 120), 'grass_block': (110, 150, 70),
                   'moss_block': (90, 120, 50), 'smooth_stone': (165, 165, 160), 'calcite': (226, 224, 218), 'water': (60, 110, 200),
                   'hay_block': (200, 170, 50), 'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (112, 110, 108),
                   'gold_block': (240, 200, 60), 'waxed_oxidized_cut_copper': (80, 160, 130), 'lapis_block': (40, 70, 170),
                   'blue_terracotta': (74, 60, 92), 'light_blue_terracotta': (114, 108, 138), 'yellow_terracotta': (186, 133, 35),
                   'orange_terracotta': (162, 84, 38), 'sea_lantern': (200, 225, 220), 'shroomlight': (240, 150, 70), 'polished_diorite': (200, 200, 202),
                   'chiseled_stone_bricks': (118, 118, 118), 'snow': (240, 244, 248), 'snow_block': (240, 244, 248), 'dirt': (134, 96, 67), 'mud': (60, 57, 60), 'stone': (125, 125, 125)})
    import pipe09
    b, _ = pipe09.build(('바람(마야)', 'maya_sky_temple', '', W.wind_sky_temple))   # 설계도와 같은 규칙 적용판
    B = b.b
    old = maya.maya_great_temple()
    i1 = top_img(old.b, 2, '지금: 바람신 대신전 603×401×125')
    i2 = top_img(B, 2, '새 시안: 바람 하늘 신전 473×316×99 (0.8배, 같은 자리·같은 축척)')
    can = Image.new('RGB', (i1.width, i1.height + i2.height + 10), (255, 255, 255)); can.paste(i1, (0, 0)); can.paste(i2, ((i1.width - i2.width) // 2, i1.height + 10))
    can.save(os.path.join(OUT, '01_위에서_지금과_새시안.png'))
    top_img(B, 3, '바람 하늘 신전 위에서(가운데 탑·창 기둥 고리·연못, 동 해 제단, 서 달 제단, 돌집 16채)').save(os.path.join(OUT, '02_위에서_새시안.png'))
    near = shell({k: v for k, v in B.items() if abs(k[0]) <= 142 and abs(k[2]) <= 56 and k[1] >= 20})
    render(near, os.path.join(OUT, '03_가운데_등각.png'), '가운데: 하늘 탑(광장에서 첨탑 끝까지 약 53, 세계 Y318) · 창 기둥 12개 · 해 제단(동) · 달 제단(서)', a=5)
    tw = {k: v for k, v in B.items() if math.hypot(k[0], k[2]) <= 18 and k[2] >= 0 and k[1] >= 30}
    render(tw, os.path.join(OUT, '04_탑_반쪽단면.png'), '하늘 탑 남쪽 반 잘라 본 속: 벽 따라 도는 나선 계단 → 꼭대기 전망 단', a=7)
    for nm, cx in (('05_해제단', 112), ('06_달제단', -112)):
        al = {k: v for k, v in B.items() if abs(k[0] - cx) <= 29 and abs(k[2]) <= 29 and k[1] >= 28}
        render(al, os.path.join(OUT, nm + '.png'), nm[3:] + ' (2단 둥근 제단, 가운데 돌·바닥 무늬·빛 기둥 8)', a=7)
    edge = shell({k: v for k, v in B.items() if 120 <= k[2] <= 160 and abs(k[0]) <= 60})
    render(edge, os.path.join(OUT, '07_남쪽_계단밭과_계단.png'), '남쪽 끝: 해자 · 계단밭 석축 4단 · 축 돌계단', a=5)
    for nm, f in (('08_설원_거대기둥성소', W.snow_sanctum), ('09_설원_쌍탑교회', W.snow_cathedral)):
        s, _ = pipe09.build(('설원', f.__name__, '', f))
        render(s.b, os.path.join(OUT, nm + '.png'), s.name + ' — 지형 없이 건물만', a=7)
    print('끝')
