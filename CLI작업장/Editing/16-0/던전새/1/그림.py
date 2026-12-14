r"""16-0 던전새 1호 그림(읽기만) → CLI작업장/Preview/16-0/던전새1_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림.py [평면만]"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_1.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'g1.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names_1.json'), encoding='utf8'))]
C = json.load(open(os.path.join(HERE, '던전새1_칸.json'), encoding='utf8'))
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in C['칸']}
OPEN = {tuple(map(int, k.split(','))): v.split('[')[0] for k, v in json.load(open(os.path.join(HERE, '던전새1_열림.json'), encoding='utf8')).items()} if os.path.exists(os.path.join(HERE, '던전새1_열림.json')) else {}
vox.OWN.update({'stone_bricks': (122, 122, 122), 'mossy_stone_bricks': (112, 120, 100), 'cracked_stone_bricks': (112, 112, 112), 'tuff_bricks': (98, 102, 92), 'polished_andesite': (135, 137, 136),
    'deepslate_tiles': (60, 60, 64), 'deepslate_bricks': (72, 72, 76), 'cracked_deepslate_tiles': (55, 55, 58), 'cracked_deepslate_bricks': (66, 66, 70), 'polished_deepslate': (84, 84, 88), 'chiseled_deepslate': (70, 70, 74), 'cobbled_deepslate': (80, 80, 84),
    'polished_blackstone_bricks': (48, 42, 50), 'cracked_polished_blackstone_bricks': (44, 38, 46), 'polished_blackstone': (56, 50, 58), 'gilded_blackstone': (120, 90, 50), 'gold_block': (246, 208, 61),
    'waxed_oxidized_copper': (80, 160, 135), 'waxed_copper_block': (195, 110, 80), 'prismarine_bricks': (99, 171, 158), 'dark_prismarine': (51, 91, 75), 'sea_lantern': (205, 230, 225), 'sea_pickle': (110, 140, 60),
    'iron_trapdoor': (200, 200, 205), 'iron_door': (205, 205, 210), 'iron_chain': (70, 75, 85), 'iron_bars': (160, 160, 165), 'lever': (120, 100, 80), 'polished_blackstone_button': (60, 55, 62), 'soul_lantern': (90, 215, 225), 'lantern': (250, 190, 90),
    'ladder': (170, 125, 70), 'dark_oak_wall_sign': (75, 55, 35), 'bell': (230, 190, 60), 'jack_o_lantern': (230, 140, 30), 'note_block': (110, 70, 50), 'bookshelf': (140, 100, 60), 'bone_block': (225, 220, 200),
    'orange_terracotta': (162, 84, 38), 'light_blue_terracotta': (113, 109, 138), 'white_terracotta': (210, 178, 161), 'brown_terracotta': (77, 51, 36), 'dark_oak_planks': (66, 43, 20), 'stripped_dark_oak_wood': (96, 76, 49),
    'deepslate_brick_wall': (72, 72, 76), 'stone_brick_wall': (122, 122, 122), 'deepslate_brick_stairs': (72, 72, 76), 'stone_brick_stairs': (122, 122, 122), 'polished_blackstone_brick_stairs': (48, 42, 50), 'dark_oak_stairs': (66, 43, 20), 'water': (60, 90, 200), 'spruce_planks': (114, 84, 48), 'chest': (160, 110, 40)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z, op=False): return (op and OPEN.get((x, y, z))) or F.get((x, y, z)) or bef(x, y, z)
ROCK = (196, 196, 196); ROOM = (252, 248, 236); SKY = (222, 236, 250)
def col(x, y, z, floor=None, op=False):
    n = aft(x, y, z, op)
    if n in AIR or (floor is not None and (n.endswith('lantern') and n != 'sea_lantern' or n.endswith('_sign') or n == 'iron_chain')):
        if floor is not None:
            f = aft(x, floor, z, op)
            if f in AIR: return (225, 205, 180)
            if f in ('water',) or f == 'iron_trapdoor' or 'gold' in f or 'copper' in f or 'sea_lantern' in f: return vox.color(f)
        return SKY if y > G[z - Z0, x - X0] else ROOM
    if (x, y, z) in F: return vox.color(n)
    return ROCK
X_0, X_1, Z_0, Z_1 = 3626, 3716, 2433, 2545
def plan(y, floor, title, lab, lines=(), s=9, op=False):
    im = Image.new('RGB', ((X_1 - X_0 + 1) * s + 20, (Z_1 - Z_0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    P = lambda x, z: (10 + (x - X_0) * s + s // 2, 38 + (z - Z_0) * s + s // 2)
    for x in range(X_0, X_1 + 1):
        for z in range(Z_0, Z_1 + 1): px, pz = 10 + (x - X_0) * s, 38 + (z - Z_0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor, op))
    for x in range((X_0 // 10 + 1) * 10, X_1 + 1, 10): dr.text((10 + (x - X_0) * s, 40 + (Z_1 - Z_0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((Z_0 // 10 + 1) * 10, Z_1 + 1, 10): dr.text((12, 38 + (z - Z_0) * s), str(z), fill=(90, 90, 90), font=FS)
    for pts, c, w in lines:
        q = [P(*p) for p in pts]; dr.line(q, fill=c, width=w)
        dr.ellipse([q[-1][0] - 5, q[-1][1] - 5, q[-1][0] + 5, q[-1][1] + 5], fill=c)
    for (x, z, t) in lab:
        px, pz = P(x, z); dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
RED, GRN, BLU, ORG, PUR = (210, 40, 40), (20, 150, 60), (40, 90, 220), (230, 130, 20), (140, 60, 200)
L1 = [(3642, 2540, '입구(봉분, 남쪽 문)'), (3642, 2510, '입구 회랑'), (3650, 2478, '대회랑'), (3650, 2452, '묘지기 방'), (3647, 2446, '[나] 다락문'), (3656, 2498, '[가] 금 간 바닥'), (3656, 2502, '무너진 예배실'),
      (3682, 2470, '왕의 우물 위 다리'), (3682, 2480, '[다] 우물 덧문'), (3706, 2451, '봉인된 보물방(열쇠)'), (3699, 2451, '잠긴 문'), (3705, 2499, '종지기 탑(액자 넷)'), (3662, 2456, '[바] 사슬 승강기 위'), (3662, 2464, '승강기 곁방')]
LN1 = [([(3642, 2486), (3642, 2478)], (90, 90, 90), 2), ([(3655, 2486), (3655, 2496)], BLU, 3), ([(3666, 2478), (3700, 2499)], (90, 90, 90), 2), ([(3693, 2463), (3699, 2451)], RED, 3)]
L2 = [(3656, 2499, '[가] 떨어지는 곳(물)'), (3652, 2494, '사제 숙소(열쇠)'), (3636, 2484, '관 창고'), (3642, 2451, '납골당'), (3647, 2447, '[나] 사다리·레버'), (3678, 2468, '우물 둘레 회랑'), (3686, 2478, '[라] 우물 사다리'),
      (3705, 2448, '순장 행렬 방(벽화)'), (3701, 2437, '[마] 돌계단 ↓'), (3702, 2496, '물에 잠긴 묘(물길)'), (3712, 2507, '수문 레버'), (3712, 2511, '곁방 철문'), (3689, 2493, '회랑 남쪽 철문'), (3700, 2513, '물 밖 길'), (3682, 2478, '우물(물)')]
LN2 = [([(3652, 2494), (3640, 2496), (3638, 2490), (3636, 2476), (3636, 2458), (3642, 2451), (3658, 2450), (3666, 2452), (3666, 2468), (3672, 2468)], GRN, 3), ([(3692, 2463), (3698, 2453), (3705, 2448)], (90, 90, 90), 2),
       ([(3700, 2489), (3702, 2494), (3701, 2502), (3706, 2502), (3706, 2509), (3711, 2509)], BLU, 3), ([(3712, 2512), (3689, 2513), (3689, 2494)], ORG, 3)]
L3 = [(3682, 2478, '우물 바닥([라])'), (3677, 2478, '서 수문'), (3682, 2483, '남 수문'), (3687, 2500, '왕의 길'), (3690, 2516, '→ 일곱 증표 제단'), (3650, 2456, '순장 회랑(석상 넷)'), (3658, 2447, '잠긴 문(행렬)'),
      (3672, 2450, '★ 왕의 묘실 · 증표'), (3662, 2456, '[바] 승강기 발판·레버'), (3665, 2437, '[마] 북길(창으로 묘실)'), (3690, 2532, '제단 방')]
LN3 = [([(3684, 2437), (3646, 2437), (3646, 2445)], PUR, 3), ([(3676, 2478), (3650, 2478), (3650, 2470)], (90, 90, 90), 2), ([(3682, 2484), (3690, 2490), (3690, 2518)], (90, 90, 90), 2)]
a = plan(52, 51, '1층(Y52)  파랑=떨어지는 길 · 빨강=잠긴 문', L1, LN1); b = plan(40, 39, '2층(Y40)  초록=고리1 귀로(납골당→회랑) · 파랑=물길 · 주황=물 밖 지름길', L2, LN2); c = plan(24, 23, '3층(Y24)  보라=돌계단에서 순장 회랑', L3, LN3)
note = Image.new('RGB', a.size, 'white'); dr = ImageDraw.Draw(note)
T = ['얽힌 고리(되돌아오는 길)', '1. 대회랑 → 예배실 [가] 떨어짐 → 사제 숙소 → 관 창고 → 납골당 → [나] 다락문 → 묘지기 방 → 대회랑',
     '2. 우물 둘레 → 순장 행렬 방 → [마] 돌계단 → 순장 회랑 → 왕의 길(우물 바닥) → [라] 우물 사다리 → 우물 둘레', '3. 대회랑 → 우물 다리 [다] 덧문(종이 울린 뒤) → 우물 물 → 우물 둘레 (두 번째 들어가는 길)',
     '4. 우물 둘레 → 물에 잠긴 묘 → 수문 곁방 → 물 밖 길 → 회랑 남쪽 철문 → 우물 둘레', '5. 대회랑 → … → 왕의 묘실 → [바] 사슬 승강기 → 승강기 곁방 → 대회랑', '',
     '지름길(한쪽에서 처음 엶, 되돌림까지 열린 채)', '[나] 납골당 사다리 위 레버 → 묘지기 방 다락문', '[바] 왕의 묘실 레버 → 사슬 승강기(1층 덮개 열림)', '물 밖 길: 곁방 레버 → 곁방 철문, 길 끝 레버 → 회랑 남쪽 철문', '',
     '잠긴 문(다른 곳의 열쇠·퍼즐)', '봉인된 보물방 ← 묘지기 열쇠(2층 사제 숙소)', '우물 바닥 수문 ← 물에 잠긴 묘의 수문 레버(물길 미로 끝)', '왕의 묘실 문 ← 순장 행렬 차례(2층 벽화 → 3층 석상 단추)', '우물 덧문 ← 종지기 탑 액자 넷(떨어지는 길을 여는 장치)']
for i, t in enumerate(T): dr.text((14, 14 + i * 24), t, fill='black', font=FB if t and not t[0].isdigit() and not t.startswith(('[', '봉', '우', '왕', '물')) else FS)
vox.sheet([a, b, c, note], os.path.join(PV, '던전새1_층별평면.png'), '던전 1호 지하 왕묘(새) — 층별 평면(위 = 북)', cols=2)
if len(sys.argv) > 1: sys.exit()
def sec(ax, c0, u0, u1, y0, y1, title, s=8):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=col(x, y, z))
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('z', 2478, X_0, X_1, 18, 76, '동서 z2478(왼쪽 서): 대회랑·우물(물)·회랑·3층 길'), sec('x', 3682, Z_0, Z_1, 18, 76, '남북 x3682(왼쪽 북): 우물·왕의 길·제단'),
           sec('x', 3642, Z_0, Z_1, 18, 76, '남북 x3642: 봉분 입구·계단·입구 회랑·대회랑'), sec('x', 3656, Z_0, Z_1, 18, 76, '남북 x3656: 묘지기 방·예배실 → 사제 숙소(떨어지는 굴)')], os.path.join(PV, '던전새1_단면.png'), '던전 1호 — 단면', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1, skip=()): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and not n.endswith('grass') and n not in ('fern', 'bush', 'leaf_litter', 'short_dry_grass') and n not in skip}
EB = (3620, 3666, 62, 80, 2478, 2552); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for e, tgt, t in (((3642.5, 66.6, 2553.5), (3642.5, 67, 2530), '정면(남쪽 들에서)'), ((3624.5, 70, 2548.5), (3642, 66, 2528), '남서쪽 위에서'), ((3642.5, 66.6, 2539.5), (3642.5, 66.6, 2531), '문 앞')):
    I += [vox.persp(Bb, e, tgt, W=760, H=440, fov=70, title='전: ' + t), vox.persp(Ba, e, tgt, W=760, H=440, fov=70, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전새1_입구_전후.png'), '던전 1호 입구 — 같은 자리 전/후(옛 봉분은 땅으로 되돌림)', cols=2)
def eye(bx, e, t, ti, fov=85, skip=(), op=False): return vox.persp({(x, y, z): n for x in range(bx[0], bx[1] + 1) for z in range(bx[4], bx[5] + 1) for y in range(bx[2], bx[3] + 1) for n in (aft(x, y, z, op),) if n not in AIR and n not in skip}, e, t, W=760, H=450, fov=fov, sky=(20, 18, 16), title=ti)
vox.sheet([eye((3634, 3666, 50, 60, 2469, 2487), (3637.5, 54.2, 2478.5), (3664, 54, 2478.5), '대회랑(서 → 동)'), eye((3666, 3698, 22, 60, 2462, 2494), (3671.5, 42.6, 2474.5), (3682, 37, 2478.5), '2층 둘레에서 내려다본 우물(물이 찬 처음)'),
           eye((3666, 3698, 22, 60, 2462, 2494), (3670.5, 42.2, 2466.5), (3684, 40, 2480), '2층 우물 둘레 회랑'), eye((3666, 3698, 22, 60, 2462, 2494), (3686.5, 36, 2478.5), (3680, 24, 2478.5), '물 빠진 뒤 우물 바닥(사다리에서)', op=True),
           eye((3698, 3712, 50, 62, 2492, 2506), (3702.5, 54.2, 2502.5), (3706, 57, 2494), '종지기 탑(액자·종)'), eye((3698, 3714, 38, 48, 2439, 2456), (3702.5, 42.2, 2448.5), (3712, 42, 2448), '순장 행렬 방 벽화'),
           eye((3640, 3659, 22, 32, 2440, 2472), (3650.5, 26.2, 2469.5), (3650, 25, 2442), '순장 회랑 석상 넷'), eye((3659, 3686, 22, 32, 2440, 2460), (3661.5, 26.2, 2447.5), (3684, 25, 2449), '왕의 묘실', op=True),
           eye((3677, 3697, 22, 32, 2484, 2540), (3690.5, 26.2, 2488.5), (3690.5, 25, 2530), '왕의 길 → 제단'), eye((3696, 3716, 33, 46, 2486, 2512), (3702.5, 41.4, 2490.5), (3705, 37, 2504), '물에 잠긴 묘(물길) 들머리에서')],
          os.path.join(PV, '던전새1_안_눈높이.png'), '던전 1호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
