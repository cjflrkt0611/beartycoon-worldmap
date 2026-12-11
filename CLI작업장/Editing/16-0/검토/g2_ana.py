"""길정리 분석: 진입로 흙길 이어짐·경사 방향, 둑 3곳 B32 전후, 새 2단 턱."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
import pathlib2 as PL
K = np.array(json.load(open('g1_keys.json', encoding='utf8')))
dk = json.load(open('d1_keys.json', encoding='utf8'))
p = np.load('d1_16-0_길정리.npz')
out = {}
def load(nm_):
    D = np.load(f'g1_{nm_}.npz'); OX, OZ = int(D['OX']), int(D['OZ'])
    r = {}
    for t in ('now', 'pre'):
        H = D[f'H_{t}']; T = K[D[f'TOP_{t}']]; TN = np.vectorize(lambda k: k.split('[')[0][10:])(T)
        r[t] = dict(H=H, T=T, TN=TN, E=PL.eff_height(H, T), WC=D[f'WC_{t}'])
    CH = np.zeros(r['now']['H'].shape, bool)
    m = (p['x'] >= OX) & (p['x'] < OX+CH.shape[1]) & (p['z'] >= OZ) & (p['z'] < OZ+CH.shape[0])
    CH[p['z'][m]-OZ, p['x'][m]-OX] = True
    return r, OX, OZ, CH
def pathmask(r):
    return np.isin(r['TN'], ('dirt_path',)) | (np.isin(r['TN'], ('mud_brick_slab',)) & np.vectorize(lambda k: 'type=bottom' in k)(r['T']))
# --- 진입로
for nm_, top, bot in (('진입로_서', (2567, 3307), (2404, 3312)), ('진입로_북동', (3589, 2850), (3648, 2763))):
    r, OX, OZ, CH = load(nm_)
    for t in ('pre', 'now'):
        P = pathmask(r[t]); E = r[t]['E']
        # 진입로 상자 안만
        box = np.zeros_like(P)
        if nm_ == '진입로_서': box[3240-OZ:3380-OZ, 2380-OX:2600-OX] = True
        else: box[2740-OZ:2880-OZ, 3530-OX:3680-OX] = True
        P &= box
        lab, n = nd.label(P, np.ones((3, 3))); sz = np.bincount(lab.ravel())
        wl = PL.links(P, E, 1.0); wc = collections.Counter(wl[wl >= 0].tolist())
        def at(x, z, L):
            zi, xi = z-OZ, x-OX
            for d in range(6):
                s = L[zi-d:zi+d+1, xi-d:xi+d+1]
                if (s > 0 if L is lab else s >= 0).any():
                    a, b = np.nonzero(s > 0 if L is lab else s >= 0); i = np.argmin((a-d)**2+(b-d)**2); return int(s[a[i], b[i]]), d
            return None, None
        lt, lb_ = at(*top, lab), at(*bot, lab)
        print(nm_, t, '흙길 칸', int(P.sum()), '평면 덩어리', n, sorted(sz[1:], reverse=True)[:6], '위끝', lt, '아래끝', lb_, '위·아래 같은 덩어리', lt[0] == lb_[0] if lt[0] else None)
        if t == 'now':
            # 평면 덩어리 사이 틈
            big = [i for i in range(1, n+1) if sz[i] >= 8]
            from scipy.spatial import cKDTree
            pts = {i: np.argwhere(lab == i) for i in big}; gaps = []
            for a_ in range(len(big)):
                for b_ in range(a_+1, len(big)):
                    i, j = big[a_], big[b_]; d, k = cKDTree(pts[j]).query(pts[i]); mm = int(np.argmin(d))
                    if d[mm] <= 30:
                        pa, pb = pts[i][mm], pts[j][k[mm]]
                        z0_, z1_ = sorted([pa[0], pb[0]]); x0_, x1_ = sorted([pa[1], pb[1]])
                        between = collections.Counter(r[t]['TN'][z0_:z1_+1, x0_:x1_+1].ravel().tolist()).most_common(3)
                        gaps.append((round(float(d[mm]), 1), (int(pa[1]+OX), int(r[t]['H'][tuple(pa)]), int(pa[0]+OZ)), (int(pb[1]+OX), int(r[t]['H'][tuple(pb)]), int(pb[0]+OZ)), int(sz[i]), int(sz[j]), between))
            gaps.sort(reverse=True); print('   틈', gaps[:10])
            # 경사 방향: 가장 큰 덩어리들 합쳐 축(서: x, 북동: z) 따라 평균 높이
            ax = 1 if nm_ == '진입로_서' else 0
            zz, xx = np.nonzero(P); hh = E[zz, xx]
            co = xx if ax == 1 else zz
            bins = collections.defaultdict(list)
            for c_, h_ in zip(co, hh): bins[c_//8].append(h_)
            prof = [(int(k*8+(OX if ax == 1 else OZ)), round(float(np.mean(v)), 1)) for k, v in sorted(bins.items())]
            rev = sum(1 for i in range(1, len(prof)) if (prof[i][1]-prof[i-1][1])*(1 if ax == 1 else -1) < -1.0)
            print('   축 따라 8칸 평균 높이', prof, '거꾸로 1칸↑ 내려가는 구간', rev)
            bp = PL.bad_pairs(P, E, 1.0)
            print('   흙길 이웃 1칸 넘는 턱', len(bp), [(int(b[1]+OX), int(r[t]['H'][b[0], b[1]]), int(b[0]+OZ), b[4]) for b in bp][:8], ' 걷기 덩어리', len(wc), [s for _, s in wc.most_common(5)])
            out[nm_] = dict(흙길칸=int(P.sum()), 평면덩어리=int(n), 큰덩어리=[int(s) for s in sorted(sz[1:], reverse=True)[:6]], 위끝=lt, 아래끝=lb_, 틈=gaps[:10], 높이단면=prof, 턱1넘음=len(bp), 걷기덩어리=[s for _, s in wc.most_common(6)])
# --- 둑 3곳
for nm_, box in (('황혼', (2850, 1580, 2930, 1655)), ('늪북', (1870, 4080, 1945, 4265)), ('동북', (3840, 1395, 3900, 1455))):
    r, OX, OZ, CH = load(nm_)
    res = {}
    for t in ('pre', 'now'):
        P = pathmask(r[t]) | (CH & np.isin(r[t]['TN'], ('stone', 'andesite', 'tuff', 'gravel', 'mud', 'clay')) & False)
        # 길 자리 = 전 흙길 자리(낮춘 뒤에도 같은 열)
        P = pathmask(r['pre']) | pathmask(r['now'])
        B = np.zeros_like(P); B[box[1]-OZ:box[3]-OZ, box[0]-OX:box[2]-OX] = True
        E = r[t]['E']; G = E.copy()
        F, lab, big, diff = PL.b32(P & B, E, G)
        # 넓은 지표: 양옆 8–12칸 땅과 길 높이 차 평균·최대
        F8, _, big8, diff8 = PL.b32(P & B, E, G, dist=8, need=2.0, run=16)
        F12, _, big12, diff12 = PL.b32(P & B, E, G, dist=12, need=2.0, run=16)
        res[t] = dict(B32_6칸2칸칸수=int(F.sum()), B32_16칸덩어리=len(big), 차6_평균=round(float(np.nanmean(diff[P & B])), 2), 차6_최대=round(float(np.nanmax(diff[P & B])), 2),
                      차12_평균=round(float(np.nanmean(diff12[P & B])), 2), 차12_최대=round(float(np.nanmax(diff12[P & B])), 2), 차12_2칸칸수=int(F12.sum()), 차12_16칸덩어리=len(big12))
    # 새 2단 턱(바뀐 열 끼고 이웃 높이 차 2↑)
    def steps(H):
        c = 0; s = []
        for dz, dx in ((0, 1), (1, 0)):
            a = H[:H.shape[0]-dz, :H.shape[1]-dx]; b = H[dz:, dx:]
            m = (np.abs(a.astype(int)-b) >= 2) & (CH[:H.shape[0]-dz, :H.shape[1]-dx] | CH[dz:, dx:])
            c += int(m.sum())
        return c
    res['바뀐열끼고_2단턱_전'] = steps(r['pre']['H']); res['바뀐열끼고_2단턱_후'] = steps(r['now']['H'])
    res['최대낮춤'] = int((r['pre']['H']-r['now']['H'])[CH].max()); res['쌓음최대'] = int((r['now']['H']-r['pre']['H'])[CH].max())
    print(nm_, res); out[nm_] = res
json.dump(out, open('g2_길정리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
