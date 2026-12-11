"""16-0 던전2 그림(읽기만): 층별 평면, 단면, 입구 눈높이 전/후, 안 눈높이. → CLI작업장/Preview/16-0/던전2_*.png
python -I -X utf8 그림.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독_d2.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(os.path.join(HERE, 'names_d2.json'), encoding='utf8'))
C = json.load(open(os.path.join(HERE, '던전2_칸.json'), encoding='utf8'))
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '') for c in C['칸']}
OPEN = {tuple(map(int, k.split(','))): v for k, v in json.load(open(os.path.join(HERE, '던전2_열림.json'), encoding='utf8')).items()}
FO = dict(F); FO.update(OPEN)
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def bef(x, y, z): return nm(K[V[y + 64, z - Z0, x - X0]])
def aft(x, y, z, FF=F):
    s = FF.get((x, y, z)); return nm(s if s else K[V[y + 64, z - Z0, x - X0]])
COL = {'air': (250, 247, 235), 'cave_air': (250, 247, 235), 'sandstone_stairs': (205, 180, 120), 'ladder': (180, 130, 60), 'iron_door': (60, 60, 60), 'iron_trapdoor': (60, 60, 60),
       'lever': (230, 120, 0), 'redstone_wire': (220, 30, 30), 'repeater': (180, 0, 80), 'comparator': (240, 60, 160), 'redstone_wall_torch': (255, 80, 0), 'redstone_block': (150, 0, 0),
       'chest': (200, 140, 30), 'lantern': (255, 210, 120), 'candle': (240, 220, 150), 'ochre_froglight': (250, 200, 90), 'jukebox': (110, 70, 50), 'decorated_pot': (170, 90, 60),
       'suspicious_sand': (230, 170, 60), 'sand': (235, 215, 150), 'stone_pressure_plate': (130, 130, 130), 'smooth_sandstone_slab': (120, 200, 120), 'chiseled_red_sandstone': (200, 90, 40),
       'piston': (150, 120, 80), 'piston_head': (190, 160, 110), 'stone_button': (100, 100, 100), 'acacia_wall_sign': (170, 90, 50), 'oxidized_copper': (80, 160, 130), 'oxidized_cut_copper': (80, 160, 130)}
WALLC = (150, 130, 100); ROCK = (205, 190, 165); SKY = (225, 238, 250)
NATR = {'sand', 'terracotta'}
G = np.load(os.path.join(HERE, 'd2_G.npy'))
def ccol(x, y, z, FF=F):
    n = aft(x, y, z, FF); ch = (x, y, z) in FF
    if n in ('air', 'cave_air') and not ch and y > G[z - Z0, x - X0]: return SKY
    if n in COL: return COL[n]
    return WALLC if (ch or n not in NATR) else ROCK
PRI = ['redstone_wire', 'repeater', 'comparator', 'redstone_wall_torch', 'redstone_block', 'iron_door', 'iron_trapdoor', 'lever', 'stone_button', 'jukebox', 'decorated_pot',
       'suspicious_sand', 'stone_pressure_plate', 'chest', 'ladder', 'piston_head', 'piston', 'acacia_wall_sign', 'sandstone_stairs', 'lantern', 'candle', 'sand', 'cave_air', 'air']
BOX = (4712, 4766, 3080, 3150)


def slab(y0, y1, x0=BOX[0], x1=BOX[1], z0=BOX[2], z1=BOX[3], s=9, title='', FF=F, floor=None):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (z1 - z0 + 1) * s + 70), (255, 255, 255)); dr = ImageDraw.Draw(im)
    dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            ns = [aft(x, y, z, FF) for y in range(y0, y1 + 1)]; best = None
            for p_ in PRI:
                if p_ in ns: best = p_; break
            if best is None:
                c = WALLC if any((x, y, z) in FF for y in range(y0, y1 + 1)) else ROCK
            else:
                c = COL.get(best, (250, 247, 235))
                if best in ('air', 'cave_air') and not any((x, y, z) in FF for y in range(y0, y1 + 1)): c = SKY if y1 > G[z - Z0, x - X0] else ROCK
                if best == 'stone_pressure_plate' and floor is not None: c = COL['smooth_sandstone_slab'] if aft(x, floor, z, FF) == 'smooth_sandstone_slab' else (120, 120, 120)
                if best in ('air', 'cave_air') and floor is not None:
                    fn = aft(x, floor, z, FF)
                    if fn == 'smooth_sandstone_slab': c = COL['smooth_sandstone_slab']
                    if fn == 'chiseled_red_sandstone': c = COL['chiseled_red_sandstone']
            px, pz = 10 + (x - x0) * s, 40 + (z - z0) * s
            dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=c)
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10):
        px = 10 + (x - x0) * s; dr.text((px + 2, 40 + (z1 - z0 + 1) * s + 2), str(x), fill=(90, 90, 90), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10):
        pz = 40 + (z - z0) * s; dr.text((12, pz + 1), str(z), fill=(90, 90, 90), font=FS)
    return im, (lambda x, z: (10 + (x - x0) * s + s // 2, 40 + (z - z0) * s + s // 2))


def label(im, P_, items):
    dr = ImageDraw.Draw(im)
    for (x, z, t) in items:
        px, pz = P_(x, z); dr.ellipse([px - 4, pz - 4, px + 4, pz + 4], outline='black', width=2)
        tw = dr.textlength(t, font=FS); dr.rectangle([px + 6, pz - 9, px + 10 + tw, pz + 8], fill=(255, 255, 255)); dr.text((px + 8, pz - 9), t, fill='black', font=FS)


a, P1 = slab(53, 55, title='1층 걷는 Y53(판 길 바닥 색: 초록 = 맞는 길 윗반)', floor=52)
label(a, P1, [(4742, 3140, '입구 계단(북쪽으로 ↓)'), (4742, 3119, 'A 들머리'), (4738, 3121, '솔 상자'), (4746, 3117, '지름길 다락문'), (4744, 3105, '① 발굴 방(무더기 여섯)'),
              (4735, 3103, '①소리통'), (4735, 3106, '①철문'), (4727, 3108, '② 출발 마당'), (4720, 3107, '②버튼'), (4722, 3101, '② 판 길'), (4722, 3094, '②철문'),
              (4736, 3090, '③ 항아리 넷'), (4729, 3094, '③물건 상자'), (4745, 3089, '③철문'), (4754, 3091, '④레버'), (4757, 3094, '④모래 더미')])
b, P2 = slab(46, 48, title='2층 걷는 Y46(모래 내린 뒤)', FF=FO)
label(b, P2, [(4757, 3095, '④모래 계단(내린 뒤)'), (4757, 3102, '2층 복도'), (4744, 3106, '기둥 홀'), (4728, 3105, '조각 상자'), (4728, 3103, '보물 상자'),
              (4728, 3107, '보물 상자'), (4746, 3114, '지름길 통로'), (4746, 3117, '사다리↑다락문')])
c, P3 = slab(51, 51, x0=4714, x1=4730, z0=3090, z1=3110, s=22, title='② 배선 Y51(판 밑 그물·걸쇠·켬/지움 줄)')
label(c, P3, [(4720, 3107, '켬 줄 시작(버튼 밑)'), (4722, 3095, '걸쇠'), (4726, 3099, '지움 중계기'), (4717, 3101, '켬 중계기')])
d_, P4 = slab(53, 53, x0=4726, x1=4764, z0=3082, z1=3100, s=16, title='③·④ 배선 Y53(항아리 비교기·반전 횃불·OR 줄 / 레버 줄·피스톤 중계기)')
lg = Image.new('RGB', (900, 200), 'white'); dr = ImageDraw.Draw(lg); dr.text((10, 6), '색', fill='black', font=FB)
items = [('빈 칸(방)', COL['air']), ('하늘(땅 위)', SKY), ('계단', COL['sandstone_stairs']), ('사다리', COL['ladder']), ('철문·다락문', COL['iron_door']), ('레버', COL['lever']),
         ('레드스톤 가루', COL['redstone_wire']), ('중계기', COL['repeater']), ('비교기', COL['comparator']), ('레드스톤 횃불', COL['redstone_wall_torch']), ('레드스톤 블록', COL['redstone_block']),
         ('상자', COL['chest']), ('등', COL['lantern']), ('소리통', COL['jukebox']), ('항아리', COL['decorated_pot']), ('의심스러운 모래', COL['suspicious_sand']), ('모래', COL['sand']),
         ('압력판', COL['stone_pressure_plate']), ('맞는 판(윗반)', COL['smooth_sandstone_slab']), ('피스톤', COL['piston']), ('새 벽·바닥', WALLC), ('자연 모래·테라코타', ROCK)]
for i, (t, cc_) in enumerate(items):
    x, y = 10 + (i % 5) * 178, 40 + (i // 5) * 30
    dr.rectangle([x, y, x + 20, y + 20], fill=cc_, outline=(60, 60, 60)); dr.text((x + 26, y + 1), t, fill='black', font=FS)
vox.sheet([a, b, c, d_, lg], os.path.join(PV, '던전2_층별평면.png'), '던전 2호 모래에 묻힌 기계 무덤 — 층별 평면(위 = 북)', cols=2)


def sec_x(z, x0, x1, y0, y1, s=8, title='', FF=F):
    im = Image.new('RGB', ((x1 - x0 + 1) * s + 20, (y1 - y0 + 1) * s + 56), (255, 255, 255)); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            dr.rectangle([10 + (x - x0) * s, 40 + (y1 - y) * s, 10 + (x - x0 + 1) * s - 1, 40 + (y1 - y + 1) * s - 1], fill=ccol(x, y, z, FF))
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 40 + (y1 - y) * s - 7), f'Y{y}', fill=(40, 40, 40), font=FS)
    for x in range((x0 // 10 + 1) * 10, x1 + 1, 10): dr.text((10 + (x - x0) * s, 40 + (y1 - y0 + 1) * s + 2), str(x), fill=(90, 90, 90), font=FS)
    return im
def sec_z(x, z0, z1, y0, y1, s=8, title='', FF=F):
    im = Image.new('RGB', ((z1 - z0 + 1) * s + 20, (y1 - y0 + 1) * s + 56), (255, 255, 255)); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for z in range(z0, z1 + 1):
        for y in range(y0, y1 + 1):
            dr.rectangle([10 + (z - z0) * s, 40 + (y1 - y) * s, 10 + (z - z0 + 1) * s - 1, 40 + (y1 - y + 1) * s - 1], fill=ccol(x, y, z, FF))
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 40 + (y1 - y) * s - 7), f'Y{y}', fill=(40, 40, 40), font=FS)
    for z in range((z0 // 10 + 1) * 10, z1 + 1, 10): dr.text((10 + (z - z0) * s, 40 + (y1 - y0 + 1) * s + 2), str(z), fill=(90, 90, 90), font=FS)
    return im
e = sec_z(4742, 3080, 3150, 40, 72, title='남북 x4742(왼쪽 북): 입구 계단·들머리·발굴 방·항아리 방')
f1 = sec_z(4757, 3084, 3112, 42, 62, title='남북 x4757 모래 굴: 처음(모래 더미가 피스톤 머리 위)')
f2 = sec_z(4757, 3084, 3112, 42, 62, title='남북 x4757 모래 굴: 레버 끈 뒤(모래 계단이 2층으로)', FF=FO)
g = sec_x(3117, 4730, 4760, 40, 62, title='동서 z3117(왼쪽 서): 들머리·지름길 사다리·다락문')
vox.sheet([e, f1, f2, g], os.path.join(PV, '던전2_단면.png'), '던전 2호 — 단면(빨간 계열 = 레드스톤, 하늘색 = 땅 위)', cols=1)
PLANT = {'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'}
def blocks(fn, x0, x1, y0, y1, z0, z1, keep_plants=False):
    B = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                n = fn(x, y, z)
                if n in ('air', 'cave_air') or (n in PLANT and not keep_plants): continue
                B[(x, y, z)] = n
    return B
EB = (4722, 4762, 52, 80, 3128, 3170)
Bb = blocks(bef, *EB); Ba = blocks(aft, *EB)
eye = (4742.5, 64.6, 3152.5); tgt = (4742.5, 60, 3138.5)
i1 = vox.persp(Bb, eye, tgt, W=760, H=470, fov=70, title='전(지금): 기계 판 위에서 북쪽 깨진 판 골(4742 63 3152)', fog=0.4)
i2 = vox.persp(Ba, eye, tgt, W=760, H=470, fov=70, title='후: 같은 자리 — 골 바닥 끝에 내려가는 계단 3칸·표지', fog=0.4)
eye2 = (4742.5, 70.6, 3150.5); tgt2 = (4742.5, 58, 3140.5)
i3 = vox.persp(Bb, eye2, tgt2, W=760, H=470, fov=70, title='전(지금): 위에서 내려다봄(4742 70 3150)', fog=0.4)
i4 = vox.persp(Ba, eye2, tgt2, W=760, H=470, fov=70, title='후: 같은 자리', fog=0.4)
vox.sheet([i1, i2, i3, i4], os.path.join(PV, '던전2_입구_눈높이_전후.png'), '던전 2호 입구 — 눈높이 전/후(기계 블록은 그대로)', cols=2)
Bc = blocks(aft, 4714, 4740, 50, 62, 3090, 3113, keep_plants=True)
j1 = vox.persp(Bc, (4733.5, 54.6, 3110.5), (4722.5, 53, 3099.5), W=760, H=470, fov=80, sky=(20, 20, 24), title='후: ② 출발 마당에서 판 길과 벽 그림 쪽')
Bp = blocks(aft, 4726, 4748, 50, 60, 3082, 3098, keep_plants=True)
j2 = vox.persp(Bp, (4738.5, 54.6, 3094.5), (4737.5, 53, 3087.5), W=760, H=470, fov=80, sky=(20, 20, 24), title='후: ③ 항아리 방 남쪽에서 항아리 넷')
Bs = blocks(lambda x, y, z: aft(x, y, z, FO), 4744, 4764, 42, 62, 3084, 3112, keep_plants=True)
j3 = vox.persp(Bs, (4757.5, 47.6, 3105.5), (4757.5, 49, 3093.5), W=760, H=470, fov=80, sky=(20, 20, 24), title='후: ④ 모래 내린 뒤 2층 복도에서 모래 계단 위로')
Bt = blocks(aft, 4724, 4752, 43, 52, 3098, 3114, keep_plants=True)
j4 = vox.persp(Bt, (4737.5, 47.6, 3105.5), (4728.5, 46, 3105.5), W=760, H=470, fov=80, sky=(20, 20, 24), title='후: 기둥 홀에서 보물 묘실(상자 셋·돌관)')
vox.sheet([j1, j2, j3, j4], os.path.join(PV, '던전2_안_눈높이.png'), '던전 2호 안 — 눈높이(그림은 블록 색만, 빛은 없음)', cols=2)
print('ok')
