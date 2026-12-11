import sys, json
import numpy as np
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
LAB = np.zeros(D['H_now'].shape, np.int32); LAB[0:1984, 64:64+1856] = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산\물무리_lab.npy')
Hn = D['H_now'].astype(int); WTp = D['WT_pre']; WCp = D['WC_pre']
res = {}
for g in (3, 4, 5, 9, 15, 26):
    m = (LAB == g) & (WCp > 0) & (Hn < WTp)
    zz, xx = np.nonzero(m)
    if len(zz) < 10: res[g] = '열린 칸 적음'; print(g, len(zz)); continue
    X = np.stack([xx, zz], 1).astype(float); mu = X.mean(0); X -= mu
    u, s, vt = np.linalg.svd(X, full_matrices=False)
    a = X @ vt[0]; l = X @ vt[1]
    bins = np.round(a).astype(int); b0 = bins.min()
    cl = {}
    for b, v in zip(bins, l): cl.setdefault(b, []).append(v)
    ks = sorted(cl); c = np.array([np.mean(cl[k]) for k in ks]); w = np.array([max(cl[k])-min(cl[k])+1 for k in ks])
    worst = 99; wpos = None
    for i in range(0, len(c)-31):
        seg = c[i:i+32]; t = np.arange(32); p = np.polyfit(t, seg, 1); r = seg-np.polyval(p, t)
        dev = r.max()-r.min()
        if dev < worst: worst = dev; wpos = i
    L = len(ks)
    res[g] = dict(길이=L, 폭평균=round(float(w.mean()), 1), 가장곧은32칸_벗어남폭=round(float(worst), 2) if L >= 32 else None, 가운데=(int(mu[0]+OX), int(mu[1]+OZ)))
    if wpos is not None:
        ctr = mu + vt[0]*(ks[wpos+16]) ; res[g]['가장곧은곳'] = (int(ctr[0]+OX), int(ctr[1]+OZ))
    print(g, res[g])
json.dump(res, open('v8_균열선.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
