r"""16-0 던전3 그림(읽기만) → CLI작업장/Preview/16-0/던전3_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_d3.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'd3_G.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_d3.json'), encoding='utf8'))]
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(os.path.join(HERE, '던전3_칸.json'), encoding='utf8'))['칸']}
vox.OWN.update({'packed_ice': (150, 185, 240), 'blue_ice': (95, 145, 235), 'snow_block': (240, 246, 250), 'powder_snow': (222, 232, 248), 'deepslate_tiles': (62, 62, 68), 'deepslate_bricks': (78, 78, 84),
    'polished_deepslate': (92, 92, 98), 'polished_deepslate_stairs': (92, 92, 98), 'polished_deepslate_slab': (92, 92, 98), 'deepslate_tile_wall': (70, 70, 76), 'dark_prismarine': (50, 100, 85), 'sea_lantern': (205, 230, 225),
    'soul_lantern': (90, 215, 225), 'target': (225, 90, 80), 'redstone_lamp': (120, 70, 40), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'spruce_wall_sign': (120, 85, 50), 'candle': (240, 220, 150), 'ladder': (170, 125, 70), 'lever': (120, 100, 80)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
PC = {'redstone_wire': (220, 30, 30), 'repeater': (180, 0, 80), 'redstone_wall_torch': (255, 110, 0), 'iron_door': (20, 20, 20), 'iron_trapdoor': (20, 20, 20), 'lever': (230, 120, 0), 'target': (235, 60, 50), 'redstone_lamp': (150, 80, 30),
      'chest': (200, 140, 30), 'ladder': (170, 110, 50), 'soul_lantern': (90, 215, 225), 'polished_deepslate_stairs': (150, 150, 160), 'deepslate_tile_wall': (70, 70, 76), 'spruce_wall_sign': (120, 85, 50), 'candle': (240, 200, 90)}
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in PC: return PC[n]
    if n in AIR:
        if floor is not None:
            f = aft(x, floor, z)
            if f in ('blue_ice', 'powder_snow'): return (95, 145, 235) if f == 'blue_ice' else (190, 205, 250)
            if f in AIR: return (225, 205, 180)
            if f in PC: return PC[f]
        return SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
def plan(y, floor, title, lab, x0=4504, x1=4552, z0=893, z1=941, s=13):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (x, z, t) in lab:
        px, pz = 10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2; dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
a = plan(95, 94, '1층(걷는 Y95) — 푸른 칸 = 미끄러운 푸른 얼음, 살구색 = 한 층 낮은 바닥', [(4546, 921, '들머리'), (4548, 925, '지름길 다락문'), (4540, 923, '입구 계단 2'), (4529, 912, '얼음 기둥 큰 방'), (4513, 916, '① 들머리 턱'), (4513, 897, '① 장화 상자'),
    (4517, 914, '돌아오는 디딤'), (4543, 911, '② 쏘는 곳'), (4548, 912, '활 상자'), (4541, 908, '낮은 담'), (4535, 905, '② 철문'), (4529, 902, '2층 계단')])
b = plan(87, 86, '2층(걷는 Y87) — 연한 파랑 = 가루눈', [(4522, 902, '2층 들머리'), (4520, 903, '밑 굴에서 올라오는 계단'), (4521, 911, '③ 가루눈 복도'), (4521, 921, '복도 끝 방'), (4532, 925, '얼음 묘실'), (4537, 921, '보물 상자(하나)'), (4533, 921, '얼음 관'), (4543, 925, '지름길 통로'), (4548, 925, '사다리')])
c = plan(84, 83, '가루눈 밑 굴(걷는 Y84)', [(4521, 911, '③ 밑 굴'), (4519, 904, '올라가는 계단')], 4512, 4532, 896, 924, 18)
e = plan(97, None, '② 과녁 높이 Y97과 기억줄', [(4541, 900, '과녁1'), (4544, 900, '과녁2'), (4547, 900, '과녁3'), (4544, 904, '얼음 기둥'), (4546, 903, '얼음 틈')], 4534, 4552, 893, 915, 22)
vox.sheet([a, b, c, e], os.path.join(PV, '던전3_층별평면.png'), '던전 3호 돌무덤 밑 얼음 굴 — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=11):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z); cc = col(x, y, z)
            if (x, y, z) not in F and n not in AIR and y > 125: cc = vox.color(n)
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('x', 4531, 893, 943, 80, 140, '남북 x4531(왼쪽 북): 돌무덤 밑 입구 계단 1·큰 방·묘실'), sec('z', 923, 4504, 4552, 80, 136, '동서 z923(왼쪽 서): 입구 계단 2·들머리·묘실'),
           sec('x', 4513, 893, 922, 80, 106, '남북 x4513: ① 미끄럼 방', 16), sec('x', 4521, 896, 927, 80, 106, '남북 x4521: ③ 가루눈 복도와 밑 굴', 16)], os.path.join(PV, '던전3_단면.png'), '던전 3호 — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('snow', 'short_grass', 'fern')}
EB = (4512, 4550, 104, 142, 905, 956); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((4531.5, 118.6, 951.5), (4531.5, 120, 936.5), '남쪽 들판에서'), ((4537.5, 119.6, 944.5), (4531.5, 118, 936.5), '입구 앞 남동쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='전: ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전3_입구_전후.png'), '던전 3호 입구 — 같은 자리 전/후(위 건물 = 돌무덤, 그대로)', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((4519, 4538, 93, 102, 904, 920), (4535.0, 96.6, 914.5), (4534.6, 95.8, 905), '큰 방 동쪽에서 본 철문과 표지'),
           eye((4507, 4519, 91, 101, 896, 919), (4513.5, 96.6, 917.2), (4513.5, 94, 903), '① 들머리 턱에서 미끄럼 길'),
           eye((4539, 4549, 93, 102, 899, 914), (4543.5, 96.6, 912.5), (4544.5, 97, 900), '② 쏘는 곳에서 과녁 쪽'),
           eye((4539, 4549, 93, 102, 899, 914), (4540.7, 96.6, 910.5), (4545, 97.3, 900), '② 왼쪽으로 옮겨 서면 과녁2'),
           eye((4517, 4525, 82, 92, 899, 925), (4521.5, 88.6, 900.8), (4521.5, 86.5, 915), '③ 2층 들머리에서 가루눈 복도'),
           eye((4524, 4540, 85, 93, 915, 929), (4528.8, 88.6, 921.5), (4537, 87.5, 921.5), '얼음 묘실: 얼음 관과 보물 상자')], os.path.join(PV, '던전3_안_눈높이.png'), '던전 3호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
