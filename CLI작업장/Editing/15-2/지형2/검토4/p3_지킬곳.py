"""검토4 p3: 지킬 곳 전후(읽기만). 큰 구멍 난간·나선 계단, 빈2 작은 바위·옛 석재 바닥·거인 뼈·망루·순례자 제단·설치 상자·길."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
d = np.load(rd.HERE/'p1_차이.npz'); X, Y, Z, B, A, S = d['X'], d['Y'], d['Z'], d['B'], d['A'], d['S']; dn = d['names']
out = {}


def count_box(x0, z0, x1, z1, y0, y1, pred, state):
    V, (RX, RZ) = rd.read_box(x0, z0, x1, z1, state); Lt = rd.luts()
    v = V[y0+64:y1+65, z0-RZ:z1-RZ+1, x0-RX:x1-RX+1]
    c = collections.Counter(Lt['nm'][v[pred(Lt)[v]]].tolist())
    return dict(c)


def diff_in(x0, z0, x1, z1, y0=-64, y1=320):
    m = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1) & (Y >= y0) & (Y <= y1); return int(m.sum())


ART = lambda Lt: Lt['art']
# 1) 큰 구멍
for st in ('before', 'after'):
    V, (RX, RZ) = rd.read_box(3180, 2274, 3280, 2374, st); Lt = rd.luts(); nm = Lt['nm']
    zz, xx = np.mgrid[RZ:RZ+V.shape[1], RX:RX+V.shape[2]]; rr = np.hypot(xx-3230, zz-2324)
    wall = (nm[V] == 'cobblestone_wall') & (rr <= 40)[None]
    yy = np.nonzero(wall.any((1, 2)))[0]-64
    out.setdefault('구멍', {})[st] = dict(조약돌담=int(wall.sum()), 조약돌담_Y=sorted(set(yy.tolist())),
                                       인공_Y28_88=int((Lt['art'][V[28+64:89+64]] & (rr <= 40)[None]).sum()),
                                       인공_종류=dict(collections.Counter(nm[V[28+64:89+64]][Lt['art'][V[28+64:89+64]] & (rr <= 40)[None]].tolist()).most_common(8)))
out['구멍']['반지름45안_바뀐칸'] = int(((np.hypot(X-3230, Z-2324) <= 45)).sum())
out['구멍']['가장가까운_바뀐칸_중심거리'] = round(float(np.hypot(X-3230, Z-2324)[S <= 2].min()), 1)
# 2) 빈2 소재
SITES = {'작은바위(2402,2301)': (2396, 2295, 2408, 2307), '옛석재바닥': (2262, 2155, 2297, 2204), '거인뼈(2730,2120)': (2670, 2060, 2790, 2180),
         '망루(1975,2175)': (1955, 2155, 1995, 2195)}
for k, (x0, z0, x1, z1) in SITES.items():
    o = {'바뀐칸_상자안': diff_in(x0, z0, x1, z1), '바뀐칸_상자+10': diff_in(x0-10, z0-10, x1+10, z1+10)}
    for st in ('before', 'after'):
        o[st] = count_box(x0, z0, x1, z1, -64, 319, lambda Lt: Lt['art'] | np.isin(Lt['nm'], ['bone_block', 'cobblestone', 'mossy_cobblestone']), st)
    o['같음'] = o['before'] == o['after']
    out[k] = o
# 작은 바위 열 판독
V, (RX, RZ) = rd.read_box(2402, 2301, 2402, 2301, 'after'); Lt = rd.luts()
col = V[:, 2301-RZ, 2402-RX]; ys = np.nonzero(~Lt['air'][col])[0]
out['작은바위(2402,2301)']['열_위5칸'] = [(int(y-64), Lt['nm'][col[y]]) for y in ys[-5:]]
# 3) 설치 상자
boxes = json.load(open(rd.WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')); bl = []
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]; xa, xb, za, zb = min(x1, x2), max(x1, x2), min(z1, z2), max(z1, z2)
    for R, (bx0, bz0, bx1, bz1) in (('빈1', rd.BOX1), ('빈2', rd.BOX2)):
        if xb >= bx0-30 and xa <= bx1+30 and zb >= bz0-30 and za <= bz1+30:
            m = (X >= xa-4) & (X <= xb+4) & (Z >= za-4) & (Z <= zb+4)
            dist = np.maximum.reduce([xa-X, X-xb, za-Z, Z-zb, np.zeros(len(X), int)])
            bl.append(dict(구역=R, 이름=b['label'], 상자=b['box'], 바뀐칸_상자4=int(m.sum()), 가장가까운바뀐칸=int(dist.min())))
out['설치상자'] = bl
# 4) 길
SRC = np.load(rd.WS/'Editing/15-2/길지도.npz')['SRC']
cols = np.unique(np.c_[X, Z], axis=0)
onroad = SRC[cols[:, 1], cols[:, 0]] > 0
road = SRC > 0
dist_road = nd.distance_transform_edt(~road[1700:2800, 1850:4050])
dr = dist_road[cols[:, 1]-1700, cols[:, 0]-1850]
out['길'] = dict(바뀐열_길위=int(onroad.sum()), 가장가까운거리=round(float(dr.min()), 1), 바뀐열_4칸안=int((dr <= 4).sum()), 바뀐열_9칸안=int((dr <= 9).sum()))
out['command_storage'] = __import__('time').strftime('%Y-%m-%d %H:%M:%S', __import__('time').localtime(os.path.getmtime(rd.AR.parents[3]/'data/bt_place/command_storage.dat')))
json.dump(out, open(rd.HERE/'p3_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=0)[:5000])
