"""06-9 그림(읽기만). 전 = 백업/06-9(06-8 결과), 후 = 설계 편집(기본) 또는 저장 월드(world 인자).
 - 쌍둥이산: 위에서 높이 음영 전/후·높이 변화, 300블록 실루엣(남·북·동·서, 06-5 전/전/후), 눈높이 전/후(바닥→벽면 3방향, 남쪽 협곡→틈, 서봉 정상→바닥)
 - 설산 A: 눈높이 전/후(자락 (4600,1000)→윗마루, A 아래→위, 윗마루→아래, 남서쪽 낮은 눈높이에서 언덕 보기)
 - 선인장 4곳: 눈높이 전/후
실행: python -I Source/06-9_그림.py [world]"""
import sys, json, math
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b65_img import shade, panel, grid_of, F
from PIL import Image, ImageDraw
from b68 import X0 as BX0, Z0 as BZ0, X1 as BX1, Z1 as BZ1, Y0 as BY0, Y1 as BY1, C
from b68_img import colors, box
from b41_render import render, label, grid
from b41_lib import props
WORLD = 'world' in sys.argv
SUF = '' if WORLD else '_설계'
ED = WS/'Editing'
colors()
def after(bx, part):
    return box(bx, 'world') if WORLD else box(bx, ('06-9', [str(ED/f'06-9_편집_{part}.npz')]))
def topH(V, y0):
    P = props(); t = P['solid'][V] & ~P['plant'][V]
    return np.where(t.any(0), V.shape[0]-1-np.argmax(t[::-1], 0), -1)+y0
OUT = {}
# ================= 쌍둥이산
bx = (BX0, BZ0, BX1, BZ1, BY0, BY1)
Vb = box(bx, '06-9'); Va = after(bx, '쌍둥이')
Hb = topH(Vb, BY0); Ha = topH(Va, BY0)
A = np.load(ED/'06-5_전판독_서.npz'); X0, Z0 = int(A['창'][0]), int(A['창'][1])
Gpre = A['g'].astype(np.int32)
sl = (slice(BZ0-Z0, BZ1-Z0), slice(BX0-X0, BX1-X0))
Gb = Gpre.copy(); Gb[sl] = Hb
Ga = Gpre.copy(); Ga[sl] = Ha
x0, z0, x1, z1 = 1620, 3690, 1930, 4010
sub = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
mk = [(1748, 3792, '서봉', (255, 0, 0)), (1841, 3789, '동봉', (255, 0, 0))]
d = (Ga-Gb)[sub]
dimg = np.full(d.shape+(3,), 240, np.uint8)
tp = np.clip(d/30, 0, 1); tn = np.clip(-d/60, 0, 1)
dimg[d > 0] = np.stack([255*(1-tp[d > 0]), 255*(1-tp[d > 0]*0.6), 255*np.ones((d > 0).sum())], -1).astype(np.uint8)
dimg[d < 0] = np.stack([255*np.ones((d < 0).sum()), 255*(1-tn[d < 0]*0.8), 255*(1-tn[d < 0]*0.8)], -1).astype(np.uint8)
pans = [panel(shade(Gb[sub], 60, 250), '전(06-8 결과): 위에서 높이 60–250', 1.4, (x0, z0), mk, 40),
        panel(shade(Ga[sub], 60, 250), '후(06-9)', 1.4, (x0, z0), mk, 40),
        panel(dimg, '높이 변화(파랑 = 돌출·올림, 빨강 = 틈 V자로 걷음, 60↓ 진함)', 1.4, (x0, z0), mk, 40)]
grid_of(pans, 2).save(WS/f'Preview/06-9_쌍둥이산_위{SUF}.png')
def silhouette(G, cam, look_az, W=640, fov=80, maxd=700):
    cx, cz = cam
    gy = G[int(cz)-Z0, int(cx)-X0]+2
    prof = []
    for i in range(W):
        az = math.radians(look_az+(i/(W-1)-0.5)*fov)
        best = -90
        for s in np.arange(5, maxd, 1.5):
            x = cx+s*math.sin(az); z = cz-s*math.cos(az)
            ix, iz = int(x)-X0, int(z)-Z0
            if not (0 <= ix < G.shape[1] and 0 <= iz < G.shape[0]): break
            a = math.degrees(math.atan2(G[iz, ix]-gy, s))
            if a > best: best = a
        prof.append(best)
    return np.array(prof)
VIEWS = [('남쪽에서(북쪽 보기)', (C[0], C[1]+300), 0), ('북쪽에서(남쪽 보기)', (C[0]+20, C[1]-330), 180), ('동쪽에서(서쪽 보기)', (C[0]+300, C[1]-40), 270), ('서쪽에서(동쪽 보기)', (C[0]-300, C[1]-40), 90)]
ims = []; sil = {}
for t_, cam, az in VIEWS:
    W, Hh = 640, 300
    ps = [silhouette(G, cam, az) for G in (Gpre, Gb, Ga)]
    img = Image.new('RGB', (W, Hh+24), (255, 255, 255)); dr = ImageDraw.Draw(img)
    def ypix(a): return 24+int(Hh*0.75-a*(Hh/30))
    for i in range(W):
        dr.line([(i, ypix(ps[2][i])), (i, Hh+24)], fill=(90, 120, 90))
        dr.point((i, ypix(ps[0][i])), fill=(200, 40, 40)); dr.point((i, ypix(ps[1][i])), fill=(40, 40, 200))
    dr.text((4, 3), f'{t_} 300블록: 06-5 전(빨강 선)·전=06-8(파랑 선)·후(초록 면)', fill=(0, 0, 0), font=F)
    ims.append(img)
    # 틈 폭: 가운데 ±20° 안에서 각 높이(도)별 하늘이 보이는 폭(픽셀 → 도)
    mid = ps[2][W//2-160:W//2+160]; midb = ps[1][W//2-160:W//2+160]
    sil[t_] = {f'{a}도': dict(전=round(float((midb < a).sum()*80/W), 1), 후=round(float((mid < a).sum()*80/W), 1)) for a in (2, 5, 10, 15, 20)}
grid_of(ims, 1).save(WS/f'Preview/06-9_쌍둥이산_실루엣{SUF}.png')
OUT['실루엣_틈폭(가운데±20°, 그 각도보다 낮은 하늘 폭, 도)'] = sil
cams = [('보스 바닥 → 북쪽 위(벽면·처마)', (1768.5, 69.6, 3858.5), (1775, 170, 3795)),
        ('보스 바닥 → 서쪽 벽면', (1772.5, 69.6, 3852.5), (1712, 140, 3852)),
        ('보스 바닥 → 남동 벽면', (1765.5, 69.6, 3845.5), (1815, 120, 3895)),
        ('남쪽 협곡 → 북쪽(틈)', (1789.5, 70.6, 3975.5), (1785, 150, 3790)),
        ('남쪽 300블록 → 두 봉우리 사이', (1776.5, 72.6, 4152.5), (1785, 150, 3800)),
        ('서봉 정상 → 보스 바닥', (1748.5, 249.6, 3792.5), (1768, 67, 3852))]
ims = []
for t_, cam, look in cams:
    for nm_, V in (('전', Vb), ('후', Va)):
        if '정상' in t_:
            P_ = props(); ix, iz = int(cam[0])-bx[0], int(cam[2])-bx[1]
            col = P_['solid'][V[:, iz, ix]]
            cam = (cam[0], int(np.nonzero(col)[0].max())+bx[4]+1+1.62, cam[2])
        if '300블록' in t_:
            Vw = box((1620, 3690, 1940, 4170, 55, 262), '06-9' if nm_ == '전' else ('world' if WORLD else ('06-9', [str(ED/'06-9_편집_쌍둥이.npz')])))
            ims.append(label(render(Vw, (1620, 55, 3690), cam, look, W=440, H=300, fov=70, maxd=420), f'{nm_}: {t_}'))
            continue
        ims.append(label(render(V, (bx[0], bx[4], bx[1]), cam, look, W=440, H=300, fov=80, maxd=300), f'{nm_}: {t_}'))
grid(ims, 2).save(WS/f'Preview/06-9_쌍둥이산_눈높이{SUF}.png')
# ================= 설산 A
sb = (4540, 900, 4870, 1110, 100, 262)
Sb = box(sb, '06-9'); Sa = after(sb, '설산')
cams = [('자락 (4600,1000) → 동쪽 윗마루', (4600.5, 129.6, 1000.5), (4790, 215, 995)),
        ('A 아래 (4723,985) → 위', (4723.5, 190.6, 985.5), (4797, 230, 1001)),
        ('A 윗마루 (4797,1001) → 아래', (4797.5, 231.6, 1001.5), (4640, 140, 1000)),
        ('남서 아래(4640,1030)에서 언덕 올려보기', (4640.5, 140, 1030.5), (4760, 210, 985))]
ims = []
for t_, cam, look in cams:
    for nm_, V in (('전', Sb), ('후', Sa)):
        P_ = props(); ix, iz = int(cam[0])-sb[0], int(cam[2])-sb[1]
        col = P_['solid'][V[:, iz, ix]] & ~P_['plant'][V[:, iz, ix]]
        c2 = (cam[0], int(np.nonzero(col)[0].max())+sb[4]+1+1.62+0.3, cam[2])
        ims.append(label(render(V, (sb[0], sb[4], sb[1]), c2, look, W=440, H=300, fov=80, maxd=300), f'{nm_}: {t_}'))
grid(ims, 2).save(WS/f'Preview/06-9_설산_눈높이{SUF}.png')
# ================= 선인장 4곳
D8 = {r['번호']: r for r in json.loads((WS/'QA/06-8_선인장조형_설계.json').read_text(encoding='utf8'))['목록'] if r.get('새중심')}
ims = []
for cid in (4, 6, 9, 16):
    cx, cy, cz = D8[cid]['새중심']
    cb = (cx-30, cz-30, cx+31, cz+31, cy-8, cy+30)
    for nm_, V in (('전', box(cb, '06-9')), ('후', after(cb, '선인장'))):
        cam = (cx+11.5, cy+4.0, cz+7.5)
        ims.append(label(render(V, (cb[0], cb[4], cb[1]), cam, (cx, cy+5, cz), W=360, H=260, fov=70, maxd=80), f'{nm_}: 선인장 {cid}번({D8[cid]["종류"]})'))
grid(ims, 4).save(WS/f'Preview/06-9_선인장_눈높이{SUF}.png')
(WS/f'QA/06-9_그림{SUF}.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(OUT, ensure_ascii=False))
