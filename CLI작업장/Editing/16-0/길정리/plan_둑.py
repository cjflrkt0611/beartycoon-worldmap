"""16-0 길정리 16번: 길 때문에 둘레보다 높게 남은 좁은 둑·언덕을 낮춰 지형을 따르게 하는 계획(세계 읽기만).
방법: 땅 높이 H의 회색 열림(원판 반지름 r) = 'r보다 좁게 솟은 것을 걷어 낸 바닥'. 길 칸 중 H−바닥 ≥1 인 칸을 씨앗으로,
씨앗 둘레에서 1 → 가장자리 0 으로 줄어드는 무게 × (H−바닥) 만큼 낮춤(깎기만, 쌓지 않음). 가장자리에 부드러운 흔들림(B1).
지킴: 물·인공(±3), 원목 밑동(±2) 둘레는 무게 0. 길은 이웃 길 칸과 1단 이하가 되게 다시 맞추고 1단마다 턱 반블록.
출력: 바뀐칸_둑_<곳>.npz, plan_둑.json, 그림 Preview/16-0/길정리_16_<곳>.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
rng = np.random.default_rng(1616)
SITES = [  # 이름, 상자, 반지름, 권장(★)
    ('황혼_분지길', (2850, 1580, 2930, 1655), 7, True),
    ('늪북_곧은길', (1870, 4080, 1945, 4265), 14, True),
    ('동북_작은둑', (3840, 1395, 3900, 1455), 6, True),
    ('강가_넓은둔덕', (2555, 1900, 2655, 2005), 20, False),
    ('쌍둥이북_언덕길', (1805, 3415, 1880, 3495), 12, False),
]
def disk(r):
    a = np.arange(-r, r+1); return (a[:, None]**2+a[None, :]**2) <= r*r
def fnoise(shape, sig, amp):
    n = nd.gaussian_filter(rng.standard_normal(shape), sig); return n/(n.std()+1e-9)*amp
res = {}
for name, (x0, z0, x1, z1), r, star in SITES:
    V, o = C.read(x0, z0, x1, z1); V0 = V.copy(); OX, OZ = o; SZ, SX = V.shape[1:]
    gy, top = C.surface(V); N = np.array(C.io.REG.names, dtype=object); topn = N[top]
    isslab = topn == 'mud_brick_slab'; road = (topn == 'dirt_path') | isslab
    H = np.where(isslab, gy-1, gy).astype(np.int32)
    art = C.art_mask(V, gy); wet = C.water_mask(V, gy); trunk = C.trunk_mask(V, gy)
    inside = np.zeros((SZ, SX), bool); inside[z0-OZ:z1-OZ, x0-OX:x1-OX] = True
    Hf = H.astype(np.float32)
    base = nd.grey_opening(Hf, footprint=disk(r)); base = np.minimum(Hf, nd.gaussian_filter(base, 2.0))
    ex = Hf-base
    seeds = road & inside & (ex >= 1.0)
    d = nd.distance_transform_edt(~seeds)
    w = np.clip(1-(d-2)/(r+2), 0, 1)
    PLAIN = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'dirt_path', 'mud_brick_slab', 'stone', 'andesite', 'diorite', 'granite',
             'tuff', 'gravel', 'sand', 'mud', 'clay', 'moss_block', 'snow_block', 'cobblestone', 'mossy_cobblestone'}
    feat = ~np.isin(topn, list(PLAIN)) & (gy > 0)          # 운석 바위(흑암·심층암) 같은 지형지물은 지킴
    prot = nd.binary_dilation(art | wet | feat, iterations=3) | nd.binary_dilation(trunk, iterations=2)
    dp = nd.distance_transform_edt(~prot); w *= np.clip((dp-1)/4, 0, 1)
    w *= inside
    cut = np.clip(np.floor(w*ex+fnoise((SZ, SX), 3, 0.35)+0.5), 0, None); cut = np.minimum(cut, np.floor(ex)); cut[w <= 0.02] = 0
    NH = (H-cut).astype(np.int32)
    # 길: 이웃 길 칸과 2단 이상 나면 덜 깎아 맞춤(원래 높이를 넘지 않음)
    for _ in range(40):
        mx = NH.copy()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(np.where(road, NH, -999), dz, 0), dx, 1); mx = np.maximum(mx, sh-1)
        nn = np.where(road, np.minimum(mx, H), NH)
        if (nn == NH).all(): break
        NH = nn
    cut = H-NH
    A_ = C.io.AIR; T = C.tabs(); DP = C.ID('dirt_path'); DIRT = C.ID('dirt'); SLAB = C.ID('mud_brick_slab', type='bottom', waterlogged='false')
    # 13번(잔디 아닌 지면 흙길 → 둘레 재질)과 같은 열이면 그 재질로 놓음(13번 쓰기는 이 열에서 전 블록이 달라 건너뜀)
    M13 = {}; S13 = {}
    if (HERE/'바뀐칸_흙길재질.npz').exists():
        Q = np.load(HERE/'바뀐칸_흙길재질.npz')
        for qx, qz, qb, qa in zip(Q['x'], Q['z'], Q['before'], Q['after']):
            if x0-2 <= qx < x1+2 and z0-2 <= qz < z1+2:
                if qb.startswith('minecraft:dirt_path'): M13[(int(qx), int(qz))] = C.kid(qa)
                elif qb.startswith('minecraft:mud_brick_slab'): S13[(int(qx), int(qz))] = qa.split('[')[0]
                elif qb.startswith('minecraft:dirt') and (int(qx), int(qz)) not in M13: M13[(int(qx), int(qz))] = C.kid(qa)
    def road_top(z, x): return M13.get((x+OX, z+OZ), DP)
    def slab_of(z, x):
        k = S13.get((x+OX, z+OZ)); m = M13.get((x+OX, z+OZ))
        if k is None and m is not None: k = C.SLABOF.get(C.nm(m))
        return C.ID(k, type='bottom', waterlogged='false') if k else SLAB
    def under_slab(z, x): return M13.get((x+OX, z+OZ), DIRT)
    zs, xs = np.nonzero(cut > 0)
    for z, x in zip(zs, xs):
        h0, h1 = H[z, x], NH[z, x]; g = gy[z, x]
        topid = road_top(z, x) if road[z, x] else top[z, x]
        plant = V[g+1, z, x] if (T['pl'][V[g+1, z, x]] and V[g+1, z, x] != A_ and C.nm(V[g+1, z, x]) in ('short_grass', 'fern', 'dandelion', 'poppy', 'cornflower', 'azure_bluet', 'oxeye_daisy', 'snow')) else None
        for y in range(h1+1, min(g+4, 383)):
            b = V[y, z, x]
            if y <= g or (T['pl'][b] and C.nm(b) not in ('cave_air', 'void_air')) or C.nm(b) == 'mud_brick_slab': V[y, z, x] = A_
            else: break
        V[h1, z, x] = topid
        if plant is not None and not road[z, x] and V[h1+1, z, x] == A_: V[h1+1, z, x] = plant
    # 턱 반블록 다시: 바뀐 칸 둘레 길 칸
    zone = nd.binary_dilation(cut > 0, iterations=2) & road
    nslab = 0; step2 = 0
    for z, x in zip(*np.nonzero(zone)):
        h = NH[z, x]; hi = False
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = z+dz, x+dx
            if 0 <= z2 < SZ and 0 <= x2 < SX and road[z2, x2]:
                if NH[z2, x2] == h+1: hi = True
                if NH[z2, x2] >= h+2: step2 += 1
        if hi and V[h+2, z, x] == A_: V[h+1, z, x] = slab_of(z, x); V[h, z, x] = under_slab(z, x); nslab += 1
        else:
            if C.nm(V[h+1, z, x]).endswith('_slab'): V[h+1, z, x] = A_
            V[h, z, x] = road_top(z, x)
    # 드러난 옆면: 이웃과 높이차가 원래보다 커진 곳(2↑)
    def jump(Hh):
        j = np.zeros_like(Hh)
        for dz, dx in ((1, 0), (0, 1)):
            j = np.maximum(j, np.abs(Hh-np.roll(np.roll(Hh, dz, 0), dx, 1)))
        return j
    newcliff = int(((jump(NH) >= 2) & (jump(NH) > jump(H)) & inside).sum())
    n = C.save_changes(V0, V, o, HERE/f'바뀐칸_둑_{name}.npz', f'둑_{name}')
    sz, sx = np.nonzero(seeds); cz, cx = np.nonzero(cut > 0)
    res[name] = dict(재질13열=len(M13), 지킨지형지물열=int(feat[inside].sum()), 권장=star, 상자=[x0, z0, x1, z1], 열림반지름=r, 씨앗길칸=int(seeds.sum()), 낮춘열=int((cut > 0).sum()), 최대낮춤=int(cut.max()),
                     평균낮춤=round(float(cut[cut > 0].mean()), 2) if (cut > 0).any() else 0, 길칸낮춤=int(((cut > 0) & road).sum()),
                     턱반블록=nslab, 길_2단이상이웃쌍=step2, 새로생긴2단턱=newcliff, 바뀐블록=n,
                     가운데=[int(np.median(sx))+OX, int(np.median(sz))+OZ] if len(sx) else None)
    print(name, res[name])
    if (cut > 0).any():
        cxw, czw = res[name]['가운데']
        # 옆에서 보기: 씨앗 주축에 수직으로 30칸 떨어져서
        P = np.stack([sx, sz], 1).astype(float); c = P.mean(0); _, _, vt = np.linalg.svd(P-c, full_matrices=False); ax = vt[0]; nr = np.array([-ax[1], ax[0]])
        figs = [C.top_pair(V0, V, o, x0, z0, x1, z1, 4 if (x1-x0) < 90 else 3, f'16번 {name}: 위에서 본 전/후(주황=흙길, 등고선 1칸)  {"★권장" if star else "선택(□)"}')]
        for sg in (1, -1):
            ex_, ez_ = c+OX+np.array([OX, OZ])*0+nr*sg*28
            ex_ = float(c[0]+OX+nr[0]*sg*28); ez_ = float(c[1]+OZ+nr[1]*sg*28)
            ex_ = min(max(ex_, x0+2), x1-3); ez_ = min(max(ez_, z0+2), z1-3)
            yaw = float(np.degrees(np.arctan2(-nr[1]*sg, -nr[0]*sg)))
            figs.append(C.eye_pair(V0, V, o, ex_, ez_, yaw, f'옆에서 ({ex_:.0f},{ez_:.0f}) 방향 {yaw:.0f}°(0=동,90=남)', far=90, fov=80, W=640, Hs=300))
            res[name].setdefault('눈', []).append([round(ex_), round(ez_), round(yaw)])
        C.stack(figs, C.PREV/f'길정리_16_{name}.png')
json.dump(res, open(HERE/'plan_둑.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
