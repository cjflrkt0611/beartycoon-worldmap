"""05-0B1b 그림(판독 열 근사 — 실제 게임 화면 아님). 왼쪽 전 / 오른쪽 후.
 (1) 바이옴 지도 전후(창 X1456–2640 Z3504–4176, 1픽셀 = 1블록, 판 윤곽·리전 경계 표시)  (2) 눈높이 전후 2자리(/tp 2221 115 3767 포함)
출력: Preview/05-0B1b_*.png, QA/05-0B1b_그림좌표.json. 실행: python -I Source/05-0B1b_그림.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from b50_공통 import *
from b50_그림 import label, font
src = (Path(__file__).resolve().parent/'05-0A2_그림.py').read_text(encoding='utf8'); src = src[:src.index('ST = [')]
G2 = {'__file__': str(Path(__file__).resolve().parent/'05-0A2_그림.py')}; exec(compile(src, '05-0A2_그림_함수', 'exec'), G2); render_eye = G2['render_eye']
src3 = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src3.index('BCOL = {'); i1 = src3.index('\n', src3.index("'?': (0, 0, 0)}"))
G3 = {}; exec(src3[i0:i1], G3); BCOL = G3['BCOL']
J = json.loads((ED/'05-0B1b_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B1b_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']
sl = (slice(WZ0, WZ1), slice(WX0, WX1))
A, na, ba = load_read('05-0B1b_전'); B, nb, bb = load_read('05-0B1b_적용후')
out = dict(지도=[], 눈높이=[])
def side(ims, gap=8):
    c = Image.new('RGB', (sum(i.width for i in ims)+gap*(len(ims)-1), max(i.height for i in ims)), (255, 255, 255)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+gap
    return c
PL = Z['PLATE']; edge = PL & ~ndi.binary_erosion(PL, iterations=2)
AL = Z['ALLOW'] | Z['TGT37']; aedge = AL & ~ndi.binary_erosion(AL, iterations=1)
zz_, xx_ = np.mgrid[WZ0:WZ1, WX0:WX1]
def biomap(S, bn):
    b = np.array(bn, dtype=object)[S['bio'][sl]]
    g_ = S['g'][sl].astype(np.float32); gz, gx = np.gradient(ndi.gaussian_filter(g_, 1.5)); sh = np.clip(1.0-0.05*gx-0.06*gz, 0.7, 1.25)[..., None]
    cols = {n: BCOL.get(n, (255, 0, 255)) for n in np.unique(b)}
    rgb = np.zeros(b.shape+(3,), np.float32)
    for n, c in cols.items(): rgb[b == n] = c
    rgb *= sh
    wat = S['fl'][sl] > S['g'][sl]; rgb[wat] = rgb[wat]*0.55 + np.array([40, 70, 160])*0.45
    rgb[edge & ((xx_+zz_) % 4 < 2)] = (0, 0, 0)            # 판(전) 윤곽: 검은 점선
    rgb[aedge] = (255, 255, 255)                           # 이번 허용 범위: 흰 선
    rgb[(xx_ == 2048) | (zz_ == 3584) | (zz_ == 4096) | (xx_ == 1536) | (xx_ == 2560)] = (90, 90, 90)
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
ims = []
for nm, S, bn in (('전', A, ba), ('후', B, bb)):
    im = biomap(S, bn); label(im, f'05-0B1b 바이옴 {nm} X{WX0}–{WX1} Z{WZ0}–{WZ1} (1픽셀=1블록)', sz=18); ims.append(im)
c = side(ims)
used = sorted(set(np.unique(np.array(ba, dtype=object)[A['bio'][sl]])) | set(np.unique(np.array(bb, dtype=object)[B['bio'][sl]])))
leg = Image.new('RGB', (c.width, 40*((len(used)+5)//6)+50), (255, 255, 255)); dl = ImageDraw.Draw(leg); f = font(18)
for k, n in enumerate(used):
    xx, yy = 10+(k % 6)*340, 8+(k//6)*40; dl.rectangle([xx, yy, xx+26, yy+26], fill=BCOL.get(n, (255, 0, 255)), outline=(0, 0, 0)); dl.text((xx+34, yy+2), n, font=f, fill=(0, 0, 0))
dl.text((10, leg.height-36), '검은 점선 = 원래 windswept 판 윤곽 · 흰 선 = 이번 허용 범위(r.3.7 남긴띠 + r.4.7 판 둘레 + B1 칸 windswept 열) · 회색 = 리전 경계(X2048 등)', font=font(16), fill=(0, 0, 0))
c2 = Image.new('RGB', (c.width, c.height+leg.height), (255, 255, 255)); c2.paste(c, (0, 0)); c2.paste(leg, (0, c.height))
c2.save(PV/'05-0B1b_바이옴지도_전후.png'); out['지도'].append('05-0B1b_바이옴지도_전후.png')
g = A['g']
VIEWS = [('사용자자리_2221_115_3767', (2221, 3767), (-1, 0.15), 115),     # 사용자가 눈을 본 곳(날던 높이 Y115 그대로), 쌍둥이산 쪽(서)으로
         ('옛판북쪽변_r47', (2150, 3640), (0.25, 1), None)]                # 옛 판 위쪽 곧은 변(Z3668)을 북에서 남으로 가로질러 봄(지면 눈높이)
for nm, (x, z), (dx, dz), fy in VIEWS:
    cy = float(fy) + 1.62 if fy else float(g[z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, S, n_, b_ in (('전', A, na, ba), ('후', B, nb, bb)):
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}  바이옴 {np.array(b_, dtype=object)[S["bio"][z, x]]}', sz=17); ims.append(im)
    ty = fy if fy else int(g[z, x])+1
    label(ims[1], f'/tp @s {x} {ty} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    fn = f'05-0B1b_눈높이_{nm}.png'; side(ims, 6).save(PV/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=ty, z=z, yaw=round(float(yaw)), 바이옴_전=str(np.array(ba, dtype=object)[A['bio'][z, x]]), 바이옴_후=str(np.array(bb, dtype=object)[B['bio'][z, x]])))
(QA/'05-0B1b_그림좌표.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(out, ensure_ascii=False))
