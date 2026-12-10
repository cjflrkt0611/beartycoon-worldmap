"""16-0 나무섬흙 6: 포니섬 흙 판독(읽기만). 윗면 흙·옆면 흙(공기에 드러난 흙 옆면)·뜬 흙·흙 판 덩어리를 찾는다.
python -I -X utf8 g1_포니판독.py → g1_포니.npz, Preview 그림"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
x0, z0, x1, z1 = 2780, 4780, 3420, 5360
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
NY, SZ, SX = V.shape; names = io.REG.names
DIRT = L.lut(lambda i, n: n in ('dirt', 'coarse_dirt', 'rooted_dirt'))
TR = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine', 'dead_bush', 'bush') or n.endswith('_leaves') or n.endswith('_sapling') or n in ('dandelion', 'poppy'))
WATER = L.lut(lambda i, n: n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'))
SKIP = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'vine', 'dead_bush', 'bush', 'snow') or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n.endswith('_sapling'))
S = ~SKIP[V]
H = NY-1-np.argmax(S[::-1], axis=0); H[~S.any(0)] = 0
zz, xx = np.indices(H.shape); TOP = V[H, zz, xx]
c = collections.Counter(names[i] for i in TOP.ravel()); print('윗면', c.most_common(25))
land = ~WATER[TOP] & (H-64 > 60)
lab, n = nd.label(land); sz = nd.sum(land, lab, range(1, n+1)); k = int(np.argmax(sz))+1; ISL = lab == k
zi, xi = np.nonzero(ISL); print('섬 땅 칸', int(ISL.sum()), 'x', xi.min()+X0, xi.max()+X0, 'z', zi.min()+Z0, zi.max()+Z0, '최고', int(H[ISL].max())-64)
for kk in np.argsort(-sz)[1:6]:
    m = lab == kk+1; z_, x_ = np.nonzero(m); print('  다른 땅', int(sz[kk]), x_.min()+X0, x_.max()+X0, z_.min()+Z0, z_.max()+Z0)
D = DIRT[V]; T = TR[V]
# 윗면 흙
topdirt = DIRT[TOP] & ISL
# 옆면 흙: 흙 칸 중 수평 이웃이 공기(투명)인 칸(윗면 제외)
side = np.zeros_like(D)
side[:, 1:, :] |= D[:, 1:, :] & T[:, :-1, :]; side[:, :-1, :] |= D[:, :-1, :] & T[:, 1:, :]
side[:, :, 1:] |= D[:, :, 1:] & T[:, :, :-1]; side[:, :, :-1] |= D[:, :, :-1] & T[:, :, 1:]
yy = np.arange(NY)[:, None, None]
side &= (yy < H[None]-0)      # 윗면 칸은 따로
sidecol = side.sum(0)
# 아래가 비어 뜬 흙
under = np.zeros_like(D); under[1:] = D[1:] & T[:-1]
print('윗면 흙 칸', int(topdirt.sum()), collections.Counter(names[i] for i in TOP[topdirt]).most_common(3))
print('옆면 흙 칸', int(side.sum()), '열', int((sidecol > 0).sum()), '밑이 빈 흙', int(under.sum()))
# 윗면 흙 덩어리
lab2, n2 = nd.label(topdirt); sz2 = nd.sum(topdirt, lab2, range(1, n2+1)); o = np.argsort(-sz2)
print('윗면 흙 덩어리', n2, '큰 것', [(int(sz2[k]), int(np.nonzero(lab2 == k+1)[1].mean()+X0), int(np.nonzero(lab2 == k+1)[0].mean()+Z0)) for k in o[:15]])
TOPK = np.array([io.REG.keys[i] for i in TOP.ravel()]).reshape(TOP.shape)
np.savez_compressed(HERE/'g1_포니.npz', H=(H-64).astype(np.int16), TOP=TOPK, ISL=ISL, topdirt=topdirt, sidecol=sidecol.astype(np.int16), origin=np.array([X0, Z0]))
# 그림: 위에서 + 흙 표시
tv, _ = vox.topview(V, (X0, Z0)); tvn = np.array(tv).astype(float)/255
mark = tvn.copy(); mark[topdirt] = (1.0, 0.1, 0.9); mark[(sidecol >= 2) & ~topdirt] = (1.0, 0.85, 0.0)
im = Image.new('RGB', (SX*2+20, SZ+60), 'white'); im.paste(tv, (0, 50)); im.paste(Image.fromarray((mark*255).astype(np.uint8)), (SX+20, 50)); dr = ImageDraw.Draw(im)
dr.text((5, 8), '포니섬 지금(위에서)', fill='black', font=FB); dr.text((SX+25, 8), '흙 표시: 분홍 = 윗면 맨 흙, 노랑 = 흙 옆면 2칸↑ 드러난 열', fill='black', font=FB)
for g in range(2800, 3420, 100):
    for off in (0, SX+20): dr.text((off+g-X0, 30), str(g), fill='black', font=FS)
for g in range(4800, 5360, 100): dr.text((2, 50+g-Z0), str(g), fill='black', font=FS)
im.save(WS/'Preview/16-0/나무섬흙_포니_흙판독.png'); print('저장')
