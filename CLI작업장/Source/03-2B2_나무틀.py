"""03-2B2 나무 틀 채취(월드 읽기만): 지역 본체의 실제 나무를 블록 단위로 복사한다(03-2B1_나무틀.py 방식).
- 엘프축소: 엘프 본체(owner 2) 나무는 짙은참나무 원목 기둥 + 짙은참나무 잎, 거의 모두 높이 25–28(작은 짙은참나무 0: 엘프 본체의 dark_oak_log 줄기 나무는
  0그루, 월드 전체 dark_oak_log 2,360그루는 황혼·툰드라 쪽). 그래서 높이 하위 25% 큰 나무 18그루를 채취(상자 ±13)한 뒤 2×2×2 칸 → 1칸으로 줄인
  '축소형'(03-2A 4.4)을 쓴다. 줄기는 칸 8개 중 2개 이상 원목이면 원목(밑동에서 이어진 것만), 잎은 3개 이상이면 잎.
- 늪: 쌍둥이산·늪 본체(owner 12), 참나무 줄기·잎, swamp 바이옴, 잎에 붙은 덩굴(vine)까지
- 화산 가문비는 Editing/03-2B1_나무틀.json '화산'을 그대로 쓴다.
출력: Editing/03-2B2_나무틀.json
실행: python -I Source/03-2B2_나무틀.py"""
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
KINDS = {
    '엘프큰': dict(own=2, logs=('dark_oak_log', 'dark_oak_wood'), tlogs=('dark_oak_wood',), leaf='dark_oak_leaves', bio=['forest'], hq=(0.0, 0.25), vine=False, R=13),
    '늪': dict(own=12, logs=('oak_log', 'oak_wood'), tlogs=('oak_log', 'oak_wood'), leaf='oak_leaves', bio=['swamp'], hq=(0.0, 1.0), vine=True, R=8),
}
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
rng = np.random.default_rng(32222)
for kind, c in KINDS.items():
    sel = (own[tz, tx] == c['own']) & np.isin(LN[tlog], c['tlogs']) & (tleaf >= 0) & np.isin(BN[tbio], c['bio'])
    sel &= LN[np.maximum(tleaf, 0)] == c['leaf']
    idx = np.nonzero(sel)[0]
    lo, hi = np.quantile(th[idx], c['hq'])
    idx = idx[(th[idx] >= lo) & (th[idx] <= hi)]
    hq = np.quantile(th[idx], [0, 1/3, 2/3, 1.0])
    found = []; tried = 0
    for qi in range(3):
        cand = idx[(th[idx] >= hq[qi]) & (th[idx] <= hq[qi+1])]
        rng.shuffle(cand)
        got = 0
        for k in cand[:400]:
            tried += 1
            x, zc, y0 = int(tx[k]), int(tz[k]), int(ty[k])+1
            R = c['R']; NN = 2*R+1
            V = box(x-R, zc-R, y0, n=NN)
            nm = REG.names
            islog = np.array([n in c['logs'] for n in nm])
            isleaf = np.array(['leaves' in n for n in nm]); isvine = np.array([n == 'vine' for n in nm])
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
            if (F & ~leaves & ndi.binary_dilation(leaves, iterations=1)).sum() > 0.25*leaves.sum(): continue     # 이웃 나무 잎과 많이 붙은 것 버림
            nl = int(leaves.sum())
            if nl < 20: continue
            vines = np.zeros_like(L)
            if c['vine']:
                vm = isvine[V]; seed = ndi.binary_dilation(leaves | comp, iterations=1) & vm
                lv, _ = ndi.label(vm, structure=np.ones((3, 3, 3)))
                u = np.unique(lv[seed]); u = u[u > 0]
                vines = np.isin(lv, u)
                if vines[:, [0, -1], :].any() or vines[:, :, [0, -1]].any(): vines[:] = False
            blocks = []
            allm = comp | leaves | vines
            for (yy, zz, xx) in zip(*np.nonzero(allm)):
                key = REG.keys[int(V[yy, zz, xx])]
                if leaves[yy, zz, xx]: key = fix_leaf(key)
                blocks.append([int(xx-R), int(yy), int(zz-R), key])
            ext = np.nonzero(allm.any(0))
            rad = int(max(np.abs(ext[0]-R).max(), np.abs(ext[1]-R).max()))
            found.append(dict(위치=[x, y0, zc], 높이=int(np.nonzero(allm.any((1, 2)))[0].max()+1), 반지름=rad, 통나무=int(comp.sum()), 잎=nl, 덩굴=int(vines.sum()),
                              줄기종류=str(LN[tlog[k]]), 블록=blocks))
            got += 1
            if got >= 6: break
    found.sort(key=lambda t: t['높이'])
    OUT[kind] = found
    print(kind, '후보', len(idx), '높이범위', float(lo), float(hi), '시도', tried, '틀', len(found), [(t['높이'], t['반지름'], t['잎'], t['덩굴']) for t in found], flush=True)
# ---------------- 엘프 축소형: 엘프 큰 나무(높이 25–26)를 1/2로 줄인다(2×2×2 칸 → 1칸) ----------------
def shrink(t, f=2):
    bl = t['블록']; R = 13
    xs = np.array([b[0] for b in bl]); ys = np.array([b[1] for b in bl]); zs = np.array([b[2] for b in bl])
    base = [(b[0], b[2]) for b in bl if b[1] == 0 and ('_wood' in b[3] or '_log' in b[3])]
    cx = int(np.floor(np.mean([a for a, _ in base]))); cz = int(np.floor(np.mean([b_ for _, b_ in base])))
    cells = {}
    for (x, y, z, k) in bl:
        key = ((x-cx)//f, y//f, (z-cz)//f)
        cells.setdefault(key, []).append(k)
    out = []
    logc = {}
    for key, ks in cells.items():
        nlog = sum(1 for k in ks if ('_wood' in k or '_log' in k)); nleaf = sum(1 for k in ks if 'leaves' in k)
        if nlog >= (2 if f == 2 else 3): logc[key] = max(set(k for k in ks if ('_wood' in k or '_log' in k)), key=ks.count)
    # 줄기: 밑동(y=0)에서 이어진 것만
    import itertools
    keep = set(); front = [k for k in logc if k[1] == 0 and abs(k[0]) <= 1 and abs(k[2]) <= 1]
    keep.update(front)
    while front:
        nf = []
        for (a, b_, c_) in front:
            for d in itertools.product((-1, 0, 1), repeat=3):
                q = (a+d[0], b_+d[1], c_+d[2])
                if q in logc and q not in keep: keep.add(q); nf.append(q)
        front = nf
    if not any(k[1] == 0 for k in keep): return None
    for key in keep: out.append([key[0], key[1], key[2], logc[key]])
    for key, ks in cells.items():
        if key in keep: continue
        nleaf = sum(1 for k in ks if 'leaves' in k)
        if nleaf >= (3 if f == 2 else 9):
            lk = max(set(k for k in ks if 'leaves' in k), key=ks.count)
            if min(abs(key[0]-a)+abs(key[1]-b_)+abs(key[2]-c_) for (a, b_, c_) in keep) <= 5: out.append([key[0], key[1], key[2], lk])
    ext = [max(abs(b[0]), abs(b[2])) for b in out]
    return dict(위치=t['위치'], 원본높이=t['높이'], 높이=max(b[1] for b in out)+1, 반지름=int(max(ext)), 통나무=sum(1 for b in out if 'leaves' not in b[3]),
                잎=sum(1 for b in out if 'leaves' in b[3]), 덩굴=0, 줄기종류=f'dark_oak_wood(1/{f} 축소)', 블록=out)
big = OUT.pop('엘프큰')
sh = [s_ for s_ in (shrink(t, f) for f in (2, 3) for t in big) if s_ is not None and s_['잎'] >= 30]
sh.sort(key=lambda t: t['높이'])
OUT['엘프축소'] = sh
print('엘프축소', len(sh), [(t['높이'], t['반지름'], t['통나무'], t['잎']) for t in sh])
(ED/'03-2B2_나무틀.json').write_text(json.dumps(OUT, ensure_ascii=False), encoding='utf8')
