r"""16-0 던전새 4호 그림(읽기만) → CLI작업장/Preview/16-0/던전새4_{층별평면,단면,입구_전후,안_눈높이}.png. python -I -X utf8 그림4.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '소재다시'))
import vox
PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(os.path.join(HERE, '판독4.npz')); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0']); G = np.load(os.path.join(HERE, 'G4.npy'))
K = [k.split('[')[0].replace('minecraft:', '') for k in json.load(open(os.path.join(HERE, 'names4.json'), encoding='utf8'))]
CJ = json.load(open(os.path.join(HERE, '던전새4_칸.json'), encoding='utf8'))
F = {(c['x'], c['y'], c['z']): c['후'].replace('minecraft:', '').split('[')[0] for c in CJ['칸']}
SP = {n: (x, y, z) for n, x, y, z in CJ['서는자리']}
vox.OWN.update({'mud_bricks': (137, 104, 79), 'mossy_stone_bricks': (115, 121, 105), 'mossy_stone_brick_stairs': (115, 121, 105), 'mud_brick_slab': (137, 104, 79), 'mud_brick_stairs': (137, 104, 79),
    'waxed_oxidized_cut_copper': (80, 160, 135), 'waxed_cut_copper': (195, 110, 80), 'waxed_copper_block': (195, 110, 80), 'polished_deepslate': (72, 72, 78), 'light_blue_concrete': (60, 175, 220),
    'bubble_column': (120, 160, 235), 'soul_sand': (85, 65, 50), 'big_dripleaf': (95, 150, 60), 'big_dripleaf_stem': (85, 130, 55), 'muddy_mangrove_roots': (90, 70, 55), 'mangrove_roots': (95, 70, 45),
    'mangrove_log': (85, 55, 45), 'mangrove_planks': (117, 54, 48), 'sea_lantern': (205, 230, 225), 'glass': (200, 225, 235), 'orange_stained_glass': (230, 140, 50), 'light_blue_stained_glass': (110, 170, 225),
    'lime_stained_glass': (130, 200, 60), 'iron_door': (200, 200, 205), 'iron_trapdoor': (200, 200, 205), 'mangrove_wall_sign': (120, 60, 50), 'ladder': (170, 125, 70), 'black_concrete': (20, 20, 24),
    'ochre_froglight': (240, 220, 160), 'verdant_froglight': (200, 230, 190), 'pearlescent_froglight': (240, 210, 225), 'gray_concrete': (55, 58, 62)})
AIR = ('air', 'cave_air')
def bef(x, y, z): return K[V[y + 64, z - Z0, x - X0]]
def aft(x, y, z): return F.get((x, y, z)) or bef(x, y, z)
ROCK = (200, 200, 200); SKY = (226, 238, 250)
PC = {'iron_door': (20, 20, 20), 'iron_trapdoor': (60, 60, 60), 'lever': (230, 120, 0), 'stone_button': (90, 90, 90), 'chest': (200, 140, 30), 'ladder': (170, 110, 50), 'lantern': (240, 200, 60),
      'mangrove_wall_sign': (120, 60, 50), 'big_dripleaf': (60, 170, 40), 'water': (70, 120, 225), 'bubble_column': (150, 190, 250)}
def col(x, y, z, floor):
    n = aft(x, y, z)
    if n in PC: return PC[n]
    if n in AIR:
        for f in range(floor, floor - 14, -1):
            m = aft(x, f, z)
            if m in ('water', 'bubble_column'): return (110, 150, 235) if f >= floor - 1 else (170, 195, 240)
            if m not in AIR:
                c = PC.get(m) or vox.color(m)
                return c if f >= floor - 1 else tuple(int(v * 0.55 + 255 * 0.45) for v in c)
        return (40, 40, 50)
    if (x, y, z) not in F and y > G[z - Z0, x - X0]: return SKY
    return tuple(int(v * 0.6) for v in vox.color(n)) if (x, y, z) in F else ROCK
X_0, X_1, Z_0, Z_1 = 1781, 1859, 4353, 4428
def plan(y, floor, title, labs, routes=(), s=10):
    im = Image.new('RGB', ((X_1 - X_0 + 1) * s + 20, (Z_1 - Z_0 + 1) * s + 66), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    def P(x, z): return 10 + (x - X_0) * s + s // 2, 38 + (z - Z_0) * s + s // 2
    for x in range(X_0, X_1 + 1):
        for z in range(Z_0, Z_1 + 1): px, pz = 10 + (x - X_0) * s, 38 + (z - Z_0) * s; dr.rectangle([px, pz, px + s - 1, pz + s - 1], fill=col(x, y, z, floor))
    for x in range((X_0 // 10 + 1) * 10, X_1 + 1, 10): dr.text((10 + (x - X_0) * s, 40 + (Z_1 - Z_0 + 1) * s), str(x), fill=(90, 90, 90), font=FS)
    for z in range((Z_0 // 10 + 1) * 10, Z_1 + 1, 10): dr.text((12, 38 + (z - Z_0) * s), str(z), fill=(90, 90, 90), font=FS)
    for pts, c, w in routes:
        q = [P(*p) for p in pts]; dr.line(q, fill=c, width=w)
        a, b = q[-2], q[-1]; dr.ellipse([b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5], fill=c)
    for (x, z, t) in labs:
        px, pz = P(x, z); dr.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline='black', width=2); tw = dr.textlength(t, font=FS); qx = min(px + 6, im.width - tw - 8)
        dr.rectangle([qx, pz - 9, qx + tw + 4, pz + 8], fill='white', outline=(150, 150, 150)); dr.text((qx + 2, pz - 9), t, fill='black', font=FS)
    return im
def L(n, t=None): x, y, z = SP[n]; return (x, z, t or n)
RED, BLU, GRN, PUR, ORG = (220, 40, 40), (40, 90, 220), (20, 150, 60), (150, 60, 190), (230, 120, 0)
a = plan(71, 70, '1층(걷는 Y71) — 파랑 = 물, 옅은 색 = 아래층 바닥, 짙은 회색 = 옛 4호 자리 돌로 메움',
         [L('계단참'), L('떠 있는 부두'), L('동쪽 걷는 턱'), L('수위 조종실', '수위 조종실(▲▼ 단추)'), L('다락 창고', '다락 창고(높음일 때 헤엄)'), L('다락 뒤 통로'), L('늪 들머리 턱', '② 흘림잎 들머리'),
          L('늪 쉬는 섬'), L('늪 끝 턱'), (1845, 4406, '지름길: 홀 다락문(밑 레버)'), (1845, 4384, '지름길: 나가는 물기둥 위'), (1828, 4374, '지름길: 다락 뒷문'), (1820, 4388, '조종실 뒷문 사다리')],
         [([(1838, 4403), (1815, 4404), (1802, 4404), (1797, 4400)], GRN, 3), ([(1833, 4376), (1828, 4374), (1820, 4375), (1820, 4388), (1814, 4390)], PUR, 3)])
b = plan(61, 60, '2층(걷는 Y61)', [L('잠긴 기계 홀'), L('저장칸 못가', '저장칸 못가(늪 구덩이 밑)'), L('개구리불 방', '③ 개구리불 방'), (1809, 4378, '③ 레버 다섯'), (1819, 4382, '③ 개구리불 셋'),
         L('관 판 방', '① 관 판 방'), L('물기둥 방', '④ 물기둥 방(색 관 셋)'), (1833, 4398, '홀 수문(보통·빠짐 열림)'), (1814, 4393, '개구리불 남쪽 철문'), (1819, 4388, '조종실 뒷문 철문'), (1790, 4410, '잠긴 계단(빠짐)')],
         [([(1835, 4405), (1822, 4408), (1815, 4405), (1814, 4394), (1809, 4386)], BLU, 3), ([(1835, 4405), (1846, 4405), (1852, 4405)], ORG, 3)])
c = plan(49, 48, '3층(걷는 Y49)', [L('우물 바닥(빠짐)'), L('배수 통로'), L('기계 심장', '기계 심장(증표·보물)'), L('물 밑 앞방'), L('진흙 굴'), L('진흙 굴 북쪽'), L('수문지기 방', '수문지기 방(열쇠)'),
         (1853, 4372, '열쇠 철문'), (1842, 4392, '배수 수문'), (1825, 4384, '수문지기 수문'), (1784, 4408, '계단 밑 수문'), (1845, 4384, '나가는 물기둥')],
         [([(1784, 4409), (1785, 4400), (1790, 4393), (1790, 4381), (1786, 4370), (1791, 4361), (1805, 4362)], RED, 3), ([(1805, 4362), (1812, 4370), (1812, 4384), (1825, 4384), (1833, 4390)], RED, 3),
          ([(1855, 4366), (1853, 4372), (1853, 4383), (1849, 4390)], ORG, 3)])
DV = json.load(open(os.path.join(HERE, '장치4.json'), encoding='utf8'))
lg = Image.new('RGB', (a.width, 380), 'white'); dr = ImageDraw.Draw(lg)
T = ['고리 다섯(되돌아오는 길)', '  고리1 부두 → 늪 흘림잎 → 개구리불 방 → 조종실 뒷문 → 조종실 → 부두 (초록 선)', '  고리2 부두 → 우물 사다리 → 홀 → 저장칸 → 개구리불 방 → 조종실 뒷문 → 부두 (파랑 선)',
     '  고리3 홀 → 저장칸 → 잠긴 계단 → 진흙 굴 → 수문지기 방 → 우물 바닥 → 사다리 → 홀 (빨강 선)', '  고리4 홀 → 관 판 방 → 배수 계단 → 우물 바닥 → 사다리 → 홀 (주황 선)', '  고리5 부두 → (높음) 헤엄 → 다락 → 다락 뒷문 → 조종실 → 부두 (보라 선)',
     '한쪽에서 먼저 여는 지름길 넷', '  ① 개구리불 방 → 조종실 뒷문(개구리불 풀면 열림)   ② 기계 심장 → 레버 → 나가는 물기둥 → 부두 동쪽 턱',
     '  ③ 홀 → 사다리 밑 레버 → 부두 다락문(10초 뒤 닫힘)   ④ 다락 창고 → 안쪽 단추 → 다락 뒷문', '떨어지는 길: 늪 흘림잎에서 떨어지면 저장칸 못(2층)으로 — 다시 개구리불 방·홀로 이어짐',
     '물 높이: 높음 Y70(다락 수문) · 보통 Y60(처음, 홀 수문) · 빠짐(3층 수문 셋)', '증표: 기계 심장 방에 들어서면 한 번(사람마다)']
for i, t in enumerate(T): dr.text((14, 10 + i * 30), t, fill='black', font=FB if not t.startswith('  ') else FS)
vox.sheet([a, b, c, lg], os.path.join(PV, '던전새4_층별평면.png'), '던전 4호 잠긴 기계 저장고(새) — 층별 평면(위 = 북)', cols=2)
def sec(ax, c0, u0, u1, y0, y1, title, s=8):
    im = Image.new('RGB', ((u1 - u0 + 1) * s + 20, (y1 - y0 + 1) * s + 60), 'white'); dr = ImageDraw.Draw(im); dr.text((10, 6), title, fill='black', font=FB)
    for u in range(u0, u1 + 1):
        for y in range(y0, y1 + 1):
            x, z = (c0, u) if ax == 'x' else (u, c0); n = aft(x, y, z)
            if n in PC: cc = PC[n]
            elif n in AIR: cc = SKY if (x, y, z) not in F and y > G[z - Z0, x - X0] else (250, 244, 226)
            elif (x, y, z) in F: cc = tuple(int(v * 0.7) for v in vox.color(n))
            elif y >= G[z - Z0, x - X0] - 1: cc = vox.color(n)
            else: cc = ROCK
            dr.rectangle([10 + (u - u0) * s, 36 + (y1 - y) * s, 10 + (u - u0 + 1) * s - 1, 36 + (y1 - y + 1) * s - 1], fill=cc)
    for y in range((y0 // 10 + 1) * 10, y1 + 1, 10): dr.text((12, 36 + (y1 - y) * s - 3), f'Y{y}', fill=(40, 40, 40), font=FS)
    for u in range((u0 // 10 + 1) * 10, u1 + 1, 10): dr.text((10 + (u - u0) * s, 38 + (y1 - y0 + 1) * s), str(u), fill=(90, 90, 90), font=FS)
    return im
vox.sheet([sec('x', 1833, 4354, 4428, 44, 88, '남북 x1833(왼쪽 북): 다락·우물(물 보통 Y60)·부두·홀', 9), sec('z', 4390, 1782, 1859, 44, 88, '동서 z4390(왼쪽 서): 진흙 굴·개구리불 방·조종실·우물·심장', 9),
           sec('z', 4405, 1782, 1859, 44, 88, '동서 z4405: 늪(흘림잎)·저장칸 못·홀·관 판 방', 9), sec('x', 1852, 4354, 4428, 44, 88, '남북 x1852: 물기둥 방·앞방·심장·관 판 방', 9)],
          os.path.join(PV, '던전새4_단면.png'), '던전 4호(새) — 단면(파랑 = 물, 연노랑 = 빈 방)', cols=2)
def blocks(fn, x0, x1, y0, y1, z0, z1): return {(x, y, z): n for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) for n in (fn(x, y, z),) if n not in AIR and n not in ('short_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion')}
EB = (1818, 1860, 72, 100, 4405, 4450); Bb, Ba = blocks(bef, *EB), blocks(aft, *EB); I = []
for eye, tgt, t in (((1838.5, 83.6, 4440.5), (1838.5, 83, 4424.5), '기계 앞 골에서 북쪽으로'), ((1847.5, 84.6, 4434.5), (1838.5, 83, 4423.5), '남동쪽에서')):
    I += [vox.persp(Bb, eye, tgt, W=760, H=470, fov=75, title='전(지금 정본): ' + t), vox.persp(Ba, eye, tgt, W=760, H=470, fov=75, title='후: ' + t)]
vox.sheet(I, os.path.join(PV, '던전새4_입구_전후.png'), '던전 4호 입구 — 같은 자리 전/후(문집은 옛 4호 것 그대로, 표지 한 쌍)', cols=2)
D_ = (16, 20, 28)
def eye(bx, e, t, ti, fov=85): return vox.persp(blocks(aft, *bx), e, t, W=760, H=470, fov=fov, sky=D_, title=ti)
vox.sheet([eye((1822, 1847, 44, 76, 4378, 4410), (1834.5, 72.9, 4400.2), (1833, 64, 4385), '부두 사다리 틈에서 우물(물 보통) — 양옆 유리 난간은 그림에서 불투명', 95),
           eye((1793, 1818, 56, 76, 4396, 4415), (1815.5, 72.6, 4405.5), (1800, 69, 4404), '② 늪 들머리 턱에서 흘림잎 길', 90),
           eye((1799, 1821, 59, 67, 4376, 4395), (1809.5, 62.6, 4391.5), (1809.5, 62.5, 4378), '③ 개구리불 방: 레버 다섯과 색판', 95),
           eye((1846, 1858, 59, 68, 4398, 4413), (1852.5, 62.6, 4410.5), (1852, 63.5, 4399), '① 관 판 방(남쪽 끝에서)', 95),
           eye((1843, 1858, 44, 68, 4361, 4388), (1855.5, 62.6, 4385.5), (1849, 58, 4368), '④ 물기둥 방: 색 관 셋과 못', 95),
           eye((1846, 1858, 47, 56, 4383, 4398), (1849.5, 50.6, 4386.5), (1855, 49.5, 4395), '기계 심장(증표 방, 북서 모서리에서)', 95)], os.path.join(PV, '던전새4_안_눈높이.png'), '던전 4호(새) 안 — 눈높이(블록 색만, 빛 없음)', cols=2)
print('ok')
