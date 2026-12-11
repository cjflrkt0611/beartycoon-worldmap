"""화산 위 그림 전/후 + 확대."""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from PIL import Image, ImageDraw
from common import *
import img as G
D = np.load(HERE/'v1_판독.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
K = json.load(open(HERE/'v1_keys.json', encoding='utf8'))
def view(s, x0, z0, x1, z1, sc):
    S = D[f'S_{s}'][z0-OZ:z1-OZ, x0-OX:x1-OX]; T = D[f'STOP_{s}'][z0-OZ:z1-OZ, x0-OX:x1-OX]
    return G.topview(S, T, K, sc)
PRE = WS/'Preview/16-0'
# 전체(반 크기)
a = view('pre', 250, 330, 1950, 1800, 1).resize((850, 735)); b = view('now', 250, 330, 1950, 1800, 1).resize((850, 735))
G.hstack([G.label(a, '화산 전체 전 (x250–1950, z330–1800)'), G.label(b, '화산 전체 후')]).save(PRE/'검토_화산_위_전후.png')
areas = [('성문앞', 1130, 1170, 1330, 1310, 3), ('남쪽굽잇길', 1060, 1260, 1220, 1440, 3), ('마을', 940, 1440, 1180, 1680, 3), ('균열5', 490, 450, 580, 520, 6),
         ('호수67', 1630, 490, 1900, 700, 2), ('용암고임14', 1260, 1010, 1350, 1090, 6), ('정상', 1020, 1150, 1200, 1250, 3), ('둑길', 1270, 940, 1400, 1130, 3)]
for nmn, x0, z0, x1, z1, sc in areas:
    a = view('pre', x0, z0, x1, z1, sc); b = view('now', x0, z0, x1, z1, sc)
    G.hstack([G.label(a, f'{nmn} 전 x{x0}–{x1} z{z0}–{z1}', 14), G.label(b, f'{nmn} 후', 14)]).save(PRE/f'검토_화산_확대_{nmn}.png')
print('끝')
