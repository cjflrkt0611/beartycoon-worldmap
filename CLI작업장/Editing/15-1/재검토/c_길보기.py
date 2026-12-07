"""고침_길 / R4이음 칸을 구역별로 묶어 전→후 종류 세기"""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
for it in ('길보정', 'R4이음', 'D1보정', '뼈보정', '가운데들보정'):
    cs = cells_of(it)
    print('=====', it, len(cs), '열쇠', list(cs[0].keys()))
    g = collections.defaultdict(list)
    for c in cs: g[(c['x']//64*64, c['z']//64*64)].append(c)
    for k in sorted(g):
        v = g[k]; cnt = collections.Counter((c['전'].split('[')[0].split(':')[-1], c['후'].split('[')[0].split(':')[-1]) for c in v)
        ex = {kk: v[0][kk] for kk in v[0] if kk not in ('x', 'y', 'z', '전', '후')}
        print(k, len(v), 'x', min(c['x'] for c in v), max(c['x'] for c in v), 'z', min(c['z'] for c in v), max(c['z'] for c in v), 'y', min(c['y'] for c in v), max(c['y'] for c in v), dict(cnt.most_common(6)), ex)
