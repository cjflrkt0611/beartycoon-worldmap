"""07-0C 눈높이 비교(읽기만): 세이브 스크린샷 자리 vs 맵 (1891,67,4699) 같은 방향. 맵은 백업/07-0C + 편집을 메모리에서 합쳐 그림.
출력 Preview/07-0C/눈높이_비교.png
실행: python -I Source/07-0C_눈높이.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b70_place import load_vol
from b70_render import raycast
from b41_lib import load_box, load_edits
from b31_io import REG
OUT = WS/'Preview/07-0C'
vol, keys, X0, Y0, Z0 = load_vol('마술학원', '본체')
EYE = 1.62
ims = []
im, _ = raycast(vol, keys, (669.15, 98+EYE, 916.57), -1.6, -7.4, 960, 540, 70, 600, 0.3, (X0, Y0, Z0)); ims.append(im)
bx = (1560, 4615, 2040, 5115, 20, 320)
V = load_box(*bx, src=WS/'백업/07-0C')
e, old, Zd = load_edits(WS/'Editing/07-0C_편집.npz')
V[e[:, 1]-bx[4], e[:, 2]-bx[1], e[:, 0]-bx[0]] = e[:, 3]
mk = list(REG.keys)
for (yaw, pit, tag) in ((-1.6, -7.4, '세이브와 같은 방향'), (4.1, -1.5, '건축배치 세이브에서 서 있던 방향')):
    im, _ = raycast(V, mk, (1891.74, 69+EYE, 4699.09), yaw, pit, 960, 540, 70, 600, 0.3, (bx[0], bx[4], bx[1])); ims.append(im)
c = Image.new('RGB', (960, 3*544), (0, 0, 0))
for i, im in enumerate(ims):
    c.paste(im, (0, i*544))
c.save(OUT/'눈높이_비교.png')
print('ok')
