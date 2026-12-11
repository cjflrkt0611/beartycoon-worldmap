import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
import pathlib2 as PL
K = np.array(json.load(open('g1_keys.json', encoding='utf8')))
out = {}
for nm_ in ('진입로_서', '진입로_북동', '황혼', '늪북', '동북'):
    D = np.load(f'g1_{nm_}.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
    TN = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['TOP_now']])
    P = TN == 'dirt_path'
    low = D['H_now'] < D['H_pre']
    s1 = PL.straight_edges(P, 16); s2 = PL.straight_edges(low, 16)
    out[nm_] = dict(흙길곧은16=len(s1), 최장=max([s[0] for s in s1], default=0), 자리=sorted([(s[0], int(s[2]+OX), int(s[1]+OZ)) for s in s1], reverse=True)[:4],
                    낮춘곳곧은16=len(s2), 낮춘최장=max([s[0] for s in s2], default=0), 낮춘자리=sorted([(s[0], int(s[2]+OX), int(s[1]+OZ)) for s in s2], reverse=True)[:4])
    print(nm_, out[nm_])
# 늪북 길 노선 곧음(가운데선)
D = np.load('g1_늪북.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
TN = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['TOP_now']])
P = (TN == 'dirt_path'); P[:4090-OZ] = False; P[4265-OZ:] = False; P[:, :1880-OX] = False; P[:, 1935-OX:] = False
zz, xx = np.nonzero(P); cl = {}
for z, x in zip(zz, xx): cl.setdefault(z, []).append(x)
ks = sorted(cl); c = np.array([np.mean(cl[k]) for k in ks]); worst = 99
for i in range(0, len(c)-31):
    seg = c[i:i+32]; t = np.arange(32); r = seg-np.polyval(np.polyfit(t, seg, 1), t); worst = min(worst, r.max()-r.min())
print('늪북 곧은길 가운데선 32칸 창 최소 벗어남폭', round(float(worst), 2), '길이', len(ks))
out['늪북_가운데선32최소폭'] = round(float(worst), 2)
json.dump(out, open('g4_곧음.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
