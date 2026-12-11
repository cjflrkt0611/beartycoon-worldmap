# 구릉·바위 옮김 전 재기(읽기만): 설계 자료에서 '가운데서' 구릉 바뀐 덩이·빈1 벼랑 위 바위 덩이를 찾고, 지금 정본과 백업의 차이가 그 안에만 있는지 본다.
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
D2 = WS/'Editing/15-2/지형2'
out = {}
# ---- 빈2 구릉
d = np.load(D2/'빈2_2판/설계.npz'); G, NEW, PROT, ROCKM = d['G'], d['NEW'], d['PROT'], d['ROCKM']; BX0, BZ0 = d['origin']
CHG = NEW != G
lab, n = nd.label(CHG, np.ones((3, 3), bool))
sizes = nd.sum(CHG, lab, range(1, n+1))
comps = []
for i in range(1, n+1):
    if sizes[i-1] < 200: continue
    zz, xx = np.nonzero(lab == i)
    comps.append(dict(id=i, 칸=int(sizes[i-1]), x=[int(xx.min()+BX0), int(xx.max()+BX0)], z=[int(zz.min()+BZ0), int(zz.max()+BZ0)], 가운데=[int(xx.mean()+BX0), int(zz.mean()+BZ0)], 최대올림=int((NEW-G)[lab == i].max())))
out['빈2_바뀐덩이'] = comps
hid = lab[2252-BZ0, 2185-BX0]; out['가운데서_id'] = int(hid)
M = lab == hid
zz, xx = np.nonzero(M); x0, x1, z0, z1 = xx.min()+BX0, xx.max()+BX0, zz.min()+BZ0, zz.max()+BZ0
out['가운데서_상자'] = [int(x0), int(z0), int(x1), int(z1)]
# 지금 정본과 백업 비교
m = 12
V, (X0, Z0) = L.read_box(x0-m, z0-m, x1+m, z1+m)
B, _ = L.read_box(x0-m, z0-m, x1+m, z1+m, base=WS/'백업/15-2/가운데빈2_전/region')
diff = V != B
dcol = diff.any(0)
zs, xs = np.arange(Z0, Z0+V.shape[1]), np.arange(X0, X0+V.shape[2])
inb = ((zs >= BZ0) & (zs < BZ0+G.shape[0]))[:, None] & ((xs >= BX0) & (xs < BX0+G.shape[1]))[None]
CHGv = np.zeros(dcol.shape, bool); Mv = np.zeros(dcol.shape, bool)
zi, xi = np.ix_(np.clip(zs-BZ0, 0, G.shape[0]-1), np.clip(xs-BX0, 0, G.shape[1]-1))
CHGv = CHG[zi, xi] & inb; Mv = M[zi, xi] & inb
out['구릉상자_다른열'] = int(dcol.sum()); out['그중_설계바뀐열'] = int((dcol & CHGv).sum()); out['그중_가운데서덩이'] = int((dcol & Mv).sum())
far = dcol & ~nd.binary_dilation(CHGv, np.ones((13, 13), bool))
out['바뀐열6칸밖_다른열'] = int(far.sum())
if far.any():
    fz, fx = np.nonzero(far); out['밖예'] = [[int(fx[k]+X0), int(fz[k]+Z0)] for k in range(0, len(fz), max(1, len(fz)//10))]
    nm = io.REG.keys; c = collections.Counter()
    for k in range(len(fz)):
        col = np.nonzero(diff[:, fz[k], fx[k]])[0]
        for y in col[:3]: c[(nm[B[y, fz[k], fx[k]]], nm[V[y, fz[k], fx[k]]])] += 1
    out['밖_바뀜종류'] = [f'{a}->{b}:{v}' for (a, b), v in c.most_common(15)]
# 덩이 안 다른 열의 바뀜 종류
nm = io.REG.keys; c = collections.Counter()
ez, ex = np.nonzero(dcol & ~Mv)
for k in range(min(len(ez), 3000)):
    for y in np.nonzero(diff[:, ez[k], ex[k]])[0][:4]: c[(nm[B[y, ez[k], ex[k]]].split('[')[0], nm[V[y, ez[k], ex[k]]].split('[')[0])] += 1
out['덩이밖다른열_종류'] = [f'{a}->{b}:{v}' for (a, b), v in c.most_common(15)]
# 지금 지면이 설계 NEW 와 같나
nat = L.lut(lambda i, n_: n_ in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'tuff', 'gravel', 'podzol', 'moss_block', 'mud', 'clay', 'granite', 'diorite', 'cobblestone', 'mossy_cobblestone', 'rooted_dirt', 'deepslate', 'sand', 'pale_moss_block', 'dirt_path'))
gy = 383-np.argmax(nat[V][::-1], 0)-64
out['덩이_지면=NEW'] = int(((gy == NEW[zi, xi]) & Mv).sum()); out['덩이열'] = int(Mv.sum())
# ---- 빈1 바위
d1 = np.load(D2/'빈1_2판/설계.npz'); G1, N1, R1, P1, W1 = d1['G'], d1['NEW'], d1['ROCKM'], d1['PROT'], d1['WLV']; AX0, AZ0 = d1['origin']
lr, nr = nd.label(nd.binary_dilation(R1, np.ones((5, 5), bool)))
rid = set()
for zq in range(2290-AZ0, 2325-AZ0):
    for xq in range(3326-AX0, 3346-AX0):
        if R1[zq, xq]: rid.add(int(lr[zq, xq]))
out['바위덩이id'] = sorted(rid)
RM = np.isin(lr, list(rid)) & R1
zz, xx = np.nonzero(RM)
out['벼랑위바위'] = dict(칸=int(RM.sum()), x=[int(xx.min()+AX0), int(xx.max()+AX0)], z=[int(zz.min()+AZ0), int(zz.max()+AZ0)], 높이=[int(N1[RM].min()), int(N1[RM].max())], 원지면=[int(G1[RM].min()), int(G1[RM].max())])
sub, nsub = nd.label(RM); out['벼랑위바위_덩이'] = [int(v) for v in nd.sum(RM, sub, range(1, nsub+1))]
# 다른 바위 덩이들 자리
lr2, nr2 = nd.label(nd.binary_dilation(R1, np.ones((9, 9), bool)) & True)
out['빈1_바위무더기'] = [[int(a+AX0), int(b+AZ0), int(nd.sum(R1, lr2, i))] for i, (b, a) in zip(range(1, nr2+1), nd.center_of_mass(R1, lr2, range(1, nr2+1)))]
# 동쪽 단면 z2300–2320: 지금 높이 x3290..3460
xA, xB, zA, zB = 3280, 3470, 2270, 2350
V1, (Y0x, Y0z) = L.read_box(xA, zA, xB, zB)
nat = L.lut(lambda i, n_: n_ in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'tuff', 'gravel', 'podzol', 'moss_block', 'mud', 'clay', 'granite', 'diorite', 'cobblestone', 'mossy_cobblestone', 'rooted_dirt', 'deepslate', 'sand', 'pale_moss_block', 'dirt_path'))
gy1 = 383-np.argmax(nat[V1][::-1], 0)-64
for zq in (2280, 2300, 2310, 2320, 2340):
    out[f'단면z{zq}'] = ' '.join(str(int(gy1[zq-Y0z, x-Y0x])) for x in range(xA, xB, 5))
np.savez_compressed(D2/'구릉바위/a1_단면.npz', gy1=gy1, o=np.array([Y0x, Y0z]))
json.dump(out, open(D2/'구릉바위/a1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
