"""화산 물 걷은 자리: 균열(열린 홈) 곧은 줄·길쭉함, 메운 자리 평판, 길 둘레 새 2단 턱."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
LAB = np.zeros(D['H_now'].shape, np.int32); LAB[0:1984, 64:64+1856] = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산\물무리_lab.npy')
Sn, Sp, WTp, WCp = D['S_now'], D['S_pre'], D['WT_pre'], D['WC_pre']
Hn, Hp = D['H_now'].astype(int), D['H_pre'].astype(int)
out = {}
for g in (3, 4, 5, 9, 15, 26, 6, 7, 13, 14, 16):
    m = (LAB == g) & (WCp > 0)
    if not m.any(): continue
    openm = m & (Hn < WTp)          # 땅이 옛 수면보다 낮음 = 열린 홈/화구
    fill = m & (Hn >= WTp)
    zz, xx = np.nonzero(openm)
    r = dict(물열=int(m.sum()), 열린열=int(openm.sum()), 메운열=int(fill.sum()))
    if len(zz) > 5:
        c = np.cov(np.stack([zz, xx]).astype(float)); w = np.linalg.eigvalsh(c); r['길쭉함(장축/단축)'] = round(float(np.sqrt(w[1]/max(w[0], 1e-6))), 1)
        se = PL.straight_edges(openm, 12); r['곧은 가장자리12칸↑'] = len(se); r['최장'] = max([s[0] for s in se], default=0)
        # 가운데선 곧음: 장축 방향으로 투영해 직선 맞춤 잔차
        X = np.stack([xx, zz], 1).astype(float); X -= X.mean(0); u, s_, vt = np.linalg.svd(X, full_matrices=False)
        r['가운데선벗어남_표준편차'] = round(float(np.std(X @ vt[1])), 2)
    if fill.any():
        hh = Hn[fill]; r['메운곳_높이범위'] = (int(hh.min()), int(hh.max())); r['메운곳_높이표준편차'] = round(float(hh.std()), 2)
        r['메운곳_같은높이최다비율'] = round(collections.Counter(hh.tolist()).most_common(1)[0][1]/len(hh), 2)
        se2 = PL.straight_edges(fill, 16); r['메운곳_곧은가장자리16칸↑'] = len(se2)
    out[g] = r; print(g, r)
# 길·물 바뀐 열 끼고 새 2단↑ 턱
CH = np.zeros(Hn.shape, bool)
for t in ('16-0_화산물', '16-0_화산지형', '16-0_화산길'):
    q = np.load(f'd1_{t}.npz'); CH[q['z']-OZ, q['x']-OX] = True
def steps(H, k):
    c = 0
    for dz, dx in ((0, 1), (1, 0)):
        a = H[:H.shape[0]-dz, :H.shape[1]-dx]; b = H[dz:, dx:]
        c += int(((np.abs(a-b) >= k) & (CH[:H.shape[0]-dz, :H.shape[1]-dx] | CH[dz:, dx:])).sum())
    return c
for k in (2, 3, 4):
    print(f'바뀐 열 끼고 {k}단↑ 이웃 쌍 전', steps(Hp, k), '후', steps(Hn, k))
    out[f'턱{k}'] = (steps(Hp, k), steps(Hn, k))
json.dump(out, open('v6_균열.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
