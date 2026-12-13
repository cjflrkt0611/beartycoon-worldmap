r"""16-0 던전4 그림(읽기만) → CLI작업장/Preview/16-0/던전4_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_d4.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'd4_G.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_d4.json'), encoding='utf8'))]
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(os.path.join(HERE, '던전4_칸.json'), encoding='utf8'))['칸']}
vox.OWN.update({'mud_bricks': (137, 104, 79), 'mossy_stone_bricks': (115, 121, 105), 'waxed_oxidized_cut_copper': (80, 160, 135), 'waxed_oxidized_chiseled_copper': (80, 160, 135), 'waxed_oxidized_cut_copper_stairs': (80, 160, 135),
    'waxed_oxidized_cut_copper_slab': (80, 160, 135), 'waxed_cut_copper': (195, 110, 80), 'waxed_copper_block': (195, 110, 80), 'waxed_weathered_copper': (110, 150, 110), 'waxed_weathered_cut_copper': (110, 150, 110), 'waxed_chiseled_copper': (190, 105, 75),
    'polished_deepslate': (72, 72, 78), 'light_blue_concrete': (60, 175, 220), 'water': (55, 95, 200), 'bubble_column': (120, 160, 235), 'soul_sand': (85, 65, 50), 'magma_block': (160, 70, 20),
    'big_dripleaf': (95, 150, 60), 'big_dripleaf_stem': (85, 130, 55), 'muddy_mangrove_roots': (90, 70, 55), 'mangrove_roots': (95, 70, 45), 'mangrove_log': (85, 55, 45), 'packed_mud': (140, 105, 80), 'lantern': (240, 200, 90),
    'sea_lantern': (205, 230, 225), 'glass': (200, 225, 235), 'orange_stained_glass': (230, 140, 50), 'light_blue_stained_glass': (110, 170, 225), 'lime_stained_glass': (130, 200, 60), 'orange_concrete': (225, 100, 10), 'lime_concrete': (95, 170, 25),
    'red_concrete': (145, 35, 35), 'yellow_concrete': (240, 175, 20), 'pink_concrete': (215, 100, 145), 'gray_concrete': (55, 58, 62), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'mangrove_wall_sign': (120, 60, 50),
    'lever': (120, 100, 80), 'stone_button': (140, 140, 140), 'chest': (160, 110, 40), 'barrel': (130, 95, 55), 'ladder': (170, 125, 70), 'moss_block': (90, 120, 50), 'mossy_stone_brick_stairs': (115, 121, 105), 'mud_brick_stairs': (137, 104, 79)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
PC = {'iron_door': (20, 20, 20), 'iron_trapdoor': (20, 20, 20), 'lever': (230, 120, 0), 'stone_button': (90, 90, 90), 'chest': (200, 140, 30), 'ladder': (170, 110, 50), 'lantern': (240, 200, 60),
      'mangrove_wall_sign': (120, 60, 50), 'big_dripleaf': (60, 170, 40), 'water': (70, 120, 225), 'bubble_column': (150, 190, 250)}
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in PC: return PC[n]
    if n in AIR:
        if floor is not None:
            f = aft(x, floor, z)
            if f in ('water', 'bubble_column'): return (110, 150, 235)
            if f in AIR: return (225, 205, 180)
            if f in PC: return PC[f]
        return SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
def plan(y, floor, title, lab, x0=1809, x1=1861, z0=4386, z1=4429, s=13):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    for (x, z, t) in lab:
        px, pz = 10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2; dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
a = plan(67, 66, '1층과 위 복도(걷는 Y67) — 파랑 = 물, 살구색 = 낮은 바닥', [(1852, 4418, '들머리'), (1856, 4416, '지름길 다락문'), (1844, 4414, '입구 계단 2'), (1829, 4420, '기계 홀'), (1832, 4407, '② 흘림잎 들머리 턱'), (1830, 4400, '② 쉬는 섬'),
    (1833, 4391, '② 끝 턱'), (1849, 4390, '③ 레버 다섯'), (1857, 4393, '③ 개구리불 셋'), (1845, 4398, '③ 철문'), (1851, 4400, '① 관 판·단추'), (1850, 4407, '① 잠긴 못'), (1818, 4402, '④ 높은 관 꼭대기'), (1814, 4397, '④ 주황 관'), (1814, 4392, '④ 하늘 관'), (1820, 4393, '④ 초록 관')])
b = plan(57, 56, '2층(걷는 Y57)', [(1830, 4408, '2층 복도'), (1842, 4408, '못 바닥 철문 →계단'), (1818, 4408, '④ 물가'), (1814, 4402, '낮은 관'), (1818, 4403, '높은 관'), (1820, 4398, '창 너머 방'), (1820, 4400, '유리창'),
    (1814, 4395, '서쪽 물길'), (1832, 4392, '북쪽 복도'), (1849, 4394, '가라앉은 저장고'), (1856, 4395, '보물 상자'), (1850, 4390, '보물표 상자'), (1850, 4408, '지름길 통로'), (1856, 4416, '사다리')])
c = plan(62, 61, '흘림잎 구덩이·못 바닥(Y62)', [(1832, 4402, '② 얕은 물'), (1827, 4403, '돌아오는 계단'), (1850, 4407, '① 못 바닥(물 빠진 뒤)'), (1856, 4405, '못 계단')], 1824, 1860, 4388, 4412, 16)
DVJ = json.load(open(os.path.join(HERE, '던전4_장치.json'), encoding='utf8'))
def elev(rot, title, s=30):                              # 관 판 정면(남쪽에서 북쪽 벽을 봄, 왼쪽 = 서)
    x0, x1, y0, y1 = 1844, 1858, 66, 73; ARM = [(0, 1), (1, 0), (0, -1), (-1, 0)]; IN = [3, 0, 3, 2, 3, 0]; OUT = [2, 1, 0, 1, 2, 1]
    w = [0] * 6; ok = True
    for i in range(6):
        hs = (rot[i], (rot[i] + 1) % 4)
        if not ok or IN[i] not in hs: break
        w[i] = 1; ok = OUT[i] in hs
    m = {}
    for i, (cx, cy) in enumerate(DVJ['관']):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): m[(cx + dx, cy + dy)] = (72, 72, 78)
        cc = (60, 175, 220) if w[i] else (205, 115, 75); m[(cx, cy)] = cc
        for a_ in (rot[i], (rot[i] + 1) % 4): m[(cx + ARM[a_][0], cy + ARM[a_][1])] = cc
    m[(1846, 71)] = (60, 175, 220); m[(1856, 68)] = (60, 175, 220) if (w[5] and ok) else (205, 115, 75)
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            cc = m.get((x, y), (137, 104, 79)); X, Y = 10 + (x - x0) * s, 36 + (y1 - y) * s
            dr.rectangle([X, Y, X + s - 1, Y + s - 1], fill=cc, outline=(235, 235, 235))
    for (cx, cy) in DVJ['관']: X, Y = 10 + (cx - x0) * s + s // 2, 36 + (y1 - cy) * s + s // 2; dr.ellipse([X - 4, Y - 4, X + 4, Y + 4], fill=(150, 150, 150), outline='black')
    X = 10 + (1846 - x0) * s; dr.text((X - 6, 36 + (y1 - 73) * s + 6), '물통', fill='black', font=FS); X = 10 + (1856 - x0) * s; dr.text((X - 10, 36 + (y1 - 67) * s + 6), '배수구', fill='black', font=FS)
    return im
e = elev(DVJ['관처음'], '① 관 판 처음(남쪽에서 봄) — 주황 = 관, 하늘 = 물'); e2 = elev(DVJ['관정답'], '① 관 판 정답 — 물이 배수구까지')
vox.sheet([a, b, c, e, e2], os.path.join(PV, '던전4_층별평면.png'), '던전 4호 잠긴 기계 저장고 — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=11):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z); cc = col(x, y, z)
            if (x, y, z) not in F and n not in AIR and y >= G[z - Z0, x - X0] - 1: cc = vox.color(n)
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('x', 1838, 4386, 4430, 50, 90, '남북 x1838(왼쪽 북): 입구 계단 1·흘림잎 방·기계 홀'), sec('z', 4408, 1809, 1861, 50, 80, '동서 z4408(왼쪽 서): 물가·2층 복도·계단·잠긴 못'),
           sec('x', 1818, 4386, 4414, 50, 76, '남북 x1818: 높은 관·위 복도·창 너머 방', 14), sec('x', 1814, 4386, 4414, 50, 76, '남북 x1814: 낮은 관·주황·하늘 관(아래로)', 14),
           sec('x', 1850, 4386, 4426, 50, 80, '남북 x1850: 개구리불 방·조종실·못·저장고·지름길', 11), sec('x', 1832, 4386, 4414, 55, 76, '남북 x1832: 흘림잎(잎·줄기)과 구덩이', 14)], os.path.join(PV, '던전4_단면.png'), '던전 4호 — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion')}
EB = (1818, 1860, 72, 100, 4405, 4450); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((1838.5, 83.6, 4440.5), (1838.5, 83, 4424.5), '기계 앞 골에서 북쪽으로'), ((1847.5, 84.6, 4434.5), (1838.5, 83, 4423.5), '남동쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='전: ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전4_입구_전후.png'), '던전 4호 입구 — 같은 자리 전/후(남쪽 = 고대 기계 2 쪽)', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((1826, 1839, 60, 73, 4389, 4410), (1832.5, 68.6, 4408.5), (1834, 66, 4398), '② 들머리 턱에서 흘림잎 길'),
           eye((1841, 1859, 65, 74, 4388, 4399), (1849.5, 68.6, 4397.3), (1849.5, 69, 4389), '③ 레버 다섯과 색판(북쪽 벽)'),
           eye((1841, 1859, 65, 74, 4388, 4399), (1845.5, 68.6, 4394.5), (1858, 69.5, 4393.5), '③ 동쪽 벽 개구리불 자리(꺼진 상태)'),
           eye((1841, 1858, 60, 74, 4398, 4412), (1850.5, 68.6, 4403.6), (1850.5, 69.5, 4399), '① 조종실 남쪽 끝에서 관 판(앞 아래 = 단추)', 100),
           eye((1812, 1825, 53, 67, 4389, 4411), (1823.4, 58.6, 4410.4), (1815, 59, 4401), '④ 물가 동쪽 끝에서 낮은 관·높은 관', 95),
           eye((1842, 1857, 55, 63, 4389, 4400), (1843.6, 58.6, 4398.4), (1856, 57.5, 4392), '가라앉은 저장고(서남 모서리에서)', 95)], os.path.join(PV, '던전4_안_눈높이.png'), '던전 4호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
