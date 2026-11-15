import os, json, numpy as np
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__)); E = r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing"
z = np.load(os.path.join(D, 'b8', 'scan.npz')); names = json.load(open(os.path.join(D, 'b8', 'scan_names.json')))
R = np.load(os.path.join(E, '05-0A_실측.npz'))['R']; print('R', R.shape)
Rw = R[2048:2048+3072, 0:2048] if R.shape[0] >= 5120 else None
RN = {0: '연결', 2: '엘프', 12: '쌍둥이산', 13: '늪'}
nm = np.array(names, object)
res = {}
for t in 'on':
    g = z['g' + t].astype(np.float32); top = nm[z['t' + t]]; pl = nm[z['p' + t]]; can = z['c' + t]
    land = (g > -999) & ~np.isin(top, ['water', 'lava', 'bubble_column', ''])
    gg = np.where(g > -999, g, 63)
    sl = np.hypot(*np.gradient(ndi.gaussian_filter(gg, 1.5)))
    r = {}
    r['land'] = int(land.sum())
    plant = land & (pl != '') & (pl != 'snow')
    r['cover%'] = round(100 * plant.sum() / land.sum(), 1)
    r['bare_grass'] = int((land & (top == 'grass_block') & ~plant).sum())
    for m in ('grass_block', 'andesite', 'podzol', 'coarse_dirt', 'stone', 'gravel', 'tuff', 'dirt', 'mud', 'moss_block', 'rooted_dirt', 'cobblestone'):
        k = land & (top == m); n = int(k.sum())
        lab, nl = ndi.label(k); sz = np.bincount(lab.ravel())[1:] if nl else np.array([])
        fb = 0; fbc = 0
        if nl:
            ms = ndi.mean(sl, lab, np.arange(1, nl + 1)); sel = (sz >= 600) & (ms < 0.3); fb = int(sel.sum()); fbc = int(sz[sel].sum())
        r[m] = dict(n=n, pct=round(100 * n / land.sum(), 2), flat=int((k & (sl < 0.3)).sum()), steep06=int((k & (sl >= 0.6)).sum()), flatbig600=fb, flatbig_cells=fbc)
    # palette windows
    elig = land & (sl < 0.3) & ~can & (top != 'water')
    ids = z['t' + t]
    fail = 0; win = 0; sec3 = 0
    for zz in range(0, elig.shape[0] - 63, 32):
        for xx in range(0, elig.shape[1] - 63, 32):
            e = elig[zz:zz+64, xx:xx+64]
            if e.sum() < 2048: continue
            win += 1
            v = ids[zz:zz+64, xx:xx+64][e]; c = np.bincount(v)
            if c.max() / e.sum() < 0.85: fail += 1
            dom = c.argmax(); s = 0
            for k2 in np.nonzero(c)[0]:
                if k2 == dom: continue
                lab, nl = ndi.label((ids[zz:zz+64, xx:xx+64] == k2) & e)
                if nl and np.bincount(lab.ravel())[1:].max() >= 10: s += 1
            if s > 2: sec3 += 1
    r['palette'] = dict(win=win, fail85=fail, fail_pct=round(100 * fail / max(win, 1), 1), sec3=sec3)
    # single speckles on flat outside canopy: non-grass block whose 8 neighbours all grass
    gr = top == 'grass_block'
    nongr = land & ~gr & (top != 'water') & elig
    nb = ndi.convolve(gr.astype(np.int8), np.ones((3, 3), np.int8), mode='constant') 
    r['single_speckle_flat'] = int((nongr & (nb == 8)).sum())
    # region split cover
    if Rw is not None:
        for rid, rn in RN.items():
            m = land & (Rw == rid)
            if m.sum(): r['cover_' + rn] = round(100 * (plant & m).sum() / m.sum(), 1)
        m = land & (Rw >= 101)
        r['cover_접경W'] = round(100 * (plant & m).sum() / max(m.sum(), 1), 1)
    res[t] = r
for k in res['o']:
    print(k, '|', res['o'][k], '→', res['n'][k])
json.dump(res, open(os.path.join(D, 'b8', 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
