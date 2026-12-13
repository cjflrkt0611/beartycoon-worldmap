r"""16-0 던전5 그림(읽기만) → CLI작업장/Preview/16-0/던전5_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_d5.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'd5_G.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_d5.json'), encoding='utf8'))]
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(os.path.join(HERE, '던전5_칸.json'), encoding='utf8'))['칸']}
vox.OWN.update({'tuff_bricks': (110, 112, 100), 'polished_tuff': (140, 142, 130), 'deepslate_tiles': (62, 62, 68), 'deepslate_bricks': (78, 78, 84), 'polished_deepslate': (92, 92, 98), 'deepslate_tile_stairs': (75, 75, 82),
    'cobbled_deepslate': (85, 85, 90), 'smooth_basalt': (72, 72, 78), 'amethyst_block': (150, 100, 200), 'amethyst_cluster': (190, 140, 230), 'calcite': (225, 225, 220), 'ochre_froglight': (250, 220, 120), 'sculk': (12, 45, 55),
    'sculk_sensor': (20, 90, 110), 'white_wool': (240, 240, 240), 'orange_terracotta': (190, 100, 45), 'purple_terracotta': (120, 70, 90), 'waxed_copper_bulb': (230, 140, 90), 'waxed_cut_copper': (190, 110, 80), 'note_block': (110, 70, 45),
    'packed_ice': (150, 185, 240), 'lectern': (170, 125, 70), 'bookshelf': (130, 95, 55), 'black_concrete': (15, 15, 20), 'orange_concrete': (230, 110, 0), 'purple_concrete': (110, 30, 160), 'cyan_concrete': (20, 130, 140), 'blackstone': (40, 35, 42),
    'lantern': (240, 190, 90), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'dark_oak_wall_sign': (70, 50, 30), 'candle': (240, 220, 150), 'ladder': (170, 125, 70), 'lever': (120, 100, 80), 'stone_button': (150, 150, 150), 'chest': (200, 140, 30), 'sea_lantern': (205, 230, 225)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in AIR:
        if floor is not None:
            f = aft(x, floor, z)
            if f in AIR: return (225, 205, 180)
            return vox.color(f)
        return SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
def plan(y, floor, title, lab, x0=2880, x1=2934, z0=1292, z1=1344, s=13):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (x, z, t) in lab:
        px, pz = 10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2; dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
a = plan(65, 64, '1층(걷는 Y65) — 흰 = 양털, 회색 = 돌, 검푸른 = 스컬크', [(2911, 1299, '입구'), (2893, 1312, '들머리'), (2896, 1309, '지름길 다락문'), (2888, 1325, '① 홀 들머리'), (2899, 1319, '① 북쪽 단추'), (2900, 1331, '① 남쪽 단추'), (2912, 1325, '문1'),
    (2920, 1318, '② 전구판'), (2926, 1318, '② 단추판'), (2928, 1320, '처음 모양'), (2926, 1331, '문2'), (2920, 1334, '2층 계단')])
b = plan(55, 54, '2층(걷는 Y55)', [(2907, 1327, '③ 주황 별자리'), (2907, 1341, '③ 보라 별자리'), (2899, 1337, '③ 청록 별자리'), (2904, 1334, '보라 책'), (2907, 1334, '청록 책'), (2910, 1334, '주황 책'), (2899, 1330, '문3'),
    (2885, 1326, '④ 악보'), (2888, 1334, '높이4'), (2892, 1334, '높이1'), (2896, 1326, '높이5'), (2896, 1321, '높이2'), (2893, 1317, '높이3'), (2888, 1317, '문4'), (2896, 1314, '3층 계단')])
c = plan(46, 45, '3층(걷는 Y46)', [(2910, 1315, '별똥'), (2916, 1314, '보물 상자 둘'), (2902, 1314, '계단에서'), (2896, 1309, '사다리(↑ 들머리)')])
vox.sheet([a, b, c], os.path.join(PV, '던전5_층별평면.png'), '던전 5호 별똥 샘 밑 굴 — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=11):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z); cc = col(x, y, z)
            if (x, y, z) not in F and n not in AIR and y > G[z - Z0, x - X0] - 1: cc = vox.color(n)
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('x', 2911, 1292, 1344, 40, 98, '남북 x2911(왼쪽 북): 입구 계단 1·메아리 홀·묘실'), sec('z', 1312, 2880, 2934, 40, 98, '동서 z1312(왼쪽 서): 입구 계단 2·들머리·사다리·3층 계단·묘실'),
           sec('z', 1325, 2880, 2934, 40, 80, '동서 z1325: 가락 방·메아리 홀·전구 방'), sec('x', 2896, 1300, 1344, 40, 80, '남북 x2896: 사다리 굴·가락 방')], os.path.join(PV, '던전5_단면.png'), '던전 5호 — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('short_grass', 'fern', 'leaf_litter', 'short_dry_grass')}
EB = (2892, 2930, 78, 100, 1280, 1318); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((2911.5, 87.6, 1286.5), (2911.5, 87, 1301.5), '샘 쪽(북)에서'), ((2902.5, 88.6, 1293.5), (2911.5, 87, 1301.5), '샘 남서쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='전: ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전5_입구_전후.png'), '던전 5호 입구 — 같은 자리 전/후(샘 구조물은 그대로)', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((2885, 2913, 63, 72, 1317, 1333), (2888.5, 66.6, 1325.5), (2900, 64.5, 1325.5), '① 홀 들머리에서: 양털·돌·스컬크 바닥'),
           eye((2913, 2930, 63, 73, 1316, 1332), (2921.5, 66.6, 1328.5), (2922, 68, 1317), '② 남쪽에서 본 전구판(왼쪽)과 단추판(오른쪽)'),
           eye((2898, 2915, 53, 63, 1326, 1342), (2911.5, 56.6, 1334.5), (2904, 56, 1334.5), '③ 서고: 독서대 셋과 별자리'),
           eye((2898, 2915, 53, 63, 1326, 1342), (2907.5, 56.6, 1335.5), (2907, 58, 1327), '③ 북벽 주황 별자리'),
           eye((2884, 2897, 53, 63, 1316, 1335), (2894.5, 56.6, 1326.5), (2885, 58, 1326), '④ 가락 방: 서쪽 벽 악보'),
           eye((2884, 2897, 53, 63, 1316, 1335), (2889.5, 56.6, 1322.5), (2890, 57, 1334), '④ 남쪽 벽 소리 자리 둘(높이 4·1)'),
           eye((2900, 2918, 44, 55, 1306, 1324), (2905.5, 47.6, 1314.5), (2912, 47, 1315), '별똥 묘실')], os.path.join(PV, '던전5_안_눈높이.png'), '던전 5호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
