"""05-0A3 그림. 인자: 모의(설계 얹은 예상, Preview/_05-0A3_모의/) | 후(적용 후 재판독, Preview/)
 (1) 위에서 본 세 재질 지도 전/후: 흰 안산암·보라 회백토·주황 거친 흙(분포지도와 같은 색), 그 밖 바닥은 옅은 회색조, 물 파랑, 용암 빨강, 잠금(지역 랜드마크) 빗금 없음
 (2) 수관 걷은 바닥 전/후(b50_그림.render, 지표 식물 색)
 (3) 눈높이 전/후 나란히, 구역마다 2자리(05-0A2_그림 render_eye 복사)
출력: Preview/05-0A3_세재질지도_<구역>.png, 05-0A3_위_<구역>.png, 05-0A3_눈높이_<이름>.png, QA/05-0A3_그림좌표.json
실행: python -I Source/05-0A3_그림.py 모의|후"""
import sys, json, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
from b50_그림 import label, render
spec = importlib.util.spec_from_file_location('g2', Path(__file__).resolve().parent/'05-0A2_그림.py')
src = (Path(__file__).resolve().parent/'05-0A2_그림.py').read_text(encoding='utf8')
src = src[:src.index('ST = [')]          # 함수 정의만 가져옴(render_eye, tables, foliage)
G2 = {'__file__': str(Path(__file__).resolve().parent/'05-0A2_그림.py')}; exec(compile(src, '05-0A2_그림_함수', 'exec'), G2)
render_eye = G2['render_eye']
MODE = sys.argv[1]; assert MODE in ('모의', '후')
OUTD = PV if MODE == '후' else PV/'_05-0A3_모의'; OUTD.mkdir(exist_ok=True)
A, na, ba = load_read('05-0A3_전')
if MODE == '후': B, nb, bb = load_read('05-0A3_적용후')
else:
    from b5a3_모의 import simulate
    B, nb, bb = simulate()
D = json.loads((ED/'05-0A3_지면설계.json').read_text(encoding='utf8'))
RM = region_map()[0]
C3 = {'andesite': (255, 255, 255), 'podzol': (150, 70, 190), 'coarse_dirt': (245, 140, 30)}
def matmap(S, names, sl):
    NN_ = np.array(names, dtype=object); gid = NN_[S['gid'][sl]]; g_ = S['g'][sl]; fl_ = S['fl'][sl]
    base = np.array([[150, 150, 150]], np.float32)
    img = np.zeros(gid.shape + (3,), np.uint8)
    lum = {'grass_block': 70, 'gravel': 135, 'stone': 150, 'tuff': 120, 'sand': 200, 'red_sand': 170, 'basalt': 45, 'smooth_basalt': 55, 'blackstone': 35, 'moss_block': 95,
           'rooted_dirt': 110, 'dirt': 105}
    L = np.full(gid.shape, 120, np.uint8)
    for k, v in lum.items(): L[gid == k] = v
    L[np.char.endswith(gid.astype(str), 'terracotta')] = 165
    gs = (g_ - np.median(g_))*2.0; L = np.clip(L.astype(np.int32) + gs.astype(np.int32), 0, 230).astype(np.uint8)
    img[:] = np.stack([L*0.85, L, L*0.85], -1).astype(np.uint8)
    for k, c in C3.items(): img[gid == k] = c
    wat = fl_ > g_; img[wat] = (60, 100, 190); img[wat & S['flv'][sl]] = (230, 60, 20)
    return img
out = dict(세재질지도=[], 위=[], 눈높이=[])
for zn, zi in D['구역'].items():
    x, z, s = zi['상자']; M = 24; sl = (slice(z-M, z+s+M), slice(x-M, x+s+M))
    if z-M < 0 or x-M < 0: sl = (slice(max(z-M, 0), z+s+M), slice(max(x-M, 0), x+s+M))
    ims = []
    for nm, (S, n_) in (('전', (A, na)), ('후' if MODE == '후' else '후(예상)', (B, nb))):
        im = Image.fromarray(matmap(S, n_, sl)).resize(((s+2*M)*2, (s+2*M)*2), Image.NEAREST)
        label(im, f'{zn} {nm}  흰 안산암·보라 회백토·주황 거친 흙', sz=15); ims.append(im)
    c = Image.new('RGB', (sum(i.width for i in ims)+6, ims[0].height), (0, 0, 0)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+6
    fn = f'05-0A3_세재질지도_{zn}.png'; c.save(OUTD/fn); out['세재질지도'].append(fn)
    ims = []
    for nm, (S, n_, b_) in (('전', (A, na, ba)), ('후' if MODE == '후' else '후(예상)', (B, nb, bb))):
        im = render(S['g'][sl], S['gid'][sl], S['cov'][sl], S['top'][sl], S['tid'][sl], S['fl'][sl], S['bio'][sl], n_, b_, scale=2, canopy=0.0, plants=True)
        label(im, f'{zn} {nm} (수관 걷음)', sz=16); ims.append(im)
    c = Image.new('RGB', (sum(i.width for i in ims)+6, ims[0].height), (0, 0, 0)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+6
    fn = f'05-0A3_위_{zn}.png'; c.save(OUTD/fn); out['위'].append(fn)
# 눈높이: (이름, x, z, dx, dz)
VIEWS = [('①해안쪽에서화산보기', 190, 1745, 1, -0.6), ('①고리자리', 300, 1700, -0.7, -1),
         ('②외벽앞', 4440, 2700, -0.2, 1), ('②타원자리', 4300, 2640, 0.3, 1),
         ('③숲안', 1060, 2280, 1, -0.3), ('③빈터', 960, 2240, 1, 0.1),
         ('④마른풀경계_동쪽에서', 5100, 2700, -1, -0.25), ('④마른풀경계_서쪽에서', 4990, 2630, 1, 0.3)]
for nm, x, z, dx, dz in VIEWS:
    cy = float(A['g'][z, x]) + 2.6
    yaw = (np.degrees(np.arctan2(-dx, dz))) % 360
    ims = []
    for snm, (S, n_, b_) in (('전', (A, na, ba)), ('후' if MODE == '후' else '후(예상)', (B, nb, bb))):
        im = render_eye(S, n_, b_, (x+0.5, z+0.5, cy), (dx, dz)); label(im, f'{nm}  {snm}', sz=17); ims.append(im)
    label(ims[1], f'/tp @s {x} {int(A["g"][z, x])+1} {z} {yaw:.0f} 10', xy=(6, 400), sz=15)
    c = Image.new('RGB', (sum(i.width for i in ims)+6, ims[0].height), (0, 0, 0)); ox = 0
    for i in ims: c.paste(i, (ox, 0)); ox += i.width+6
    fn = f'05-0A3_눈높이_{nm}.png'; c.save(OUTD/fn)
    out['눈높이'].append(dict(그림=fn, 이름=nm, x=x, y=int(A['g'][z, x])+1, z=z, yaw=round(float(yaw))))
(QA/f'05-0A3_그림좌표{"" if MODE == "후" else "_모의"}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
print('끝', OUTD, len(out['세재질지도']), len(out['위']), len(out['눈높이']))
