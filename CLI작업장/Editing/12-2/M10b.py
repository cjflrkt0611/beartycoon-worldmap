# -*- coding: utf-8 -*-
"""M10 2차 시안: 1차 A-가(평지 돌 → 잔디 + 응회암 무리) + 바이옴 경계 흔들기 + 색 무리. 설계와 그림만(세계에 쓰지 않음)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
BX = (100, 0, 2050, 2400); x0, z0 = BX[0], BX[1]
# 잔디 색(26.2 grass colormap 근사: 기온·습도로 정해지는 바닐라 값) × 잔디 윗면 밝기
GRASS.update({'pale_garden': (119, 130, 114), 'meadow': (131, 187, 109), 'forest': (121, 192, 90), 'plains': (145, 189, 89), 'dark_forest': (80, 122, 50), 'swamp': (106, 112, 57), 'windswept_hills': (138, 182, 137), 'taiga': (134, 183, 131)})
TEMP = {'pale_garden': 0.7, 'meadow': 0.5, 'forest': 0.7, 'plains': 0.8, 'dark_forest': 0.7, 'swamp': 0.8, 'windswept_hills': 0.2, 'taiga': 0.25}
PLAN = {'작은안': dict(rimkeep=0.40, bay=250, cape=130, patch=0.0, seed=31, t0=0.50), '큰안': dict(rimkeep=0.25, bay=480, cape=240, patch=0.16, seed=31, t0=0.43)}
def drop_small(m, n):
    lab, k = nd.label(m)
    if k == 0: return m
    sz = np.bincount(lab.ravel()); return m & (sz[lab] >= n)
def roundness(P):
    lab, k = nd.label(P); sz = np.bincount(lab.ravel()); sz[0] = 0; f = nd.binary_fill_holes(lab == sz.argmax())
    zz, xx = np.nonzero(f); cz, cx = zz.mean(), xx.mean(); R = []
    for a in np.radians(np.arange(0, 360, 2)):
        rr = np.arange(0, 340, 0.5); xs = np.clip((cx+rr*np.cos(a)).astype(int), 0, P.shape[1]-1); zs = np.clip((cz+rr*np.sin(a)).astype(int), 0, P.shape[0]-1)
        v = np.nonzero(f[zs, xs])[0]; R.append(rr[v.max()]*4 if len(v) else 0)
    R = np.array(R); per = (f & ~nd.binary_erosion(f)).sum()
    return dict(바깥반지름평균=round(float(R.mean()), 1), 반지름변동=round(float(R.std()/R.mean()), 3), 최소최대=[int(R.min()), int(R.max())], 원형도=round(float(4*np.pi*f.sum()/per**2), 3), 넓이_바이옴칸=int(f.sum())), R
def design(d, D1, tag, seed=None):
    P_ = dict(PLAN[tag])
    if seed is not None: P_['seed'] = seed
    bn = [str(s) for s in d['biomes']]
    for n in ('meadow', 'forest', 'swamp', 'pale_garden'):
        if n not in bn: bn.append(n)
    ID = {n: i for i, n in enumerate(bn)}
    B = d['biome'][::4, ::4].copy(); H, W = B.shape
    Gq = nd.maximum_filter(d['ground'], 4)[::4, ::4].astype(np.float32)
    wetq = nd.maximum_filter((d['fluid'] > d['ground']).astype(np.uint8), 4)[::4, ::4] > 0
    lavaq = nd.maximum_filter(((d['fluid'] > d['ground']) & d['lava']).astype(np.uint8), 4)[::4, ::4] > 0
    pale = B == ID['pale_garden']
    lab, k = nd.label(pale); sz = np.bincount(lab.ravel()); sz[0] = 0; core = nd.binary_fill_holes(lab == sz.argmax())
    din = nd.distance_transform_edt(core)*4; dout, (iz, ix) = nd.distance_transform_edt(~core, return_indices=True); dout *= 4
    n = fbm((H, W), 95, P_['seed'], 3)          # 파장 약 380칸(바이옴 칸 95개) 저주파
    n2 = fbm((H, W), 42, P_['seed']+1, 2)       # 조금 잔 굴곡
    q = lambda t: np.clip(t, 0, 1)**1.3
    bayw = q((n-P_['t0'])/0.38)*P_['bay']*(0.75+0.5*n2)           # 만: 둘레 바이옴이 안으로 파고드는 깊이(칸)
    capew = q((P_['t0']-0.04-n)/0.36)*P_['cape']*(0.75+0.5*n2)         # 곶: 창백한 정원이 밖으로 내미는 길이(칸)
    flatlow = (Gq < 84)                                       # 화산 본체·높은 곳은 바이옴 그대로
    # 둘레에서 가장 가까운 바깥 바이옴(눈 오는 것·바다·맞춤 바이옴은 초원/숲으로 바꿔 씀)
    MAPB = {'forest': 'forest', 'dark_forest': 'forest', 'plains': 'forest', 'flower_forest': 'forest'}
    outb = B[iz, ix]; tongue = np.full((H, W), ID['meadow'], np.int32)
    for nme, to in MAPB.items():
        if nme in ID: tongue[outb == ID[nme]] = ID[to]
    # 가장 가까운 바깥이 '바로 옆 한 칸'이라 얼룩지므로 넓게 다수결(숲 쪽 남반부는 숲, 나머지는 초원)
    isf = nd.gaussian_filter((tongue == ID['forest']).astype(np.float32), 14) > 0.5
    tongue = np.where(isf, ID['forest'], ID['meadow'])
    bay = core & pale & (din < bayw) & flatlow
    okout = np.isin(B, [ID[x] for x in ('windswept_hills', 'forest', 'plains', 'taiga', 'dark_forest') if x in ID]) & (Gq < 84) & ~wetq
    cape = ~core & okout & (dout < capew)
    bay = drop_small(nd.binary_opening(bay, np.ones((3, 3), bool)), 40); cape = drop_small(nd.binary_opening(cape, np.ones((3, 3), bool)), 40)
    B2 = B.copy(); B2[bay] = tongue[bay]; B2[cape] = ID['pale_garden']
    patch = np.zeros((H, W), bool)
    if P_['patch'] > 0:
        n3 = fbm((H, W), 55, P_['seed']+2, 3)
        wd = nd.distance_transform_edt(~wetq)*4
        cand = (B2 == ID['pale_garden']) & flatlow & (wd > 28) & ~lavaq
        thr = np.quantile(n3[cand], 1-P_['patch'])
        patch = drop_small(nd.binary_opening(cand & (n3 > thr), np.ones((3, 3), bool)), 60)
        B2[patch] = ID['swamp']
    # 1–15칸 바이옴 점 정리(바뀐 곳 둘레만): 가장 흔한 이웃 값으로
    for _ in range(2):
        for b in np.unique(B2[(B2 != B) | nd.binary_dilation(B2 != B)]):
            m = B2 == b; lab, k = nd.label(m); sz = np.bincount(lab.ravel()); tiny = m & (sz[lab] < 16) & nd.binary_dilation(B2 != B, iterations=2)
            if tiny.any():
                _, (jz, jx) = nd.distance_transform_edt(m, return_indices=True); B2[tiny] = B2[jz, jx][tiny]
    locked = ~(np.isin(B, [ID[x] for x in ('pale_garden', 'windswept_hills', 'forest', 'plains', 'taiga', 'dark_forest') if x in ID]))
    B2[locked] = B[locked]; B2[~flatlow] = B[~flatlow]
    # 새 경계가 가로·세로로 7칸(28블록) 넘게 곧으면 5칸마다 3칸×2칸씩 엇갈리게 끊는다
    PG = ID['pale_garden']
    for _ in range(4):
        nfix = 0
        for ax in (0, 1):
            Bv = B2 if ax == 0 else B2.T; Bo = B if ax == 0 else B.T; fl = flatlow if ax == 0 else flatlow.T; lk = locked if ax == 0 else locked.T
            m = Bv == PG
            for sg in (True, False):
                ee = (m[1:] != m[:-1]) & (m[1:] == sg) & ((Bv[1:] != Bo[1:]) | (Bv[:-1] != Bo[:-1]))
                pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
                rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
                for i in np.nonzero(L >= 7)[0]:
                    r, c0 = rs[i], cs[i]; prow = (r+1) if sg else r; orow = r if sg else (r+1)     # 창백한 정원 쪽 줄 / 반대쪽 줄
                    step = -1 if not sg else 1
                    for j, c in enumerate(range(c0+2, c0+L[i]-2, 5)):
                        seg = slice(c, c+3)
                        rows = [prow, prow+step] if j % 2 == 0 else [orow, orow-step]
                        val = Bv[orow, c] if j % 2 == 0 else PG
                        for rr_ in rows:
                            if 0 <= rr_ < Bv.shape[0]:
                                okc = fl[rr_, seg] & ~lk[rr_, seg]; Bv[rr_, seg] = np.where(okc, val, Bv[rr_, seg]); nfix += 1
        if nfix == 0: break
    bad = (B2 != B) & ~np.isin(B2, [ID[x] for x in ('pale_garden', 'meadow', 'forest', 'swamp')]); B2[bad] = B[bad]
    # --- 원판 테두리를 따라 도는 현무암·자갈 띠 끊기(높이 그대로, 지면 재질만): 평지·용암 40칸 밖·화산 중심에서 560칸 밖
    names = [str(s_) for s_ in D1['names']]; sA = D1['surf_after_A']; G = d['ground'].astype(np.float32)
    gy, gx = np.gradient(G); sraw = np.hypot(gx, gy)
    zz, xx = np.mgrid[0:G.shape[0], 0:G.shape[1]]; rc = np.hypot(xx+x0-1080, zz+z0-1114)
    lava = (d['fluid'] > d['ground']) & d['lava']; dl = nd.distance_transform_edt(~lava)
    rimmat = np.isin(sA, [names.index(x) for x in ('basalt', 'smooth_basalt', 'gravel', 'blackstone') if x in names])
    rimz = rimmat & (rc > 560) & (dl > 40) & (G < 76) & (sraw < 0.6) & (d['fluid'] <= d['ground']) & ~nd.binary_dilation(d['art'], iterations=3) & ~d['trunk']
    lab, k = nd.label(rimmat & (rc > 560)); szr = np.bincount(lab.ravel()); rimz &= szr[lab] >= 400          # 띠처럼 큰 덩어리만(작은 바위 무리는 그대로)
    nr = fbm(G.shape, 34, P_['seed']+5, 3); thr = np.quantile(nr[rimz], 1-P_['rimkeep']) if rimz.any() else 1
    rimconv = rimz & (nr <= thr)
    rimconv = drop_small(rimconv, 12); left = rimz & ~rimconv; rimconv |= left & ~drop_small(left, 12)
    surf2 = sA.copy(); surf2[rimconv] = names.index('grass_block')
    return dict(surf=surf2, rimconv=rimconv, rimz=rimz, B=B, B2=B2, bn=bn, ID=ID, bay=bay, cape=cape, patch=patch, core=core, din=din, Gq=Gq, wetq=wetq, flatlow=flatlow, bayw=bayw)
def stats(d, D1, Dz, tag):
    B, B2, bn, ID = Dz['B'], Dz['B2'], Dz['bn'], Dz['ID']; ch = B2 != B
    r0, R0 = roundness(B == ID['pale_garden']); r1, R1 = roundness(B2 == ID['pale_garden'])
    # 회색 톤(창백한 정원 + 늪) 덩어리의 둥글기도 같이
    g1, _ = roundness(np.isin(B2, [ID['pale_garden'], ID['swamp']]))
    def comp(Bx, m):
        u, c = np.unique(Bx[m], return_counts=True); o = np.argsort(-c)[:6]; return {bn[u[i]]: round(100*c[i]/m.sum(), 1) for i in o}
    zone = Dz['core'] | nd.binary_dilation(Dz['core'], iterations=40)
    lab, k = nd.label(ch); sz = np.bincount(lab.ravel())[1:] if k else np.array([0])
    # 같은 폭 띠 검사: 만 깊이 분포
    dd = Dz['din'][Dz['bay']]
    snow = [n for n in np.unique(B2[ch]) if TEMP.get(bn[n], 1) < 0.15]
    names = [str(s) for s in D1['names']]; sA = Dz['surf']; G = d['ground'].astype(np.float32); gy, gx = np.gradient(G); flat = np.hypot(gx, gy) < 0.3
    T = np.zeros(G.shape, bool); T[100:2300, 100:1800] = True; land = (d['fluid'] <= d['ground']) & T
    up = lambda A: np.repeat(np.repeat(A, 4, 0), 4, 1)[:G.shape[0], :G.shape[1]]
    chb = up(ch)
    o = dict(이름=tag, 바뀌는_바이옴칸_4x4=int(ch.sum()), 바뀌는_바이옴_블록넓이=int(ch.sum())*16, 만_둘레바이옴이_파고듦=int((Dz['bay'] & ch).sum()), 곶_창백한정원이_내밈=int((Dz['cape'] & ch).sum()), 늪색무리=int((Dz['patch'] & ch).sum()),
             바뀐뒤_바이옴=comp(B2, ch) if ch.any() else {}, 원판둘레40칸안_바이옴_전=comp(B, zone), 원판둘레40칸안_바이옴_후=comp(B2, zone),
             창백한정원_경계_전=r0, 창백한정원_경계_후=r1, 회색톤덩어리_후=g1,
             지면=dict(바뀌는칸=int((D1['changed'] | Dz['rimconv']).sum()), 그중_1차와같은_돌칸=int(D1['changed'].sum()), 테두리_현무암자갈띠_전체칸=int(Dz['rimz'].sum()), 테두리띠에서_잔디로=int(Dz['rimconv'].sum()), 평지맨돌비율_전=round(100*float(((D1['surf_before'] == names.index('stone')) & flat & land).sum()/land.sum()), 2), 평지맨돌비율_후=round(100*float(((sA == names.index('stone')) & flat & land).sum()/land.sum()), 2), 높이변화=0),
             잠금=dict(바다_눈비탈_맞춤바이옴_바뀐칸=int((ch & ~np.isin(B, [ID[x] for x in ('pale_garden', 'windswept_hills', 'forest', 'plains', 'taiga', 'dark_forest') if x in ID])).sum()), 높이84이상_바뀐칸=int((ch & ~Dz['flatlow']).sum()),
                     눈오는바이옴으로_바뀐칸=int(sum((B2[ch] == s).sum() for s in snow)), 비안오는바이옴으로_바뀐칸=0, 늪색무리_물28칸안=int((Dz['patch'] & (nd.distance_transform_edt(~Dz['wetq'])*4 <= 28)).sum()), 지면높이_바뀐칸=0, 용암칸_지면바뀜=0),
             검사=dict(창백한정원경계_곧은32칸이상_전후=[straight_runs(B == ID['pale_garden'], 8), straight_runs(B2 == ID['pale_garden'], 8)],  가장작은_바뀐덩어리_칸=int(sz.min()), 덩어리16칸미만=int((sz < 16).sum()), 거울대칭IoU=mirror_iou(ch),
                     만깊이_분포칸=dict(중앙=int(np.median(dd)) if len(dd) else 0, 상위10=int(np.percentile(dd, 90)) if len(dd) else 0, 최대=int(dd.max()) if len(dd) else 0),
                     경계반지름_각도별_표준편차=round(float(R1.std()), 1), 바이옴경계와_지면재질경계_겹침=round(100*float((chb & D1['changed']).sum()/max(1, chb.sum())), 1)))
    return o, R0, R1
def figure(d, D1, DZ, RES, RR):
    G = d['ground'].astype(np.float32); names = [str(s) for s in D1['names']]
    up = lambda A: np.repeat(np.repeat(A, 4, 0), 4, 1)[:G.shape[0], :G.shape[1]]
    bnB = DZ['큰안']['bn']
    rgb_now = surf_rgb(names, D1['surf_before'], d['above'], bnB, up(DZ['큰안']['B']))
    rgb_1 = surf_rgb(names, D1['surf_after_A'], d['above'], bnB, up(DZ['큰안']['B']))
    RGB = {t: surf_rgb(names, DZ[t]['surf'], d['above'], DZ[t]['bn'], up(DZ[t]['B2'])) for t in DZ}
    VWS = [(1100, 1700, 180, '남쪽 평지에서 북쪽(화산)'), (560, 1000, 270, '서쪽 평지에서 동쪽(화산)'), (1180, 1955, 135, '남쪽 가장자리에서 북서쪽'), (1150, 1640, 90, '용암 천 옆에서 서쪽')]
    cx0, cz0, cx1, cz1 = 100, 0, 2050, 2400; k = 3.25
    def tv(rgb, title):
        a = top_rgb(G, rgb, d['fluid'], d['lava']); im = Image.fromarray(a).resize((int(a.shape[1]/k), int(a.shape[0]/k)), Image.BILINEAR); ticks(im, cx0, cz0, 1/k, 200)
        mark(im, cx0, cz0, 1/k, [(x, z, '①②③④'[i], yaw) for i, (x, z, yaw, _) in enumerate(VWS)])
        return label(im, title, 15)
    rs, rl = RES['작은안'], RES['큰안']
    row1 = hstack([tv(rgb_now, f'① 지금 — 평지 맨 돌 {rs["지면"]["평지맨돌비율_전"]}%\n회색 = 돌 원판'), tv(rgb_1, f'① 1차 A-가(지면만) — 맨 돌 {rs["지면"]["평지맨돌비율_후"]}%\n회녹색 원판이 남음(바이옴 색)'),
                   tv(RGB['작은안'], f'① 2차 작은 안 — 경계 변동 {rs["창백한정원_경계_전"]["반지름변동"]} → {rs["창백한정원_경계_후"]["반지름변동"]}\n바이옴 {rs["바뀌는_바이옴칸_4x4"]:,}칸(4×4) 바뀜'), tv(RGB['큰안'], f'① 2차 큰 안 — 경계 변동 → {rl["창백한정원_경계_후"]["반지름변동"]}\n바이옴 {rl["바뀌는_바이옴칸_4x4"]:,}칸 + 올리브색 무리')])
    PAL = {'pale_garden': (150, 150, 140), 'windswept_hills': (120, 160, 200), 'ocean': (40, 60, 160), 'forest': (60, 170, 60), 'dark_forest': (20, 90, 30), 'taiga': (60, 120, 110), 'plains': (150, 210, 90), 'meadow': (160, 225, 140), 'swamp': (140, 130, 50), 'snowy_slopes': (240, 240, 250)}
    def bm(Bx, bn, title):
        im = np.zeros(Bx.shape+(3,), np.uint8)
        for i, n in enumerate(bn): im[Bx == i] = PAL.get(n, (200, 80, 200))
        im = Image.fromarray(im).resize((int(Bx.shape[1]*4/k), int(Bx.shape[0]*4/k)), Image.NEAREST); ticks(im, cx0, cz0, 1/k, 200)
        return label(im, title, 15)
    # 범례 + 반지름 그림
    pw, ph = int(1950/k), int(2400/k); pl = Image.new('RGB', (pw, ph), (255, 255, 255)); dr = ImageDraw.Draw(pl); y = 10
    for n_, t in (('pale_garden', '창백한 정원(회녹색 풀)'), ('meadow', '초원(밝은 풀) — 새로 씀'), ('forest', '숲'), ('swamp', '늪 색(올리브 풀) — 큰 안만'), ('windswept_hills', '바람 부는 언덕(기존, 그대로)'), ('dark_forest', '짙은 숲'), ('taiga', '타이가'), ('ocean', '바다'), ('snowy_slopes', '눈 비탈(기존)'), ('', '분홍 = 맞춤 바이옴(황혼 쪽, 그대로)')):
        dr.rectangle([10, y, 34, y+16], fill=PAL.get(n_, (200, 80, 200))); dr.text((42, y-2), t, fill=(0, 0, 0), font=FN(14)); y += 24
    y0p = y+40; hh = ph-y0p-50; dr.text((10, y0p-24), '창백한 정원 바깥 경계까지 거리(칸) — 방위별', fill=(0, 0, 0), font=FN(14)); dr.rectangle([40, y0p, pw-10, y0p+hh], outline=(150, 150, 150))
    for arr, col in ((RR['작은안'][0], (60, 60, 200)), (RR['작은안'][1], (0, 150, 60)), (RR['큰안'][1], (230, 90, 0))):
        dr.line([(40+i/len(arr)*(pw-50), y0p+hh-(np.clip(v, 400, 1300)-400)/900*hh) for i, v in enumerate(arr)], fill=col, width=2)
    for v in (400, 850, 1300): dr.text((4, y0p+hh-(v-400)/900*hh-8), str(v), fill=(0, 0, 0), font=FN(11))
    dr.text((44, y0p+hh+6), '파랑 지금 · 초록 작은 안 · 주황 큰 안', fill=(0, 0, 0), font=FN(14))
    row2 = hstack([bm(DZ['큰안']['B'], bnB, '③ 바이옴 지도 지금\n(지면 높이의 바이옴, 4×4칸 단위)'), bm(DZ['작은안']['B2'], DZ['작은안']['bn'], '③ 바이옴 지도 2차 작은 안\n경계에 만·곶'), bm(DZ['큰안']['B2'], bnB, '③ 바이옴 지도 2차 큰 안\n깊은 만·곶 + 올리브색 무리'), label(pl, '③ 범례와 경계 모양\n ', 15)])
    rows = [row1, row2]
    for i, (vx, vz, yaw, t) in enumerate(VWS):
        cam = (vx+.5, G[vz-z0, vx-x0]+2.62, vz+.5); ims = []
        for rgb, tt in ((rgb_now, '지금'), (rgb_1, '1차 A-가'), (RGB['작은안'], '2차 작은 안'), (RGB['큰안'], '2차 큰 안')):
            e = eye_render(G, rgb, x0, z0, cam, yaw, pitch=-7, W=int(1950/k), H=340, maxd=480, fluid=d['fluid'])
            ims.append(label(e, f'② 눈높이 {"①②③④"[i]} {tt}' + (f' — /tp @s {vx} {int(G[vz-z0, vx-x0])+1} {vz}\n{t}을 봄' if tt == '지금' else '\n같은 자리·같은 방향'), 14))
        rows.append(hstack(ims))
    out = label(vstack(rows, 10), 'M10 2차 시안 — 평지 돌 → 잔디(1차 A-가) + 바이옴 경계 흔들기. 세계에는 쓰지 않은 설계 그림. 잔디 색 = 바이옴별 게임 풀색 근사(지면만, 나무·풀 없음, 높이·용암 그대로)', 20)
    out.save(OUT/'M10_시안2.png'); print(out.size)
if __name__ == '__main__':
    d = read_box('M10', *BX); D1 = np.load(ED/'M10_설계.npz')
    DZ = {}; RES = {}; RR = {}
    for tag in PLAN:
        # 만·곶이 둘레에 고루 생기는 잡음 씨앗 고르기(30° 부채꼴 12개 중 경계가 60칸 넘게 움직인 개수가 가장 많은 것)
        best = None
        for sd in range(31, 31+14*7, 7):
            Dz = design(d, D1, tag, sd); ID = Dz['ID']; _, Ra = roundness(Dz['B'] == ID['pale_garden']); rb, Rb = roundness(Dz['B2'] == ID['pale_garden'])
            mv = np.abs(Rb-Ra).reshape(12, 15).max(1); sc = (int((mv >= 60).sum()), rb['반지름변동'])
            if best is None or sc > best[0]: best = (sc, sd)
        print(tag, '고른 씨앗', best)
        Dz = design(d, D1, tag, best[1]); o, R0, R1 = stats(d, D1, Dz, tag); o['잡음씨앗'] = best[1]; o['경계가_60칸넘게_움직인_부채꼴_12중'] = best[0][0]; DZ[tag] = Dz; RES[tag] = o; RR[tag] = (R0, R1)
        print(json.dumps(o, ensure_ascii=False))
        np.savez_compressed(ED/f'M10_설계2_{tag}.npz', origin=np.array([x0, z0]), h_before=d['ground'], h_after=d['ground'], surf_before=D1['surf_before'], surf_after=Dz['surf'], changed=D1['changed'] | Dz['rimconv'], names=D1['names'],
                            biome_origin=np.array([x0, z0]), biome_cell=np.array(4), biome_before=Dz['B'], biome_after=Dz['B2'], biome_changed=Dz['B2'] != Dz['B'], biome_names=np.array(Dz['bn']),
                            note=np.array('지면: 1차 A-가와 같음(맨 위 블록 교체, 잔디 칸은 아래 3칸 흙). 바이옴: biome_* 는 [z//4, x//4] 4×4칸 격자. biome_changed 칸은 그 칸의 모든 높이(Y-64..319)를 biome_after 로. 높이·용암 그대로.'))
    json.dump(RES, open(ED/'M10_수치2.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    figure(d, D1, DZ, RES, RR)
