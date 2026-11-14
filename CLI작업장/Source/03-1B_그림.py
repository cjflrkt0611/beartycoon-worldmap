"""03-1B 전후 그림(9차): 저장한 월드에서 읽은 맨 위 블록(높이·재질)으로 조감·근접을 그린다.
위 = 8차 결과(Editing/03-1B_저장후지도_8차.npz), 아래 = 9차 결과(03-1B_검수.py가 다시 읽은 저장 월드). 확장층 그림은 위 = 적용 전 원본.
입력: Editing/03-1B_저장후지도.npz·_8차.npz, 03-1B_블록번호.json·_8차.json, 03-1A_설계높이_8차/9차.npy, 03-1A_설계9_보조.npz, 03-1A_탐험_9차.json
출력: Preview/03-1B_전후_*.png, Preview/03-1B_9차_경사분포.png
실행: python -I Source/03-1B_그림.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
M9 = np.load(ED/'03-1B_저장후지도.npz'); K9 = json.loads((ED/'03-1B_블록번호.json').read_text(encoding='utf8'))
M8 = np.load(ED/'03-1B_저장후지도_8차.npz'); K8 = json.loads((ED/'03-1B_블록번호_8차.json').read_text(encoding='utf8'))
sea = np.load(ED/'03-1A_현황.npz')['sea']
EXP = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 18); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13)
COL = {'snow': (246, 248, 252), 'snow_block': (236, 240, 247), 'powder_snow': (250, 250, 255), 'grass_block': (104, 146, 72), 'short_grass': (96, 150, 66),
       'fern': (82, 132, 60), 'tall_grass': (96, 150, 66), 'coarse_dirt': (128, 98, 72), 'dirt': (122, 90, 62), 'podzol': (98, 72, 44),
       'stone': (126, 126, 126), 'andesite': (146, 146, 143), 'gravel': (138, 130, 124), 'cobblestone': (112, 112, 112), 'mossy_cobblestone': (96, 116, 86),
       'cobblestone_wall': (100, 100, 100), 'mossy_cobblestone_wall': (86, 104, 78), 'spruce_leaves': (48, 82, 54), 'spruce_log': (92, 62, 36),
       'oak_leaves': (60, 110, 45), 'oak_log': (110, 85, 50), 'water': (58, 104, 196), 'lava': (226, 92, 24), 'ice': (160, 190, 235), 'packed_ice': (150, 180, 230),
       'blue_ice': (100, 145, 230), 'sand': (214, 200, 150), 'red_sand': (190, 105, 50), 'basalt': (80, 80, 86), 'blackstone': (45, 40, 45),
       'smooth_basalt': (70, 70, 76), 'calcite': (220, 220, 214), 'clay': (160, 165, 178), 'dirt_path': (168, 132, 72), 'tuff': (110, 110, 100)}
def lut_of(keys):
    names = [k.split('[')[0].split(':')[-1] for k in keys]; lut = np.zeros((len(names), 3), np.float32)
    for i, n in enumerate(names):
        c = COL.get(n)
        if c is None:
            if 'leaves' in n: c = (60, 100, 55)
            elif 'log' in n or 'wood' in n or 'planks' in n: c = (120, 90, 55)
            elif 'terracotta' in n: c = (170, 110, 80)
            elif 'ice' in n: c = (160, 190, 235)
            else: c = (150, 150, 150)
        lut[i] = c
    return lut
L8, L9 = lut_of(K8), lut_of(K9)
def oblique(h, ids, lut, sl, view, st=2, vs=1.5, elev=0.55, cell=1, K=None):
    hs = h[sl][::st, ::st].astype(float); idd = ids[sl][::st, ::st]
    rgb = lut[idd]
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
    K = K or 14*cell
    ys_all = syo[:, None]+np.arange(K)[None, :]; xs_all = np.repeat(sxo[:, None], K, 1)
    fade = np.where(np.arange(K) < 2*cell, 1.0, 0.78-0.25*np.arange(K)/K)
    cols = np.uint8(np.clip(co[:, None, :]*fade[None, :, None], 0, 255))
    ys_all = np.clip(ys_all, 0, img.shape[0]-1).ravel(); xs_all = xs_all.ravel(); cols = cols.reshape(-1, 3)
    img[ys_all, xs_all] = cols; img[ys_all, np.clip(xs_all+1, 0, img.shape[1]-1)] = cols
    return Image.fromarray(img)
def pair(sl, view, name, title, st=2, cell=1, maxw=1800, K=None, elev=0.55, vs=1.5, before='8차'):
    if before == '8차': a = oblique(M8['TA'], M8['TIDA'], L8, sl, view, st, vs, elev, cell, K); tb = '위: 8차 결과(저장 월드)'
    else: a = oblique(M9['TB'], M9['TIDB'], L9, sl, view, st, vs, elev, cell, K); tb = '위: 적용 전(백업 원본)'
    b = oblique(M9['TA'], M9['TIDA'], L9, sl, view, st, vs, elev, cell, K)
    sc = min(1.0, maxw/max(a.width, b.width))
    if sc < 1:
        a = a.resize((int(a.width*sc), int(a.height*sc)), Image.Resampling.LANCZOS); b = b.resize((int(b.width*sc), int(b.height*sc)), Image.Resampling.LANCZOS)
    can = Image.new('RGB', (max(a.width, b.width), a.height+b.height+76), (250, 250, 248))
    can.paste(a, (0, 32)); can.paste(b, (0, a.height+70)); d = ImageDraw.Draw(can)
    d.text((8, 6), f'{title} — {tb}', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+42), '아래: 9차 결과(저장한 작업장 월드를 다시 읽음)', fill=(0, 0, 0), font=FONT)
    can.save(PV/name); print(name, can.size)
def plan(sl, name, title, cell=3, marks=()):
    """위에서 본 그림(겉면 재질 + 음영 + 등고선 5), 왼쪽 8차·오른쪽 9차"""
    ims = []
    for MM, LL in ((M8, L8), (M9, L9)):
        h = MM['TA'][sl].astype(float); rgb = LL[MM['TIDA'][sl]]
        gz, gx = np.gradient(h); rgb = rgb*np.clip(0.95-0.08*gx-0.10*gz, 0.4, 1.3)[..., None]
        for l_ in range(60, 250, 5):
            e = h >= l_; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); rgb[ed] *= 0.82
        rgb[sea[sl] & (h <= 63)] = [40, 80, 165]
        im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).resize((rgb.shape[1]*cell, rgb.shape[0]*cell), Image.Resampling.NEAREST)
        ims.append(im)
    W_ = ims[0].width*2+20; can = Image.new('RGB', (W_, ims[0].height+40), (250, 250, 248)); can.paste(ims[0], (0, 34)); can.paste(ims[1], (ims[0].width+20, 34))
    d = ImageDraw.Draw(can); d.text((8, 6), f'{title} — 왼쪽 8차, 오른쪽 9차 (위에서, 등고선 5)', fill=(0, 0, 0), font=FONT)
    for (x, zc, t) in marks:
        px, pz = (x-sl[1].start)*cell+ims[0].width+20, (zc-sl[0].start)*cell+34
        d.ellipse((px-4, pz-4, px+4, pz+4), outline=(200, 0, 0), width=2); d.text((px+6, pz-8), t, fill=(160, 0, 0), font=FS)
    can.save(PV/name); print(name, can.size)
CORE = (slice(250, 1760), slice(4300, 5950))
MT = (slice(250, 1400), slice(4400, 5150))
# ---- 조감 ----
pair((slice(250, 1700), slice(4450, 5250)), (0, -1), '03-1B_전후_바람마을에서_북쪽.png',
     '03-1B(9차) 조감: 남쪽 바람마을 쪽 낮은 하늘에서 북쪽 마루(Y238)를 올려다봄(시안 B 각도) — 계단식 바위 턱, 등산로', st=1, cell=1, K=40, elev=0.32, vs=2.2)
pair((slice(250, 1400), slice(3900, 5300)), (1, 0), '03-1B_전후_서쪽툰드라에서_동쪽.png', '03-1B(9차) 조감: 서쪽 툰드라에서 동쪽 — 성채·칼날 너머 완만해진 산계', K=34, elev=0.45, vs=1.8)
pair(CORE, (-1, 1), '03-1B_전후_북동에서.png', '03-1B(9차) 조감: 북동 바다 위에서 남서쪽 — 산계와 설원 몸체, 해안 절벽', K=34)
pair(CORE, (1, 1), '03-1B_전후_북서에서.png', '03-1B(9차) 조감: 북서에서 남동쪽', K=34)
# ---- 근접 ----
T = EXP['주등산로']['좌표']; xs = [p[0] for p in T]; zs = [p[1] for p in T]
mk = [(EXP['주등산로']['경유'][0]['X'], EXP['주등산로']['경유'][0]['Z'], '출발'), (EXP['삼거리']['X'], EXP['삼거리']['Z'], '삼거리'),
      (*EXP['전망턱'][0]['중심'], '남쪽 전망 턱'), (*EXP['전망턱'][1]['중심'], '서쪽 전망 턱'), (*EXP['얼음호수']['중심'], '얼음 호수'),
      (*EXP['은신동굴']['입구'], '동굴'), *[(c['자리'][0], c['자리'][1], '돌무더기') for c in EXP['돌무더기'] if c['자리']]]
plan((slice(min(zs)-40, max(zs)+30), slice(min(xs)-130, max(xs)+90)), '03-1B_전후_근접_주등산로_위에서.png',
     '근접: 주 등산로 전체·샛길 ①②·탐험 지점', cell=2, marks=mk)
def box(c, r): return (slice(c[1]-r, c[1]+r), slice(c[0]-r, c[0]+r))
LS = EXP['전망턱'][0]['중심']; LW = EXP['전망턱'][1]['중심']
pair(box(LS, 40), (0, -1), '03-1B_전후_근접_전망턱_남쪽.png', f'근접: 남쪽 전망 턱 {LS} Y{EXP["전망턱"][0]["높이"]}(앞면 바위 턱, 분지·바람 고원 조망), 남쪽에서', st=1, cell=4, K=60)
pair(box(LW, 40), (1, -0.15), '03-1B_전후_근접_전망턱_서쪽.png', f'근접: 서쪽 전망 턱 {LW} Y{EXP["전망턱"][1]["높이"]}(툰드라·성채 조망), 서쪽에서', st=1, cell=4, K=60)
CE = EXP['은신동굴']['입구']; dv = EXP['은신동굴']['방향_오르막']
pair(box(CE, 30), (dv[0], dv[1]), '03-1B_전후_근접_동굴입구.png', f'근접: 은신 동굴 입구 {CE}(바닥 Y{EXP["은신동굴"]["바닥Y"]}, 깊이 9, 머리 공간 3, 뒷벽 바위), 입구 앞에서', st=1, cell=5, K=70)
for i, w in enumerate(EXP['빙벽'][:2]):
    pair(box(w['중심'], 30), (0, -1), f'03-1B_전후_근접_빙벽{i+1}.png', f'근접: 빙벽 {i+1} {w["중심"]}(북쪽을 보는 턱 면, 단단한 얼음·푸른 얼음), 북쪽에서 남쪽으로', st=1, cell=5, K=70)
LC = EXP['얼음호수']['중심']
pair(box(LC, 36), (-0.4, -1), '03-1B_전후_근접_얼음호수.png', f'근접: 얼음 호수 {LC}(바닥 Y{EXP["얼음호수"]["바닥Y"]}, 얼음 블록만, 둘레 눈)', st=1, cell=4, K=50)
pair((slice(760, 1000), slice(4620, 4840)), (1, 0.2), '03-1B_전후_근접_칼날둘레.png', '근접: 거대 얼음 칼날 둘레(얼음 열 20칸 안 올림 ≤8·12칸 안 변화 0), 서쪽에서', st=1, cell=2, K=120)
pair((slice(1120, 1300), slice(4740, 4920)), (1, 1), '03-1B_전후_근접_패드남동쪽.png', '근접: 끝 패드 남동쪽(계단식 바위 턱으로 나눈 옛 절벽), 북서에서', st=1, cell=3, K=120)
pair((slice(1420, 1630), slice(5180, 5370)), (1, 0.35), '03-1B_전후_근접_NE어깨.png', '근접: NE 어깨(눈 위주, 바위는 작은 노두), 서쪽에서', st=1, cell=3, K=80)
pair((slice(560, 780), slice(5150, 5430)), (-0.5, 1), '03-1B_전후_근접_해안절벽_P1협곡.png', '근접: P1 협곡 바닥(거친 흙 → 자갈·조약돌·돌)과 북쪽 해안 절벽, 바다에서 남서쪽', st=1, cell=3, K=150)
pair((slice(700, 1050), slice(4600, 4900)), (1, 0.2), '03-1B_전후_근접_산계마루_칼날.png', '근접: 마루(Y238)와 서사면(8차의 긴 어두운 줄 = X≈4770의 3–4블록 단, 9차에서 없어짐), 서쪽에서', st=1, cell=2, K=120)
# 확장층(8차와 같음: 위 = 적용 전 원본)
pair((slice(150, 1000), slice(200, 1900)), (0.3, 1), '03-1B_전후_화산북.png', '03-1B 확장층 조감: 화산 북쪽 구릉(8차와 같음)', before='원본')
pair((slice(350, 1100), slice(2000, 3500)), (0.2, 1), '03-1B_전후_황혼북만.png', '03-1B 확장층 조감: 황혼 북쪽 만(8차와 같음)', before='원본')
# ---- 경사 분포(평면): 1:2보다 가파른 칸 색칠, 8차 | 9차 ----
h8 = np.load(ED/'03-1A_설계높이_8차.npy').astype(float); h9 = np.load(ED/'03-1A_설계높이_9차.npy').astype(float)
A9 = np.load(ED/'03-1A_설계9_보조.npz')
def slope8(h):
    hf = ndi.uniform_filter(h, 3)
    return np.hypot((np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8, (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8)
ims = []
for nm, h in (('8차', h8), ('9차', h9)):
    s = slope8(h)[MT]; hs = h[MT]
    g = np.clip((hs-60)/180, 0, 1); rgb = np.stack([200+40*g, 205+40*g, 200+45*g], -1)
    gz, gx = np.gradient(hs); rgb *= np.clip(0.95-0.06*gx-0.08*gz, 0.5, 1.2)[..., None]
    rgb[(s > 0.5) & (s <= 1/1.2)] = [245, 170, 60]; rgb[s > 1/1.2] = [215, 30, 30]
    if nm == '9차':
        rgb[A9['ledge_face'][MT]] = [70, 60, 50]; rgb[A9['path'][MT]] = [120, 80, 30]
    rgb[sea[MT]] = [40, 80, 165]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im); d.text((6, 4), nm, fill=(0, 0, 0), font=FONT)
    for x in range(4500, 5150, 100): d.text((x-MT[1].start+2, 24), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(300, 1400, 100): d.text((2, zc-MT[0].start-7), str(zc), fill=(0, 0, 0), font=FS)
    ims.append(im)
can = Image.new('RGB', (ims[0].width*2+20, ims[0].height+40), (250, 250, 248)); can.paste(ims[0], (0, 34)); can.paste(ims[1], (ims[0].width+20, 34))
ImageDraw.Draw(can).text((8, 6), '03-1B 경사 분포(8블록 기준선): 주황 = 1:2–1:1.2, 빨강 = 1:1.2보다 가파름, 9차 갈색 = 바위 턱 면, 밤색 = 등산로·샛길', fill=(0, 0, 0), font=FONT)
can.save(PV/'03-1B_9차_경사분포.png'); print('03-1B_9차_경사분포.png', can.size)
