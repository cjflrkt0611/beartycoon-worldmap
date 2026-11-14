"""03-2A 진단(읽기만): 64×64 표본 급변, 직선·사각 경계, 전환 순서(7.4)·전환선 겹침, 랜드마크 320블록 시야, 보존·길 겹침.
입력: Editing/03-2A_판독.npz, 03-2A_측정.npz, 03-2A_나무.npz, 03-2A_나무분류.npz
출력: QA/03-2A_진단.json, Editing/03-2A_진단.npz(표본 격자·급변 칸·직선 흔적 칸·전환선)
"""
from pathlib import Path
import json, numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
d = np.load(ED/'03-2A_판독.npz'); g = d['g'].astype(np.int32); gid = d['gid']; cov = d['cov']; fl = d['fl']; bio = d['bio']; top = d['top'].astype(np.int32)
names = json.loads((ED/'03-2A_블록이름.json').read_text(encoding='utf8'))
bnames = json.loads((ED/'03-2A_바이옴이름.json').read_text(encoding='utf8'))
M = np.load(ED/'03-2A_측정.npz'); p = M['p'].astype(np.float32); zone = M['zone']; fcls = M['fcls']; vcov = M['vcov']; own = M['own']
T = np.load(ED/'03-2A_나무.npz'); TC = np.load(ED/'03-2A_나무분류.npz')
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
old = np.load(ED/'지도_ground.npy')
chg9 = np.zeros(g.shape, bool); chg9[:2048] = (g[:2048] != old[:2048])
aux = np.load(ED/'03-1A_설계9_보조.npz'); pres = np.load(ED/'03-1A_보존마스크3.npz')
core31 = np.zeros(g.shape, bool)
for k in ('range_zone', 'ne_shoulder', 'path', 'path_trail', 'path_s1', 'path_s2', 'ledges', 'lake', 'cave', 'cave_wall', 'icewall', 'ledge_face', 'ice'):
    core31[:2048] |= aux[k]
core31[:2048] |= pres['preserve']
core31 = ndi.binary_dilation(core31, iterations=3)
path = gid == names.index('dirt_path')
water = fl > g; land = ~water
out = {}
WSET = [1, 2, 3, 4, 6, 7, 8]
BIOS = {1: (['forest'], ['pale_garden']), 2: (['maple', 'copper', 'amber', 'russet', 'olive'], ['snowy_plains', 'snowy_taiga', 'frozen_peaks', 'frozen_river', 'snowy_slopes']),
        3: (['snowy_plains', 'snowy_taiga', 'frozen_peaks', 'snowy_slopes'], ['forest']), 4: (['plains'], ['forest']), 6: (['plains'], ['desert']),
        7: (['forest'], ['swamp']), 8: (['forest'], ['desert'])}
bn = np.array(bnames)
# ---------- 표본 64×64 ----------
B = 64
def grid_frac(mask_den, cls, k, w):
    """64칸 격자에서 분류 k 비율(%)과 분모"""
    H = 6000//B
    den = mask_den[:H*B, :H*B].reshape(H, B, H, B).sum((1, 3))
    num = (mask_den & (cls == k))[:H*B, :H*B].reshape(H, B, H, B).sum((1, 3))
    return num/np.maximum(den, 1)*100, den
jumps = {}; JMAP = np.zeros((6000//B, 6000//B), np.uint8)
for w in WSET + [5]:
    m = (wz == w) & land & (fcls > 0)
    fr = [grid_frac(m, fcls, k, w) for k in (1, 2, 3)]
    den = fr[0][1]; ok = den >= 400
    cnt = 0; tot = 0; worst = []
    for ax in (0, 1):
        for k in range(3):
            a = fr[k][0]
            if ax == 0: a1, a2, o1, o2 = a[:-1], a[1:], ok[:-1], ok[1:]
            else: a1, a2, o1, o2 = a[:, :-1], a[:, 1:], ok[:, :-1], ok[:, 1:]
            both = o1 & o2
            dif = np.abs(a1-a2)*both
            tot += int(both.sum())
            bad = dif > 15
            cnt += int(bad.sum())
            zz, xx = np.nonzero(bad)
            for z_, x_ in zip(zz, xx):
                JMAP[z_, x_] = max(JMAP[z_, x_], 1)
                if ax == 0: JMAP[z_+1, x_] = 1
                else: JMAP[z_, x_+1] = 1
                worst.append((float(dif[z_, x_]), int(x_*B+B//2), int(z_*B+B//2), k+1, ax))
    worst.sort(reverse=True)
    # 식생(나무) 표본: 128칸(64칸은 그루 수 부족) — 참고
    jumps[w] = dict(바닥_인접쌍=tot//3, 바닥_15pp초과=cnt, 비율=round(cnt/max(tot, 1)*100, 1), 최악5=[dict(차=round(a, 1), 중심=[b, c], 분류=k, 방향='남북' if ax == 0 else '동서') for a, b, c, k, ax in worst[:5]])
out['급변_64표본'] = jumps
# ---------- 직선·사각 경계 ----------
def runs_1d(b):
    """bool 2D, 축0 방향(같은 x 줄에서 z로 연속) 연속 길이 ≥ L 찾기"""
    res = []
    return res
straight = {}; SMAP = np.zeros(g.shape, bool)
L = 24
for w in WSET + [5, 11]:
    m = (wz == w) & (fcls > 0) & land
    c = np.where(m, fcls, 0).astype(np.int16)
    # x 방향 이웃 경계(세로선), z 방향 이웃 경계(가로선)
    ex = (c[:, :-1] != c[:, 1:]) & (c[:, :-1] > 0) & (c[:, 1:] > 0)
    ez = (c[:-1, :] != c[1:, :]) & (c[:-1, :] > 0) & (c[1:, :] > 0)
    lv = np.zeros_like(ex); lh = np.zeros_like(ez)
    # 세로선: 같은 x 경계가 z로 L 이상 연속
    st = ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0]
    lens = np.bincount(st.ravel()); longv = np.nonzero(lens >= L)[0]; longv = longv[longv > 0]
    sv = np.isin(st, longv)
    sh_ = ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0]
    lens2 = np.bincount(sh_.ravel()); longh = np.nonzero(lens2 >= L)[0]; longh = longh[longh > 0]
    shh = np.isin(sh_, longh)
    SMAP[:, :-1] |= sv; SMAP[:-1, :] |= shh
    # 청크선 정렬 지수: 경계가 x%16==15|0 사이에 놓인 비율
    xs = np.nonzero(ex)[1]; zs = np.nonzero(ez)[0]
    chunk = (np.mean((xs % 16) == 15) + np.mean((zs % 16) == 15))/2 if len(xs) and len(zs) else 0
    reg = (np.mean((xs % 512) == 511) + np.mean((zs % 512) == 511))/2 if len(xs) and len(zs) else 0
    straight[w] = dict(긴직선_세로=int(len(longv)), 긴직선_가로=int(len(longh)), 직선흔적칸=int(sv.sum()+shh.sum()),
                       청크선위_경계비율=round(float(chunk)*100, 2), 기대값=6.25, 리전선위_경계비율=round(float(reg)*100, 3))
# 바이옴 직선 경계(바이옴은 4칸 단위라 64칸 이상 직선만)
bsm = {}
for w in WSET + [5, 11]:
    m = wz == w
    b = np.where(m, bio.astype(np.int16), -1)
    ex = (b[:, :-1] != b[:, 1:]) & (b[:, :-1] >= 0) & (b[:, 1:] >= 0)
    ez = (b[:-1, :] != b[1:, :]) & (b[:-1, :] >= 0) & (b[1:, :] >= 0)
    st = ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0]; l1 = np.bincount(st.ravel())[1:]
    sh_ = ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0]; l2 = np.bincount(sh_.ravel())[1:]
    bsm[w] = dict(바이옴직선64이상=int((l1 >= 64).sum()+(l2 >= 64).sum()), 최장=int(max(l1.max() if len(l1) else 0, l2.max() if len(l2) else 0)))
out['직선경계_바닥'] = straight; out['직선경계_바이옴'] = bsm
# 리전 파일 경계 지형 단절: 512선 양쪽 지반 차 평균 vs 일반 선
rb = {}
for w in WSET + [5, 11]:
    m = (wz == w) & land
    dx = np.abs(np.diff(g, axis=1)).astype(np.float32); mm = m[:, :-1] & m[:, 1:]
    on = np.zeros_like(mm); on[:, 511::512] = True
    rb[w] = dict(리전선_평균단차=round(float(dx[mm & on].mean()) if (mm & on).any() else 0, 2), 일반_평균단차=round(float(dx[mm & ~on].mean()), 2))
out['리전경계_지형'] = rb
# 직선 벽(지형): 이웃 단차 ≥4 가 같은 선을 따라 16 이상
wall = {}; WMAP = np.zeros(g.shape, bool)
for w in WSET + [5, 11]:
    m = (wz == w) & land
    ex = (np.abs(np.diff(g, axis=1)) >= 4) & m[:, :-1] & m[:, 1:]
    ez = (np.abs(np.diff(g, axis=0)) >= 4) & m[:-1, :] & m[1:, :]
    st = ndi.label(ex, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))[0]; l1 = np.bincount(st.ravel()); k1 = np.nonzero(l1 >= 16)[0]; k1 = k1[k1 > 0]
    sh_ = ndi.label(ez, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))[0]; l2 = np.bincount(sh_.ravel()); k2 = np.nonzero(l2 >= 16)[0]; k2 = k2[k2 > 0]
    a = np.isin(st, k1); b_ = np.isin(sh_, k2)
    WMAP[:, :-1] |= a; WMAP[:-1, :] |= b_
    lab = ndi.label(ndi.binary_dilation(a[:, :] if False else np.pad(a, ((0, 0), (0, 1))) | np.pad(b_, ((0, 1), (0, 0))), iterations=2))[0]
    objs = ndi.find_objects(lab)
    items = []
    for i, s in enumerate(objs):
        n = int((lab[s] == i+1).sum())
        items.append((n, int((s[1].start+s[1].stop)//2), int((s[0].start+s[0].stop)//2)))
    items.sort(reverse=True)
    wall[w] = dict(직선벽_조각=int(len(k1)+len(k2)), 직선벽칸=int(a.sum()+b_.sum()), 큰것=[dict(칸=n, 중심=[x, z]) for n, x, z in items[:6]])
out['직선벽_지형'] = wall
# ---------- 7.4 순서 · 전환선 ----------
order = {}; LINES = np.zeros(g.shape, np.uint8)
tx, tz = T['x'], T['z']
for w in WSET:
    m = (wz == w) & land
    bins = np.linspace(0, 1, 21)
    pf = p[m]; fz = fcls[m]; hz = g[m]; bz = bn[bio[m]]
    A_b, B_b = BIOS[w]
    bidx = np.where(np.isin(bz, B_b), 1.0, np.where(np.isin(bz, A_b), 0.0, 0.5))
    fidx = np.where(fz == 3, 1.0, np.where(fz == 2, 0.5, np.where(fz == 1, 0.0, np.nan)))
    if w in (6, 8):
        vz = vcov[m]; vidx = np.where(vz == 3, 1.0, np.where(vz == 2, 0.5, np.where(vz == 1, 0.0, np.nan))); vp = pf
    else:
        tv = TC[f'w{w}']; sel = m[tz, tx] & (tv > 0)
        vidx = np.where(tv[sel] == 3, 1.0, np.where(tv[sel] == 2, 0.5, 0.0)); vp = p[tz[sel], tx[sel]]
    prof = {}
    for nm, val, pp in (('지형', hz.astype(float), pf), ('식생', vidx, vp), ('재질', fidx, pf), ('바이옴', bidx, pf)):
        cur = []
        for i in range(20):
            s = (pp >= bins[i]) & (pp < bins[i+1]) & ~np.isnan(val)
            cur.append(float(np.nanmean(val[s])) if s.sum() > 30 else np.nan)
        prof[nm] = cur
    def cross(c, frac):
        c = np.array(c); v = ~np.isnan(c)
        if v.sum() < 4: return None
        vi = np.nonzero(v)[0]
        a0 = np.nanmean(c[vi[:2]]); a1 = np.nanmean(c[vi[-2:]])
        if abs(a1-a0) < 1e-6: return None
        t = (c-a0)/(a1-a0)
        for i in range(20):
            if v[i] and t[i] >= frac: return round((bins[i]+bins[i+1])/2, 3)
        return None
    res = {nm: dict(시작15=cross(c, 0.15), 중앙50=cross(c, 0.5), 끝값=[None if np.isnan(c[0]) else round(c[0], 2), None if np.isnan(c[-1]) else round(c[-1], 2)]) for nm, c in prof.items()}
    # 순서 판정
    s = {k: v['시작15'] for k, v in res.items()}
    viol = []
    if s['식생'] is not None and s['재질'] is not None and s['재질'] < s['식생']: viol.append('재질이 식생보다 먼저 바뀜')
    if s['지형'] is not None and s['식생'] is not None and s['식생'] < s['지형']: viol.append('식생이 지형보다 먼저 바뀜')
    if res['바이옴']['중앙50'] is not None and res['식생']['중앙50'] is not None and abs(res['바이옴']['중앙50']-res['식생']['중앙50']) > 0.1: viol.append(f"바이옴 중앙({res['바이옴']['중앙50']})이 식생 중앙({res['식생']['중앙50']})과 0.1 넘게 어긋남")
    for k, tgt in (('식생', 0.15), ('재질', 0.30)):
        if s[k] is not None and abs(s[k]-tgt) > 0.15: viol.append(f'{k} 전환 시작 p={s[k]} (기준 약 {tgt})')
    # 전환선(2D): 4칸 격자 평활 후 0.5 등치선
    sub = (slice(None, None, 4), slice(None, None, 4))
    mm = m[sub]
    def field(idx_full):
        a = np.where(mm, idx_full[sub], np.nan)
        wgt = (~np.isnan(a)).astype(float); a0 = np.nan_to_num(a)
        num = ndi.gaussian_filter(a0, 6); den = ndi.gaussian_filter(wgt, 6)
        return np.where(den > 0.2, num/np.maximum(den, 1e-6), np.nan)
    ffull = np.full(g.shape, np.nan, np.float32); ffull[m] = fidx
    bfull = np.full(g.shape, np.nan, np.float32); bfull[m] = bidx
    vfull = np.full(g.shape, np.nan, np.float32)
    if w in (6, 8): vfull[m] = vidx
    else:
        tv = TC[f'w{w}']; sel = m[tz, tx] & (tv > 0)
        vfull[tz[sel], tx[sel]] = np.where(tv[sel] == 3, 1.0, np.where(tv[sel] == 2, 0.5, 0.0))
    def contour(f):
        a = f >= 0.5; v = ~np.isnan(f)
        e = np.zeros_like(a)
        e[:-1] |= (a[:-1] != a[1:]) & v[:-1] & v[1:]; e[:, :-1] |= (a[:, :-1] != a[:, 1:]) & v[:, :-1] & v[:, 1:]
        return e & mm
    cf, cb, cv = contour(field(ffull)), contour(field(bfull)), contour(field(vfull) if w in (6, 8) else ndi.gaussian_filter(np.nan_to_num(vfull[sub]), 1) * 0 + field(vfull))
    # 겹침: 두 선이 4칸 격자 2칸(=8블록) 안에서 나란히 이어진 길이
    def overlap(a, b):
        near = a & ndi.binary_dilation(b, iterations=2)
        lab, n = ndi.label(near, structure=np.ones((3, 3)))
        if n == 0: return 0, 0
        sz = np.bincount(lab.ravel())[1:]*4
        return int(sz.max()), int((sz >= 64).sum())
    ov = {'식생–재질': overlap(cv, cf), '식생–바이옴': overlap(cv, cb), '재질–바이옴': overlap(cf, cb)}
    big = {k: v for k, v in ov.items() if v[0] >= 64}
    if '식생–재질' in big: viol.append(f"식생·재질 전환선이 {big['식생–재질'][0]}블록 겹침")
    if '재질–바이옴' in big: viol.append(f"재질·바이옴 전환선이 {big['재질–바이옴'][0]}블록 겹침")
    LINES[::4, ::4][cf] |= 1; LINES[::4, ::4][cb] |= 2; LINES[::4, ::4][cv] |= 4
    order[w] = dict(단면=res, 겹침_최장블록_및_64이상개수={k: list(v) for k, v in ov.items()}, 위반=viol, 지형단면Y=[None if np.isnan(x) else round(x, 1) for x in prof['지형']])
out['전환순서'] = order
# ---------- 미지정 공간 ----------
unas = land & (own == 0) & (wz == 0)
lab, n = ndi.label(unas)
szs = np.bincount(lab.ravel())[1:]
out['미지정'] = dict(열=int(unas.sum()), 덩어리=int(n), 큰것=[dict(면적=int(szs[k]), 중심=[int(c[1]), int(c[0])]) for k, c in zip(np.argsort(-szs)[:10], ndi.center_of_mass(unas, lab, np.argsort(-szs)[:10]+1))])
# 섬(보정 owner 20–23) 제외 후
# ---------- 랜드마크 시야 ----------
def peak_in(mask):
    t = np.where(mask, top, -999); i = np.argmax(t); z_, x_ = divmod(int(i), 6000); return [x_, z_, int(t[z_, x_])]
box = np.zeros(g.shape, bool); box[546:653, 4333:4517] = True
LM = {'엘프 고목': peak_in(own == 2), '화산 정상': peak_in(own == 1), '황혼 최고(능선)': peak_in(own == 3), '툰드라 성채 탑': peak_in(box),
      '바람 중앙 고원': peak_in((own == 5) & (np.abs(np.arange(6000)[None, :]-5044) < 300) & (np.abs(np.arange(6000)[:, None]-1791) < 250)),
      '로비 고원': peak_in(own == 6), '사막 큰 피라미드': peak_in(own == 7), '쌍둥이산 서봉': [1749, 3775, 246], '설산 마루': [4827, 920, 238]}
ARR = {1: (['엘프 고목'], ['화산 정상']), 2: (['황혼 최고(능선)'], ['툰드라 성채 탑', '설산 마루']), 3: (['툰드라 성채 탑', '설산 마루'], ['바람 중앙 고원']),
       4: (['로비 고원'], ['엘프 고목']), 6: (['로비 고원'], ['사막 큰 피라미드']), 7: (['엘프 고목'], ['쌍둥이산 서봉']), 8: (['바람 중앙 고원'], ['사막 큰 피라미드'])}
def los(x0, z0, y0, x1, z1, y1):
    L_ = int(np.hypot(x1-x0, z1-z0))
    if L_ < 2: return True
    t = np.linspace(0, 1, max(L_//2, 2))[1:-1]
    xs = (x0+(x1-x0)*t).astype(int); zs = (z0+(z1-z0)*t).astype(int); ys = y0+(y1-y0)*t
    near = np.hypot(xs-x1, zs-z1) > 12
    return bool(((top[zs, xs] <= ys) | ~near).all())
vis = {}; VPTS = []
for w in WSET:
    m = (wz == w) & land & (p >= 0)
    res = {}
    for side, (lms, zsel) in (('A쪽 예고대 시작→B 랜드마크', (ARR[w][1], (p < 0.06))), ('B쪽 시작→A 랜드마크(역방향)', (ARR[w][0], (p > 0.94)))):
        cand = m & zsel
        zz, xx = np.nonzero(cand[::32, ::32]); zz *= 32; xx *= 32
        # 64칸 간격 표본
        keep = []; seen = set()
        for z_, x_ in zip(zz, xx):
            k = (z_//64, x_//64)
            if k in seen: continue
            seen.add(k); keep.append((x_, z_))
        ok = 0; within = 0; dists = []
        for x_, z_ in keep:
            best = None
            for nm in lms:
                lx, lz, ly = LM[nm]; dd = float(np.hypot(lx-x_, lz-z_))
                v = dd <= 320 and los(x_, z_, g[z_, x_]+2, lx, lz, ly)
                if best is None or dd < best[0]: best = (dd, v, nm)
            dists.append(best[0]); within += best[0] <= 320; ok += best[1]
            VPTS.append((w, x_, z_, int(best[1]), int(best[0] <= 320)))
        res[side] = dict(표본=len(keep), 랜드마크=lms, 거리320안=int(within), 보임=int(ok), 거리중앙값=round(float(np.median(dists)), 0) if dists else None, 최소거리=round(float(min(dists)), 0) if dists else None)
    vis[w] = res
out['랜드마크'] = LM; out['시야320'] = vis
# ---------- 보존·길 겹침 ----------
pv = {}
for w in WSET + [5, 9, 10, 11]:
    m = wz == w
    pv[w] = {'설산9차_지형변경열': int((m & chg9).sum()), '설산_핵심층·탐험(3칸 확장)': int((m & core31).sum()), '흙길': int((m & path).sum()), '육지': int((m & land).sum())}
out['보존겹침'] = pv
np.savez_compressed(ED/'03-2A_진단.npz', jmap=JMAP, smap=SMAP, wmap=WMAP, lines=LINES, chg9=chg9, core31=core31, vpts=np.array(VPTS, np.int32))
(QA/'03-2A_진단.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o)), encoding='utf8')
print(json.dumps({k: out[k] for k in ('급변_64표본', '직선경계_바닥', '직선경계_바이옴', '리전경계_지형')}, ensure_ascii=False)[:5000])
for w, v in order.items(): print('순서', w, {k: (vv['시작15'], vv['중앙50']) for k, vv in v['단면'].items()}, v['겹침_최장블록_및_64이상개수'], v['위반'])
print(json.dumps(out['시야320'], ensure_ascii=False)); print(out['랜드마크'])
print(json.dumps(out['직선벽_지형'], ensure_ascii=False)[:3000]); print(json.dumps(out['보존겹침'], ensure_ascii=False)); print(out['미지정'])
