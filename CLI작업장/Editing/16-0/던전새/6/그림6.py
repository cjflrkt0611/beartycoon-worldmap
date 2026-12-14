r"""던전새 6호 그림(읽기만) → CLI작업장/Preview/16-0/던전새6_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림6.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_6.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'G6.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_6.json'), encoding='utf8'))]
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in json.load(open(os.path.join(HERE, '던전새6_칸.json'), encoding='utf8'))['칸']}
vox.OWN.update({'bookshelf': (140, 95, 50), 'chiseled_bookshelf': (150, 105, 60), 'lectern': (170, 130, 80), 'jungle_wood': (95, 75, 40), 'jungle_log': (95, 75, 40), 'stripped_jungle_wood': (175, 130, 80),
    'stripped_dark_oak_wood': (80, 58, 38), 'dark_oak_planks': (70, 48, 28), 'spruce_planks': (115, 85, 50), 'spruce_stairs': (115, 85, 50), 'mossy_stone_bricks': (112, 120, 100), 'stone_bricks': (122, 122, 122),
    'chiseled_stone_bricks': (135, 135, 135), 'iron_door': (205, 205, 210), 'iron_trapdoor': (200, 200, 205), 'iron_bars': (150, 150, 160), 'shroomlight': (240, 150, 70), 'verdant_froglight': (200, 230, 150),
    'red_wool': (170, 40, 40), 'blue_wool': (50, 60, 160), 'green_wool': (70, 120, 40), 'hanging_roots': (150, 110, 80), 'mangrove_roots': (90, 70, 45), 'water': (60, 90, 200), 'gold_block': (240, 200, 60), 'ladder': (170, 125, 70)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None):
    n = aft(x, y, z)
    if n in AIR or (floor is not None and (n.endswith('lantern') or 'candle' in n or n.endswith('button') or n == 'hanging_roots' or n.endswith('sign'))):
        if floor is not None:
            f = aft(x, floor, z)
            if f in AIR: return (225, 205, 180)
            if f in ('water', 'gold_block', 'iron_trapdoor') or 'wool' in f: return vox.color(f)
        return SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else ROOM
    return vox.color(n) if (x, y, z) in F else ROCK
X_0, X_1, Z_0, Z_1 = 504, 597, 2700, 2780
def plan(y, floor, title, lab, lines=(), s=9):
    im = Image.new('RGB', ((X_1 - X_0 + 1) * s + 20, (Z_1 - Z_0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(X_0, X_1 + 1):
        for z in range(Z_0, Z_1 + 1): px, pz = 10 + (x - X_0) * s, 38 + (z - Z_0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((X_0 // 10 + 1) * 10, X_1 + 1, 10): dr.text((10 + (x - X_0) * s, 40 + (Z_1 - Z_0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((Z_0 // 10 + 1) * 10, Z_1 + 1, 10): dr.text((12, 38 + (z - Z_0) * s), str(z), fill=(90, 90, 90), font=FS)
    P = lambda x, z: (10 + (x - X_0) * s + s // 2, 38 + (z - Z_0) * s + s // 2)
    for pts, c in lines: dr.line([P(*p) for p in pts], fill=c, width=4)
    for (x, z, t) in lab:
        px, pz = P(x, z); dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
LOOP = (220, 60, 160); SH = (20, 150, 60); DROP = (30, 110, 230)
a = plan(64, 62, '1층(발 Y63): 열람 마당·목록실 둘·발코니   분홍=고리 초록=지름길',
    [(511, 2741, '뿌리 문(입구)'), (532, 2741, '열람 마당'), (525, 2738, '안내 상자'), (534, 2713, '북쪽 목록실'), (523, 2712, '책장 틈(미끄럼)'), (536, 2767, '① 남쪽 목록실'), (537, 2770, '금색 접시'), (545, 2767, '문(추 3)'),
     (541, 2774, '돌 추 상자'), (571, 2741, '발코니'), (576, 2745, '숨은 책장'), (548, 2750, '뿌리 계단'), (537, 2747, '승강 다락문')],
    [([(532, 2741), (536, 2767), (546, 2767), (574, 2767), (574, 2745), (548, 2745), (532, 2741)], LOOP), ([(576, 2745), (589, 2746), (589, 2756)], SH)])
b = plan(54, 52, '2층(발 Y53): 잉크 공방·뿌리 기둥 둘레·서가 미로 둘·지도실',
    [(527, 2710, '잉크 공방'), (521, 2716, '열쇠 상자'), (530, 2705, '다락문(사다리)'), (557, 2741, '뿌리 기둥'), (557, 2744, '뿌리 틈(떨어짐)'), (527, 2769, '지도실'), (534, 2766, '문(열쇠)'),
     (580, 2714, '② 북동 서가 미로'), (590, 2704, '붉은 책등'), (580, 2767, '③ 남동 서가 미로'), (589, 2757, '출구 책장'), (590, 2759, '버섯 단추')],
    [([(527, 2710), (549, 2712), (550, 2725), (552, 2733), (557, 2741)], LOOP), ([(552, 2757), (552, 2766), (534, 2766)], LOOP), ([(589, 2756), (589, 2746)], SH), ([(592, 2706), (592, 2716)], SH)])
c = plan(44, 42, '3층(발 Y43): 물웅덩이·뿌리 굴·봉인 서고·첫 책의 방',
    [(557, 2741, '뿌리 밑 물웅덩이'), (528, 2712, '뿌리 굴'), (530, 2705, '사다리·레버'), (579, 2712, '④ 봉인 서고'), (575, 2708, '독서대 셋'), (579, 2723, '봉인 문'), (568, 2757, '수문'),
     (579, 2765, '첫 책의 방(증표)'), (571, 2770, '승강 레버'), (537, 2749, '물기둥 승강')],
    [([(557, 2744), (546, 2732), (537, 2730), (536, 2714), (528, 2712)], DROP), ([(568, 2752), (568, 2762), (579, 2765)], SH), ([(571, 2770), (538, 2771), (537, 2749)], SH)])
os.makedirs(PV, exist_ok=True)
vox.sheet([a, b, c], os.path.join(PV, '던전새6_층별평면.png'), '던전 6호 뿌리 서고 — 층별 평면(위 = 북, 파랑 선 = 떨어지는 길)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=8):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=col(x, y, z))
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('z', 2741, 504, 597, 38, 90, '동서 z2741(왼쪽 서): 뿌리 문·내림 계단·열람 마당·뿌리 기둥·발코니'), sec('z', 2712, 504, 597, 38, 90, '동서 z2712: 북쪽 목록실·미끄럼·잉크 공방·북동 미로'),
           sec('z', 2767, 504, 597, 38, 90, '동서 z2767: 남쪽 목록실·지도실·남동 미로·첫 책의 방'), sec('x', 557, 2700, 2780, 38, 90, '남북 x557(왼쪽 북): 뿌리 기둥 둘레·뿌리 틈·물웅덩이'),
           sec('x', 537, 2700, 2780, 38, 90, '남북 x537: 목록실 둘·물기둥 승강'), sec('x', 579, 2700, 2780, 38, 90, '남북 x579: 봉인 서고·복도·첫 책의 방')], os.path.join(PV, '던전새6_단면.png'), '던전 6호 — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1, skip=()): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and not n.endswith('grass') and n not in skip and n != 'short_grass'}
EB = (470, 530, 64, 100, 2705, 2777); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for e, t, ti in (((488.5, 76.6, 2741.5), (512, 76, 2741.5), '서쪽 정면 눈높이'), ((494.5, 78.0, 2728.5), (512, 76, 2741), '남서쪽에서'), ((496.5, 84, 2753.5), (512, 75, 2741), '북서쪽 위에서')):
    I += [vox.persp(Bb, e, t, W=760, H=440, fov=70, title='전: ' + ti), vox.persp(Ba, e, t, W=760, H=440, fov=70, title='후: ' + ti)]
vox.sheet(I, os.path.join(PV, '던전새6_입구_전후.png'), '던전 6호 입구 뿌리 문 — 같은 자리 전/후', cols=2)
THIN = ('spruce_fence', 'dark_oak_fence', 'iron_bars')
def eye(bx, e, t, ti, fov=85, skip=()): return vox.persp(blocks(aft, *bx, skip=skip), e, t, W=760, H=450, fov=fov, sky=(20, 18, 16), title=ti)
vox.sheet([eye((520, 560, 60, 70, 2728, 2756), (526.5, 64.6, 2741.5), (545, 63, 2741.5), '열람 마당(입구 계단 끝에서 동쪽)'), eye((528, 546, 60, 68, 2758, 2776), (533.5, 64.6, 2763.5), (538, 62.5, 2771), '① 남쪽 목록실: 금색 접시와 촛불 셋'),
           eye((545, 570, 40, 68, 2724, 2758), (551.5, 54.6, 2731.5), (557, 50, 2744), '2층 뿌리 기둥 둘레', 90, THIN), eye((566, 594, 50, 58, 2702, 2730), (568.5, 54.6, 2722.5), (575, 54, 2712), '② 북동 서가 미로 들목: 천장 뿌리'),
           eye((566, 594, 50, 58, 2755, 2780), (569.5, 54.6, 2759.5), (580, 54, 2767), '③ 남동 서가 미로'), eye((570, 590, 40, 49, 2704, 2724), (579.5, 44.6, 2719.5), (579, 43.5, 2708), '④ 봉인 서고: 독서대 셋'),
           eye((570, 590, 40, 50, 2756, 2775), (575.5, 44.6, 2760.5), (587, 43.5, 2766), '첫 책의 방'), eye((545, 570, 38, 50, 2726, 2758), (548.5, 44.6, 2735.5), (557, 43, 2744), '3층 뿌리 밑 물웅덩이', 90)],
          os.path.join(PV, '던전새6_안_눈높이.png'), '던전 6호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
