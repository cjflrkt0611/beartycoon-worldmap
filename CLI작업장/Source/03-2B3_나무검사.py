"""03-2B3 줄기·수관·선인장 3D 검사(읽기만): 바뀐 청크(백업/03-2B3 와 다른 청크) 전부에서 전후를 비교한다(03-2B2_나무검사.py 와 같은 정의).
- 줄기 없는 수관: 잎 블록 중 6칸 안에 통나무가 없는 것 / 수관 없는 줄기: 통나무 덩어리 중 2칸 안에 잎이 없는 것
- 선인장: 새로 심은 선인장 기둥마다 아래 블록이 모래·붉은 모래인지, 옆 4칸(높이마다)이 단단한 블록이 아닌지
출력: QA/03-2B3_나무검사.json
실행: python -I Source/03-2B3_나무검사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-2B3'
J = json.loads((WS/'Editing/03-2B3_설계.json').read_text(encoding='utf8'))
APP = json.loads((WS/'QA/03-2B3_적용_기록.json').read_text(encoding='utf8'))
raws = {'new': {}, 'old': {}}
def raw(kind, rn):
    if rn not in raws[kind]:
        p = (REGION/rn) if kind == 'new' else ((BK/rn) if (BK/rn).exists() else REGION/rn)
        raws[kind][rn] = p.read_bytes() if p.exists() else None
    return raws[kind][rn]
cache = {}
def chunk(kind, cx, cz):
    k = (kind, cx, cz)
    if k not in cache:
        r = raw(kind, f'r.{cx//32}.{cz//32}.mca')
        b = payload(r, 32*(cz % 32)+cx % 32) if r is not None else None
        cache[k] = None if b is None else chunk_volume(parse(b)[1])[94:384]   # Y30–319
        if len(cache) > 300: cache.pop(next(iter(cache)))
    return cache[k]
def box(kind, cx, cz):
    out = np.full((290, 32, 32), AIR, np.int32)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            v = chunk(kind, cx+dx, cz+dz)
            if v is None: continue
            zs, xs = 8+dz*16, 8+dx*16
            a0z, a0x = max(zs, 0), max(xs, 0); a1z, a1x = min(zs+16, 32), min(xs+16, 32)
            out[:, a0z:a1z, a0x:a1x] = v[:, a0z-zs:a1z-zs, a0x-xs:a1x-xs]
    return out
changed = []
for rn in J['리전']:
    a = raw('new', rn); b = raw('old', rn)
    rx, rz = map(int, rn.split('.')[1:3])
    for i in range(1024):
        pa = payload(a, i)
        if pa is not None and pa != payload(b, i): changed.append((rx*32+i % 32, rz*32+i//32))
# 나무가 바뀐 청크만 3D 비교(바이옴만 바뀐 청크는 블록이 같다)
res = dict(바뀐청크=len(changed), 블록바뀐청크=0, 줄기없는수관_잎블록=[0, 0], 수관없는줄기_덩어리=[0, 0], 늘어난청크=[])
for n_, (cx, cz) in enumerate(changed):
    vo = chunk('old', cx, cz); vn = chunk('new', cx, cz)
    if vo is not None and vn is not None and np.array_equal(vo, vn): continue
    res['블록바뀐청크'] += 1
    out = []
    for k, kind in enumerate(('old', 'new')):
        V = box(kind, cx, cz)
        nm = REG.names
        islog = np.array([(n.endswith('_log') or n.endswith('_wood')) for n in nm]); isleaf = np.array(['leaves' in n for n in nm])
        L = islog[V]; F = isleaf[V]
        if not (L.any() or F.any()): out.append((0, 0)); continue
        dl = ndi.distance_transform_edt(~L) if L.any() else np.full(L.shape, 99.0)
        orph = int((F & (dl > 6))[:, 8:24, 8:24].sum())
        bare = 0
        if L.any():
            lab, n = ndi.label(L, structure=np.ones((3, 3, 3)))
            df = ndi.distance_transform_edt(~F) if F.any() else np.full(L.shape, 99.0)
            mind = ndi.minimum(df, lab, np.arange(1, n+1))
            for j, m_ in enumerate(mind):
                if m_ > 2:
                    zz, xx = np.nonzero((lab == j+1).any(0))
                    if 8 <= zz.mean() < 24 and 8 <= xx.mean() < 24: bare += 1
        out.append((orph, bare))
        res['줄기없는수관_잎블록'][k] += orph; res['수관없는줄기_덩어리'][k] += bare
    if out[1][0] > out[0][0] or out[1][1] > out[0][1]: res['늘어난청크'].append([cx*16+8, cz*16+8, out[0], out[1]])
    if n_ % 1000 == 0: print(n_, len(changed), res['줄기없는수관_잎블록'], res['수관없는줄기_덩어리'], flush=True)
res['늘어난청크수'] = len(res['늘어난청크']); res['늘어난청크'] = res['늘어난청크'][:40]
# 선인장
nm = REG.names
solid_bad = lambda n: not (n.endswith('air') or n in ('short_grass', 'tall_grass', 'fern', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'cactus', 'snow', 'water'))
cres = dict(심음=0, 아래모래=0, 옆막힘=0, 예=[])
for ci, c_ in enumerate(J['선인장']):
    if APP['선인장'].get(str(ci)) != '심음': continue
    x, z = c_['x'], c_['z']
    cx, cz = x//16, z//16
    V = box('new', cx, cz); lx, lz = x-cx*16+8, z-cz*16+8
    col = [nm[V[y, lz, lx]] for y in range(290)]
    ys = [y for y, n in enumerate(col) if n == 'cactus']
    if not ys: continue
    cres['심음'] += 1
    if col[min(ys)-1] in ('sand', 'red_sand'): cres['아래모래'] += 1
    bad = any(solid_bad(nm[V[y, lz+dz, lx+dx]]) for y in ys for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    if bad:
        cres['옆막힘'] += 1
        if len(cres['예']) < 10: cres['예'].append([x, min(ys)+30, z])
res['선인장'] = cres
(WS/'QA/03-2B3_나무검사.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps({k: v for k, v in res.items() if k != '늘어난청크'}, ensure_ascii=False), res['늘어난청크'][:10])
