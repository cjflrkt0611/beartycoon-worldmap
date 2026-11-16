"""07-0A 읽기만: 추출 배열 원본(지형 포함) 위·옆 그림 — 덩어리 판단용."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image
from b70_render import top_view, side_view, label
WS = Path(__file__).resolve().parents[1]
name, tag = sys.argv[1], sys.argv[2]; ymin = int(sys.argv[3]) if len(sys.argv) > 3 else -999
d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
if ymin > -999: vol = vol[ymin-Y0:]; Y0 = ymin
im, _ = top_view(vol, keys, 2)
label(im, f'{name} 위에서(원본) X{X0}..{X0+vol.shape[2]-1} Z{Z0}..{Z0+vol.shape[1]-1} 위=북', sz=16)
im.save(WS/f'Preview/_07-0A_시험_{name}_위.png')
for f in 'NSEW':
    s = side_view(vol, keys, f, 1); label(s, f'{name} {f}', sz=16); s.save(WS/f'Preview/_07-0A_시험_{name}_{f}.png')
print('ok')
