r"""16-0 던전새 7호 그림(읽기만) → CLI작업장/Preview/16-0/던전새7_{층별평면,단면,입구_전후,안_눈높이}.png.  python -I -X utf8 그림7.py"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시')); sys.path.insert(0, HERE)
import vox
from 기반 import G as GB
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13); FM = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 14)
d = np.load(os.path.join(HERE, '판독_7.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_7.json'), encoding='utf8'))]
CJ = json.load(open(os.path.join(HERE, '던전새7_칸.json'), encoding='utf8'))
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in CJ['칸']}
NEW = {(c['x'], c['y'], c['z']) for c in CJ['칸'] if c['무엇'] != '옛 7호 되돌림'}
DV = json.load(open(os.path.join(HERE, '던전새7_장치.json'), encoding='utf8')); SP = {s[0]: tuple(s[1:]) for s in CJ['서는자리']}
vox.OWN.update({'waxed_copper_bulb': (230, 140, 90), 'waxed_cut_copper': (190, 110, 80), 'waxed_copper_grate': (190, 120, 90), 'waxed_copper_lantern': (240, 190, 90), 'waxed_oxidized_copper_lantern': (120, 200, 170), 'soul_lantern': (100, 220, 230),
    'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'spruce_wall_sign': (90, 65, 40), 'ladder': (170, 125, 70), 'lever': (120, 100, 80), 'stone_button': (150, 150, 150), 'chest': (200, 140, 30), 'barrel': (140, 100, 55),
    'rail': (150, 120, 90), 'powered_rail': (220, 170, 60), 'water': (60, 110, 220), 'red_concrete': (160, 35, 35), 'yellow_concrete': (240, 175, 20), 'blue_concrete': (45, 47, 145), 'lime_concrete': (95, 170, 25),
    'red_wool': (160, 40, 35), 'yellow_wool': (250, 200, 50), 'blue_wool': (55, 60, 160), 'iron_chain': (70, 75, 85), 'spruce_fence': (110, 80, 50), 'stripped_spruce_log': (115, 90, 55)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in AIR or n in ('rail', 'powered_rail', 'spruce_wall_sign', 'lever', 'stone_button', 'iron_chain') and floor is not None:
        if floor is not None:
            for f in range(y, y - 16, -1):
                m = aft(x, f, z)
                if m not in AIR: c = vox.color(m); k = 1 - min(0.6, (y - f) * 0.04); return tuple(int(v * k + 30 * (1 - k)) for v in c)
            return (40, 40, 50)
        return SKY if y > GB(x, z) else ROOM
    return vox.color(n) if (x, y, z) in NEW else ROCK
X_, Z_ = (2911, 2992), (4375, 4453)
def P_(p, s): return (10 + (p[0] - X_[0]) * s + s // 2, 38 + (p[1] - Z_[0]) * s + s // 2)
def arrow(dr, a, b, c, t=None, s=10, w=4):
    pa, pb = P_(a, s), P_(b, s); dr.line([pa, pb], fill=c, width=w); ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    for da in (2.6, -2.6): dr.line([pb, (pb[0] + 14 * math.cos(ang + da), pb[1] + 14 * math.sin(ang + da))], fill=c, width=w)
    if t: dr.text(((pa[0] + pb[0]) / 2 + 4, (pa[1] + pb[1]) / 2 - 18), t, fill=c, font=FM)
def plan(y, title, lab, arrows=(), s=10):
    x0, x1 = X_; z0, z1 = Z_
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, y - 1))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (a, b, c, t) in arrows: arrow(dr, a, b, c, t, s)
    for (x, z, t) in lab:
        px, pz = P_((x, z), s); dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
RED, BLU, GRN, PUR, ORG = (210, 40, 40), (40, 100, 220), (20, 150, 60), (140, 70, 200), (230, 130, 20)
def sp(n, t=None): p = SP[n]; return (p[0], p[2], t or n)
def dr_(n, t): p = DV['문'][n]['p']; return (p[0], p[2], t)
a = plan(64, '1층(걷는 Y64, 선로 마당 바닥 Y60) — 빨강=잠긴 문, 주황=수레 길, 초록=지름길(한쪽에서 엶)',
    [sp('입구 앞(바깥)', '입구(돌 테)'), sp('들머리'), sp('선로 마당 난간마루', '난간마루(레버 셋)'), sp('수레 승강장', '① 승강장'), (2925, 4392, '붉은 갈림'), (2932, 4385, '노란 갈림'), (2940, 4389, '푸른 갈림'),
     sp('망루 종점'), sp('바다 망루', '바다 망루(깃발)'), sp('밀수꾼 주점', '주점(③ 신호등)'), sp('숨은 창고'), dr_('DL', 'DL'), dr_('D2', 'D2'), (2939, 4427, '술통 문'), (2949, 4408, '다락문(돌음 계단)'), (2973, 4441, '밧줄 뚜껑')],
    [((2920, 4392), (2972, 4389), ORG, '켬켬끔 → 창고 종점(2층)'), ((2940, 4389), (2973, 4382), ORG, '켬켬켬 → 망루'), ((2938, 4426), (2944, 4428), GRN, '술통 문'), ((2973, 4447), (2973, 4441), GRN, '')])
b = plan(55, '2층(걷는 Y54–55) — 창고 종점·화물 창고·부두·갈래 굴·열쇠 방·낙하 방',
    [sp('창고 종점'), sp('화물 창고', '② 화물 창고(통 셋)'), sp('바다 동굴 부두', '부두(잠수·밧줄 ↑)'), sp('갈래 굴'), sp('열쇠 방'), sp('③뛰는 곳', '④ 뛰는 곳(박자)'), dr_('DS', 'DS'), dr_('D1', 'D1'), dr_('S1', 'S1'),
     (2917, 4389, '낙하 굴 ↓'), (2966, 4415, '화물 상자')],
    [((2970, 4400), (2970, 4404), RED, 'DS'), ((2965, 4409), (2958, 4396), GRN, 'S1'), ((2927, 4398), (2927, 4403), RED, 'D1'), ((2929, 4427), (2938, 4427), GRN, '술통 오르막 ↑'), ((2977, 4420), (2979, 4428), BLU, '잠수 ↓')])
c = plan(43, '3층(걷는 Y43) — 물웅덩이·금고 앞방·밀수꾼 금고(증표)·가라앉은 배',
    [sp('물웅덩이 옆'), sp('금고 앞방'), sp('밀수꾼 금고', '밀수꾼 금고(증표)'), sp('돌음 계단 밑', '돌음 계단 ↑'), sp('가라앉은 배'), sp('솟는 물 옆', '솟는 물(잠수 끝)'), dr_('D3', 'D3'), (2933, 4410, '잠긴 상자(인장)')],
    [((2940, 4415), (2940, 4419), RED, 'D3'), ((2949, 4409), (2952, 4409), GRN, '다락문 ↑'), ((2980, 4424), (2980, 4419), BLU, '')])
vox.sheet([a, b, c], os.path.join(PV, '던전새7_층별평면.png'), '던전 7호 밀수굴(새) — 층별 평면(위 = 북). 색칠 = 새로 지은 칸, 회색 = 바위', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=9):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z); cc = col(x, y, z)
            if (x, y, z) not in NEW and n not in AIR and y > GB(x, z) - 1: cc = vox.color(n)
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('z', 4403, 2911, 2992, 36, 92, '동서 z4403(왼쪽 서): 입구 계단 → 계단참, 마당 통로, S1 굴'), sec('z', 4389, 2911, 2992, 36, 92, '동서 z4389: 낙하 굴(박자 다락문 셋)·물웅덩이·선로 마당·창고 내리막'),
           sec('x', 2949, 4375, 4453, 36, 92, '남북 x2949(왼쪽 북): 마당 계단·돌음 계단·배로 가는 굴·주점'), sec('x', 2980, 4375, 4453, 36, 92, '남북 x2980: 바다 망루·화물 창고·부두 물·잠수 굴·가라앉은 배')],
          os.path.join(PV, '던전새7_단면.png'), '던전 7호(새) — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('short_grass', 'fern', 'leaf_litter', 'short_dry_grass', 'tall_dry_grass', 'bush')}
EB = (2940, 2975, 70, 95, 4388, 4420); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((2946.5, 85.6, 4403.5), (2961.5, 80, 4403.5), '서쪽 정면에서'), ((2947.5, 87.6, 4412.5), (2961.5, 80, 4403.5), '남서쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='지금 정본(옛 7호 입구 = 오른쪽 z4412): ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후(새 돌 테 입구 z4403, 옛 입구 되돌림): ' + t)]
vox.sheet(I, os.path.join(PV, '던전새7_입구_전후.png'), '던전 7호 입구 — 돌 테 좌우 대칭(거울 z=4403), 땅과 매끈하게', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((2914, 2952, 57, 68, 4379, 4400), (2944.5, 65.6, 4398.5), (2925, 60, 4389), '선로 마당: 난간마루에서 본 갈림 셋과 승강장', fov=90),
           eye((2914, 2952, 57, 68, 4379, 4400), (2921.5, 61.6, 4392.5), (2945, 60, 4390), '승강장에서 본 선로(동쪽)', fov=90),
           eye((2964, 2986, 52, 60, 4400, 4420), (2968.5, 55.6, 4404.5), (2984, 55, 4410), '화물 창고: 통 셋과 등'),
           eye((2968, 2991, 38, 62, 4418, 4443), (2972.5, 55.6, 4422.5), (2980, 48, 4432), '바다 동굴 부두: 물·밧줄 사다리', fov=90),
           eye((2939, 2957, 62, 70, 4421, 4435), (2942.5, 65.6, 4428.5), (2957, 66, 4425), '주점: 신호등 셋(동쪽 벽)'),
           eye((2912, 2926, 38, 60, 4383, 4399), (2923.5, 56.6, 4394.5), (2913, 55.5, 4389.5), '낙하 방: 박자 등(왼쪽 벽 셋)과 바닥 구멍', fov=95),
           eye((2932, 2948, 41, 48, 4403, 4431), (2944.5, 44.6, 4406.5), (2938, 43.5, 4416), '금고 앞방: 잠긴 상자와 금고 문(남)'),
           eye((2966, 2990, 39, 49, 4399, 4421), (2970.5, 44.6, 4410.5), (2985, 43, 4410), '가라앉은 배 굴')], os.path.join(PV, '던전새7_안_눈높이.png'), '던전 7호(새) 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
