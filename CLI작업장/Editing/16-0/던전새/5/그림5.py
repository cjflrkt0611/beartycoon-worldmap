r"""16-0 던전새 5호 그림(읽기만) → CLI작업장/Preview/16-0/던전새5_{층별평면,단면,입구_전후,안_눈높이}.png.  python -I -X utf8 그림5.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13); FM = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 14)
d = np.load(os.path.join(HERE, '판독.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'G.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names.json'), encoding='utf8'))]
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(os.path.join(HERE, '던전새5_칸.json'), encoding='utf8'))['칸']}
DV = json.load(open(os.path.join(HERE, '던전새5_장치.json'), encoding='utf8'))
vox.OWN.update({'tuff_bricks': (110, 112, 100), 'polished_tuff': (140, 142, 130), 'deepslate_tiles': (62, 62, 68), 'deepslate_bricks': (78, 78, 84), 'polished_deepslate': (92, 92, 98), 'deepslate_tile_stairs': (75, 75, 82),
    'cobbled_deepslate': (85, 85, 90), 'smooth_basalt': (72, 72, 78), 'amethyst_block': (150, 100, 200), 'amethyst_cluster': (190, 140, 230), 'calcite': (225, 225, 220), 'ochre_froglight': (250, 220, 120), 'pearlescent_froglight': (240, 200, 230), 'sculk': (12, 45, 55),
    'sculk_sensor': (20, 90, 110), 'white_wool': (240, 240, 240), 'orange_terracotta': (190, 100, 45), 'purple_terracotta': (120, 70, 90), 'waxed_copper_bulb': (230, 140, 90), 'waxed_cut_copper': (190, 110, 80), 'note_block': (110, 70, 45),
    'packed_ice': (150, 185, 240), 'lectern': (170, 125, 70), 'bookshelf': (130, 95, 55), 'black_concrete': (15, 15, 20), 'orange_concrete': (230, 110, 0), 'purple_concrete': (110, 30, 160), 'cyan_concrete': (20, 130, 140), 'blackstone': (40, 35, 42),
    'lantern': (240, 190, 90), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'dark_oak_wall_sign': (70, 50, 30), 'candle': (240, 220, 150), 'ladder': (170, 125, 70), 'lever': (120, 100, 80), 'stone_button': (150, 150, 150), 'chest': (200, 140, 30),
    'sea_lantern': (205, 230, 225), 'tuff_brick_wall': (95, 97, 88), 'water': (60, 110, 220)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in AIR:
        if floor is not None:
            for f in range(floor, floor - 14, -1):
                m = aft(x, f, z)
                if m not in AIR: c = vox.color(m); k = 1 - min(0.6, (floor - f) * 0.05); return tuple(int(v * k + 30 * (1 - k)) for v in c)
            return (40, 40, 50)
        return SKY if y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
def arrow(dr, a, b, c, w=4, t=None, x0=0, z0=0, s=1):
    P = lambda p: (10 + (p[0] - x0) * s + s // 2, 38 + (p[1] - z0) * s + s // 2)
    pa, pb = P(a), P(b); dr.line([pa, pb], fill=c, width=w)
    import math
    ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    for da in (2.6, -2.6): dr.line([pb, (pb[0] + 14 * math.cos(ang + da), pb[1] + 14 * math.sin(ang + da))], fill=c, width=w)
    if t: dr.text(((pa[0] + pb[0]) / 2 + 4, (pa[1] + pb[1]) / 2 - 16), t, fill=c, font=FM)
def plan(y, floor, title, lab, arrows=(), x0=2864, x1=2940, z0=1294, z1=1380, s=11):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (a, b, c, t) in arrows: arrow(dr, a, b, c, t=t, x0=x0, z0=z0, s=s)
    for (x, z, t) in lab:
        px, pz = 10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2; dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
RED, BLU, GRN, PUR, ORG = (210, 40, 40), (40, 100, 220), (20, 150, 60), (140, 70, 200), (230, 130, 20)
T = DV['다락문']
a = plan(63, 62, '1층(걷는 Y63) — 빨강=잠긴 문, 파랑=떨어짐, 초록=지름길(밑에서 엶), 보라=사다리', [(2911, 1299, '입구'), (2892, 1312, '들머리'), (2888, 1325, '① 메아리 홀'), (2899, 1319, '①단추'), (2900, 1331, '①단추'), (2920, 1317, '② 전구판'),
    (2926, 1333, '② → 사다리 ↓'), (2874, 1322, '수정 틈'), (2911, 1332, '문1(①)'), (2906, 1336, '밧줄 사다리 ↓'), (2911, 1361, '별빛 사다리 꼭대기'), (2916, 1329, '굴뚝 꼭대기'), (2874, 1328, '숨은 길 꼭대기'), (2879, 1338, '수정 틈 구멍'), (2900, 1352, '구덩이 윗테')],
    [((2911, 1331), (2911, 1336), RED, '문1'), ((2879, 1334), (2879, 1339), BLU, '떨어짐')])
b = plan(51, 50, '2층(걷는 Y51) — 서쪽·동쪽 선반, 자수정 다리(가운데 구멍 ↓)', [(2882, 1342, '서쪽 선반 방'), (2896, 1347, '서쪽 선반'), (2916, 1347, '동쪽 선반'), (2906, 1347, '다리 구멍 ↓'), (2926, 1345, '동쪽 선반 방'), (2926, 1334, '사다리 ↑ 전구 방'),
    (2906, 1336, '밧줄 사다리 ↑'), (2889, 1366, '문2(①)'), (2880, 1362, '④ 가락 방'), (2934, 1362, '문3(②)'), (2926, 1362, '③ 별 서고')],
    [((2891, 1352), (2891, 1365), RED, '문2'), ((2936, 1352), (2935, 1362), RED, '문3'), ((2900, 1347), (2905, 1347), BLU, '')])
c = plan(39, 38, '3층(걷는 Y39) — 별똥 심장(샘), 정원·밑굴, 묘실', [(2906, 1347, '샘(떨어지는 곳)'), (2878, 1335, '수정 정원(보물)'), (2874, 1329, '숨은 길 ↑'), (2920, 1324, '메아리 밑굴'), (2916, 1329, '굴뚝 ↑'), (2903, 1360, '문4(③+④)'),
    (2906, 1370, '별똥 묘실·증표'), (2911, 1361, '별빛 사다리 ↑'), (2901, 1360, '봉인'), (2905, 1360, '봉인')],
    [((2903, 1357), (2903, 1364), RED, '문4'), ((2916, 1330), (2916, 1322), GRN, '굴뚝'), ((2874, 1332), (2874, 1327), GRN, '숨은 길'), ((2911, 1364), (2911, 1359), GRN, '별빛')])
vox.sheet([a, b, c], os.path.join(PV, '던전새5_층별평면.png'), '던전 5호 별똥 샘 밑 굴(새 개념) — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=10):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z); cc = col(x, y, z)
            if (x, y, z) not in F and n not in AIR and y > G[z - Z0, x - X0] - 1: cc = vox.color(n)
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('z', 1347, 2864, 2940, 34, 90, '동서 z1347(왼쪽 서): 서쪽 선반 방·선반·다리·구멍·샘·동쪽 선반'), sec('x', 2906, 1294, 1380, 34, 92, '남북 x2906(왼쪽 북): 입구 계단·홀·밧줄 사다리·구덩이·묘실'),
           sec('x', 2911, 1294, 1380, 34, 92, '남북 x2911: 입구 계단 1·홀·문1·윗테·별빛 사다리·묘실'), sec('z', 1329, 2864, 2940, 34, 80, '동서 z1329: 숨은 길·수정 틈·메아리 홀·굴뚝·전구 방')], os.path.join(PV, '던전새5_단면.png'), '던전 5호(새) — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('short_grass', 'fern', 'leaf_litter', 'short_dry_grass')}
PRE = d['P']
def pre(x, y, z): return K[PRE[y + 64, z - Z0, x - X0]]
EB = (2892, 2930, 78, 100, 1280, 1318); Bb, Ba = blocks(pre, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((2911.5, 87.6, 1286.5), (2911.5, 87, 1301.5), '샘 쪽(북)에서'), ((2902.5, 88.6, 1293.5), (2911.5, 87, 1301.5), '샘 남서쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='던전 전 땅: ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전새5_입구_전후.png'), '던전 5호 입구 — 자연 별똥 바위(일부러 울퉁불퉁), 샘 구조물 그대로', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((2890, 2922, 37, 72, 1331, 1362), (2906.5, 67.5, 1339.5), (2906, 40, 1351), '1층 윗테 북쪽 난간 너머로 내려다본 구덩이: 다리·선반·샘', fov=90),
           eye((2890, 2922, 37, 72, 1331, 1362), (2895.5, 52.6, 1347.5), (2917, 52, 1347), '2층 서쪽 선반에서 본 자수정 다리와 동쪽 선반', fov=90),
           eye((2890, 2922, 37, 72, 1331, 1362), (2898.5, 40.6, 1347.5), (2906, 50, 1347), '3층 별똥 심장: 샘과 위층 다리 구멍', fov=95),
           eye((2885, 2913, 61, 72, 1316, 1334), (2888.5, 64.6, 1325.5), (2900, 62.5, 1325.5), '① 메아리 홀 들머리'),
           eye((2896, 2912, 37, 45, 1348, 1378), (2903.5, 41.1, 1352.5), (2903, 40.5, 1361), '묘실 문(두 봉인 전구)'),
           eye((2898, 2914, 37, 47, 1361, 1378), (2903.5, 40.6, 1364.5), (2910, 40, 1371), '별똥 묘실(증표·보물)'),
           eye((2870, 2886, 37, 45, 1327, 1342), (2882.5, 40.6, 1338.5), (2874, 40, 1330), '수정 정원(숨은 길 틈은 왼쪽 위 구석)'),
           eye((2874, 2895, 49, 60, 1337, 1351), (2889.5, 52.6, 1348.5), (2879, 51, 1339), '서쪽 선반 방: 떨어지는 곳 샘물')], os.path.join(PV, '던전새5_안_눈높이.png'), '던전 5호(새) 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
