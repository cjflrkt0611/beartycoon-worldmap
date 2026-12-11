"""확인용: 땅 높이 분포와 제외·심을 수 있는 땅·무리 그림(_제외_<섬>.png). 읽기만."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np
from PIL import Image
NM = sys.argv[1]; f = np.load(n0.HERE/f'숲_{NM}.npz'); G = f['G']; LAND = f['LAND']
print(np.percentile(G[LAND], [5, 25, 50, 75, 95]))
im = np.zeros(G.shape+(3,), np.uint8); im[LAND] = (90, 150, 70); im[~LAND] = (40, 70, 160)
im[f['EXCL']] = (190, 80, 70); im[f['ELIG']] = (150, 220, 120); im[f['GROVE']] = (20, 90, 20); im[f['BLD']] = (0, 0, 0); im[f['PATH']] = (240, 220, 80)
g = ((G-60).clip(0, 50)*4).astype(np.uint8)
Image.fromarray(np.concatenate([im, np.stack([g]*3, -1)], 1)).save(n0.HERE/f'_제외_{NM}.png')
