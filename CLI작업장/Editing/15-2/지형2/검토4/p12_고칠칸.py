"""검토4 p12: 고칠 칸 목록(읽기만, 세계에 쓰지 않음). ① 땅 바로 위 외톨이 두 칸 식물 반쪽(정본 지금), ② 못2 바닥 점토 칸.
결과: 검토4/고칠칸.json"""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
UP = rd.HERE.parent
DOUBLE = ('tall_grass', 'large_fern', 'peony', 'rose_bush', 'lilac', 'sunflower')
out = dict(반쪽식물=[], 못2점토=[])
summ = {}
for R in ('빈1', '빈2'):
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); X0, Z0 = [int(v) for v in m['origin']]; keys = m['keys']
    CH = nd.binary_dilation(m['CHG'] > 0, iterations=1)
    dbl = np.array([any(str(q).startswith('minecraft:'+d+'[') for d in DOUBLE) for q in keys])     # 번호별 표(작음)
    UPL = dbl & np.array(['half=upper' in str(q) for q in keys]); LOL = dbl & np.array(['half=lower' in str(q) for q in keys])
    A1 = m['A1a']; k1 = None
    up1 = UPL[m['A1a']]; lo1 = LOL[m['A1a']]; up2 = UPL[m['A2a']]
    lone_up = up1 & CH; lone_lo = lo1 & ~up2 & CH
    zz, xx = np.nonzero(lone_up | lone_lo)
    for z, x in zip(zz, xx):
        out['반쪽식물'].append(dict(구역=R, x=int(x+X0), y=int(m['GYa'][z, x]+1), z=int(z+Z0), 블록=str(keys[A1[z, x]]).replace('minecraft:', ''), 고칠것='공기로(또는 아랫동 깔고 윗동 한 칸 위로)'))
    summ[R] = dict(외톨이윗동=int(lone_up.sum()), 외톨이아랫동=int(lone_lo.sum()), 종류=dict(collections.Counter(str(keys[A1[z, x]]).split('[')[0].replace('minecraft:', '') for z, x in zip(zz, xx))))
s = np.load(UP/'빈1_2판'/'설계.npz'); WLV = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
m = np.load(rd.HERE/'p2_빈1_지도.npz'); X0, Z0 = [int(v) for v in m['origin']]; names = m['names']
lab, k = nd.label(WLV > -999)
for i in range(1, k+1):
    P = lab == i; zz, xx = np.nonzero(P)
    if abs(xx.mean()+BX0-3386) > 30: continue
    T = m['TOPa'][zz+BZ0-Z0, xx+BX0-X0]; G = m['GYa'][zz+BZ0-Z0, xx+BX0-X0]
    cl = names[T] == 'clay'
    for j in np.nonzero(cl)[0]: out['못2점토'].append([int(xx[j]+BX0), int(G[j]), int(zz[j]+BZ0)])
    c = np.array(out['못2점토']); summ['못2'] = dict(칸=int(P.sum()), 점토=int(cl.sum()), 점토가운데=[int(c[:, 0].mean()), int(c[:, 2].mean())], 점토범위=dict(x=[int(c[:, 0].min()), int(c[:, 0].max())], z=[int(c[:, 2].min()), int(c[:, 2].max())]),
                       진흙으로바꿀칸_85퍼센트까지=int(cl.sum()-int(P.sum()*0.15)))
out['요약'] = summ
json.dump(out, open(rd.HERE/'고칠칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(summ, ensure_ascii=False))
