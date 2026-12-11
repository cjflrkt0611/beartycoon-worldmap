"""16-0 길정리 추가(12/12 사용자 답): 마을 밖에 남은 흙길 가운데 큰 무리만 그 자리 지면과 구분되는 지역 재질 돌길로(세계 읽기만).
대상 ① 잔디 아닌 땅 위 흙길 무리(정본검토 g3 정의: 둘레 반지름 5 자연 윗면에서 잔디·숲흙 <50%) 중 큰 10곳(다른 작업자 상자·로비 상자 밖)
     ② 바람 고원 아래(바람 고원군 상자 안, Y<200) 흙길   ③ 사막 북서(x4068–4575, z2635–3031) 흙길
②③은 상자 경계 밖으로 이어지는 같은 흙길 6칸을 섞이며 바뀌게 함(곧은 경계 금지, B1).
뺌: 설치 상자 184개(±2), 엘프 폭포, 로비 마을 안, 다른 작업자 상자(①), 잔디 위 다른 흙길.
재질(점 무늬가 아니라 2–4칸 덩이로 섞음): 바람 아래 = 자갈·안산암·조약돌 / 사막 = 매끄러운 사암·깎은 사암·사암 / 돌 지대 = 조약돌·자갈·이끼 조약돌.
턱 반블록(진흙 벽돌·13번 돌 반블록)은 같은 계열 반블록으로, 그 밑 흙도 길 재질로.
실행: plan_흙길큰무리.py 큰무리10|바람아래|사막북서 → 바뀐칸_<부분>.npz, plan_흙길큰무리.json, 그림 Preview/16-0/길정리_큰무리_*.png"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
import common as CM
rng = np.random.default_rng(1612)
WS = C.WS
D = np.load(HERE/'판독2.npz'); OX, OZ = [int(v) for v in D['origin']]
gn = D['gnames']; G = D['G']; GB = D['GB']; W = D['W']
N = np.where(GB >= 0, gn[np.clip(GB, 0, None)], '')
dp = N == 'dirt_path'; wet = W > G
grass = np.isin(N, ('grass_block', 'podzol', 'mycelium'))
natural = ~dp & ~wet & np.isin(N, ('grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite',
                                    'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'sand', 'red_sand', 'sandstone', 'snow_block', 'powder_snow', 'mud', 'clay', 'packed_mud',
                                    'basalt', 'smooth_basalt', 'blackstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'white_terracotta', 'brown_terracotta',
                                    'yellow_terracotta', 'light_gray_terracotta', 'magma_block', 'sulfur'))
k = np.ones((11, 11)); yy, xx = np.mgrid[-5:6, -5:6]; k[(yy**2+xx**2) > 25] = 0
cg = nd.convolve(grass.astype(np.float32), k, mode='constant'); cn = nd.convolve(natural.astype(np.float32), k, mode='constant')
bad = dp & (np.where(cn > 0, cg/np.maximum(cn, 1), 1.0) < 0.5)
def boxmask(b, pad=0):
    m = np.zeros(G.shape, bool); x0, z0, x1, z1 = b; m[max(0, z0-pad-OZ):z1+pad+1-OZ, max(0, x0-pad-OX):x1+pad+1-OX] = True; return m
ZONES = np.zeros(G.shape, bool)
for nm_, a, b, c, d in CM.BOXES: ZONES |= boxmask((a, b, c, d))
ZONES |= boxmask(CM.LOBBY_BOX)
inst = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
INST = np.zeros(G.shape, bool)
for e in inst:
    x0, z0, x1, z1 = e['box'][:4]; INST |= boxmask((x0, z0, x1, z1), 2)
ELF = boxmask((1271, 2791, 1350, 2854), 3)
LOB = CM.lobby_inside(G, OX, OZ)
NOGO = INST | ELF | LOB
# ① 큰 무리 10곳
lab, n = nd.label(bad & ~ZONES & ~NOGO, np.ones((3, 3)))
sz = np.bincount(lab.ravel())[1:]; top10 = np.argsort(-sz)[:10]+1
S1 = np.isin(lab, top10)
c1 = []
for i in top10:
    zz, xx = np.nonzero(lab == i)
    win = (slice(zz.min()-5, zz.max()+6), slice(xx.min()-5, xx.max()+6))
    main = collections.Counter(N[win][natural[win]].tolist()).most_common(3)
    c1.append(dict(번호=int(i), 칸=int(sz[i-1]), 가운데=[int(np.median(xx))+OX, int(np.median(zz))+OZ], 둘레=main))
# ② 바람 아래, ③ 사막 북서
B2 = boxmask((4250, 1330, 5830, 2540)) & (G < 200); B3 = boxmask((4068, 2635, 4575, 3031))
S2 = dp & B2 & ~NOGO & bad; S3 = dp & B3 & ~NOGO   # ② 은 잔디 아닌 땅 위 칸만(12/12 정정: 잔디 위 흙길은 동선 표시라 그대로)
# 상자 경계 밖으로 이어지는 같은 흙길 6칸 섞이며 바뀜
def fade(S, inside):
    out = dp & ~inside & ~ZONES & ~NOGO & nd.binary_dilation(S, iterations=6)
    d = nd.distance_transform_cdt(~S, metric='chessboard').astype(np.float32)
    keep = out & (rng.random(G.shape) < np.clip(1-d/7, 0, 1))
    return keep
S3f = fade(S3, B3)
d2 = nd.distance_transform_cdt(~S2, metric='chessboard').astype(np.float32)
S2f = dp & ~S2 & ~NOGO & (G < 200) & (d2 <= 2) & (rng.random(G.shape) < np.clip(1-d2/3, 0, 1))   # ② 끝 2칸만 섞임(잔디 위 칸은 최소로)
GRP = np.zeros(G.shape, np.int8)   # 1 돌 지대, 2 바람, 3 사막
GRP[S1] = 1; GRP[S2 | S2f] = 2; GRP[S3 | S3f] = 3
# ① 무리 가운데 둘레가 모래 계열이면 사막 재질
for c in c1:
    if c['둘레'] and c['둘레'][0][0] in ('sand', 'sandstone', 'red_sand', 'terracotta'): GRP[lab == c['번호']] = 3
PAL = {1: (['cobblestone', 'gravel', 'mossy_cobblestone'], [0.5, 0.35, 0.15], ['cobblestone_slab', 'mossy_cobblestone_slab'], [0.8, 0.2]),
       2: (['gravel', 'andesite', 'cobblestone'], [0.5, 0.3, 0.2], ['andesite_slab', 'cobblestone_slab'], [0.6, 0.4]),
       3: (['smooth_sandstone', 'cut_sandstone', 'sandstone'], [0.55, 0.3, 0.15], ['smooth_sandstone_slab', 'cut_sandstone_slab'], [0.6, 0.4]),
       4: (['cobblestone', 'mossy_cobblestone'], [0.7, 0.3], ['cobblestone_slab', 'mossy_cobblestone_slab'], [0.7, 0.3]),     # 둘레가 자갈이면
       5: (['gravel', 'andesite'], [0.6, 0.4], ['andesite_slab'], [1.0])}                                                     # 둘레가 조약돌이면
for c in c1:
    if GRP[lab == c['번호']].max() == 1 and c['둘레']:
        if c['둘레'][0][0] == 'gravel': GRP[lab == c['번호']] = 4
        elif c['둘레'][0][0] in ('cobblestone', 'mossy_cobblestone'): GRP[lab == c['번호']] = 5
PART = sys.argv[1] if len(sys.argv) > 1 else '큰무리10'
KEEP = {'큰무리10': S1, '바람아래': S2 | S2f, '사막북서': S3 | S3f}[PART]
GRP[~KEEP] = 0
# ③ 사막 재질(12/12 정정): 마을길 m7_사막연하게 B안과 같은 규칙 — 엔드 돌 벽돌 바탕 + 매끄러운 사암·사암 굽은 무리
# (가장 작은 무리 15칸↑, 64칸 창마다 주재질 85%↑), 반블록은 엔드 돌 벽돌 반블록, 보조 자리는 매끄러운 사암 반블록
MAT3 = np.zeros(G.shape, np.int8)
DESERT_MATS = ['end_stone_bricks', 'smooth_sandstone', 'sandstone']; DESERT_SLABS = ['end_stone_brick_slab', 'smooth_sandstone_slab', 'smooth_sandstone_slab']
if PART == '사막북서':
    zz_, xx_ = np.nonzero(KEEP); za, zb, xa, xb = zz_.min()-2, zz_.max()+3, xx_.min()-2, xx_.max()+3
    COL = KEEP[za:zb, xa:xb]; SZ3, SX3 = COL.shape
    def nse(sig, seed):
        a_ = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ3, SX3)).astype(np.float32), sig); return a_/(a_.std()+1e-6)
    DT = nd.distance_transform_edt(COL)
    EDGEB = nd.gaussian_filter(0.7*np.exp(-(DT-1)/1.5)*(nse(6.0, 2333) > -0.3), 1.5)
    def clus(seed, frac, base):
        nz_ = nse(4.0, seed)+0.45*nse(1.3, seed+1); nz_ = (nz_-nz_[base].mean())/nz_[base].std()+EDGEB
        q = np.quantile(nz_[base], 1-frac); m_ = base & (nz_ > q); lb, nn = nd.label(m_)
        szs = np.array(nd.sum(m_, lb, range(1, nn+1))); ok = np.zeros(nn+1, bool); ok[1:] = szs >= 15
        return ok[lb]
    M3 = np.zeros(COL.shape, np.int8); A1 = clus(2301, 0.12, COL); M3[A1] = 1; A2 = clus(2311, 0.07, COL & ~A1) & ~A1; M3[A2] = 2
    for a in range(-32, SZ3, 32):
        for b in range(-32, SX3, 32):
            a0, b0 = max(0, a), max(0, b); r_ = COL[a0:a+64, b0:b+64]
            if r_.sum() < 30: continue
            while ((M3[a0:a+64, b0:b+64] == 0) & r_).sum()/r_.sum() < 0.85:
                lb, nn = nd.label((M3 > 0) & COL); ids = [i for i in np.unique(lb[a0:a+64, b0:b+64]) if i > 0]
                if not ids: break
                ids.sort(key=lambda i: (lb == i).sum()); M3[lb == ids[0]] = 0
    MAT3[za:zb, xa:xb] = M3
    lb, nn = nd.label((M3 > 0) & COL); szs = np.array(nd.sum((M3 > 0) & COL, lb, range(1, nn+1))) if nn else np.array([0])
    DESERT_INFO = dict(주재질비율=round(float(((M3 == 0) & COL).sum()/COL.sum()), 3), 보조무리수=int(nn), 가장작은무리=int(szs.min()) if nn else 0)
    print('사막 무리', DESERT_INFO)
NOISE = nd.gaussian_filter(rng.standard_normal(G.shape).astype(np.float32), 1.2); NOISE = (NOISE-NOISE.mean())/NOISE.std()
from scipy.stats import norm
U = norm.cdf(NOISE)                                    # 0..1, 2–4칸 덩이
def pick(names, ps, u):
    cp = np.cumsum(ps); return names[int(np.searchsorted(cp, u*cp[-1], side='right').clip(0, len(names)-1))]
SLABLIKE = ('mud_brick_slab', 'stone_slab', 'andesite_slab', 'tuff_slab', 'sandstone_slab', 'blackstone_slab', 'cobblestone_slab', 'red_sandstone_slab',
            'cobbled_deepslate_slab', 'mossy_cobblestone_slab', 'diorite_slab', 'granite_slab')
zs, xs = np.nonzero(GRP > 0)
tiles = sorted({((x+OX)//128, (z+OZ)//128) for z, x in zip(zs, xs)})
allch = []; stat = collections.Counter(); slabs = collections.Counter(); figV = {}
for (tx, tz) in tiles:
    x0, z0 = tx*128, tz*128
    V, o = C.read(x0-1, z0-1, x0+128, z0+128); V0 = V.copy(); SZ, SX = V.shape[1:]
    gy, top = C.surface(V); names = np.array(C.io.REG.names, dtype=object)
    sub = GRP[o[1]-OZ:o[1]-OZ+SZ, o[0]-OX:o[0]-OX+SX]; u = U[o[1]-OZ:o[1]-OZ+SZ, o[0]-OX:o[0]-OX+SX]
    own = np.zeros((SZ, SX), bool); own[z0-o[1]:z0-o[1]+128, x0-o[0]:x0-o[0]+128] = True
    conv = np.zeros((SZ, SX), np.int8)
    for z, x in zip(*np.nonzero((sub > 0) & own)):
        h = gy[z, x]
        if names[top[z, x]] != 'dirt_path': stat['윗면이 흙길 아님(지금 정본)'] += 1; continue
        up = names[V[h+1, z, x]]
        if up not in ('air', 'short_grass', 'snow'): stat['위가 막힘'] += 1; continue
        g = int(sub[z, x]); nmz, ps, _, _ = PAL[g]; mt = pick(nmz, ps, u[z, x])
        if PART == '사막북서': mt = DESERT_MATS[MAT3[z+o[1]-OZ, x+o[0]-OX]]
        V[h, z, x] = C.ID(mt)
        if up != 'air': V[h+1, z, x] = C.io.AIR
        conv[z, x] = g; stat[f'바꿈_{g}'] += 1
    # 턱 반블록: 4이웃에 바뀐 칸
    near = nd.grey_dilation(conv, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    for z, x in zip(*np.nonzero((near > 0) & own & ~NOGO[o[1]-OZ:o[1]-OZ+SZ, o[0]-OX:o[0]-OX+SX])):
        h = gy[z, x]; nmz = names[top[z, x]]
        if nmz not in SLABLIKE: continue
        g = int(near[z, x]); _, _, sn, sp = PAL[g]; nm_s = pick(sn, sp, u[z, x])
        if PART == '사막북서':
            zw, xw = z+o[1]-OZ, x+o[0]-OX; mm3 = MAT3[max(0, zw-1):zw+2, max(0, xw-1):xw+2]; kk = int(np.bincount(mm3.ravel(), minlength=3).argmax()) if KEEP[max(0, zw-1):zw+2, max(0, xw-1):xw+2].any() else 0
            nm_s = DESERT_SLABS[kk]
        props = C.io.REG.props[top[z, x]]
        V[h, z, x] = C.ID(nm_s, type=props.get('type', 'bottom'), waterlogged=props.get('waterlogged', 'false'))
        if names[V[h-1, z, x]] in ('dirt', 'dirt_path', 'grass_block', 'coarse_dirt'): V[h-1, z, x] = C.ID(DESERT_MATS[0] if PART == '사막북서' else pick(PAL[g][0], PAL[g][1], u[z, x]))
        slabs[nm_s] += 1
    D_ = V != V0
    if D_.any():
        y, z, x = np.nonzero(D_)
        allch.append((x+o[0], y-64, z+o[1], np.array([C.key(i) for i in V0[y, z, x]]), np.array([C.key(i) for i in V[y, z, x]])))
X = np.concatenate([a[0] for a in allch]); Y = np.concatenate([a[1] for a in allch]); Z = np.concatenate([a[2] for a in allch])
np.savez_compressed(HERE/f'바뀐칸_{PART}.npz', x=X, y=Y, z=Z, before=np.concatenate([a[3] for a in allch]).astype(str),
                    after=np.concatenate([a[4] for a in allch]).astype(str), part=np.array(PART))
res = dict(대상칸=dict(돌지대큰무리=int(S1.sum()), 바람아래=int(S2.sum()), 바람경계섞임=int(S2f.sum()), 사막북서=int(S3.sum()), 사막경계섞임=int(S3f.sum())),
           판정=dict(stat), 턱반블록=dict(slabs), 바뀐블록=len(X), 리전=sorted({f'r.{a >> 9}.{b >> 9}.mca' for a, b in zip(X.tolist(), Z.tolist())}),
           사막무리=(DESERT_INFO if PART == '사막북서' else None), 큰무리10=c1, 전체무리수=int(n), 전체칸=int((bad & ~ZONES & ~NOGO).sum()))
json.dump(res, open(HERE/f'plan_흙길큰무리_{PART}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k_: v for k_, v in res.items() if k_ != '큰무리10'}, ensure_ascii=False))
for c in c1: print(' ', c)
