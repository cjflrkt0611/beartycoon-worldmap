"""16-0 길정리 2번: 로비 진입로 흙길을 진입 경사로 가운데를 따라 내려오게 다시 놓는 계획(세계 읽기만).
서쪽 주 진입로: 경사로 가운데선을 따라 위(망루 단 서쪽 끝)→아래(들 길과 합침), 남동 어깨 갈래는 잇는 길로 붙여 남김.
북동 보조 진입로: 망루 단 북쪽 끝 → 경사로 가운데 → 착지 → 옛 길과 합침. 옛 서쪽 비탈 대각선 흙길은 둘레 지면으로 되돌림.
출력: 바뀐칸_진입로_<서|북동>.npz, plan_진입로.json, 그림 Preview/16-0/길정리_2_*.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
rng = np.random.default_rng(1602)
SITES = {
    '서': dict(box=(2380, 3250, 2630, 3405),
              lines=[[(2404, 3312), (2424, 3310), (2442, 3304), (2458, 3297), (2474, 3294), (2492, 3294), (2511, 3296), (2530, 3299), (2549, 3304), (2567, 3307)],
                     [(2526, 3299), (2536, 3308), (2546, 3318)]],
              revert=(2412, 3292, 2541, 3327),
              eyes=[((2562, 3306), 180, '경사로 위(망루 단 서쪽 끝)에서 서쪽 아래를 봄'), ((2438, 3300), 0, '경사로 아래 들머리에서 동쪽 위를 봄')],
              view=(2400, 3260, 2615, 3395)),
    '북동': dict(box=(3515, 2735, 3705, 2875),
               lines=[[(3566, 2852), (3589, 2850), (3591, 2838), (3592, 2826), (3596, 2813), (3600, 2801), (3603, 2790), (3610, 2781), (3624, 2773), (3637, 2767), (3648, 2763)]],
               revert=(3537, 2758, 3644, 2849),
               eyes=[((3590, 2846), 270, '망루 단 북쪽 끝에서 북쪽 경사로 아래를 봄'), ((3612, 2778), 100, '착지에서 남쪽 경사로 위를 봄')],
               view=(3520, 2740, 3700, 2870)),
}
def smooth_noise(n, sig, amp):
    return nd.gaussian_filter1d(rng.standard_normal(n), sig, mode='nearest')*amp/max(1e-6, nd.gaussian_filter1d(rng.standard_normal(4000), sig).std())
def sample_line(pts, step=0.25):
    P = []; S = []; s0 = 0.0
    for (a, b) in zip(pts[:-1], pts[1:]):
        a = np.array(a, float); b = np.array(b, float); L_ = np.linalg.norm(b-a); n = max(2, int(L_/step))
        t = np.linspace(0, 1, n, endpoint=False); P.append(a+(b-a)*t[:, None]); S.append(s0+L_*t); s0 += L_
    P.append(np.array([pts[-1]], float)); S.append(np.array([s0])); P = np.concatenate(P); S = np.concatenate(S)
    # 가볍게 굽이: 법선 방향 ±1칸 부드러운 흔들림(B1)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    off = smooth_noise(len(P), 60, 0.9); off[:20] *= np.linspace(0, 1, 20); off[-20:] *= np.linspace(1, 0, 20)
    return P+nrm*off[:, None], S
summary = {}
for name, st in SITES.items():
    x0, z0, x1, z1 = st['box']
    V, o = C.read(x0, z0, x1, z1); V0 = V.copy(); OX, OZ = o; SZ, SX = V.shape[1:]
    gy, top = C.surface(V); N = C.io.REG.names
    topn = np.array(N, dtype=object)[top]
    isslab = topn == 'mud_brick_slab'; isdp = topn == 'dirt_path'
    below = np.take_along_axis(V, np.clip(gy-1, 0, 383)[None], 0)[0]
    H = np.where(isslab, gy-1, gy)                                   # 밟는 바닥 블록 y 번호
    baseN = np.where(isslab, np.array(N, dtype=object)[below], topn)
    art = C.art_mask(V, gy); trunk = nd.binary_dilation(C.trunk_mask(V, gy), iterations=1); wet = C.water_mask(V, gy)
    oldpath = isdp | isslab
    # 새 길 칸
    zz, xx = np.mgrid[0:SZ, 0:SX]; cells = np.stack([xx.ravel()+OX+0.5, zz.ravel()+OZ+0.5], 1)
    NEW = np.zeros((SZ, SX), bool)
    for li, pts in enumerate(st['lines']):
        P, S_ = sample_line(pts); hw = np.clip(2.05+smooth_noise(len(P), 40, 0.45), 1.5, 2.6)
        if li > 0: hw = np.clip(hw-0.3, 1.4, 2.2)
        tr_ = cKDTree(P); dist, idx = tr_.query(cells, distance_upper_bound=4)
        ok = np.isfinite(dist); m = np.zeros(len(cells), bool); m[ok] = dist[ok] <= hw[idx[ok]]
        NEW |= m.reshape(SZ, SX)
    soil = np.array([n in C.SOIL for n in baseN.ravel()]).reshape(SZ, SX)
    NEWok = NEW & soil & ~art & ~trunk & ~wet & (gy > 0)
    skipped = dict(돌_자갈_등=int((NEW & ~soil).sum()), 인공=int((NEW & art).sum()), 밑동=int((NEW & trunk).sum()), 물=int((NEW & wet).sum()))
    # 되돌릴 옛 길
    rx0, rz0, rx1, rz1 = st['revert']; RB = np.zeros((SZ, SX), bool); RB[rz0-OZ:rz1-OZ, rx0-OX:rx1-OX] = True
    REV = oldpath & RB & ~NEWok
    A_ = C.io.AIR; DP = C.ID('dirt_path'); DIRT = C.ID('dirt'); GR = C.ID('grass_block', snowy='false')
    SLAB = C.ID('mud_brick_slab', type='bottom', waterlogged='false')
    T = C.tabs()
    def clear_above(z, x, h):
        for y in range(h+1, min(h+4, 383)):
            b = V[y, z, x]
            if C.nm(b) == 'mud_brick_slab' or (T['pl'][b] and b != A_ and C.nm(b) not in ('cave_air', 'void_air')): V[y, z, x] = A_
            else: break
    # 되돌림: 둘레(반지름 3, 길·인공·물 뺌) 자연 윗면에서 고름. 잔디 비율 ≥0.4면 잔디 + 풀 덮개
    natural_top = ~oldpath & ~art & ~wet & (gy > 0)
    upk = np.take_along_axis(V, np.clip(gy+1, 0, 383)[None], 0)[0]
    rz_, rx_ = np.nonzero(REV); nrev = dict()
    for z, x in zip(rz_, rx_):
        a, b, c, d = max(0, z-3), min(SZ, z+4), max(0, x-3), min(SX, x+4)
        nb = natural_top[a:b, c:d]; names = topn[a:b, c:d][nb]
        h = H[z, x]
        if len(names) == 0 or np.mean(names == 'grass_block') >= 0.4:
            V[h, z, x] = GR; clear_above(z, x, h)
            g_up = upk[a:b, c:d][nb & (topn[a:b, c:d] == 'grass_block')]
            pl = [u for u in g_up if C.nm(u) in ('short_grass', 'fern', 'dandelion', 'poppy', 'cornflower', 'azure_bluet', 'oxeye_daisy')]
            if len(g_up) and rng.random() < len(pl)/len(g_up): V[h+1, z, x] = pl[rng.integers(len(pl))]
            nrev['잔디'] = nrev.get('잔디', 0)+1
        else:
            ch = names[rng.integers(len(names))]; V[h, z, x] = C.ID(ch) if ch != 'grass_block' else GR; clear_above(z, x, h)
            nrev[ch] = nrev.get(ch, 0)+1
    # 새 길 놓기 + 1단 턱 반블록
    nz_, nx_ = np.nonzero(NEWok)
    for z, x in zip(nz_, nx_):
        h = H[z, x]; clear_above(z, x, h); V[h, z, x] = DP
    nslab = 0; steps2 = 0
    for z, x in zip(nz_, nx_):
        h = H[z, x]; hi = False
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = z+dz, x+dx
            if 0 <= z2 < SZ and 0 <= x2 < SX and NEWok[z2, x2]:
                if H[z2, x2] == h+1: hi = True
                if H[z2, x2] >= h+2: steps2 += 1
        if hi and V[h+2, z, x] == A_:
            V[h+1, z, x] = SLAB; V[h, z, x] = DIRT; nslab += 1
    n = C.save_changes(V0, V, o, HERE/f'바뀐칸_진입로_{name}.npz', f'진입로_{name}')
    summary[name] = dict(새길칸=int(NEWok.sum()), 새길_못놓은칸=skipped, 턱반블록=nslab, 새길_2단이상이웃쌍=steps2,
                         되돌린옛길칸=int(REV.sum()), 되돌림재질=nrev, 남긴옛길칸=int((oldpath & ~RB).sum()), 바뀐블록=n,
                         리전=sorted({f'r.{(x)>>9}.{(z)>>9}.mca' for x in (x0, x1) for z in (z0, z1)}))
    print(name, summary[name])
    vx0, vz0, vx1, vz1 = st['view']
    figs = [C.top_pair(V0, V, o, vx0, vz0, vx1, vz1, 3 if name == '서' else 3.2, f'2번 로비 {name}쪽 진입로: 위에서 본 전/후(주황=흙길, 등고선 1칸)',
                       mark=[(e[0][0], e[0][1], f'눈{i+1}') for i, e in enumerate(st['eyes'])])]
    for i, ((ex, ez), yaw, t) in enumerate(st['eyes']):
        figs.append(C.eye_pair(V0, V, o, ex, ez, yaw, f'눈{i+1} ({ex},{ez}) {t}', far=170, pitch=-0.05))
    C.stack(figs, C.PREV/f'길정리_2_진입로_{name}.png')
json.dump(summary, open(HERE/'plan_진입로.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
