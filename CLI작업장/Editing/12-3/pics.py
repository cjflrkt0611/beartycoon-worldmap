"""12-3 시안 그림. python -I -X utf8 pics.py
  건축시안/B3_아즈텍_비교.png        기존 3채 + 시안 2채: 4면 + 위에서 본 평면(같은 축척)
  건축시안/B4_<탑>_4면.png           탑 4면 정면도 + 남동 등각
  건축시안/B4_<마을>_실루엣.png      마을 기존 건물과 같은 축척 정면 + 200칸 거리 실루엣
"""
import sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import *  # noqa
import gen  # noqa  (색 더하기 포함)
import render09
from PIL import Image, ImageDraw, ImageFont
from schemlib import color, name_of

os.makedirs(OUT, exist_ok=True)
F = lambda n: ImageFont.truetype(FONT, n)


def plan(B, s):
    tops = {}
    for (x, y, z), st_ in B.items():
        if y >= 0 and ((x, z) not in tops or y > tops[(x, z)][0]):
            tops[(x, z)] = (y, st_)
    xs = [p[0] for p in tops]; zs = [p[1] for p in tops]
    X0, Z0 = min(xs), min(zs)
    im = Image.new('RGB', ((max(xs) - X0 + 3) * s, (max(zs) - Z0 + 3) * s), (236, 240, 244))
    d = ImageDraw.Draw(im)
    Ym = max(v[0] for v in tops.values())
    for (x, z), (y, st_) in tops.items():
        c = color(name_of(st_))
        f = 0.6 + 0.5 * y / max(1, Ym)
        cc = tuple(min(255, int(v * f)) for v in c)
        d.rectangle([(x - X0 + 1) * s, (z - Z0 + 1) * s, (x - X0 + 2) * s - 1, (z - Z0 + 2) * s - 1], fill=cc, outline=tuple(int(v * 0.75) for v in cc))
    return im


def sil(B, s, face='남'):
    """정면 실루엣(검정)."""
    cells = set()
    for (x, y, z), st_ in B.items():
        if y < 0:
            continue
        u = x if face == '남' else -z
        cells.add((u, y))
    us = [c[0] for c in cells]; ys = [c[1] for c in cells]
    U0, Y1 = min(us), max(ys)
    im = Image.new('RGB', ((max(us) - U0 + 1) * s, (Y1 + 1) * s), (196, 222, 244))
    d = ImageDraw.Draw(im)
    for (u, y) in cells:
        d.rectangle([(u - U0) * s, (Y1 - y) * s, (u - U0 + 1) * s - 1, (Y1 - y + 1) * s - 1], fill=(40, 46, 56))
    return im


def new(fname):
    return schemlib.read_schem(os.path.join(HERE, 'schem', fname + '.schem'))


# ---------------- B3 비교 한 장
rows = [('기존  bt_az_alchemy  약초 치료사 집', load('bt_az_alchemy')), ('기존  bt_az_house_m  중간 집(그대로 둠)', load('bt_az_house_m')),
        ('기존  bt_az_shop_obsidian  흑요석 공예 가게', load('bt_az_shop_obsidian')),
        ('시안  bt_az_alchemy_시안  약초 치료사 집: ㄱ자 + 증류 뜰 + 굴뚝', new('bt_az_alchemy_시안')),
        ('시안  bt_az_shop_obsidian_시안  흑요석 공예 가게: ㄷ자 좌판 + 차양 + 평지붕', new('bt_az_shop_obsidian_시안'))]
s = 10
cells = []
for lab, B in rows:
    ims = [render09.elevation(B, f, s) for f in ('남', '동', '북', '서')] + [plan(B, s)]
    cells.append((lab, ims))
colw = [max(c[1][i].width for c in cells) for i in range(5)]
H = sum(max(i.height for i in c[1]) + 46 for c in cells) + 50
W = sum(colw) + 20 * 6
H += 24
im = Image.new('RGB', (W, H), (252, 252, 252))
d = ImageDraw.Draw(im)
d.text((12, 8), 'B3 아즈텍 같은 껍데기 3채 → 2채를 바꾸는 시안', fill=(20, 20, 20), font=F(18))
d.text((12, 34), '같은 축척(1칸=10픽셀) · 왼쪽부터 남·동·북·서 정면, 맨 오른쪽 = 위에서 본 평면(위쪽이 북) · 유리 = 하늘색', fill=(70, 70, 70), font=F(14))
y = 64
for lab, ims in cells:
    d.text((12, y), lab, fill=(150, 30, 30) if lab.startswith('시안') else (40, 40, 40), font=F(16))
    x = 20
    hh = max(i.height for i in ims)
    for i, pim in enumerate(ims):
        im.paste(pim, (x, y + 24 + hh - pim.height))
        x += colw[i] + 20
    y += hh + 46
im.save(os.path.join(OUT, 'B3_아즈텍_비교.png'))
print('B3', im.size)

# ---------------- B4 탑별
for key, fname, title, pat, town in (('aka', 'bt_aka_beacon_시안', '아칼라 봉화 등대 망루(시안)', 'bt_aka_*', '아칼라 바다 마을'),
                                     ('vol', 'bt_vol_stack_시안', '화산 마을 굴뚝 탑(시안)', 'bt_vol_v*', '화산 마을')):
    B = new(fname)
    xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
    dims = f'{max(xs) - min(xs) + 1}×{max(zs) - min(zs) + 1}×높이 {max(ys) + 1}'
    p4 = os.path.join(OUT, f'B4_{fname}_4면.png')
    render09.elev_sheet(B, p4, f'{title}  {dims}', s=9)
    schemlib.render(B, os.path.join(OUT, f'B4_{fname}_등각.png'), f'{title}  {dims}', a=9)
    # 실루엣 비교: 기존 건물(남쪽 정면) + 시안, 같은 축척
    olds = [(os.path.basename(p)[:-6], load(os.path.basename(p)[:-6])) for p in sorted(glob.glob(os.path.join(SCH, pat + '.schem')))]
    items = [(k, Bk) for k, Bk in olds] + [(fname, B)]
    s1 = 5
    el = [render09.elevation(Bk, '남', s1) for _, Bk in items]
    s2 = 4                                                                    # 200칸 거리: 1080p·시야 70° 화면에서 1칸 ≈ 3.9픽셀
    sl = [sil(Bk, s2) for _, Bk in items]
    W = max(sum(e.width for e in el) + 16 * (len(el) + 1), sum(e.width for e in sl) + 16 * (len(sl) + 1), 1500)
    H1 = max(e.height for e in el); H2 = max(e.height for e in sl)
    im = Image.new('RGB', (W, H1 + H2 + 150), (252, 252, 252))
    d = ImageDraw.Draw(im)
    d.text((12, 8), f'B4 {town}: 기존 건물과 시안을 같은 축척으로 나란히 (남쪽 정면, 1칸={s1}픽셀)', fill=(20, 20, 20), font=F(17))
    x = 16
    for (k, Bk), e in zip(items, el):
        im.paste(e, (x, 40 + H1 - e.height))
        hh = max(p[1] for p in Bk) + 1
        d.text((x, 44 + H1), f"{k.replace('bt_', '')}\n높이 {hh}", fill=(150, 30, 30) if '시안' in k else (60, 60, 60), font=F(12))
        x += e.width + 16
    y2 = 40 + H1 + 50
    d.text((12, y2), f'200칸 떨어져서 본 윤곽(1080p 화면·시야 70° 기준 1칸이 약 {s2}픽셀, 실제 화면 크기 그대로)', fill=(20, 20, 20), font=F(17))
    d.rectangle([0, y2 + 30, W, y2 + 30 + H2 + 14], fill=(196, 222, 244))
    x = 16
    for e in sl:
        im.paste(e, (x, y2 + 36 + H2 - e.height))
        x += e.width + 16
    d.rectangle([0, y2 + 36 + H2, W, y2 + 36 + H2 + 8], fill=(90, 120, 80))
    im.save(os.path.join(OUT, f'B4_{key}_실루엣.png'))
    print(key, im.size)
