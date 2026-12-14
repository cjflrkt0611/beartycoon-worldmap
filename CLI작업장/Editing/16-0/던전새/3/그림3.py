r"""3호 새 자리 그림(읽기만) → CLI작업장/Preview/16-0/던전새3_{층별평면,단면,입구_전후,안_눈높이}.png
python -I -X utf8 그림3.py"""
import os, sys, json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / '소재다시'))
import vox
PV = HERE.parents[3] / 'Preview/16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(HERE / '판독_새.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(HERE / 'names.json', encoding='utf8'))]
s = np.load(HERE / '설계3_상태.npz'); A = s['A']; BX, BY, BZ = s['BX'], s['BY'], s['BZ']
R = [k.split('[')[0] for k in json.load(open(HERE / '설계3_REG.json', encoding='utf8'))]
CH = {(c['x'], c['y'], c['z']) for c in json.load(open(HERE / '던전새3_칸.json', encoding='utf8'))['칸']}
vox.OWN.update({'packed_ice': (150, 185, 240), 'blue_ice': (95, 145, 235), 'snow_block': (240, 246, 250), 'powder_snow': (222, 232, 248), 'sea_lantern': (205, 230, 225), 'soul_lantern': (90, 215, 225),
                'target': (225, 90, 80), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'spruce_sign': (120, 85, 50), 'ladder': (170, 125, 70), 'lever': (120, 100, 80), 'spruce_fence': (110, 80, 45),
                'spruce_stairs': (114, 84, 48), 'ice': (170, 205, 250), 'bone_block': (225, 220, 200), 'barrel': (130, 95, 55), 'spruce_slab': (114, 84, 48), 'stripped_spruce_log': (170, 130, 85), 'stripped_spruce_wood': (170, 130, 85)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z):
    if BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1] and BZ[0] <= z <= BZ[1]: return R[A[y - BY[0], z - BZ[0], x - BX[0]]]
    return bef(x, y, z)
GT = {}
def G(x, z):
    if (x, z) not in GT:
        y = 140
        while bef(x, y, z) in AIR + ('snow', 'short_grass', 'fern') or bef(x, y, z).endswith(('_leaves', '_log', '_wood')): y -= 1
        GT[(x, z)] = y
    return GT[(x, z)]
ROCK = (150, 150, 150); ROOM = (252, 248, 236); SKY = (222, 236, 250)
PC = {'chest': (200, 140, 30), 'ladder': (170, 110, 50), 'iron_door': (20, 20, 20), 'iron_trapdoor': (20, 20, 20), 'lever': (230, 120, 0), 'target': (235, 60, 50), 'spruce_fence': (110, 80, 45), 'spruce_sign': (120, 85, 50),
      'campfire': (255, 120, 30), 'spruce_stairs': (160, 120, 70), 'ice': (120, 200, 255)}
FLC = {'blue_ice': (95, 145, 235), 'powder_snow': (200, 215, 255), 'packed_ice': (180, 205, 240), 'snow_block': (250, 250, 252), 'sea_lantern': (210, 240, 230), 'ice': (120, 200, 255)}
def plan(y0, y1, title, lab, arrows=(), x0=3748, x1=3842, z0=690, z1=772, s=9):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c = ROCK
            for y in range(y0, y1 + 1):
                n = aft(x, y, z)
                if n in PC and (x, y, z) in CH: c = PC[n]; break
                if n in AIR and aft(x, y + 1, z) in AIR + ('ladder',) and (x, y, z) in CH:
                    f = aft(x, y - 1, z); c = PC.get(f) or FLC.get(f, ROOM if f not in AIR else (225, 205, 180)); break
            px, pz = 10 + (x - x0) * s, 38 + (z - z0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=c)
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (z1 - z0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((12, 38 + (z - z0) * s), str(z), fill=(90, 90, 90), font=FS)
    P = lambda x, z: (10 + (x - x0) * s + s // 2, 38 + (z - z0) * s + s // 2)
    for (a, b, col, t) in arrows:
        pa, pb = P(*a), P(*b); dr.line([pa, pb], fill=col, width=3); v = np.array(pb) - np.array(pa); v = v / (np.linalg.norm(v) + 1e-9); q = np.array([-v[1], v[0]])
        dr.polygon([tuple(pb), tuple(np.array(pb) - v * 12 + q * 6), tuple(np.array(pb) - v * 12 - q * 6)], fill=col)
        if t: m = (np.array(pa) + np.array(pb)) / 2; dr.text((m[0] + 4, m[1] - 8), t, fill=col, font=FS)
    for (x, z, t) in lab:
        px, pz = P(x, z); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
RED, BLU, GRN, PUR = (220, 30, 30), (30, 90, 230), (20, 150, 60), (140, 60, 200)
a = plan(84, 104, '1층(걷는 Y86) · 입구 틈 — 파랑 화살 = 떨어지는 길, 초록 = 지름길, 빨강 = 잠김', [(3766, 738, '입구 얼음 틈'), (3785, 751, '모닥불 쉼터'), (3812, 758, '얼음 칼날 굴'), (3800, 717, '폭포 전망대'), (3766, 704, '눈보라 복도 · 구덩이'),
    (3832, 707, '얼어붙은 짐 썰매'), (3815, 716, '얼음 벽'), (3778, 753, '바구니 철판'), (3800, 714, '철문'), (3796, 716, '고드름 사다리')],
    [((3806, 762), (3790, 766), BLU, '미끄럼↓2층'), ((3764, 703), (3764, 697), BLU, '구덩이↓곰 굴'), ((3778, 757), (3778, 753), GRN, '바구니↑(밑에서 엶)'), ((3800, 708), (3800, 714), GRN, '계단↑(안에서 엶)'), ((3808, 716), (3820, 714), RED, '과녁 셋')])
b = plan(69, 80, '2층(걷는 Y73)', [(3768, 735, '미끄럼 갈림길'), (3768, 706, '곰 굴'), (3800, 739, '폭포 둘레'), (3826, 713, '과녁 굴'), (3815, 746, '썰매꾼 방(장화)'), (3810, 745, '얇은 얼음'), (3832, 717, '위 틈 사다리'), (3800, 722, '얼어붙은 폭포')],
    [((3767, 760), (3767, 748), BLU, '미끄럼(1층에서)'), ((3762, 726), (3759, 717), BLU, '긴 미끄럼↓3층'), ((3811, 746), (3811, 752), BLU, '깨지면↓호수'), ((3796, 717), (3792, 712), GRN, '사다리↑전망대')])
c = plan(53, 66, '3층(걷는 Y59)·가루눈 다리 밑 굴(Y55)', [(3801, 745, '얼어붙은 호수'), (3800, 724, '폭포 발치'), (3785, 708, '가루눈 다리'), (3822, 698, '얼음 왕관 방 · 증표'), (3775, 757, '호수 밑 굴'), (3778, 753, '바구니 사다리'), (3810, 702, '폭포 뒤 계단'), (3779, 714, '돌아오는 디딤')],
    [((3785, 714), (3785, 703), RED, '장화를 신어야'), ((3778, 753), (3778, 747), GRN, '바구니↑쉼터'), ((3812, 702), (3802, 702), GRN, '계단↑전망대')])
vox.sheet([a, b, c], str(PV / '던전새3_층별평면.png'), '던전 3호 얼음 굴(새 자리) — 층별 평면(위 = 북). 흰 = 눈, 연파랑 = 단단한 얼음, 진파랑 = 미끄러운 푸른 얼음, 보라빛 흰 = 가루눈', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=8):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        g = G(*((c0, u) if ax == 'x' else (u, c0)))
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z)
            if n in AIR: cc = SKY if y > g else (ROOM if (x, y, z) in CH else (60, 60, 60))
            elif (x, y, z) in CH: cc = PC.get(n) or vox.color(n)
            else: cc = vox.color(n) if y >= g - 1 else ROCK
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('x', 3800, 696, 760, 50, 108, '남북 x3800(왼쪽 북): 폭포 뒤 계단 · 전망대 · 큰 구멍 · 호수'), sec('z', 728, 3750, 3840, 50, 108, '동서 z728(왼쪽 서): 미끄럼 갈림길 · 큰 구멍(1·2·3층이 서로 보임)'),
           sec('x', 3785, 696, 760, 50, 108, '남북 x3785: 가루눈 다리와 밑 굴 · 쉼터'), sec('z', 750, 3750, 3840, 50, 108, '동서 z750: 입구 틈 · 쉼터 · 바구니 사다리 · 썰매꾼 방')], str(PV / '던전새3_단면.png'), '던전 3호 — 단면(빨강 = 과녁, 검정 = 철문·철판)', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1, skip=('snow', 'short_grass', 'fern')): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in skip}
EB = (3744, 3782, 92, 112, 728, 762); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((3772.5, 106.5, 730.5), (3762, 100, 744), '남동 눈밭에서'), ((3750.5, 107.5, 735.5), (3762, 100, 745), '서쪽 눈밭에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='전: ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, str(PV / '던전새3_입구_전후.png'), '던전 3호 입구 얼음 틈 — 같은 자리 전/후', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((3786, 3814, 56, 88, 712, 742), (3803.5, 89.2, 718.6), (3800, 60, 742), '전망대 난간 너머로 큰 구멍(폭포·둘레·호수)'),
           eye((3786, 3814, 56, 95, 712, 745), (3800.5, 74.6, 739.5), (3800, 82, 722), '2층 둘레에서 얼어붙은 폭포'),
           eye((3760, 3776, 68, 80, 722, 748), (3768.5, 73.6, 745.5), (3766, 72, 727), '미끄럼 갈림길 S 턱에서'),
           eye((3820, 3832, 70, 80, 704, 721), (3825.5, 74.6, 718.5), (3826, 75, 706), '과녁 굴 쏘는 곳에서'),
           eye((3780, 3790, 52, 63, 700, 719), (3785.5, 59.6, 717.5), (3785, 58, 703), '가루눈 다리 앞'),
           eye((3814, 3830, 56, 66, 690, 706), (3816.5, 60.6, 699.5), (3824, 60, 698), '얼음 왕관 방')], str(PV / '던전새3_안_눈높이.png'), '던전 3호 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
