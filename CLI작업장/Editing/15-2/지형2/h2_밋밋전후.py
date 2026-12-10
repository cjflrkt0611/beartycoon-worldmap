"""가운데 들 밋밋함: 지금 vs 빈1·빈2 시안을 얹은 뒤(읽기만). 기준은 g2_밋밋재기.py와 같음."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'g2_밋밋재기.py'), encoding='utf8').read()
exec(src[:src.index('R1, F1, S1, sl1 = tiles(hg)')])
import sys
SUF = sys.argv[1] if len(sys.argv) > 1 else ''
hn = hg.copy(); boxes = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(HERE, r+SUF, '설계.npz')); bx, bz = [int(v) for v in s['origin']]; N = s['NEW'].astype(np.float32); W = s['WLV']
    N = np.where(W > -999, W, N); Z_, X_ = N.shape
    x0, z0 = max(bx, X0), max(bz, Z0); x1, z1 = min(bx+X_, X1), min(bz+Z_, Z1)
    hn[z0-Z0:z1-Z0, x0-X0:x1-X0] = N[z0-bz:z1-bz, x0-bx:x1-bx]; boxes[r] = (x0, z0, x1, z1)
    wat[z0-Z0:z1-Z0, x0-X0:x1-X0] |= (W > -999)[z0-bz:z1-bz, x0-bx:x1-bx] if False else False
out = {}
for nm_, h in (('지금', hg), ('시안', hn)):
    R, F, S, sl = tiles(h); ny, nx = R.shape
    TR = np.array([[tree[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
    WA = np.array([[wat[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
    cx = X0+(np.arange(nx)+.5)*T; cz = Z0+(np.arange(ny)+.5)*T
    near = np.array([[min([np.hypot(cx[j]-x, cz[i]-z) for x, z in LM.values()]+[np.hypot(cx[j]-(b['box'][0]+b['box'][2])/2, cz[i]-(b['box'][1]+b['box'][3])/2) for b in BOX]) for j in range(nx)] for i in range(ny)])
    dull = (R <= 10) & (TR < 0.25) & (WA < 0.02) & (near > 160)
    o = dict(밋밋타일_전체=int(dull.sum()), 거의평지비율_전체=round(float((sl < 0.2).mean()), 3))
    for r, (x0, z0, x1, z1) in boxes.items():
        jj = (cx >= x0) & (cx < x1); ii = (cz >= z0) & (cz < z1); sub = dull[np.ix_(ii, jj)]
        o[r+'_밋밋타일'] = int(sub.sum()); o[r+'_타일'] = int(sub.size)
        o[r+'_거의평지비율'] = round(float((sl[z0-Z0:z1-Z0, x0-X0:x1-X0] < 0.2).mean()), 3)
    out[nm_] = o
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(os.path.join(HERE, f'밋밋전후_빈1빈2{SUF}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 타일 지도: # 그대로 밋밋, o 시안으로 빠짐, + 시안으로 새로 밋밋, . 아님 (빈 상자 안만)
def dullmap(h):
    R, F, S, sl = tiles(h); ny, nx = R.shape
    TR = np.array([[tree[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
    WA = np.array([[wat[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
    cx = X0+(np.arange(nx)+.5)*T; cz = Z0+(np.arange(ny)+.5)*T
    near = np.array([[min([np.hypot(cx[j]-x, cz[i]-z) for x, z in LM.values()]+[np.hypot(cx[j]-(b['box'][0]+b['box'][2])/2, cz[i]-(b['box'][1]+b['box'][3])/2) for b in BOX]) for j in range(nx)] for i in range(ny)])
    return (R <= 10) & (TR < 0.25) & (WA < 0.02) & (near > 160), R, cx, cz, near, TR
d0, R0_, cx, cz, near, TR = dullmap(hg); d1, R1_, _, _, _, _ = dullmap(hn)
for r, (x0, z0, x1, z1) in boxes.items():
    jj = np.nonzero((cx >= x0) & (cx < x1))[0]; ii = np.nonzero((cz >= z0) & (cz < z1))[0]
    print(r, 'x', int(cx[jj[0]]-32), '~', int(cx[jj[-1]]+32), '열마다 64칸, 줄 = z')
    for i in ii:
        row = ''.join('#' if d0[i, j] and d1[i, j] else 'o' if d0[i, j] else '+' if d1[i, j] else ('n' if near[i, j] <= 160 else 't' if TR[i, j] >= 0.25 else '.') for j in jj)
        print(f'{int(cz[i]):5d} ', row, ' 높낮이 후:', ' '.join(f'{int(R1_[i, j]):2d}' for j in jj))
