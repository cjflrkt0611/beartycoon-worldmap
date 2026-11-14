"""03-1B 전후 그림: 저장한 월드에서 읽은 맨 위 블록(높이·재질)으로 조감·근접을 그린다.
입력: Editing/03-1B_저장후지도.npz, 03-1B_블록번호.json (03-1B_검수.py 출력)
출력: Preview/03-1B_전후_*.png
실행: python -I Source/03-1B_그림.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
M = np.load(ED/'03-1B_저장후지도.npz'); KEYS = json.loads((ED/'03-1B_블록번호.json').read_text(encoding='utf8'))
sea = np.load(ED/'03-1A_현황.npz')['sea']
FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 18); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13)
COL = {'snow': (246, 248, 252), 'snow_block': (236, 240, 247), 'powder_snow': (250, 250, 255), 'grass_block': (104, 146, 72), 'short_grass': (96, 150, 66),
       'fern': (82, 132, 60), 'tall_grass': (96, 150, 66), 'coarse_dirt': (128, 98, 72), 'dirt': (122, 90, 62), 'podzol': (98, 72, 44),
       'stone': (126, 126, 126), 'andesite': (146, 146, 143), 'gravel': (138, 130, 124), 'cobblestone': (112, 112, 112), 'mossy_cobblestone': (96, 116, 86),
       'cobblestone_wall': (100, 100, 100), 'mossy_cobblestone_wall': (86, 104, 78), 'spruce_leaves': (48, 82, 54), 'spruce_log': (92, 62, 36),
       'oak_leaves': (60, 110, 45), 'oak_log': (110, 85, 50), 'water': (58, 104, 196), 'lava': (226, 92, 24), 'ice': (160, 190, 235), 'packed_ice': (150, 180, 230),
       'blue_ice': (120, 160, 230), 'sand': (214, 200, 150), 'red_sand': (190, 105, 50), 'basalt': (80, 80, 86), 'blackstone': (45, 40, 45),
       'smooth_basalt': (70, 70, 76), 'calcite': (220, 220, 214), 'clay': (160, 165, 178), 'dirt_path': (150, 122, 70), 'tuff': (110, 110, 100)}
NAMES = [k.split('[')[0].split(':')[-1] for k in KEYS]
def rgb_of(ids):
    lut = np.zeros((len(NAMES), 3), np.float32)
    for i, n in enumerate(NAMES):
        c = COL.get(n)
        if c is None:
            if 'leaves' in n: c = (60, 100, 55)
            elif 'log' in n or 'wood' in n or 'planks' in n: c = (120, 90, 55)
            elif 'terracotta' in n: c = (170, 110, 80)
            elif 'ice' in n: c = (160, 190, 235)
            else: c = (150, 150, 150)
        lut[i] = c
    return lut[ids]
def oblique(h, ids, sl, view, st=2, vs=1.5, elev=0.55, cell=1, K=None):
    hs = h[sl][::st, ::st].astype(float); idd = ids[sl][::st, ::st]
    rgb = rgb_of(idd)
    gz, gx = np.gradient(hs); shade = np.clip(0.92-0.06*gx-0.08*gz, 0.45, 1.3)
    rgb = rgb*shade[..., None]
    s = sea[sl][::st, ::st] & (hs <= 63); rgb[s] = [40, 80, 165]
    if cell > 1:
        hs = np.kron(hs, np.ones((cell, cell))); rgb = np.kron(rgb, np.ones((cell, cell, 1)))
    hh, ww = hs.shape
    zi, xi = np.mgrid[0:hh, 0:ww].astype(float)
    vx, vz = view; nrm = np.hypot(vx, vz); vx, vz = vx/nrm, vz/nrm
    depth = xi*vx+zi*vz; u = xi*(-vz)+zi*vx
    sx = (u-u.min()).astype(int)
    sy = -depth*elev-hs*cell/st*vs; sy = (sy-sy.min()).astype(int)+10
    img = np.full((sy.max()+40, sx.max()+3, 3), 236, np.uint8)
    order = np.argsort(-depth.ravel(), kind='stable')
    sxo, syo = sx.ravel()[order], sy.ravel()[order]
    co = np.clip(rgb.reshape(-1, 3)[order], 0, 255)
    K = K or 14*cell                                   # 기둥 옆면 길이(픽셀). 절벽이 있는 그림은 길게(절벽 면이 이어 보이게)
    ys_all = syo[:, None]+np.arange(K)[None, :]; xs_all = np.repeat(sxo[:, None], K, 1)
    fade = np.where(np.arange(K) < 2*cell, 1.0, 0.78-0.25*np.arange(K)/K)          # 옆면은 어둡게(윗면과 구분)
    cols = np.uint8(np.clip(co[:, None, :]*fade[None, :, None], 0, 255))
    ys_all = np.clip(ys_all, 0, img.shape[0]-1).ravel(); xs_all = xs_all.ravel(); cols = cols.reshape(-1, 3)
    img[ys_all, xs_all] = cols; img[ys_all, np.clip(xs_all+1, 0, img.shape[1]-1)] = cols
    return Image.fromarray(img)
def pair(sl, view, name, title, st=2, cell=1, maxw=1800, K=None):
    a = oblique(M['TB'], M['TIDB'], sl, view, st, cell=cell, K=K); b = oblique(M['TA'], M['TIDA'], sl, view, st, cell=cell, K=K)
    sc = min(1.0, maxw/max(a.width, b.width))
    if sc < 1:
        a = a.resize((int(a.width*sc), int(a.height*sc)), Image.Resampling.LANCZOS); b = b.resize((int(b.width*sc), int(b.height*sc)), Image.Resampling.LANCZOS)
    can = Image.new('RGB', (max(a.width, b.width), a.height+b.height+76), (250, 250, 248))
    can.paste(a, (0, 32)); can.paste(b, (0, a.height+70)); d = ImageDraw.Draw(can)
    d.text((8, 6), f'{title} — 위: 적용 전(백업 원본)', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+42), '아래: 적용 후(저장한 작업장 월드를 다시 읽음)', fill=(0, 0, 0), font=FONT)
    can.save(PV/name); print(name, can.size)
CORE = (slice(250, 1760), slice(4300, 5950))
pair(CORE, (-1, 1), '03-1B_전후_북동에서.png', '03-1B(8차) 북부 설산 조감: 북동 바다 위에서 남서쪽 — 낮춘 3차 산맥(최고 Y238)과 설원 몸체가 한 산계, 해안 절벽·P1–P3', K=34)
pair(CORE, (1, 1), '03-1B_전후_북서에서.png', '03-1B(8차) 조감: 북서에서 남동쪽 — 툰드라 성채 뒤 산계', K=34)
pair((slice(250, 2047), slice(4300, 5950)), (0, -1), '03-1B_전후_바람마을에서_북쪽.png', '03-1B(8차) 조감: 남쪽 바람마을에서 북쪽 — 남쪽 절벽·분지, NE 어깨(경사로 없앰), 뒤로 산계', K=34)
pair((slice(250, 1500), slice(3500, 5600)), (1, 0), '03-1B_전후_서쪽툰드라에서_동쪽.png', '03-1B(8차) 조감: 서쪽 툰드라 본체에서 동쪽 — 성채·칼날 너머 낮춘 산계와 설원', K=34)
# 8차 근접
pair((slice(800, 1400), slice(4600, 4950)), (1, 0.6), '03-1B_전후_근접_산계남쪽_패드_NW다리.png',
     '근접: 낮춘 3차 산맥 남쪽(마루 Y238→남쪽 어깨→끝 패드 Y236)·산맥길·NW 다리, 서남서에서', st=1, cell=2, K=120)
pair((slice(700, 1050), slice(4600, 4900)), (1, 0.2), '03-1B_전후_근접_산계마루_칼날.png',
     '근접: 새 마루(Y238, 넓고 둥근 꼭대기)와 서사면 거대 얼음 칼날(4699,882) 둘레, 서쪽에서', st=1, cell=2, K=120)
pair((slice(1430, 1610), slice(5200, 5360)), (1, 0.35), '03-1B_전후_근접_NE어깨.png', '근접: NE 어깨 — 경사로·옹벽·바깥 턱 벽을 없애고 자연 어깨로(고원 벽은 원래대로), 서쪽에서', st=1, cell=3)
PLT = []
for p_ in ED.glob('03-1B_심은나무_r.*.json'):
    PLT += [t for t in json.loads(p_.read_text(encoding='utf8')) if t[3] >= 4]
if PLT:
    P_ = np.array(PLT); hist, ze, xe = np.histogram2d(P_[:, 2], P_[:, 0], bins=[np.arange(0, 2048, 40), np.arange(4400, 6000, 40)])
    sm = hist[:-3, :-3]+hist[1:-2, :-3]+hist[2:-1, :-3]+hist[:-3, 1:-2]+hist[1:-2, 1:-2]+hist[2:-1, 1:-2]+hist[:-3, 2:-1]+hist[1:-2, 2:-1]+hist[2:-1, 2:-1]
    i_, j_ = np.unravel_index(np.argmax(sm), sm.shape); z0_, x0_ = int(ze[i_]), int(xe[j_])
    pair((slice(z0_, z0_+120), slice(x0_, x0_+120)), (-0.6, 1), '03-1B_전후_근접_툰드라가문비숲.png',
         f'근접: 툰드라 가문비 숲(크기별 틀: 작음·중간·큼) X{x0_}–{x0_+120} Z{z0_}–{z0_+120}, 북쪽에서', st=1, cell=4, K=60)
# 7차 근접: 해안 절벽·길목, 남쪽 절벽·분지 (1칸 = 3픽셀, 옆면 길게)
pair((slice(560, 780), slice(5150, 5430)), (-0.5, 1), '03-1B_전후_근접_해안절벽_P1협곡.png',
     '근접: 북쪽 해안 절벽(조간대·탈루스·잔설 가장자리)과 P1 협곡 경사로, 바다에서 남서쪽 — 해식동 1 (5165,604)는 절벽 밑(위에서 그린 그림이라 안 보임)', st=1, cell=3, K=150)
pair((slice(760, 960), slice(5400, 5680)), (-1, 1), '03-1B_전후_근접_P2만_해식동2.png',
     '근접: P2 작은 만(모래·자갈 해변, 1:3.2 바닥)과 양옆 절벽, 해식동 2 (5601,889) 자리, 북동 바다에서', st=1, cell=3, K=150)
pair((slice(1180, 1400), slice(5600, 5800)), (-1, 0.3), '03-1B_전후_근접_P3배수골.png', '근접: P3 북동 분지 배수 골 해변(절벽 끊김), 동쪽 바다에서', st=1, cell=3, K=90)
pair((slice(1110, 1330), slice(5130, 5400)), (0, -1), '03-1B_전후_근접_남쪽절벽_동분지.png',
     '근접: 몸체 남쪽 낮은 절벽(높이 15–23)·탈루스·길목 혀, 동쪽 분지에서 북쪽', st=1, cell=3, K=110)
pair((slice(1120, 1320), slice(4870, 5080)), (0, -1), '03-1B_전후_근접_남쪽절벽_서분지.png',
     '근접: 몸체 남쪽 낮은 절벽과 길목 2곳, 서쪽 분지(NW 벽 앞)에서 북쪽', st=1, cell=3, K=110)
pair((slice(150, 1000), slice(200, 1900)), (0.3, 1), '03-1B_전후_화산북.png', '03-1B 확장층 조감: 화산 북쪽 구릉, 북쪽 바다에서')
pair((slice(350, 1100), slice(2000, 3500)), (0.2, 1), '03-1B_전후_황혼북만.png', '03-1B 확장층 조감: 황혼 북쪽 만, 북쪽 바다에서')
# 근접(1칸 = 3픽셀)
pair((slice(1460, 1590), slice(5240, 5330)), (1, 0.35), '03-1B_전후_근접_NE경사로.png', '근접: NE 고원 경사로, 서쪽에서(노면 자갈·조약돌, 옹벽 돌·안산암·이끼 조약돌, 바깥 턱 벽)', st=1, cell=3)
pair((slice(820, 960), slice(4990, 5150)), (-1, 1), '03-1B_전후_근접_북사면턱_노두.png', '근접: 북사면 턱·오름면(돌·자갈·안산암)과 바위 노두 (5064,880), 눈 경계', st=1, cell=3)
pair((slice(1100, 1240), slice(5080, 5230)), (0, -1), '03-1B_전후_근접_남사면_잔설.png', '근접: 남사면 턱(눈 블록·눈층 → 아래쪽 서리 흙·풀), 노두 (5150,1160), 가문비', st=1, cell=3)
pair((slice(500, 640), slice(1180, 1360)), (0.3, 1), '03-1B_전후_근접_화산북.png', '근접: 화산북 구릉(잔설 낮게, 오름면 돌·자갈, 가문비)', st=1, cell=3)
