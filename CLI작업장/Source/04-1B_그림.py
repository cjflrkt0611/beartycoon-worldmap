"""04-1B 그림(저장된 작업장 월드를 다시 읽어 실제 블록으로 그림). Preview/04-1B_*.png
- 동굴①·② 플레이어 눈높이(입구 바깥·입구 안·중간 단·기포 기둥·맨 위·올려다봄), 세로 단면, 단별 평면
- 진입로 복구 E1–E6 전후(위에서·바깥 눈높이)
- 다리: C 다리·다리5 남쪽 토막·쉼터 옆모습(단면)과 위에서
실행: python -I Source/04-1B_그림.py [동굴1] [동굴2] [복구] [다리]"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_render import render, label, grid, topview, tables, F
ED = WS/'Editing'; PV = WS/'Preview'; PV.mkdir(exist_ok=True)
ONLY = sys.argv[1:]
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)

def vol(box, src):
    x0, z0, x1, z1, y0, y1 = box
    return load_box(x0, z0, x1, z1, y0, y1, src=src)

def eye(V, box, cam, look, title, sub=None, light=None, W=620, H=370, fov=78, maxd=160):
    return label(render(V, (box[0], box[4], box[1]), cam, look, W=W, H=H, fov=fov, maxd=maxd, step=0.3, light=light), title, sub)

def section(V, box, axis, k, crop=None, scale=3, title=''):
    """axis='z' → z=k 단면(가로 x, 세로 y), axis='x' → x=k 단면(가로 z)"""
    x0, z0, x1, z1, y0, y1 = box
    T = tables()
    sl = V[:, k-z0, :] if axis == 'z' else V[:, :, k-x0]
    c = T['col'][sl].copy(); kd = T['kind'][sl]
    c[kd == 0] = (18, 18, 24)
    em = props()['emit'][sl] >= 7
    c[em] = np.clip(c[em]*1.2+40, 0, 255)
    img = c[::-1]
    if crop: img = img[crop[0]:crop[1], crop[2]:crop[3]]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((img.shape[1]*scale, img.shape[0]*scale), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    # Y 눈금(20칸마다)
    for y in range(((y0+19)//20)*20, y1, 20):
        py = (y1-1-y-(crop[0] if crop else 0))*scale
        if 0 <= py < im.height: dr.line([(0, py), (10, py)], fill=(255, 255, 0)); dr.text((12, py-7), f'Y{y}', fill=(255, 255, 0), font=F(12))
    return label(im, title)

def tierplan(V, box, ys, title, below=7, above=3, scale=3, mark=None):
    x0, z0, x1, z1, y0, y1 = box
    sub = V[ys-below-y0:ys+above-y0]
    im = topview(sub, (x0, ys-below, z0), scale)
    return label(im, title)

_VB = {}
def walkcell(meta, name, near):
    """그 이름 길 칸 중 near 에 가까운, 지금 월드에서 실제로 설 수 있는(발·머리 칸 빈) 칸의 눈높이"""
    V, box = _VB['V'], _VB['box']
    P = props()
    best = None
    for (x, y, z, n) in meta['walk']:
        if n != name: continue
        iy, iz, ix = y-box[4], z-box[1], x-box[0]
        if not (P['air'][V[iy, iz, ix]] and P['air'][V[iy+1, iz, ix]] and P['solid'][V[iy-1, iz, ix]]): continue
        d = (x-near[0])**2+(z-near[1])**2
        if best is None or d < best[0]: best = (d, (x+0.5, y+1.62, z+0.5))
    return best[1]

# ================================================================ 동굴①
if not ONLY or '동굴1' in ONLY:
    M = json.loads((ED/'04-1B_동굴1_meta.json').read_text(encoding='utf8')); box = M['box']
    V = vol(box, REGION); L = block_light(V); _VB.update(V=V, box=box)
    ims = []
    ims.append(eye(V, box, (4296.5, 74.6, 1979.5), (4330, 77, 1977), '① 입구 M1 바깥(서벽 산록 발치)', 'R12 흙길 끝에서 본 젖은 바위 틈', light=None, maxd=120))
    ims.append(eye(V, box, (4388.5, 79.6, 1963.5), (4425, 100, 1958), '① 진입 굴 끝 → 홀', '처음 드러나는 높은 홀과 폭포 단', light=L))
    c = walkcell(M, 'P3', (4433, 1975)); ims.append(eye(V, box, c, (4400, 140, 1950), '① 중간 단 P3(Y127)', '남동 선반에서 서쪽 위 P4·F3 폭포', light=L))
    c = walkcell(M, 'P4', (4390, 1960)); ims.append(eye(V, box, c, (4405, 168, 1959), '① P4 걷는 길(커튼 뒤)', 'F4 바위 기둥과 그 앞 커튼 — 기둥 앞면 홈에 기포 기둥', light=L))
    ims.append(eye(V, box, (4411.5, 158.0, 1960.0), (4399, 168, 1959.5), '① F4 커튼 앞(홀 쪽에서)', '커튼 속 기포 기둥으로 헤엄쳐 들어가면 P5로', light=L))
    c = walkcell(M, 'P6', (4405, 1940)); ims.append(eye(V, box, c, (4425, 205, 1955), '① 맨 위 P6 샘 방', '샘 웅덩이 → F5, 동쪽으로 균열 선반', light=L))
    ims.append(eye(V, box, (4418.5, 79.5, 1958.5), (4420, 215, 1957), '① P1에서 올려다봄', '천장 균열 하늘빛, 단마다 폭포', light=L, fov=85))
    ims.append(eye(V, box, (4420.5, 223.0, 1945.5), (4420, 206, 1958), '① 정상 균열(뛰어드는 자리)', '끊긴 바위 턱, 아래 P1 웅덩이(139칸)', light=None))
    grid(ims, 2).save(PV/'04-1B_동굴①_눈높이.png'); log('동굴① 눈높이')
    secs = [section(V, box, 'z', 1959, title='① 세로 단면 z=1959 (서→동)'), section(V, box, 'x', 4416, title='① 세로 단면 x=4416 (북→남)')]
    grid(secs, 1).save(PV/'04-1B_동굴①_단면.png'); log('동굴① 단면')
    tp = []
    for nm, ys in (('P1', 77), ('P2', 101), ('P3', 126), ('P4', 154), ('P5', 187), ('P6', 206)):
        tp.append(tierplan(V, box, ys, f'① {nm} 수면 Y{ys} (위에서, Y{ys-7}–{ys+2})'))
    grid(tp, 3).save(PV/'04-1B_동굴①_단별평면.png'); log('동굴① 단별평면')

# ================================================================ 동굴②
if not ONLY or '동굴2' in ONLY:
    M = json.loads((ED/'04-1B_동굴2_meta.json').read_text(encoding='utf8')); box = M['box']
    V = vol(box, REGION); L = block_light(V); _VB.update(V=V, box=box)
    ims = []
    ims.append(eye(V, box, (5338.5, 82.6, 2264.5), (5352, 85, 2251), '② 입구 M2 바깥(옛 남동 사다리 자리)', 'R10 흙길 끝 바로 앞 젖은 바위 아치', light=None, maxd=120))
    ims.append(eye(V, box, (5371.5, 83.6, 2235.5), (5395, 88, 2229), '② R1 물안개 입구 방', '낮고 넓은 방, 동쪽 웅덩이에 천장 틈 폭포 F1', light=L))
    c = walkcell(M, 'R2', (5405, 2234)); ims.append(eye(V, box, c, (5401, 124, 2214), '② 중간 R2 바람 창 방', '높은 방, 북벽 틈 폭포 F2', light=L))
    c = walkcell(M, 'R3', (5388, 2203)); ims.append(eye(V, box, c, (5418, 146, 2197), '② R3 커튼 회랑 → 동쪽 커튼', '커튼 뒤 낮은 턱 밑 물굴 = 기포 굴뚝 입구', light=L))
    ims.append(eye(V, box, walkcell(M, 'R3', (5412, 2201)), (5419, 139, 2197), '② 커튼 바로 앞(회랑 동쪽 끝)', '커튼 너머 천장이 물에 닿은 낮은 턱, 그 뒤 기포 굴뚝', light=L, fov=85))
    c = walkcell(M, 'R4', (5440, 2186)); ims.append(eye(V, box, c, (5421, 176, 2197), '② R4 굴뚝 폭포 방', '서쪽 웅덩이 가운데로 기포 굴뚝 솟음, 북벽 F4', light=L))
    c = walkcell(M, 'R5', (5428, 2216)); ims.append(eye(V, box, c, (5441, 198, 2220), '② 맨 위 R5 운석 방', '비스듬히 박힌 운석·깨진 조각·틈 수정', light=L))
    ims.append(eye(V, box, (5434.5, 198.6, 2213.5), (5436, 226, 2216), '② R5에서 올려다봄', '운석 천장 구멍(지름 9) 빛', light=L, fov=85))
    grid(ims, 2).save(PV/'04-1B_동굴②_눈높이.png'); log('동굴② 눈높이')
    secs = [section(V, box, 'z', 2197, title='② 세로 단면 z=2197 (R3 회랑·기포 굴뚝·R4)'), section(V, box, 'x', 5404, title='② 세로 단면 x=5404 (R2·R3, 북→남)'),
            section(V, box, 'x', 5388, title='② 세로 단면 x=5388 (마른 수직굴 → 문간 웅덩이)')]
    grid(secs, 1).save(PV/'04-1B_동굴②_단면.png'); log('동굴② 단면')
    tp = []
    for nm, ys in (('R1', 81), ('R2', 109), ('R3', 137), ('R4', 171), ('R5', 195), ('문간', 80)):
        tp.append(tierplan(V, box, ys, f'② {nm} 바닥(수면 Y{ys}, 위에서 Y{ys-5}–{ys+3})', below=5, above=4))
    grid(tp, 3).save(PV/'04-1B_동굴②_단별평면.png'); log('동굴② 단별평면')

# ================================================================ 복구 전후
if not ONLY or '복구' in ONLY:
    rows = []
    def before_after(part, box_xz, cam, look, title, crop_y=(64, 240)):
        Z = np.load(ED/f'04-1B_편집_{part}.npz', allow_pickle=True)
        x0, z0, x1, z1, y0, y1 = map(int, Z['box'])
        bx = [max(x0, box_xz[0]), max(z0, box_xz[1]), min(x1, box_xz[2]), min(z1, box_xz[3]), y0, y1]
        V0 = vol(bx, BK41); V1 = vol(bx, REGION)
        sc = 2 if (bx[2]-bx[0]) < 250 else 1
        top = [label(topview(V0, (bx[0], y0, bx[1]), sc), f'{title} 전(위에서)'), label(topview(V1, (bx[0], y0, bx[1]), sc), f'{title} 후(위에서)')]
        e = [eye(V0, bx, cam, look, f'{title} 전(바깥 눈높이)', light=None, maxd=320, W=560, H=330),
             eye(V1, bx, cam, look, f'{title} 후(바깥 눈높이)', light=None, maxd=320, W=560, H=330)]
        return top, e
    t, e = before_after('E4', (4880, 2228, 5214, 2406), (5040, 82, 2405), (5050, 150, 2335), 'E4 옛 진입 A(S 고원 남면)')
    grid(t, 2).save(PV/'04-1B_복구_E4_위에서.png'); grid(e, 2).save(PV/'04-1B_복구_E4_눈높이.png'); log('E4')
    t, e = before_after('동굴2', (5262, 2100, 5598, 2302), (5480, 100, 2300), (5470, 160, 2250), 'E5 옛 진입 B(SE 고원 남동)')
    grid(t, 2).save(PV/'04-1B_복구_E5_위에서.png'); grid(e, 2).save(PV/'04-1B_복구_E5_눈높이.png'); log('E5')
    t, e = before_after('동굴2', (5300, 2200, 5420, 2302), (5345, 84, 2290), (5352, 140, 2250), 'E2 남동 사다리')
    grid(e, 2).save(PV/'04-1B_복구_E2_눈높이.png'); log('E2')
    t, e = before_after('E1', (4398, 2055, 4444, 2108), (4420, 95, 2107), (4420, 150, 2075), 'E1 남서 사다리')
    grid(t+e, 2).save(PV/'04-1B_복구_E1.png'); log('E1')
    t, e = before_after('동굴1', (4296, 1862, 4450, 1960), (4300, 175, 1890), (4345, 200, 1890), 'E6 서벽 옛 다리 홈')
    grid(t+e, 2).save(PV/'04-1B_복구_E6.png'); log('E6')
    t, e = before_after('E3', (4738, 1258, 4766, 1358), (4775, 236, 1300), (4750, 232, 1310), 'E3 NW 다리')
    grid(t+e, 2).save(PV/'04-1B_복구_E3.png'); log('E3')

# ================================================================ 다리
if not ONLY or '다리' in ONLY:
    D = json.loads((WS/'QA/04-1B_설계_다리.json').read_text(encoding='utf8'))
    ims = []
    Z = np.load(ED/'04-1B_편집_C다리.npz', allow_pickle=True); bx = list(map(int, Z['box']))
    V = vol(bx, REGION); V0 = vol(bx, BK41)
    ims.append(section(V, bx, 'z', 1935, crop=(0, 45, 0, bx[2]-bx[0]), scale=8, title='C 다리 옆모습(z=1935 단면): 처짐 1칸 → 계단 12개를 3칸마다 섞어 오름 24칸'))
    ims.append(section(V, bx, 'z', 1932, crop=(0, 45, 0, bx[2]-bx[0]), scale=8, title='C 다리 가장자리 줄(z=1932): 가문비 울타리'))
    grid(ims, 1).save(PV/'04-1B_다리_C옆.png')
    e = [eye(V0, bx, (4700.5, 236, 1956.5), (4705, 230, 1935), 'C 다리 자리 전', light=None, maxd=200), eye(V, bx, (4700.5, 236, 1956.5), (4705, 230, 1935), 'C 다리 후(남쪽 옆에서)', light=None, maxd=200),
         eye(V, bx, (4689.5, 221.6, 1935.5), (4724, 242, 1935), 'C 다리 서끝에서 동쪽(오르막)', light=None, maxd=200),
         label(topview(V, (bx[0], bx[4], bx[1]), 6), 'C 다리 위에서')]
    grid(e, 2).save(PV/'04-1B_다리_C.png'); log('C다리')
    Z = np.load(ED/'04-1B_편집_다리5.npz', allow_pickle=True); bx = list(map(int, Z['box']))
    V = vol(bx, REGION); V0 = vol(bx, BK41)
    s5 = [section(V, bx, 'x', 4631, crop=(bx[5]-bx[4]-36, bx[5]-bx[4], 1790-bx[1], 1885-bx[1]), scale=6, title='다리5 남쪽 토막 옆모습(x=4631): 쉼터 Y211 → 고원① Y219, 반 칸씩'),
          label(topview(V0[:, 1790-bx[1]:1885-bx[1]], (bx[0], bx[4], 1790), 5), '다리5 남쪽 전(위에서): X4633–4639, 남끝 끊김'),
          label(topview(V[:, 1790-bx[1]:1885-bx[1]], (bx[0], bx[4], 1790), 5), '다리5 남쪽 후: 쉼터 12×11 + 남쪽 토막 서쪽 5칸')]
    s5.append(eye(V, bx, (4645.5, 216, 1806.5), (4633, 211, 1822), '다리5 쉼터(눈높이)', light=None, maxd=200))
    grid(s5, 2).save(PV/'04-1B_다리_5쉼터.png'); log('다리5')
    Z = np.load(ED/'04-1B_편집_다리3.npz', allow_pickle=True); bx = list(map(int, Z['box']))
    V = vol(bx, REGION)
    Z6 = np.load(ED/'04-1B_편집_다리6.npz', allow_pickle=True); bx6 = list(map(int, Z6['box']))
    V6 = vol(bx6, REGION); V60 = vol(bx6, BK41)
    s3 = [label(topview(V, (bx[0], bx[4], bx[1]), 8), '다리3 쉼터 11×11(위에서, 상판 Y219)'),
          eye(V, bx, (5288.5, 224, 2044.5), (5277, 220, 2058), '다리3 쉼터(눈높이)', light=None, maxd=120),
          label(topview(V60, (bx6[0], bx6[4], bx6[1]), 6), '다리6 서끝 전(위에서): 상판 끊김·안산암 턱'),
          label(topview(V6, (bx6[0], bx6[4], bx6[1]), 6), '다리6 서끝 후: B3 상판으로 보수')]
    grid(s3, 2).save(PV/'04-1B_다리_3쉼터_6보수.png'); log('다리3·6')
log('끝')
