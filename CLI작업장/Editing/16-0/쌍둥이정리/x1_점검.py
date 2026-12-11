"""16-0 쌍둥이정리 마무리 점검(읽기만): 세 칸 목록 겹침, 흙길 조각 바꾼 뒤 남는 작은 흙길 토막, /tp 자리 높이. python -I -X utf8 x1_점검.py"""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
HERE = Path(__file__).resolve().parent
sets = {}
for f in ('동사면_칸.json', '흙길조각_칸.json', '균열15_칸.json'):
    sets[f] = {(c['x'], c['y'], c['z']) for c in json.load(open(HERE/f, encoding='utf8'))['칸']}
ks = list(sets); ov = {f'{a}∩{b}': len(sets[a] & sets[b]) for i, a in enumerate(ks) for b in ks[i+1:]}
col = {f: {(x, z) for x, y, z in s} for f, s in sets.items()}
ovc = {f'{a}∩{b}(열)': len(col[a] & col[b]) for i, a in enumerate(ks) for b in ks[i+1:]}
print('겹침', ov, ovc)
P = np.load(HERE/'판독3.npz'); OX, OZ = [int(v) for v in P['origin']]; gn = P['gnames']; G = P['G']; GB = P['GB']; W = P['W']
U = np.load(HERE/'u1_대상.npz'); CHG = U['CHG']; T = U['T']
Nm = np.where(GB >= 0, gn[np.clip(GB, 0, None)], '')
dp = Nm == 'dirt_path'; REST = dp & ~CHG
lab, n = nd.label(REST, np.ones((3, 3))); sz = np.bincount(lab.ravel())
near = nd.binary_dilation(CHG, np.ones((3, 3)), iterations=1)
ids = np.unique(lab[near & REST]); ids = ids[ids > 0]
small = [int(i) for i in ids if sz[i] <= 5]
print('바뀐 칸에 닿는 남는 흙길 토막', len(ids), '그 가운데 5칸 이하', len(small), '칸', int(sum(sz[i] for i in small)))
t = np.load(HERE/'t1_높이.npz'); tX0, tZ0 = [int(v) for v in t['origin']]; dH = t['HA'].astype(int)-t['H'].astype(int)
def gy(x, z, after1=False):
    g = int(G[z-OZ, x-OX]); w = int(W[z-OZ, x-OX])
    if after1 and 0 <= x-tX0 < dH.shape[1] and 0 <= z-tZ0 < dH.shape[0]: g += int(dH[z-tZ0, x-tX0])
    return g, str(Nm[z-OZ, x-OX]), w > g
tp = {}
for nm, (x, z, yaw, pitch, a1) in {'1 북동 들에서 사면(남서쪽)': (2000, 3600, 45, -10, True), '1 동쪽 들에서 사면(서쪽)': (2060, 3790, 80, -10, True),
                                   '1 새 북동 능선 위(남서쪽 정상)': (1935, 3672, 40, -15, True), '1 새 골 안(서쪽)': (1925, 3765, 90, -15, True),
                                   '2 쌍둥이 남동 사이 이음(북북동)': (1955, 3955, -165, 15, False), '2 쌍둥이 동쪽 한쪽 끝(북쪽)': (1800, 3800, 180, 10, False),
                                   '2 (2168,1425) 한쪽 끝(북동)': (2150, 1440, -135, 20, False), '3 15번 균열 남쪽 끝(북쪽)': (282, 1203, 180, 15, False),
                                   '3 15번 균열 동쪽(서남서)': (300, 1128, 70, 20, False)}.items():
    g, top, wet = gy(x, z, a1); tp[nm] = dict(명령=f'/tp @s {x} {g+1} {z} {yaw} {pitch}', 윗면=top, 물=bool(wet))
    print(nm, tp[nm])
json.dump(dict(겹침=ov, 겹침열=ovc, 남는토막=dict(닿는토막=len(ids), 작은토막=len(small), 칸=int(sum(sz[i] for i in small))), tp=tp),
          open(HERE/'x1_점검.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
