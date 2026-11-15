"""05-0A 시험 구역 후보 미리보기(읽기만): 후보 창 256×256 을 1블록=1픽셀로 붙여 Preview/05-0A_후보_*.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
from b50_그림 import render, label
S, names, bnames = load_read()
C = json.loads((QA/'05-0A_구역후보.json').read_text(encoding='utf8'))
extra = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for k, v in list(C.items())+list(extra.items()):
    tiles = []
    for b in v[:6]:
        x, z = b['x'], b['z']; sl = (slice(z, z+256), slice(x, x+256))
        im = render(S['g'][sl], S['gid'][sl].astype(int), S['cov'][sl].astype(int), S['top'][sl], S['tid'][sl].astype(int), S['fl'][sl], S['bio'][sl].astype(int), names, bnames, scale=1)
        label(im, f'X{x} Z{z}', sz=14); tiles.append(im)
    W_ = Image.new('RGB', (256*3+8, 256*2+4), (0, 0, 0))
    for i, t in enumerate(tiles): W_.paste(t, ((i % 3)*260, (i//3)*260))
    W_.save(PV/f'05-0A_후보_{k}.png')
print('끝')
