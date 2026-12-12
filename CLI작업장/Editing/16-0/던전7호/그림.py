r"""16-0 던전7호 그림(읽기만) → CLI작업장/Preview/16-0/던전7호_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_d7.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'd7_G.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_d7.json'), encoding='utf8'))]
FS_ = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in json.load(open(os.path.join(HERE, '던전7호_칸.json'), encoding='utf8'))['칸']}; F = {k: v.split('[')[0] for k, v in FS_.items()}
CU = {'waxed_cut_copper': (192, 108, 80), 'waxed_weathered_cut_copper': (108, 150, 110), 'waxed_oxidized_cut_copper': (80, 160, 135), 'waxed_copper_block': (195, 110, 80), 'waxed_copper_bulb': (235, 165, 90), 'waxed_copper_lantern': (250, 190, 90), 'waxed_oxidized_copper_lantern': (130, 225, 190)}
vox.OWN.update({**CU, 'stone_bricks': (122, 122, 122), 'mossy_stone_bricks': (112, 120, 100), 'cracked_stone_bricks': (112, 112, 112), 'chiseled_stone_bricks': (135, 135, 135), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (105, 115, 92), 'stone_brick_stairs': (135, 135, 138), 'stone_brick_slab': (140, 140, 143),
    'spruce_log': (70, 48, 28), 'stripped_spruce_log': (122, 92, 55), 'stripped_spruce_wood': (122, 92, 55), 'spruce_fence': (114, 84, 48), 'spruce_trapdoor': (105, 78, 46), 'spruce_wall_sign': (150, 110, 65), 'barrel': (135, 98, 55), 'hay_block': (200, 170, 40), 'red_concrete': (160, 35, 35), 'yellow_concrete': (240, 190, 25), 'blue_concrete': (48, 50, 150),
    'rail': (150, 130, 105), 'powered_rail': (215, 150, 40), 'redstone_block': (170, 25, 10), 'polished_andesite': (135, 137, 136), 'iron_trapdoor': (200, 200, 205), 'iron_door': (205, 205, 210), 'iron_chain': (70, 75, 85), 'lever': (120, 100, 80), 'stone_button': (150, 150, 150), 'soul_lantern': (90, 215, 225), 'sea_lantern': (205, 230, 225), 'ladder': (170, 125, 70)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in AIR or (n.endswith('lantern') and floor is not None):
        if floor is not None:
            f = aft(x, floor, z)
            if f in AIR: return (225, 205, 180)
            if f in ('water', 'iron_trapdoor') or 'concrete' in f: return vox.color(f)
            if 'copper' in f: return tuple(int(v * .35 + 160) for v in vox.color(f))
        return SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
def plan(y, floor, title, lab, x0=2933, x1=2979, z0=4390, z1=4431, s=14):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (x, z, t) in lab:
        px, pz = 10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2; dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
a = plan(62, 61, '1층 아래 높이(Y62): 선로 마당·종점·창고', [(2940, 4400, '승강장'), (2946, 4400, '붉은 갈림'), (2954, 4395, '노란 갈림'), (2962, 4398, '푸른 갈림'), (2950, 4399, '막힌 길'), (2960, 4396, '막힌 길'), (2962, 4401, '막힌 길'), (2970, 4398, '푸른 등 굴'), (2974, 4411, '종점'), (2972, 4414, '문 1'), (2970, 4420, '② 화물 창고'), (2967, 4428, '통 셋'), (2976, 4422, '화물 상자·장부'), (2963, 4425, '문 2')])
b = plan(64, 63, '1층 위 높이(Y64): 들머리·난간마루', [(2953, 4413, '들머리'), (2951, 4416, '지름길 다락문'), (2960, 4416, '입구 계단 2'), (2953, 4407, '마당 통로'), (2946, 4403, '붉은 레버'), (2954, 4403, '노란 레버'), (2962, 4403, '푸른 레버'), (2950, 4402, '마당 계단')])
c = plan(58, 57, '2층(Y58): 열쇠 방·박자 낙하', [(2952, 4425, '열쇠 방'), (2952, 4429, '열쇠 상자'), (2939, 4420, '③ 낙하 구멍'), (2940, 4425, '뛰는 곳'), (2960, 4425, '2층 계단'), (2950, 4418, '돌음 계단')])
e = plan(43, 42, '3층(Y43): 물웅덩이·금고', [(2939, 4420, '물웅덩이'), (2942, 4412, '3층 통로'), (2952, 4410, '금고 앞방'), (2958, 4410, '④ 잠긴 상자'), (2952, 4406, '문 3'), (2952, 4401, '밀수꾼 금고'), (2952, 4396, '보물 상자 둘'), (2950, 4417, '돌음 계단(나가는 길)')])
vox.sheet([a, b, c, e], os.path.join(PV, '던전7호_층별평면.png'), '던전 7호 버려진 섬 밀수굴 — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=11):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=col(x, y, z))
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('z', 4412, 2932, 2979, 38, 90, '동서 z4412(왼쪽 서): 입구 계단 1·들머리·3층'), sec('z', 4416, 2932, 2979, 38, 90, '동서 z4416: 입구 계단 2·돌음 계단'),
           sec('z', 4425, 2932, 2979, 38, 90, '동서 z4425: 창고 → 2층 → 낙하 방'), sec('x', 2940, 4390, 4431, 38, 90, '남북 x2940(왼쪽 북): 선로 마당·낙하 굴·물웅덩이'), sec('x', 2952, 4390, 4431, 38, 90, '남북 x2952: 마당·들머리·금고'), sec('x', 2974, 4390, 4431, 38, 90, '남북 x2974: 종점 선로·창고')], os.path.join(PV, '던전7호_단면.png'), '던전 7호 — 단면', cols=3)
def blocks(fn, x0, x1, y0, y1, z0, z1, skip=()): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and not n.endswith('grass') and n not in skip}
EB = (2928, 2985, 68, 100, 4390, 4434); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((2936.5, 87.2, 4413.5), (2958, 82, 4412.5), '서쪽 길가에서'), ((2950.5, 84.0, 4415.5), (2959, 82, 4412.2), '입구 앞에서'), ((2948.5, 90, 4402.5), (2959, 81, 4412.5), '북서쪽 위에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=440, fov=70, title='전: ' + t), vox.persp(Ba, eye, tgt, W=760, H=440, fov=70, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전7호_입구_전후.png'), '던전 7호 입구 — 같은 자리 전/후', cols=2)
THIN = ('spruce_fence',)
def eye(bx, e, t, ti, fov=85, skip=()): return vox.persp(blocks(aft, *bx, skip=skip), e, t, W=760, H=450, fov=fov, sky=(20, 18, 16), title=ti)
vox.sheet([eye((2936, 2970, 60, 70, 4392, 4406), (2950.5, 66.2, 4404.6), (2952, 61.5, 4397), '① 난간마루에서 본 선로 마당', 95, THIN), eye((2936, 2971, 60, 70, 4392, 4406), (2953.5, 66.6, 4403.2), (2970, 62, 4397.5), '① 동쪽 푸른 등 굴 쪽', 80, THIN),
           eye((2963, 2977, 60, 68, 4414, 4429), (2970.5, 63.6, 4418.5), (2970.5, 63, 4428), '② 창고의 통 셋'), eye((2963, 2977, 60, 68, 4414, 4429), (2968.5, 63.6, 4421.5), (2976.5, 63.2, 4421.5), '② 화물 상자와 장부'),
           eye((2935, 2945, 40, 63, 4418, 4429), (2940.0, 59.8, 4426.0), (2940.0, 58.6, 4419), '③ 뛰는 곳에서 본 구멍과 등 여섯'), eye((2935, 2945, 39, 49, 4416, 4427), (2942.5, 44.6, 4425.5), (2939, 43, 4419), '3층 물웅덩이'),
           eye((2945, 2959, 41, 49, 4394, 4415), (2948.5, 44.6, 4412.5), (2958, 43.6, 4409.5), '④ 금고 앞방: 잠긴 상자'), eye((2945, 2959, 41, 49, 4394, 4406), (2952.5, 44.6, 4404.6), (2952.5, 43.4, 4396), '밀수꾼 금고')], os.path.join(PV, '던전7호_안_눈높이.png'), '던전 7호 안 — 눈높이(블록 색만, 빛 없음. 표지·선로는 네모로 보임)', cols=2)
print('ok')
