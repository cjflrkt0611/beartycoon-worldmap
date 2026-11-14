"""03-2B1 나무 틀 채취(월드 읽기만): 지역 본체의 실제 나무를 블록 단위로 복사해 틀로 저장한다.
- 황혼 활엽: 황혼 본체(owner 3), 참나무·짙은참나무 줄기 + 참나무 잎, 황혼 바이옴(maple·copper·amber·russet·olive)
- 바람 참나무: 바람 본체(owner 5), 참나무 줄기·잎, forest 바이옴
- 화산 가문비: 화산 본체(owner 1), 가문비 줄기·잎, pale_garden 바이옴
- 툰드라 가문비는 03-1B 틀(Editing/03-1B_가문비틀_8차.json 15틀)을 그대로 쓴다.
한 그루 분리: 밑동에서 이어진 통나무(26방향) 덩어리 + 상자 안 잎 중 가장 가까운 통나무가 그 덩어리인 잎(거리 6 이하).
밑동 땅 닿는 칸이 다른 줄기와 이어지거나 수관이 상자(±8) 끝에 닿으면 버린다. 잎은 persistent=true, waterlogged=false 로 바꾼다.
출력: Editing/03-2B1_나무틀.json
실행: python -I Source/03-2B1_나무틀.py"""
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
TW = ['maple', 'copper', 'amber', 'russet', 'olive']
KINDS = {
    '황혼': dict(own=3, logs=('oak_log', 'dark_oak_log'), leaf='oak_leaves', bio=TW),
    '바람': dict(own=5, logs=('oak_log',), leaf='oak_leaves', bio=['forest']),
    '화산': dict(own=1, logs=('spruce_log',), leaf='spruce_leaves', bio=['pale_garden']),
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
def box(x0, z0, y0, n=17, ny=44):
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
rng = np.random.default_rng(32022)
for kind, c in KINDS.items():
    sel = (own[tz, tx] == c['own']) & np.isin(LN[tlog], c['logs']) & (tleaf >= 0) & np.isin(BN[tbio], c['bio'])
    sel &= LN[np.maximum(tleaf, 0)] == c['leaf']
    idx = np.nonzero(sel)[0]
    # 크기(높이) 고르게: 높이 분위 5칸에서 섞어 뽑기
    hq = np.quantile(th[idx], [0, .2, .4, .6, .8, 1.0])
    found = []; tried = 0
    for qi in range(5):
        cand = idx[(th[idx] >= hq[qi]) & (th[idx] <= hq[qi+1])]
        rng.shuffle(cand)
        got = 0
        for k in cand[:120]:
            tried += 1
            x, zc, y0 = int(tx[k]), int(tz[k]), int(ty[k])+1
            V = box(x-8, zc-8, y0)
            nm = [REG.names[i] for i in range(len(REG.names))]
            islog = np.array([n in c['logs'] or n.replace('_wood', '_log') in c['logs'] for n in nm])
            isleaf = np.array(['leaves' in n for n in nm])
            L = islog[V]; F = isleaf[V]
            # 밑동 칸: 가운데 3×3 안 땅 닿는(y=0) 통나무
            base = np.zeros_like(L); base[0, 6:11, 6:11] = L[0, 6:11, 6:11]
            if not base.any(): continue
            lab, n = ndi.label(L, structure=np.ones((3, 3, 3)))
            ks = np.unique(lab[base]); ks = ks[ks > 0]
            if len(ks) != 1: continue
            comp = lab == ks[0]
            # 땅 닿는 통나무가 한 덩어리(다른 그루 줄기와 붙지 않음)
            g0 = ndi.label(L[0])[0]
            if len(np.unique(g0[comp[0]])) - (0 in np.unique(g0[comp[0]])) != 1: continue
            if (L[0] & ~comp[0]).any() and ndi.binary_dilation(comp[0], iterations=1)[L[0] & ~comp[0]].any(): continue
            if comp[:, [0, -1], :].any() or comp[:, :, [0, -1]].any() or comp[-1].any(): continue
            d, ind = ndi.distance_transform_edt(~L, return_indices=True)
            near_lab = lab[ind[0], ind[1], ind[2]]
            leaves = F & (near_lab == ks[0]) & (d <= 6)
            if leaves[:, [0, -1], :].any() or leaves[:, :, [0, -1]].any() or leaves[-1].any(): continue
            nl = int(leaves.sum())
            if nl < 20: continue
            blocks = []
            for (yy, zz, xx) in zip(*np.nonzero(comp | leaves)):
                key = REG.keys[int(V[yy, zz, xx])]
                if leaves[yy, zz, xx]: key = fix_leaf(key)
                blocks.append([int(xx-8), int(yy), int(zz-8), key])
            ext = np.nonzero((comp | leaves).any(0))
            rad = int(max(np.abs(ext[0]-8).max(), np.abs(ext[1]-8).max()))
            found.append(dict(위치=[x, y0, zc], 높이=int(np.nonzero((comp | leaves).any((1, 2)))[0].max()+1), 반지름=rad, 통나무=int(comp.sum()), 잎=nl,
                              줄기종류=LN[tlog[k]], 블록=blocks))
            got += 1
            if got >= 6: break
    found.sort(key=lambda t: t['높이'])
    OUT[kind] = found
    print(kind, '후보', len(idx), '시도', tried, '틀', len(found), [(t['높이'], t['반지름'], t['잎'], t['줄기종류']) for t in found], flush=True)
(ED/'03-2B1_나무틀.json').write_text(json.dumps(OUT, ensure_ascii=False), encoding='utf8')
