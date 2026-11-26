r"""11-5 설계 전 실측(읽기만): 가운데 고원 몸체·가장자리 거리·인공(다리·길)·호수 자리 높이·남쪽 고원 완만한 비탈·북동 고원 기둥 자리
python -I -X utf8 -B measure.py"""
import json, numpy as np
from scipy import ndimage as nd
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_names.json', encoding='utf8'))['블록']
X0, Z0 = 4096, 1024
g = A['g'].astype(int); gid = A['gid']; tid = A['tid']; top = A['top'].astype(int)
nm = np.array([n.replace('minecraft:', '').split('[')[0] for n in N])
ART = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'chain', '_wall', 'stripped_', 'polished_', 'chiseled_', 'smooth_stone', 'glass',
       'dirt_path', 'cut_', 'tiles', 'pillar', 'rail', 'ladder', 'barrel', 'campfire', 'log')
isart = np.array([any(k in n for k in ART) and not n.endswith('_log') for n in nm])
art = isart[gid] | isart[tid] & ((top - g) < 6)
R = {}
def P(x, z): return z - Z0, x - X0
# 고원 몸체: g >= 200 덩어리(다리 끊으려고 열기 6)
body = nd.binary_opening(g >= 205, iterations=6)
lab, n = nd.label(body)
cid = lab[P(5030, 1745)]; C = lab == cid
zz, xx = np.nonzero(C)
R['가운데고원'] = dict(넓이=int(C.sum()), X=[int(xx.min() + X0), int(xx.max() + X0)], Z=[int(zz.min() + Z0), int(zz.max() + Z0)], 높이백분위_5_50_95=[int(np.percentile(g[C], q)) for q in (5, 50, 95)])
dr = nd.distance_transform_edt(C)
R['가장자리거리_최대'] = float(dr.max())
# 호수 후보 타원 안 높이
zc, xc = P(5030, 1745)
Z_, X_ = np.mgrid[0:g.shape[0], 0:g.shape[1]]
E = ((X_ - xc) / 225.0) ** 2 + ((Z_ - zc) / 172.0) ** 2
lake = (E <= 1) & C
ring = (E > 1) & (E <= 1.12) & C
isl = (((X_ - xc) / 175.0) ** 2 + ((Z_ - zc) / 128.0) ** 2) <= 1
R['호수타원'] = dict(칸=int(lake.sum()), 고원밖칸=int(((E <= 1) & ~C).sum()), 가장자리거리_최소=float(dr[lake].min()) if lake.any() else None,
                   높이_5_50_95=[int(np.percentile(g[lake & ~isl], q)) for q in (5, 50, 95)], 둘레띠높이_최소_5_50=[int(g[ring].min()), int(np.percentile(g[ring], 5)), int(np.percentile(g[ring], 50))],
                   섬높이_5_50_95=[int(np.percentile(g[isl], q)) for q in (5, 50, 95)], 인공칸=int((art & (E <= 1.3)).sum()))
# 인공(다리·길) 위치 요약(가운데 고원 둘레 60칸)
near = nd.binary_dilation(C, iterations=60) & art
lab2, n2 = nd.label(nd.binary_dilation(near, iterations=2)); sz2 = np.bincount(lab2.ravel()); sz2[0] = 0
R['인공덩어리'] = []
for i in np.argsort(-sz2)[:14]:
    if sz2[i] < 20: break
    z_, x_ = np.nonzero(lab2 == i)
    R['인공덩어리'].append(dict(칸=int(sz2[i]), X=[int(x_.min() + X0), int(x_.max() + X0)], Z=[int(z_.min() + Z0), int(z_.max() + Z0)], 재질=list(dict.fromkeys(nm[gid[lab2 == i]].tolist()))[:4]))
# 가운데 고원 가장자리 절벽(폭포 후보): 몸체 가장자리 열에서 바깥 25칸 안 최저 땅과의 차
edge = C & ~nd.binary_erosion(C)
lowout = nd.minimum_filter(np.where(C, 999, g), 25)
ez, ex = np.nonzero(edge)
drop = g[ez, ex] - lowout[ez, ex]
cand = []
for k in np.argsort(-drop)[:4000:40]:
    cand.append([int(ex[k] + X0), int(ez[k] + Z0), int(g[ez[k], ex[k]]), int(drop[k])])
R['가장자리낙차표본'] = cand[:40]
# 남쪽 두 고원·북동 고원
for nmk, (x, z) in (('남고원', (4900, 2160)), ('남동고원', (5300, 2060)), ('북동고원', (5480, 1500)), ('서고원', (4420, 1900))):
    c = lab[P(x, z)]
    if c == 0: R[nmk] = '몸체 아님'; continue
    m = lab == c; z_, x_ = np.nonzero(m)
    gs = nd.gaussian_filter(g.astype(float), 3); sl = np.hypot(*np.gradient(gs))
    R[nmk] = dict(넓이=int(m.sum()), X=[int(x_.min() + X0), int(x_.max() + X0)], Z=[int(z_.min() + Z0), int(z_.max() + Z0)], 높이_5_50_95=[int(np.percentile(g[m], q)) for q in (5, 50, 95)],
                  경사0p15_0p5칸=int((m & (sl > 0.15) & (sl < 0.5)).sum()))
    gz_, gx_ = np.nonzero(m & (sl > 0.15) & (sl < 0.5) & (nd.distance_transform_edt(m) > 20))
    if len(gz_):
        R[nmk]['완만비탈_가운데'] = [int(gx_.mean() + X0), int(gz_.mean() + Z0)]
json.dump(R, open(WS + r'\QA\11-5\실측.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=0)[:6000])
np.savez_compressed(WS + r'\Editing\11-5\measure.npz', body=lab.astype(np.int16), art=art)
