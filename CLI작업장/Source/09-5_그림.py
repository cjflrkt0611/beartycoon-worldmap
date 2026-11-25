"""09-5 전/후 눈높이 그림(읽기만): 백업/09-5/건축배치_전 vs 지금 건축배치 세계. 그리기는 09-2_그림.py 함수. 출력 Preview/09-5/"""
import importlib.util
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = WS/'Preview/09-5'; BK = WS/'백업/09-5/건축배치_전/region'
CAMS = [('동굴_20번우물밑', (3236, 177, 3229, 270, 2)), ('동굴_굴', (3286, 170, 3220, 290, 4)), ('동굴_던전홀', (3418, 159, 3180, 200, 6)),
        ('계단밭_남서기슭', (3196, 192, 3030, 225, 14)), ('오두막', (3196, 176, 2978, 330, 8)), ('나무_고원', (2900, 182, 3080, 200, 4))]
for nm, (x, y, z, yw, pt) in CAMS:
    ims = []
    for base in (BK, g.AR):
        V, X0, Z0 = g.load(base, x-200, z-200, 400, 400, y0=60, y1=260)
        ims.append(g.eye_img(V, X0, 60, Z0, (x, y, z), yw, pt, far=200))
    g.pair(ims[0], ims[1], f'09-5 {nm}: 카메라 ({x},{y},{z})', f'눈높이_{nm}.png')
