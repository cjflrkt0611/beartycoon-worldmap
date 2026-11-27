"""12-7 그림: 건물마다 4면 전/후(건축시안/12-7_그림/<이름>_전후.png) + 굴뚝 시안2 4면·등각·실루엣(건축시안/B4_vol_시안2_*.png)."""
import sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib7 import *  # noqa
import gen as G  # noqa (색)
import gen7  # noqa (색)
import render09
from PIL import Image, ImageDraw, ImageFont
PD = os.path.join(OUT, '12-7_그림')
os.makedirs(PD, exist_ok=True)
F = lambda n: ImageFont.truetype(FONT, n)
G._sl.COL.update({'glass': (170, 205, 225), 'waxed_weathered_copper': (104, 150, 120), 'waxed_exposed_copper': (164, 120, 92),
                  'cyan_terracotta': (86, 91, 91), 'light_blue_terracotta': (114, 110, 138), 'dark_oak_wood': (60, 46, 30),
                  'oak_wood': (109, 85, 50), 'moss_block': (90, 120, 50)})
J = [('bt_az_alchemy', src_path('bt_az_alchemy')), ('bt_az_shop_obsidian', src_path('bt_az_shop_obsidian')), ('bt_aka_h5_beacon', None),
     ('bt_vol_stack_시안2', os.path.join(P3, 'schem', 'bt_vol_stack_시안.schem'))]
J += [(k, src_path(k)) for k in ('bt_sp3_p13_alchemy', 'bt_sp3_p21_arcade', 'bt_sp3_p5_lighthouse', 'bt_sp3_p4_shop_tea', 'bt_sp3_p2_trade',
                                 'bt_des3_d6_alchemy', 'bt_des3_d15_shrine', 'bt_des3_d8_house_dome', 'bt_lob10_s4_guild_o', 'bt_elf_e2_stump_big',
                                 'bt_sp3_p1_powerplant', 'bt_sp_p11_base')]
only = set(sys.argv[1:])
for k, before in J:
    if only and k not in only:
        continue
    S = Schem(os.path.join(OUT7, k + '.schem'))
    B = S.blocks()
    A = Schem(before).blocks() if before else None
    render09.elev_sheet(B, os.path.join(PD, k + '_전후.png'), f'{k}  {S.name}  (위 = 전, 아래 = 후)' if A else f'{k}  {S.name}  (새 건물)', before=A)
    print(k, flush=True)


def sil(B, s):
    cells = {(x, y) for (x, y, z) in B if y >= 0}
    us = [c[0] for c in cells]; ys = [c[1] for c in cells]
    U0, Y1 = min(us), max(ys)
    im = Image.new('RGB', ((max(us) - U0 + 1) * s, (Y1 + 1) * s), (196, 222, 244))
    d = ImageDraw.Draw(im)
    for (u, y) in cells:
        d.rectangle([(u - U0) * s, (Y1 - y) * s, (u - U0 + 1) * s - 1, (Y1 - y + 1) * s - 1], fill=(40, 46, 56))
    return im


if not only or 'bt_vol_stack_시안2' in only:
    S = Schem(os.path.join(OUT7, 'bt_vol_stack_시안2.schem')); B = S.blocks()
    xs = [p[0] for p in B if p[1] >= 0]; ys = [p[1] for p in B]; zs = [p[2] for p in B if p[1] >= 0]
    dims = f'{max(xs) - min(xs) + 1}×{max(zs) - min(zs) + 1}×높이 {max(ys) + 1}'
    render09.elev_sheet(B, os.path.join(OUT, 'B4_vol_시안2_4면.png'), f'화산 마을 굴뚝(시안 2)  {dims}', s=9)
    schemlib.render(B, os.path.join(OUT, 'B4_vol_시안2_등각.png'), f'화산 마을 굴뚝(시안 2)  {dims}', a=9)
    items = [(os.path.basename(p)[:-6], schemlib.read_schem(p)) for p in sorted(glob.glob(os.path.join(SCH, 'bt_vol_v*.schem')))]
    items += [('시안1(탑)', schemlib.read_schem(os.path.join(P3, 'schem', 'bt_vol_stack_시안.schem'))), ('시안2(굴뚝)', B)]
    s1, s2 = 5, 4
    el = [render09.elevation(Bk, '남', s1) for _, Bk in items]
    sl = [sil(Bk, s2) for _, Bk in items]
    W = max(sum(e.width for e in el) + 16 * (len(el) + 1), 1500)
    H1 = max(e.height for e in el); H2 = max(e.height for e in sl)
    im = Image.new('RGB', (W, H1 + H2 + 150), (252, 252, 252))
    d = ImageDraw.Draw(im)
    d.text((12, 8), f'B4 화산 마을: 기존 건물 10채 · 시안1 · 시안2 를 같은 축척으로 (남쪽 정면, 1칸={s1}픽셀)', fill=(20, 20, 20), font=F(17))
    x = 16
    for (k, Bk), e in zip(items, el):
        im.paste(e, (x, 40 + H1 - e.height))
        d.text((x, 44 + H1), f"{k.replace('bt_', '')}\n높이 {max(p[1] for p in Bk) + 1}", fill=(150, 30, 30) if '시안' in k else (60, 60, 60), font=F(12))
        x += e.width + 16
    y2 = 40 + H1 + 50
    d.text((12, y2), f'200칸 떨어져서 본 윤곽(1080p 화면·시야 70° 기준 1칸이 약 {s2}픽셀)', fill=(20, 20, 20), font=F(17))
    d.rectangle([0, y2 + 30, W, y2 + 30 + H2 + 14], fill=(196, 222, 244))
    x = 16
    for e in sl:
        im.paste(e, (x, y2 + 36 + H2 - e.height))
        x += e.width + 16
    d.rectangle([0, y2 + 36 + H2, W, y2 + 36 + H2 + 8], fill=(90, 120, 80))
    im.save(os.path.join(OUT, 'B4_vol_시안2_실루엣.png'))
    print('vol2', im.size)
