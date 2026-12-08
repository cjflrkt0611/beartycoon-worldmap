"""검토2-9c: 눈높이 전·후(같은 카메라) 광선 그림. python -I -X utf8 d9c_눈높이.py [보기이름...]"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(Path(__file__).parent))
import h_read as H, b70_render as R
OUT = Path(__file__).parent
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
# 이름: (카메라 x, y(None=땅+2), z, 목표 x, y, z, 설명, 상자 y0, y1, 거리)
VIEWS = {
    '언덕_남동': (2160, None, 2330, 1960, 112, 2170, '왕의 언덕을 남동쪽 들에서', 60, 175, 330),
    '언덕_북서': (1790, None, 2020, 1960, 112, 2170, '왕의 언덕을 북서쪽에서', 60, 175, 330),
    '언덕_곁봉우리': (2150, None, 2060, 2040, 115, 2130, '곁봉우리·능선 쪽을 북동에서', 60, 175, 260),
    '언덕_가까이': (2010, None, 2250, 1960, 125, 2175, '언덕 남쪽 비탈 가까이(윗면 재질)', 60, 175, 160),
    '개울_샘넘침': (2536, None, 1890, 2514, 96, 1873, '분홍 샘 동쪽 테 넘침을 남동에서', 60, 140, 120),
    '개울_숲들머리': (2556, None, 1878, 2552, 108, 1853, '숲 들머리 골 벽(3–4칸 턱)', 60, 140, 100),
    '개울_뜬나무': (2588, None, 1915, 2588, 95, 1895, '개울 위 뜬 수관(2568–2603, 1889–1905)', 60, 140, 100),
    '개울_뜬나무물위': (2612, 89, 1893, 2586, 94, 1896, '개울 물 위 허공에서 서쪽 뜬 수관', 60, 140, 90),
    '숲들머리_골바닥': (2549, None, 1868, 2551, 107, 1852, '숲 들머리 골 바닥에서 북쪽 3–4칸 턱', 60, 140, 80),
    '골_북쪽끝': (2556, None, 1856, 2576, 122, 1832, '개울 북쪽 골 바닥에서 북동 골 끝(새 3칸 턱)', 60, 150, 90),
    '골_전체': (2600, None, 1880, 2550, 105, 1845, '개울 북쪽 깊은 골을 남동에서', 60, 150, 140),
    '개울_큰길': (2668, None, 1894, 2700, 84, 1864, '큰길에서 개울이 길 밑으로 지나는 곳', 60, 140, 160),
    '개울_길동쪽': (2722, None, 1850, 2697, 84, 1866, '큰길 동쪽 둑에서 길 밑 물길', 60, 140, 120),
    '개울_뼈옆': (2872, None, 1930, 2895, 80, 2040, '거인 뼈 동쪽 개울을 하류(남) 쪽으로', 60, 140, 200),
    '개울_뜬나무동': (2830, None, 1925, 2817, 95, 1903, '뼈 북쪽 개울 위 뜬 수관(2814–2819, 1902–1909)', 60, 140, 100),
    '구멍_서남테': (3238, 96, 2340, 3216, 74, 2324, '구멍 위 허공(남동)에서 서쪽 테 개울 끝·돌 홈', 15, 130, 120),
    '구멍_동테': (3240, 88, 2326, 3214, 50, 2323, '구멍 위 허공(동)에서 서쪽 벽 폭포', 15, 130, 120),
    '구멍_계단': (3234, 68, 2322, 3214, 63, 2319, '구멍 안 Y68에서 서쪽 나선 계단', 15, 130, 80),
    '상자남동모서리': (3283, None, 2446, 3230, 84, 2420, '상자 밖 남동에서 상자 남쪽 경계(z2440)', 60, 140, 140),
    '상자동쪽경계': (3286, None, 2200, 3279, 86, 2250, '상자 밖 동쪽에서 동쪽 경계(x3280)', 60, 140, 140),
    '돌기둥': (2985, None, 2440, 2952, 104, 2420, '상자 남쪽 돌기둥·문', 60, 140, 120),
}
names = sys.argv[1:] or list(VIEWS)
d8 = np.load(OUT/'d8_지면.npz'); ox, oz = d8['origin']
G0, G1 = d8['G_전'], d8['G_후']
for nm in names:
    cx, cy, cz, tx, ty, tz, desc, y0, y1, md = VIEWS[nm]
    if cy is None: cy = int(max(G0[cz-oz, cx-ox], G1[cz-oz, cx-ox]))+2.6
    dx, dz, dy = tx-cx, tz-cz, ty-cy
    yaw = math.degrees(math.atan2(-dx, dz)); pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    # 상자: 카메라·목표 둘레 + 목표 너머
    ux, uz = dx/math.hypot(dx, dz), dz/math.hypot(dx, dz)
    far = (cx+ux*md, cz+uz*md)
    xs = [cx, tx, far[0]]; zs = [cz, tz, far[1]]
    x0, x1 = int(min(xs))-90, int(max(xs))+90; z0, z1 = int(min(zs))-90, int(max(zs))+90
    ims = []; AA = {}
    for tag, base in (('전', H.TER), ('후', None)):
        AA[tag] = H.read_crop(x0, z0, x1, z1, y0, y1, base=base)
    air = np.array([k.split('[')[0].endswith('air') for k in H.keys()])
    while not all(air[AA[t][int(cy)-y0+k, cz-z0, cx-x0]] for t in AA for k in (0, 1)): cy += 1
    pitch = -math.degrees(math.atan2(ty-cy, math.hypot(dx, dz)))
    K = H.keys(); PL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
                        'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet')
    plant = np.array([k.split('[')[0].split(':')[1] in PL or 'tulip' in k for k in K])
    for tag in ('전', '후'):
        A = AA[tag].copy(); A[plant[A]] = 0
        im, _ = R.raycast(A, H.keys(), (cx+0.5, cy, cz+0.5), yaw, pitch, W=760, H=430, fov=72, maxd=md, step=0.3, origin=(x0, y0, z0))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 70, 30), fill=(0, 0, 0)); dr.text((8, 2), tag, fill=(255, 255, 255), font=F(20))
        ims.append(im)
    cv = Image.new('RGB', (760*2+8, 430+34), (255, 255, 255)); cv.paste(ims[0], (0, 34)); cv.paste(ims[1], (768, 34))
    ImageDraw.Draw(cv).text((6, 6), f'{desc}  카메라 /tp {cx} {cy:.0f} {cz} → 목표 ({tx},{ty},{tz})  왼쪽 전(백업) / 오른쪽 후(정본)', fill=(0, 0, 0), font=F(16))
    cv.save(OUT/f'그림_눈높이_{nm}.png'); print(nm, 'yaw', round(yaw), 'pitch', round(pitch, 1), flush=True)
