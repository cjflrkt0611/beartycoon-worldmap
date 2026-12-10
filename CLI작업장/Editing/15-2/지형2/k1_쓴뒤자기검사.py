# 가운데 들 빈1·빈2 정본에 쓴 뒤 자기 검사(읽기만). 사용: python -I -X utf8 k1_쓴뒤자기검사.py 빈1|빈2 폴더
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
REGN, FOLD = sys.argv[1], sys.argv[2]
HERE = Path(__file__).parent
s = np.load(HERE/FOLD/'설계.npz'); G = s['G'].astype(int); NEW = s['NEW'].astype(int); WLV = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
SZ, SX = G.shape
names = io.REG.names
def nm_(i): return names[i].split('[')[0].replace('minecraft:', '')
WLVd = nd.grey_dilation(WLV, size=(3, 3))
gy = np.zeros((SZ, SX), int); TOP = np.zeros((SZ, SX), int); ABV = np.zeros((SZ, SX), int); WLB = np.zeros((SZ, SX), int)
T = 128
for z0 in range(0, SZ, T):
    for x0 in range(0, SX, T):
        sz, sx = min(T, SZ-z0), min(T, SX-x0)
        V, (RX0, RZ0) = L.read_box(BX0+x0, BZ0+z0, BX0+x0+sx-1, BZ0+z0+sz-1)
        V = V[:, BZ0+z0-RZ0:BZ0+z0-RZ0+sz, BX0+x0-RX0:BX0+x0-RX0+sx]
        N = len(io.REG.names)
        NM = np.array([nm_(i) for i in range(N)])
        GROUND = np.array([q in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'stone', 'andesite', 'tuff', 'gravel', 'clay', 'mud', 'cobblestone', 'mossy_cobblestone',
                                 'sand', 'sandstone', 'granite', 'diorite', 'calcite', 'deepslate', 'moss_block', 'rooted_dirt', 'mycelium', 'dirt_path') for q in NM])
        g_ = 383-np.argmax(GROUND[V][::-1], 0)-64; gy[z0:z0+sz, x0:x0+sx] = g_
        ii, jj = np.meshgrid(np.arange(sz), np.arange(sx), indexing='ij')
        nw = NEW[z0:z0+sz, x0:x0+sx]
        TOP[z0:z0+sz, x0:x0+sx] = V[np.clip(nw+64, 0, 383), ii, jj]
        ABV[z0:z0+sz, x0:x0+sx] = V[np.clip(nw+65, 0, 383), ii, jj]
        wl = WLVd[z0:z0+sz, x0:x0+sx]; WLB[z0:z0+sz, x0:x0+sx] = np.where(wl > -999, V[np.clip(wl+64, 0, 383), ii, jj], 0)
N = len(io.REG.names); NM = np.array([nm_(i) for i in range(N)])
out = {}
CHG = NEW != G
out['바뀐열'] = int(CHG.sum())
out['바뀐열_세계높이=설계'] = int((gy[CHG] == NEW[CHG]).sum())
dif = CHG & (gy != NEW)
out['바뀐열_설계와다름'] = int(dif.sum())
if dif.any():
    zz, xx = np.nonzero(dif); d = (gy-NEW)[dif]
    out['다름_예'] = [[int(BX0+xx[i]), int(BZ0+zz[i]), int(gy[zz[i], xx[i]]), int(NEW[zz[i], xx[i]])] for i in range(min(8, len(zz)))]
    out['다름_차이분포'] = {str(k): int(v) for k, v in zip(*np.unique(np.clip(d, -5, 5), return_counts=True))}
# 못 바닥
P = WLV > -999
if P.any():
    fl = NM[TOP[P]]
    c = collections.Counter(fl.tolist()); tot = sum(c.values())
    out['못바닥재질'] = {k: round(v/tot, 3) for k, v in c.most_common()}
    lab, k = nd.label(P)
    for i in range(1, k+1):
        m = lab == i; zz, xx = np.nonzero(m)
        wv = int(WLV[m].max()); wat = int((NM[WLB[m]] == 'water').sum())
        # 물 높이 칸 옆(못 밖)이 공기면 샘
        ring = nd.binary_dilation(m, np.ones((3, 3), bool)) & ~m
        leak = int(np.isin(NM[WLB[ring]], ['air', 'short_grass', 'tall_grass', 'fern']).sum())
        out.setdefault('못', []).append(dict(x=int(BX0+xx.mean()), z=int(BZ0+zz.mean()), 칸=int(m.sum()), 물높이=wv, 물칸=int(wat), 테_물높이칸_비었음=int(leak)))
# 격자 풀: 바뀐 열 위의 짧은 풀이 (7X+13Z)%9==0에만 몰렸나
zz, xx = np.nonzero(CHG)
above = ABV[zz, xx]
sg = NM[above] == 'short_grass'
X, Z = BX0+xx, BZ0+zz
g9 = ((X*7+Z*13) % 9 == 0)
out['바뀐열_위_풀'] = {q: int(v) for q, v in collections.Counter(NM[above].tolist()).most_common(8)}
out['짧은풀_격자칸비율'] = round(float((sg & g9).sum()/max(sg.sum(), 1)), 3)
# 골 바닥 칠: 바뀐 열 윗면 자갈·거친 흙 무리
top = NM[TOP]
bedm = CHG & np.isin(top, ['gravel', 'coarse_dirt']) & ~P
lab, k = nd.label(bedm, np.ones((3, 3), bool))
ext = [int(np.hypot(a.stop-a.start, b.stop-b.start)) for a, b in nd.find_objects(lab)] if k else [0]
out['바뀐열_자갈거친흙'] = dict(칸=int(bedm.sum()), 무리=int(k), 최장=int(max(ext)), 무리30칸넘음=int(sum(e > 30 for e in ext)))
out['바뀐열_윗면재질'] = {q: int(v) for q, v in collections.Counter(top[CHG].tolist()).most_common(10)}
print(json.dumps(out, ensure_ascii=False))
json.dump(out, open(HERE/FOLD/'쓴뒤자기검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
