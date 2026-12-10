"""16-0 길정리 13번: 마을 밖에서 '잔디가 아닌 지면' 위 흙길을 둘레 자연 지면으로 바꾸는 계획(세계 읽기만).
대상: 다른 작업자 상자·로비 마을 안·로비 진입로 상자(2번 계획이 따로 다룸) 밖의 흙길 칸.
판정(좁은 해석): 모래·눈·진흙이 주재질이면 둘레 합쳐 ≥50%. 돌·자갈 등은 길 방향에 수직인 양쪽(반지름 4) 자연 윗면이 **둘 다** 잔디·숲흙이 아닌 것 ≥60%(한쪽이 물·인공뿐이면 다른 쪽 ≥75%).
바꾼 칸 무리(8이웃)가 돌·자갈 무리는 6칸↑, 눈·모래·진흙은 3칸↑일 때만.
바꿀 재질: 그 칸 둘레 자연 윗면에서 개수 비례로 뽑음(경계는 저절로 섞임). 둘레 열 절반↑에 눈 층이 있으면 눈 층 1도 얹음.
턱 반블록(mud_brick_slab): 이웃 흙길이 바뀌면 같은 재질 반블록으로(★), 그 밑 흙도 같은 재질로.
출력: 바뀐칸_흙길재질.npz, plan_흙길재질.json, 그림 Preview/16-0/길정리_13_*.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
import common as CM
rng = np.random.default_rng(1613)
A = np.load(HERE/'ana13.npz'); XYZ = A['xyz']; BOX = A['box']; NG = A['nongrass']
cand = (BOX == '밖') & NG
SOFT = {tuple(map(int, v)) for v in XYZ[cand & np.isin(A['dom'], [2, 3, 4])]}   # 모래·눈·진흙이 주재질인 칸은 둘레 합쳐 ≥50%면 바꿈(지시에 이름이 나온 재질)
tiles = sorted({(int(x)//128, int(z)//128) for x, _, z in XYZ[cand]})
print('후보 타일', len(tiles), '후보 칸(넓은 거름)', int(cand.sum()))
GRASSY = {'grass_block', 'podzol', 'coarse_dirt', 'dirt', 'rooted_dirt', 'moss_block', 'mycelium', 'farmland'}
STONY = {'stone', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'cobblestone', 'mossy_cobblestone', 'calcite', 'deepslate', 'blackstone', 'basalt', 'smooth_basalt', 'cobbled_deepslate'}
SLABOF = {'stone': 'stone_slab', 'andesite': 'andesite_slab', 'diorite': 'diorite_slab', 'granite': 'granite_slab', 'tuff': 'tuff_slab', 'gravel': 'andesite_slab',
          'cobblestone': 'cobblestone_slab', 'mossy_cobblestone': 'mossy_cobblestone_slab', 'calcite': 'diorite_slab', 'deepslate': 'cobbled_deepslate_slab',
          'cobbled_deepslate': 'cobbled_deepslate_slab', 'blackstone': 'blackstone_slab', 'basalt': 'blackstone_slab', 'smooth_basalt': 'blackstone_slab',
          'sand': 'sandstone_slab', 'sandstone': 'sandstone_slab', 'red_sand': 'red_sandstone_slab', 'red_sandstone': 'red_sandstone_slab',
          'mud': 'mud_brick_slab', 'packed_mud': 'mud_brick_slab', 'clay': 'mud_brick_slab'}
def lobby_or_entry(x, z):
    for b in (CM.ENTRY_W, CM.ENTRY_NE):
        if b[0] <= x <= b[2] and b[1] <= z <= b[3]: return True
    return False
LOB = None
allch = []; stats = collections.Counter(); bymat = collections.Counter(); clusters = []; slabs = collections.Counter(); figsites = []
VALL = []
for (tx, tz) in tiles:
    x0, z0, x1, z1 = tx*128-8, tz*128-8, tx*128+136, tz*128+136
    V, o = C.read(x0, z0, x1, z1); V0 = V.copy(); OX, OZ = o; SZ, SX = V.shape[1:]
    gy, top = C.surface(V); N = np.array(C.io.REG.names, dtype=object); topn = N[top]
    isdp = topn == 'dirt_path'; isslab = topn == 'mud_brick_slab'; path = isdp | isslab
    art = C.art_mask(V, gy); wet = C.water_mask(V, gy)
    up = np.take_along_axis(V, np.clip(gy+1, 0, 383)[None], 0)[0]; upn = N[up]
    natural = ~path & ~art & ~wet & (gy > 0)
    m = nd.gaussian_filter(path.astype(np.float32), 1.5); gz, gx = np.gradient(m)
    Jxx = nd.gaussian_filter(gx*gx, 3); Jzz = nd.gaussian_filter(gz*gz, 3); Jxz = nd.gaussian_filter(gx*gz, 3)
    th = 0.5*np.arctan2(2*Jxz, Jxx-Jzz); nx, nz = np.cos(th), np.sin(th)
    own = np.zeros((SZ, SX), bool); own[tz*128-OZ:tz*128+128-OZ, tx*128-OX:tx*128+128-OX] = True
    dz_, dx_ = np.mgrid[-4:5, -4:5]; disk = (dz_**2+dx_**2 <= 16) & ~((dz_ == 0) & (dx_ == 0))
    conv = np.zeros((SZ, SX), bool); mat = np.full((SZ, SX), None, object); snowtop = np.zeros((SZ, SX), bool)
    zs, xs = np.nonzero(isdp & own & (C.io.AIR == up) | (isdp & own & np.isin(upn, ['short_grass', 'snow'])))
    for z, x in zip(zs, xs):
        X, Z = x+OX, z+OZ
        if CM.box_of(X, Z) is not None or lobby_or_entry(X, Z): continue
        a, b, c, d = z-4, z+5, x-4, x+5
        if a < 0 or c < 0 or b > SZ or d > SX: continue
        nb = natural[a:b, c:d] & disk; nm_ = topn[a:b, c:d]; side = dx_*nx[z, x]+dz_*nz[z, x]
        sides = []
        for sg in (1, -1):
            sel = nb & (side*sg > 0.5); v = nm_[sel]
            sides.append((len(v), float(np.mean([n not in GRASSY for n in v])) if len(v) else None))
        (n1, f1), (n2, f2) = sides
        if (X, int(gy[z, x])-64, Z) in SOFT: ok = True
        elif n1 >= 3 and n2 >= 3: ok = f1 >= 0.6 and f2 >= 0.6
        elif n1 >= 3: ok = f1 >= 0.75
        elif n2 >= 3: ok = f2 >= 0.75
        else: ok = False
        if not ok: continue
        pool = nm_[nb]; pool = [p for p in pool if p not in ('grass_block',)] or list(pool)
        if not len(pool): continue
        conv[z, x] = True; mat[z, x] = pool[rng.integers(len(pool))]
        snowtop[z, x] = np.mean(upn[a:b, c:d][nb] == 'snow') >= 0.5
    # 무리 거름
    lab, n = nd.label(conv, structure=np.ones((3, 3)))
    for k, s in enumerate(nd.find_objects(lab), 1):
        mm = lab[s] == k; mats = collections.Counter(mat[s][mm]); stony = sum(v for kk, v in mats.items() if kk in STONY)/mm.sum()
        need = 6 if stony >= 0.5 else 3
        zz, xx = np.nonzero(mm)
        if mm.sum() < need: conv[s][mm] = False; stats['작은무리_뺌'] += int(mm.sum()); continue
        clusters.append(dict(가운데=[int(np.median(xx+s[1].start+OX)), int(np.median(zz+s[0].start+OZ))], 칸=int(mm.sum()), 재질=dict(mats.most_common(3))))
    # 적용(계획 배열 V)
    zs, xs = np.nonzero(conv)
    for z, x in zip(zs, xs):
        h = gy[z, x]; mt = mat[z, x]
        V[h, z, x] = C.ID('grass_block', snowy='false') if mt == 'grass_block' else C.ID(mt); bymat[mt] += 1
        if C.nm(V[h+1, z, x]) == 'short_grass': V[h+1, z, x] = C.io.AIR
        if snowtop[z, x] and V[h+1, z, x] == C.io.AIR: V[h+1, z, x] = C.ID('snow', layers='1')
    # 턱 반블록: 4이웃에 바뀐 칸이 있고 자기 자리도 상자 밖이면 지역 재질 반블록으로
    zs, xs = np.nonzero(isslab & own & nd.binary_dilation(conv, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])))
    for z, x in zip(zs, xs):
        X, Z = x+OX, z+OZ
        if CM.box_of(X, Z) is not None or lobby_or_entry(X, Z): continue
        a, b, c, d = max(0, z-3), z+4, max(0, x-3), x+4
        ms = [mm for mm in mat[a:b, c:d][conv[a:b, c:d]] if mm in SLABOF]
        if not ms: continue
        mt = collections.Counter(ms).most_common(1)[0][0]; h = gy[z, x]
        old = C.io.REG.props[V[h, z, x]]
        V[h, z, x] = C.ID(SLABOF[mt], type=old.get('type', 'bottom'), waterlogged='false'); V[h-1, z, x] = C.ID(mt); slabs[SLABOF[mt]] += 1
    nch = int((V != V0).sum())
    if nch:
        D = V != V0; y, z, x = np.nonzero(D)
        allch.append((x+OX, y-64, z+OZ, np.array([C.key(i) for i in V0[y, z, x]]), np.array([C.key(i) for i in V[y, z, x]])))
        VALL.append(((tx, tz), int(conv.sum())))
    stats['타일'] += 1
X = np.concatenate([a[0] for a in allch]); Y = np.concatenate([a[1] for a in allch]); Z = np.concatenate([a[2] for a in allch])
B = np.concatenate([a[3] for a in allch]); Af = np.concatenate([a[4] for a in allch])
np.savez_compressed(HERE/'바뀐칸_흙길재질.npz', x=X, y=Y, z=Z, before=B.astype(str), after=Af.astype(str), part=np.array('흙길재질'))
clusters.sort(key=lambda r: -r['칸'])
res = dict(바꾼흙길칸=sum(bymat.values()), 재질별=dict(bymat.most_common()), 턱반블록바꿈=dict(slabs), 바뀐블록=len(X), 무리수=len(clusters), 거름=dict(stats),
           리전=sorted({f'r.{a >> 9}.{b >> 9}.mca' for a, b in zip(X.tolist(), Z.tolist())}), 무리=clusters)
json.dump(res, open(HERE/'plan_흙길재질.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if k != '무리'}); print('큰 무리'); [print(' ', c) for c in clusters[:25]]
