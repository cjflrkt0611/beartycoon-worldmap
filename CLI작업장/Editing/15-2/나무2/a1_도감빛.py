"""도감 나무마다 빛 내는 블록 수·키·수관폭·가늘기(읽기만). python -I -X utf8 a1_도감빛.py"""
import numpy as np, glob, os, csv, json, collections
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
LIGHT = ('glowstone', 'shroomlight', 'sea_lantern', 'froglight', 'lantern', 'end_rod', 'torch', 'jack_o_lantern', 'redstone_lamp', 'glow_lichen', 'candle', 'campfire', 'beacon', 'glow_berries', 'cave_vines')
R = {r['번호']: r for r in csv.DictReader(open(ROOT + r'\review\claude\나무분류\나무분류.csv', encoding='utf-8-sig'))}
res = {}
for f in sorted(glob.glob(ROOT + r'\review\claude\나무분류\나무\t*.npz')):
    t = os.path.basename(f)[:-4]; d = np.load(f); pal = [str(p).split('[')[0].replace('minecraft:', '') for p in d['pal']]; v = d['v']
    cnt = collections.Counter(); 
    for i, n in enumerate(pal):
        c = int((v == i).sum())
        if c and n != 'air': cnt[n] = c
    lit = {n: c for n, c in cnt.items() if any(k in n for k in LIGHT)}
    ys, zs, xs = np.nonzero(np.isin(v, [i for i, n in enumerate(pal) if n not in ('air', 'cave_air')]))
    leaf = np.isin(v, [i for i, n in enumerate(pal) if 'leaves' in n])
    ly, lz, lx = np.nonzero(leaf)
    h = int(ys.max() - ys.min() + 1) if len(ys) else 0
    cw = int(max(lx.max() - lx.min() + 1, lz.max() - lz.min() + 1)) if len(lx) else 0
    res[t] = dict(계열=R.get(t, {}).get('계열'), 크기=R.get(t, {}).get('크기'), 모양=R.get(t, {}).get('모양'), 높이=h, 수관폭=cw, 가늘기=round(h / max(cw, 1), 2), 빛=lit, 특수=R.get(t, {}).get('특수블록'))
json.dump(res, open(os.path.join(os.path.dirname(__file__), '도감_빛가늘기.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
L = {t: r for t, r in res.items() if r['빛']}
print('빛 든 나무', len(L))
for t, r in L.items(): print(t, r['계열'], r['크기'], r['모양'], r['높이'], r['수관폭'], r['빛'])
