"""14-0 t367 0.7배(12/03 사용자 "t367은 0.7배로 줄여서"). 나무 디자인 t367.npz → 줄인 칸 목록 Editing/14-0/t367_07.npz + 옆·위 그림.
줄이기: 새 칸마다 원본에서 대응하는 1/0.7 상자를 보고 원목 > 장식(분홍 양털·유리·테라코타·발광) > 잎(상자의 30% 이상) 순으로 고름
  → 가는 가지·줄기가 끊기지 않음. 잎 종류는 상자에서 가장 많은 것(참나무·정글·가문비 섞임 유지, 자작 → 참나무). 잎은 썩지 않게(persistent).
검사: 원목 덩어리 하나(끊긴 가지 0), 원목에 닿지 않는 잎 덩어리 0(있으면 지움).
실행: python -I CLI작업장/Source/14-0_t367축소.py"""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]
D = np.load(WS.parent/'review/claude/나무분류/나무/t367.npz', allow_pickle=True)
v = D['v'][75:]; pal = [str(s) for s in D['pal']]              # y11(전시판 위)부터
nm = [p.split('[')[0].replace('minecraft:', '') for p in pal]
SKIP = {'air', 'white_wool', 'green_wool'}
kind = np.array([0 if n in SKIP or n.endswith('_sign') else 3 if n.endswith(('_log', '_wood')) else 1 if n.endswith('_leaves') else 2 for n in nm])   # 0 빈 1 잎 2 장식 3 원목
K = kind[v]
ys, zs, xs = np.nonzero(K > 0)
v = v[:ys.max()+1, zs.min():zs.max()+1, xs.min():xs.max()+1]; K = kind[v]
H, Z, X = v.shape
S = 0.7
nh, nz, nx = int(np.ceil(H*S)), int(np.ceil(Z*S)), int(np.ceil(X*S))
out = np.zeros((nh, nz, nx), np.int32)        # 팔레트 번호(0 = 비움)
def rng(i, n): a = int(np.floor(i/S)); b = max(a+1, int(np.floor((i+1)/S))); return a, min(b, n)
for y in range(nh):
    y0, y1 = rng(y, H)
    for z in range(nz):
        z0, z1 = rng(z, Z)
        for x in range(nx):
            x0, x1 = rng(x, X)
            blk = v[y0:y1, z0:z1, x0:x1].ravel(); k = kind[blk]
            if not (k > 0).any(): continue
            if (k == 3).any(): out[y, z, x] = collections.Counter(blk[k == 3]).most_common(1)[0][0]
            elif (k == 2).any(): out[y, z, x] = collections.Counter(blk[k == 2]).most_common(1)[0][0]
            elif (k == 1).mean() >= 0.3: out[y, z, x] = collections.Counter(blk[k == 1]).most_common(1)[0][0]
OK = kind[out]; OK[out == 0] = 0
logs = OK == 3; leaves = OK == 1
lab, n = nd.label(logs, np.ones((3, 3, 3))); sz = nd.sum(logs, lab, range(1, n+1))
st = dict(원본높이=H, 원본폭=[X, Z], 줄인높이=nh, 줄인폭=[nx, nz], 원목덩어리=int(n), 원목칸=int(logs.sum()), 잎칸=int(leaves.sum()), 장식칸=int((OK == 2).sum()))
# 가장 큰 원목 덩어리 밖의 원목 조각(끊긴 가지) → 지움
if n > 1:
    keep = lab == (np.argmax(sz)+1); st['끊긴가지_지움'] = int((logs & ~keep).sum()); out[logs & ~keep] = 0; logs = keep
# 원목·장식에 닿지 않는 잎 덩어리 지움
OK = kind[out]; OK[out == 0] = 0; leaves = OK == 1
ll, ln = nd.label(leaves | (OK == 2), np.ones((3, 3, 3)))
touch = np.unique(ll[nd.binary_dilation(logs, np.ones((3, 3, 3))) & (ll > 0)])
fl = (ll > 0) & ~np.isin(ll, touch); st['떠있는잎_지움'] = int(fl.sum()); out[fl] = 0
# 밑동 가운데(맨 아래층 원목 가운데)
by = np.nonzero((kind[out] == 3).any((1, 2)))[0].min()
bz, bx = np.nonzero(kind[out[by]] == 3); cz, cx = int(round(bz.mean())), int(round(bx.mean()))
st['밑동_가운데_배열'] = [cx, int(by), cz]; st['밑동_원목칸수'] = int(len(bz))
rr = np.hypot(bz - cz, bx - cx); st['밑동_반지름'] = float(rr.max())
oz, ox = np.nonzero((out > 0).any(0)); st['수관_반지름'] = float(np.hypot(oz-cz, ox-cx).max())
yy, zz, xx = np.nonzero(out > 0)
keys = []
for p in pal:
    n_ = p.split('[')[0].replace('minecraft:', '')
    if n_ == 'birch_leaves': p = p.replace('birch_leaves', 'oak_leaves')
    keys.append(p)
np.savez_compressed(WS/'Editing/14-0/t367_07.npz', dx=(xx-cx).astype(np.int16), dy=(yy-by).astype(np.int16), dz=(zz-cz).astype(np.int16), p=out[yy, zz, xx].astype(np.int16), keys=np.array(keys))
json.dump(st, open(WS/'QA/14-0/t367_07.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(st)
# 그림: 옆(남쪽에서)·위
col = {1: (60, 120, 45), 2: (235, 140, 180), 3: (80, 55, 35)}
def draw(a3, axis):
    k = kind[a3]; k[a3 == 0] = 0
    m = k > 0
    if axis == 'side': idx = np.argmax(m, 1); vis = np.take_along_axis(k, idx[:, None], 1)[:, 0]; img = vis[::-1]
    else: idx = np.argmax(m[::-1], 0); vis = np.take_along_axis(k[::-1], idx[None], 0)[0]; img = vis
    rgb = np.full(img.shape + (3,), 245, np.uint8)
    for kk, c in col.items(): rgb[img == kk] = c
    return Image.fromarray(rgb)
for nm_, a3 in (('원본', v), ('0.7배', out)):
    s_, t_ = draw(a3, 'side'), draw(a3, 'top')
    sc = 4 if nm_ == '0.7배' else 3
    s_.resize((s_.width*sc, s_.height*sc), Image.NEAREST).save(WS/f'Preview/14-0/t367_{nm_}_옆.png')
    t_.resize((t_.width*sc, t_.height*sc), Image.NEAREST).save(WS/f'Preview/14-0/t367_{nm_}_위.png')
