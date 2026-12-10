"""독립 검토 7: 올린 땅 한가운데 갇힌 작은 지킬 곳(섬)이 구덩이가 되는가, 그 섬이 무엇인지(정본 읽기만)."""
import json, sys, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
E = WS/'Editing/15-2/지형2/엘프'; OUT = WS/'Editing/15-2/지형2/검토'
s = np.load(E/'설계.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G, NEW, PROT = s['G'].astype(int), s['NEW'].astype(int), s['PROT']; D = NEW-G
d = np.load(E/'판독.npz'); ART, WAT = d['ART'], d['WAT']
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ0+G.shape[0], BX0:BX0+G.shape[1]] > 0
lab, k = nd.label(PROT); out = []
for i, sl in enumerate(nd.find_objects(lab)):
    m = lab == i+1
    if m.sum() > 6000: continue
    big = (slice(max(sl[0].start-30, 0), sl[0].stop+30), slice(max(sl[1].start-30, 0), sl[1].stop+30))
    mm = m[big]; dd = nd.distance_transform_edt(~mm); ring = (dd > 0) & (dd <= 25)
    dr = D[big][ring]
    if (dr > 0).mean() > 0.6 and dr.max() >= 8:
        cz, cx = nd.center_of_mass(m)
        why = [n for n, M in (('인공', ART), ('물', WAT), ('길', ROAD)) if (M[big] & mm).any() or (M[big] & (dd <= 6)).any()]
        out.append(dict(중심=[int(BX0+cx), int(BZ0+cz)], 칸=int(m.sum()), 둘레25칸_올림비율=round(float((dr > 0).mean()), 2), 둘레올림최대=int(dr.max()),
                        섬안_지면=int(G[m].mean()), 둘레25칸_새지면평균=int(NEW[big][ring].mean()), 무엇=why))
# 섬 속 인공 블록 이름
for o in out:
    if '인공' not in o['무엇']: continue
    x, z = o['중심']; V, (X0, Z0) = L.read_box(x-12, z-12, x+12, z+12); nm = io.REG.names
    c = collections.Counter()
    for zz in range(z-12, z+13):
        for xx in range(x-12, x+13):
            if not ART[zz-BZ0, xx-BX0]: continue
            g = G[zz-BZ0, xx-BX0]
            for y in range(g-11, g+40):
                n = nm[V[y+64, zz-Z0, xx-X0]]
                if n not in ('air', 'cave_air') and not n.endswith(('_leaves', '_log', '_wood')) and n not in ('grass_block', 'dirt', 'stone', 'short_grass', 'tall_grass', 'fern', 'andesite', 'tuff', 'podzol', 'coarse_dirt', 'gravel', 'moss_block', 'large_fern', 'water', 'deepslate', 'granite', 'diorite'):
                    c[n] += 1
    o['인공블록'] = dict(c.most_common(6))
json.dump(out, open(OUT/'r7_지킬섬.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
