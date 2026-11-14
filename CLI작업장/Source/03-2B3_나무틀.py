"""03-2B3 나무 틀 채취(월드 읽기만): 로비 본체(owner 6, 평원 바이옴) 참나무를 블록 단위로 복사한다(03-2B2_나무틀.py 방식 그대로).
W11 황혼–로비 진입대의 단풍 활엽 일부를 이 틀로 바꾼다(03-2A 4.9).
출력: Editing/03-2B3_나무틀.json
실행: python -I Source/03-2B3_나무틀.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b31_io import *
ED = WS/'Editing'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
T = np.load(ED/'03-2A_나무.npz'); own = np.load(ED/'03-2A_측정.npz')['own']
tx, tz, ty, tlog, tleaf, tbio, th = T['x'], T['z'], T['y'], T['log'], T['leaf'], T['bio'], T['h']
LN = np.array(names, dtype=object); BN = np.array(bnames, dtype=object)
KINDS = {'로비': dict(own=6, logs=('oak_log', 'oak_wood'), tlogs=('oak_log', 'oak_wood'), leaf='oak_leaves', bio=['plains'], hq=(0.0, 1.0), R=8)}
raws = {}; cache = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k not in cache:
        rn = f'r.{cx//32}.{cz//32}.mca'
        if rn not in raws: raws[rn] = (REGION/rn).read_bytes()
        b = payload(raws[rn], 32*(cz % 32)+cx % 32)
        cache[k] = None if b is None else chunk_volume(parse(b)[1])
        if len(cache) > 400: cache.pop(next(iter(cache)))
    return cache[k]
def box(x0, z0, y0, n=17, ny=48):
    out = np.full((ny, n, n), AIR, np.int32)
    for cz in range(z0//16, (z0+n-1)//16+1):
        for cx in range(x0//16, (x0+n-1)//16+1):
            v = chunk(cx, cz)
            if v is None: continue
            zs, zt = max(z0, cz*16), min(z0+n, cz*16+16); xs, xt = max(x0, cx*16), min(x0+n, cx*16+16)
            out[:, zs-z0:zt-z0, xs-x0:xt-x0] = v[y0+64:y0+64+ny, zs-cz*16:zt-cz*16, xs-cx*16:xt-cx*16]
    return out
def fix_leaf(k):
    return k.replace('persistent=false', 'persistent=true').replace('waterlogged=true', 'waterlogged=false')
OUT = {}
rng = np.random.default_rng(32322)
for kind, c in KINDS.items():
    sel = (own[tz, tx] == c['own']) & np.isin(LN[tlog], c['tlogs']) & (tleaf >= 0) & np.isin(BN[tbio], c['bio'])
    sel &= LN[np.maximum(tleaf, 0)] == c['leaf']
    idx = np.nonzero(sel)[0]
    hq = np.quantile(th[idx], [0, 1/3, 2/3, 1.0])
    found = []; tried = 0
    for qi in range(3):
        cand = idx[(th[idx] >= hq[qi]) & (th[idx] <= hq[qi+1])]
        rng.shuffle(cand)
        got = 0
        for k in cand[:500]:
            tried += 1
            x, zc, y0 = int(tx[k]), int(tz[k]), int(ty[k])+1
            R = c['R']; NN = 2*R+1
            V = box(x-R, zc-R, y0, n=NN)
            nm = REG.names
            islog = np.array([n in c['logs'] for n in nm])
            isleaf = np.array(['leaves' in n for n in nm])
            L = islog[V]; F = isleaf[V]
            base = np.zeros_like(L); base[0, R-2:R+3, R-2:R+3] = L[0, R-2:R+3, R-2:R+3]
            if not base.any(): continue
            lab, n = ndi.label(L, structure=np.ones((3, 3, 3)))
            ks = np.unique(lab[base]); ks = ks[ks > 0]
            if len(ks) != 1: continue
            comp = lab == ks[0]
            g0 = ndi.label(L[0])[0]
            if len(np.unique(g0[comp[0]])) - (0 in np.unique(g0[comp[0]])) != 1: continue
            if (L[0] & ~comp[0]).any() and ndi.binary_dilation(comp[0], iterations=1)[L[0] & ~comp[0]].any(): continue
            if comp[:, [0, -1], :].any() or comp[:, :, [0, -1]].any() or comp[-1].any(): continue
            d, ind = ndi.distance_transform_edt(~L, return_indices=True)
            leaves = F & (lab[ind[0], ind[1], ind[2]] == ks[0]) & (d <= 6)
            if leaves[:, [0, -1], :].any() or leaves[:, :, [0, -1]].any() or leaves[-1].any(): continue
            if (F & ~leaves & ndi.binary_dilation(leaves, iterations=1)).sum() > 0.25*leaves.sum(): continue
            nl = int(leaves.sum())
            if nl < 20: continue
            blocks = []
            allm = comp | leaves
            for (yy, zz, xx) in zip(*np.nonzero(allm)):
                key = REG.keys[int(V[yy, zz, xx])]
                if leaves[yy, zz, xx]: key = fix_leaf(key)
                blocks.append([int(xx-R), int(yy), int(zz-R), key])
            ext = np.nonzero(allm.any(0))
            rad = int(max(np.abs(ext[0]-R).max(), np.abs(ext[1]-R).max()))
            found.append(dict(위치=[x, y0, zc], 높이=int(np.nonzero(allm.any((1, 2)))[0].max()+1), 반지름=rad, 통나무=int(comp.sum()), 잎=nl, 덩굴=0,
                              줄기종류=str(LN[tlog[k]]), 블록=blocks))
            got += 1
            if got >= 6: break
    found.sort(key=lambda t: t['높이'])
    OUT[kind] = found
    print(kind, '후보', len(idx), '높이 분위', hq.tolist(), '시도', tried, '틀', len(found), [(t['높이'], t['반지름'], t['잎']) for t in found], flush=True)
(ED/'03-2B3_나무틀.json').write_text(json.dumps(OUT, ensure_ascii=False), encoding='utf8')
