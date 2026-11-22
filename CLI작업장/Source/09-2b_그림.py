"""09-2b 협곡 전/후 눈높이 그림(읽기만): 백업/09-2/협곡_전 vs 지금 건축배치 세계. 그리기 함수는 09-2_그림.py 것을 씀. 출력 Preview/09-2b/"""
import importlib.util, sys
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = WS/'Preview/09-2b'
BK = WS/'백업/09-2/협곡_전'
CAMS = [('분지에서_북쪽', (1010, 82, 2960, 180, -12)), ('분지에서_동쪽', (1100, 82, 2850, 270, -12)), ('입구_서쪽에서', (560, 95, 2800, 270, -6)),
        ('북쪽고원_위', (900, 225, 2580, 0, 18)), ('남쪽_밖에서', (1015, 100, 3330, 180, -8))]
for nm, (x, y, z, yw, pt) in CAMS:
    ims = []
    for base in (BK, g.AR):
        V, X0, Z0 = g.load(base, x-260, z-260, 520, 520)
        ims.append(g.eye_img(V, X0, -64, Z0, (x, y, z), yw, pt, far=300))
    g.pair(ims[0], ims[1], f'엘프 협곡 {nm}: 카메라 ({x},{y},{z})', f'눈높이_{nm}.png')
