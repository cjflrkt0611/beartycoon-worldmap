"""독립 검토 a5: 밋밋 타일(64×64 높낮이 10 이하·나무 25% 미만·물 2% 미만·소재 160칸 밖) 전후를 다시 재고, 남은 밋밋 타일이 어디인지 글자 지도로. 읽기만(g2 식을 옮겨 씀)."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
d = np.load(os.path.join(UP, '가운데들_지금.npz'), allow_pickle=True)
X0, Z0, X1, Z1 = [int(v) for v in d['box']]; hg = d['hg'].astype(np.float32); wat = d['wat']; tree = d['tree']
LM = {'거인 뼈': (2740, 2088), '그루터기': (1848, 2348), '무너진 성문': (2401, 2557), '영묘': (2134, 2722), '왕의 거상': (1421, 2633),
      '분홍 샘': (2505, 1873), '봉화탑': (1602, 2306), '큰 구멍': (3230, 2324), '부러진 망루': (1962, 2172), '틈1': (1898, 2425), '틈2': (2344, 2636), '틈3': (1676, 2109)}
BOX = [b for b in json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2\설치상자_지금.json', encoding='utf8'))
       if b['box'][2] >= X0 and b['box'][0] <= X1 and b['box'][3] >= Z0 and b['box'][1] <= Z1]
T = 64
def tiles(h):
    hs = nd.uniform_filter(h, 5); gy, gx = np.gradient(hs); sl = np.hypot(gx, gy)
    ny, nx = h.shape[0]//T, h.shape[1]//T; R = np.zeros((ny, nx))
    for i in range(ny):
        for j in range(nx):
            b = h[i*T:(i+1)*T, j*T:(j+1)*T]; R[i, j] = np.percentile(b, 95)-np.percentile(b, 5)
    return R, sl
hn = hg.copy(); wn = wat.copy(); boxes = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); bx, bz = [int(v) for v in s['origin']]; N = s['NEW'].astype(np.float32); W = s['WLV']
    N = np.where(W > -999, W, N); Z_, X_ = N.shape
    x0, z0 = max(bx, X0), max(bz, Z0); x1, z1 = min(bx+X_, X1), min(bz+Z_, Z1)
    hn[z0-Z0:z1-Z0, x0-X0:x1-X0] = N[z0-bz:z1-bz, x0-bx:x1-bx]; boxes[r] = (x0, z0, x1, z1)
    wn[z0-Z0:z1-Z0, x0-X0:x1-X0] |= (W > -999)[z0-bz:z1-bz, x0-bx:x1-bx]
R0, sl0 = tiles(hg); R1, sl1 = tiles(hn); ny, nx = R0.shape
TR = np.array([[tree[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
def WA(w): return np.array([[w[i*T:(i+1)*T, j*T:(j+1)*T].mean() for j in range(nx)] for i in range(ny)])
cx = X0+(np.arange(nx)+.5)*T; cz = Z0+(np.arange(ny)+.5)*T
near = np.array([[min([np.hypot(cx[j]-x, cz[i]-z) for x, z in LM.values()]+[np.hypot(cx[j]-(b['box'][0]+b['box'][2])/2, cz[i]-(b['box'][1]+b['box'][3])/2) for b in BOX]) for j in range(nx)] for i in range(ny)])
d0 = (R0 <= 10) & (TR < 0.25) & (WA(wat) < 0.02) & (near > 160)
d1 = (R1 <= 10) & (TR < 0.25) & (WA(wat) < 0.02) & (near > 160)
d1w = (R1 <= 10) & (TR < 0.25) & (WA(wn) < 0.02) & (near > 160)
out = dict(전체_전=int(d0.sum()), 전체_후=int(d1.sum()), 전체_후_새못을물로셈=int(d1w.sum()))
for r, (x0, z0, x1, z1) in boxes.items():
    jj = np.nonzero((cx >= x0) & (cx < x1))[0]; ii = np.nonzero((cz >= z0) & (cz < z1))[0]
    sub0 = d0[np.ix_(ii, jj)]; sub1 = d1[np.ix_(ii, jj)]
    # 바뀐 열이 든 타일 수
    chg = np.zeros((ny, nx), bool)
    s = np.load(os.path.join(UP, r, '설계.npz')); bx, bz = [int(v) for v in s['origin']]; C = (s['NEW'] != s['G']) | (s['WLV'] > -999)
    for i in ii:
        for j in jj:
            zs, xs = Z0+i*T-bz, X0+j*T-bx
            blk = C[max(zs, 0):max(zs+T, 0), max(xs, 0):max(xs+T, 0)]
            chg[i, j] = blk.size > 0 and blk.mean() > 0.05
    o = dict(타일=int(sub0.size), 밋밋_전=int(sub0.sum()), 밋밋_후=int(sub1.sum()), 밋밋인데_5퍼센트넘게바뀐타일=int((d0 & chg)[np.ix_(ii, jj)].sum()),
             밋밋인데안바뀐타일=int((d0 & ~chg)[np.ix_(ii, jj)].sum()),
             거의평지_전=round(float((sl0[z0-Z0:z1-Z0, x0-X0:x1-X0] < 0.2).mean()), 3), 거의평지_후=round(float((sl1[z0-Z0:z1-Z0, x0-X0:x1-X0] < 0.2).mean()), 3))
    rows = []
    for i in ii:
        rows.append(f'{int(cz[i]):5d} '+''.join('#' if d0[i, j] and d1[i, j] and not chg[i, j] else '%' if d0[i, j] and d1[i, j] else 'o' if d0[i, j] else '+' if d1[i, j] else '.' for j in jj))
    o['지도(열 x '+str(int(cx[jj[0]]-32))+'부터 64칸씩; # 밋밋·안바뀜, % 밋밋·바뀌었는데도 밋밋, o 시안으로 빠짐, + 새로 밋밋, . 아님)'] = rows
    out[r] = o
    print(r, json.dumps({k: v for k, v in o.items() if not k.startswith('지도')}, ensure_ascii=False))
    for row in rows: print(row)
print(json.dumps({k: v for k, v in out.items() if k.startswith('전체')}, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a5_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
