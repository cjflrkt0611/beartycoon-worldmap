"""14-4 다듬기 검사(읽기만): 출발(정본) 리전과 결과 리전을 타일마다 비교.
 바뀐 열이 설계(D≠0 또는 나무 옮김) 안에만 있는지, 결과 땅 높이 = 설계 높이, 뜬 덩어리(면 이음, 바닥과 안 닿는 1000칸 미만), 밑이 빈 풀·꽃.
실행: python -I -X utf8 Source/14-4_단차검사.py before=<리전> after=<리전> [out=QA/14-4/검사.json]"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
B0, B1 = Path(ARG['before']), Path(ARG['after']); OUT = Path(ARG.get('out', WS/'QA/14-4/검사.json'))
s = np.load(WS/'Editing/14-4/설계.npz'); D = s['D'].astype(int); X0 = int(s['X0']); Z0 = int(s['Z0'])
h = np.load(WS/'Editing/14-4/높이.npz', allow_pickle=True); HG = h['H'].astype(int); TR = h['TRUNK']
dist, idx = nd.distance_transform_edt(~TR, return_indices=True); DT = np.where(dist <= 6, D[idx[0], idx[1]], D)
todo = (D != 0) | (DT != 0)
SOFT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
        'azure_bluet', 'allium', 'pink_petals', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'lily_of_the_valley', 'blue_orchid',
        'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'brown_mushroom', 'red_mushroom', 'open_eyeblossom', 'closed_eyeblossom', 'pale_moss_carpet', 'cactus_flower')
r = dict(인공바뀐칸=0, 인공예=[], 바뀐열=0, 설계밖바뀐열=0, 설계밖예=[], 높이어긋남=0, 높이어긋남예=[], 뜬덩어리=0, 뜬칸=0, 뜬예=[], 밑빈풀=0, 밑빈풀예=[])
TS = 192; S6 = nd.generate_binary_structure(3, 1)
for tz in range(0, D.shape[0], TS):
    for tx in range(0, D.shape[1], TS):
        sub = todo[tz:tz + TS, tx:tx + TS]
        x0, z0 = X0 + tx, Z0 + tz; x1, z1 = x0 + sub.shape[1] - 1, z0 + sub.shape[0] - 1
        A, (vx, vz) = L.read_box(x0, z0, x1, z1, base=B0); Bv, _ = L.read_box(x0, z0, x1, z1, base=B1)
        zz = slice(z0 - vz, z1 - vz + 1); xx = slice(x0 - vx, x1 - vx + 1)
        A = A[:, zz, xx]; Bv = Bv[:, zz, xx]
        ch = (A != Bv).any(0); r['바뀐열'] += int(ch.sum())
        Nn = [n.split('[')[0] for n in io.REG.names]
        okb = np.array([n in ('air', 'cave_air', 'water', 'stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt',
                              'deepslate', 'snow_block', 'moss_block', 'clay', 'sand', 'mud', 'dirt_path', 'packed_mud', 'cobblestone', 'mossy_cobblestone', 'powder_snow', 'ice', 'packed_ice',
                              'copper_ore', 'coal_ore', 'iron_ore', 'smooth_basalt', 'dripstone_block', 'cobbled_deepslate') or n in SOFT or n in ('vine', 'glow_lichen') or n.endswith(('_log', '_leaves', '_wood')) for n in Nn])
        ac = (A != Bv) & (~okb[A] | ~okb[Bv]); r['인공바뀐칸'] += int(ac.sum())
        if ac.any() and len(r['인공예']) < 5:
            y_, k_, j_ = np.argwhere(ac)[0]; r['인공예'].append((int(x0 + j_), int(y_ - 64), int(z0 + k_), Nn[A[y_, k_, j_]], Nn[Bv[y_, k_, j_]]))
        out = ch & ~sub
        if out.any():
            r['설계밖바뀐열'] += int(out.sum()); k, j = np.nonzero(out); r['설계밖예'] += [(int(x0 + j[0]), int(z0 + k[0]))][:max(0, 5 - len(r['설계밖예']))]
        if not sub.any(): continue
        N = [n.split('[')[0] for n in io.REG.names]
        nat = np.array([n in ('stone', 'dirt', 'grass_block', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'podzol', 'rooted_dirt', 'deepslate', 'snow_block',
                              'moss_block', 'clay', 'sand', 'mud', 'dirt_path', 'packed_mud', 'cobblestone', 'mossy_cobblestone', 'water', 'powder_snow', 'ice', 'packed_ice') for n in N])
        k, j = np.nonzero(sub)
        tgt = HG[tz + k, tx + j] + D[tz + k, tx + j] + 64
        got = 383 - np.argmax(nat[Bv[::-1, k, j]], axis=0)
        bad = got != tgt; r['높이어긋남'] += int(bad.sum())
        for i in np.nonzero(bad)[0][:max(0, 5 - len(r['높이어긋남예']))]: r['높이어긋남예'].append((int(x0 + j[i]), int(z0 + k[i]), int(tgt[i] - 64), int(got[i] - 64)))
        soft = np.array([n in SOFT for n in N]); air = np.array([n in ('air', 'cave_air') for n in N])
        sb = soft[Bv[1:]] & air[Bv[:-1]] & sub[None]
        r['밑빈풀'] += int(sb.sum())
        if sb.any():
            y, kk, jj = np.nonzero(sb); r['밑빈풀예'] += [(int(x0 + jj[0]), int(y[0] + 1 - 64), int(z0 + kk[0]))][:max(0, 5 - len(r['밑빈풀예']))]
        ylo = max(0, int(tgt.min()) - 12); yhi = min(384, int(tgt.max()) + 40)
        solid = ~air[Bv[ylo:yhi]] & ~np.isin(np.array(N, dtype=object)[Bv[ylo:yhi]], ['water'])
        lab, n = nd.label(solid, S6)
        if n:
            sz = nd.sum(solid, lab, range(1, n + 1))
            ground = set(np.unique(lab[0])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
            near = nd.binary_dilation(sub, iterations=2)
            for c in range(1, n + 1):
                if c in ground or sz[c - 1] >= 1000: continue
                w = np.argwhere(lab == c)
                if not near[w[:, 1], w[:, 2]].any(): continue
                r['뜬덩어리'] += 1; r['뜬칸'] += int(sz[c - 1])
                if len(r['뜬예']) < 8: r['뜬예'].append((int(x0 + w[0, 2]), int(w[0, 0] + ylo - 64), int(z0 + w[0, 1]), N[Bv[w[0, 0] + ylo, w[0, 1], w[0, 2]]], int(sz[c - 1])))
        print(tz, tx, {k_: v for k_, v in r.items() if not k_.endswith('예')}, flush=True)
json.dump(r, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(json.dumps(r, ensure_ascii=False))
