# 화산 경계 안 맨 위 인공 블록 무리(계단길 등) 찾기 (읽기만)
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); T = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys = T['keys']; X0, Z0 = [int(v) for v in D['origin']]
HS, TOPB, LN, HG = D['HS'], D['TOPB'], D['LN'], D['HG']
def kname(i): return keys[i].split('[')[0].replace('minecraft:', '') if i >= 0 else '-'
nmv = np.array([kname(i) for i in range(len(keys))] + ['-']); TN = nmv[TOPB]
REG = np.load(hc.HERE/'화산경계.npy')
B = json.load(open(hc.HERE/'건물_화산.json', encoding='utf8'))
inb = np.zeros(REG.shape, bool)
for nm_, b, a0, b0, a1, b1, y0, y1 in B:
    inb[max(b0-Z0-2, 0):b1-Z0+3, max(a0-X0-2, 0):a1-X0+3] = True
NAT = set(hc.NATURAL) | {'water', 'lava', 'snow', 'fern', 'bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'dead_bush', 'short_grass', 'large_fern', 'dandelion', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'sweet_berry_bush', 'poppy', 'wildflowers', 'orange_tulip', 'red_tulip', 'moss_carpet', 'air', '-'}
art = ~np.isin(TN, list(NAT)) & ~np.char.endswith(TN.astype(str), '_leaves') & ~np.char.endswith(TN.astype(str), '_log') & ~np.char.endswith(TN.astype(str), '_wood')
m = art & REG & ~inb
lab, n = nd.label(m, structure=np.ones((3, 3)))
sz = nd.sum(m, lab, range(1, n+1))
print('건물 밖 맨 위 인공 칸', int(m.sum()), '무리', n)
out = []
for i in np.argsort(-sz)[:40]:
    zz, xx = np.nonzero(lab == i+1)
    c = collections.Counter(TN[zz, xx].tolist()).most_common(4)
    out.append((int(sz[i]), int(xx.min()+X0), int(xx.max()+X0), int(zz.min()+Z0), int(zz.max()+Z0), int(HS[zz, xx].min()), int(HS[zz, xx].max()), c))
    print(out[-1])
