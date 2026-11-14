"""03-1A 3차: 참고 자료(읽기 전용 사본)와 2차 보존 마스크 대조. 월드는 열지 않는다.
실행: python -I Source/03-1A_대조.py
"""
from pathlib import Path
import json, zipfile
import numpy as np
from scipy import ndimage as ndi

WS = Path(__file__).resolve().parents[1]; RF = WS/'참고'; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(int); cls = z['cls']; sea = z['sea']
H, W = g0.shape
masks = [z[f'mask_{i}'] for i in range(10)]

own = np.load(RF/'01_owner_W05.npz')['mask'][:H, :W]
for v in range(13):
    zz, xx = np.nonzero(own == v)
    if len(zz):
        print('owner', v, len(zz), 'X', xx.min(), xx.max(), 'Z', zz.min(), zz.max())

bl = json.load(open(RF/'거대얼음칼날.json', encoding='utf8'))
print('\n칼날')
for b in bl:
    p = b.get('ground') or b.get('A')
    x, y, zc = p
    inm6 = bool(masks[6][zc, x]); anyp = bool(z['preserve'][zc, x])
    # 칼날 주변 반경 length 안의 얼음 칸
    r = b['length']
    sl = (slice(max(0, zc-r), zc+r), slice(x-r, x+r))
    ice = (cls[sl] == 2) & (g0[sl] >= y+5)
    print(b['kind'], p, 'len', b['length'], 'w', b['width'], 'top', b.get('top_y'), 'mask6', inm6, 'pres', anyp,
          'ice>=ground+5 칸', int(ice.sum()), 'g0', g0[zc, x], 'cls', cls[zc, x])

for f in ['track_연결고원.json', 'track_W고원상부.json', 'track_연결고원_쉼터.json']:
    a = np.array(json.load(open(RF/f, encoding='utf8')))
    inn = (a[:, 1] < H)
    print('\n', f, a.shape, 'min', a.min(0), 'max', a.max(0), 'Z<2048 점', int(inn.sum()))
    b = a[inn]
    if len(b):
        pr = z['preserve'][b[:, 1], b[:, 0]]
        print('  보존마스크 안 비율', round(float(pr.mean()), 3), '지반-트랙Y 중앙', float(np.median(g0[b[:, 1], b[:, 0]]-b[:, 2])))

zf = zipfile.ZipFile(RF/'02R3_QA자료.zip')
for n in zf.infolist():
    nm = n.filename
    try:
        nm = n.filename.encode('cp437').decode('utf8')
    except Exception:
        pass
    print('\nzip:', nm)
    if '산맥' in nm or 'NW' in nm or 'final_walk' in nm:
        print(zf.read(n.filename).decode('utf8')[:1500])
