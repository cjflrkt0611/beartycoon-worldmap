"""재검토7(읽기만): 틈 셋을 6판(구역9)·7판(구역10)으로 얹어 위에서 본 높이 그림·가로 단면·벽 띠 수치·방 지붕·입구 낙하·무너진 돌을 잰다.
python -I -X utf8 m1_틈재기.py → m1.json, 위_틈{1,2,3}.png, 단면_틈{1,2,3}.png"""
import sys, json, math, collections
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; TT = HERE.parent.parent
sys.path.insert(0, str(TT))
import t_공통 as TC
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
NONSOL = {'air', 'cave_air', 'water', 'lava', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dandelion', 'poppy', 'azure_bluet', 'red_tulip',
          'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'wildflowers', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony', 'short_dry_grass',
          'tall_dry_grass', 'dead_bush', 'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'open_eyeblossom', 'closed_eyeblossom', 'allium', 'lily_of_the_valley', 'blue_orchid',
          'lantern', 'brown_mushroom', 'red_mushroom', 'torchflower', 'cactus_flower', 'sweet_berry_bush', 'pale_hanging_moss'}
RUB = {'cobblestone', 'mossy_cobblestone', 'andesite', 'gravel'}
nm = lambda s: s.split('[')[0].split(':')[-1]
VERS = [('6', '9'), ('7', '10')]
AFs = {v: TC.After(v, z) for v, z in VERS}
PLs = {v: json.load(open(TT / f'자리_{v}.json', encoding='utf8')) for v, _ in VERS}
TPs = {v: json.load(open(TT / f'plan_흔적틈_{v}.json', encoding='utf8'))['칸'] for v, _ in VERS}
res = {}
def analyse(v, ci, box):
    x0, z0, x1, z1, y0, y1 = box
    A0, A1, K = AFs[v].crop(x0, z0, x1, z1, y0, y1, with_trace=False)   # A1 = 정본+①
    _, A2, K2 = AFs[v].crop(x0, z0, x1, z1, y0, y1)                    # 정본+①+③
    N1 = np.array([nm(k) for k in K]); N2 = np.array([nm(k) for k in K2])
    s1 = ~np.isin(N1, list(NONSOL))[A1]; s2 = ~np.isin(N2, list(NONSOL))[A2]
    a2 = np.isin(N2, ['air', 'cave_air'])[A2]
    Yn = s1.shape[0]
    def topof(s): return np.where(s.any(0), Yn - 1 - np.argmax(s[::-1], 0), 0) + y0
    t1, t2 = topof(s1), topof(s2)
    dug = s1 & ~s2                                                      # 판 칸
    # 덮인 판 칸(위에 단단한 칸이 있음) → 굴·방
    above_sol = np.flip(np.cumsum(np.flip(s2, 0), 0), 0) - s2           # 그 칸 위 단단한 칸 수
    covered = dug & (above_sol > 0)
    cov_col = covered.any(0)
    roof = np.zeros(t1.shape, int)
    for zz, xx in np.argwhere(cov_col):
        hi = int(np.nonzero(covered[:, zz, xx])[0].max()); y = hi + 1; n = 0
        while y < Yn and s2[y, zz, xx]: n += 1; y += 1
        roof[zz, xx] = n
    fp = (t2 < t1) & ~cov_col                                           # 하늘이 열린 판 열(지면이 내려감)
    allfp = fp | cov_col
    # 벽 띠 수치: 열린 판 열의 깊이 h와 테두리 거리 d
    dist = nd.distance_transform_edt(allfp)
    h = (t1 - t2)
    m = fp & (h > 0)
    d_, h_ = dist[m], h[m]
    lv = collections.defaultdict(list)
    for dd, hh in zip(d_, h_): lv[int(hh)].append(dd)
    stds = [(k, float(np.std(a)), len(a)) for k, a in lv.items() if len(a) >= 15]
    band_std = float(np.average([s for _, s, _ in stds], weights=[n for _, _, n in stds])) if stds else None
    # 같은 깊이 단의 테두리 거리 변동(평균 거리로 나눔)
    band_cv = float(np.average([np.std(lv[k]) / max(1e-6, np.mean(lv[k])) for k, _, _ in stds], weights=[n for _, _, n in stds])) if stds else None
    mm = d_ <= np.percentile(d_, 70)
    A_ = np.c_[d_[mm], np.ones(mm.sum())]; coef, *_ = np.linalg.lstsq(A_, h_[mm], rcond=None); pred = A_ @ coef
    r2 = 1 - ((h_[mm] - pred) ** 2).sum() / max(1e-9, ((h_[mm] - h_[mm].mean()) ** 2).sum())
    # 단(턱) 줄: 이웃과 높이가 다른 경계선이 테두리와 나란한 정도 → 단 경계 칸에서 테두리 거리의 '소수부' 대신, 경계마다 거리 변화
    # 낙하: 판 아닌 열 → 붙은 판 열 지면
    drops = []
    for zz, xx in np.argwhere(allfp):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = zz + b, xx + a
            if 0 <= z2 < t1.shape[0] and 0 <= x2 < t1.shape[1] and not allfp[z2, x2]:
                d = int(t2[z2, x2] - t2[zz, xx])
                if d >= 6: drops.append((int(x2 + x0), int(t2[z2, x2] + 1), int(z2 + z0), d, '덮인열 옆' if cov_col[zz, xx] else '열린열'))
    # 덮인 열이 열린 판 열과 붙은 가장자리(굴 입구 위 턱)
    edge = cov_col & nd.binary_dilation(fp)
    lip = [(int(xx + x0), int(t2[zz, xx]), int(zz + z0), int(roof[zz, xx])) for zz, xx in np.argwhere(edge)]
    # 방(덮인 판 칸 덩어리 가운데 방중심 둘레)
    rcx, rcy, rcz = ci['방중심']
    roomcols = [(zz, xx) for zz, xx in np.argwhere(cov_col) if math.hypot(xx + x0 - rcx, zz + z0 - rcz) <= 7]
    rc_open = [(int(xx + x0), int(zz + z0)) for zz, xx in np.argwhere(fp) if math.hypot(xx + x0 - rcx, zz + z0 - rcz) <= 3.5]
    # 무너진 돌(③ 목록에서 틈 이름, 후 = 돌 무더기 재질, 그 칸 밑이 판 칸 바닥)
    rub = [c for c in TPs[v] if c['왜'] == ci['이름'] and nm(c['후']) in RUB and x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1]
    rub_xy = [(c['x'], c['y'], c['z'], nm(c['후'])) for c in rub if c['y'] - y0 - 1 >= 0 and a2[min(Yn - 1, c['y'] - y0 + 1), c['z'] - z0, c['x'] - x0]]
    # 뜬 단단한 칸(새로): 6연결 덩어리 중 바닥(y0)·상자 테두리에 닿지 않는 것
    lab, n = nd.label(s2)
    border = set(np.unique(lab[0])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
    sizes = np.bincount(lab.ravel())
    floating = [int(i) for i in range(1, n + 1) if i not in border]
    lab1, n1 = nd.label(s1); border1 = set(np.unique(lab1[0])) | set(np.unique(lab1[:, 0])) | set(np.unique(lab1[:, -1])) | set(np.unique(lab1[:, :, 0])) | set(np.unique(lab1[:, :, -1]))
    fl1 = sum(1 for i in range(1, n1 + 1) if i not in border1)
    fl_new = []
    for i in floating:
        zz, yy, xx = np.argwhere(lab == i)[0]; fl_new.append((int(xx + x0), int(yy + y0), int(zz + z0), int(sizes[i])))
    out = dict(열린판열=int(fp.sum()), 덮인판열=int(cov_col.sum()),
               같은깊이단_테두리거리_표준편차=round(band_std, 2) if band_std is not None else None,
               같은깊이단_테두리거리_변동계수=round(band_cv, 2) if band_cv is not None else None,
               깊이_테두리거리_기울기=round(float(coef[0]), 2), R2=round(float(r2), 2),
               낙하6칸이상=sorted(drops, key=lambda q: -q[3])[:40], 낙하6칸이상_수=len(drops),
               낙하8칸이상_수=sum(1 for q in drops if q[3] >= 8), 낙하11칸이상_수=sum(1 for q in drops if q[3] >= 11),
               입구위턱=lip, 입구위턱_두께분포=dict(collections.Counter(q[3] for q in lip)),
               방열_지붕두께분포=dict(collections.Counter(int(roof[zz, xx]) for zz, xx in roomcols)), 방가운데_하늘열린열=rc_open,
               무너진돌=rub_xy, 무너진돌_칸=len(rub),
               뜬덩어리_후=fl_new[:20], 뜬덩어리_후_수=len(fl_new), 뜬덩어리_전_수=fl1)
    return out, dict(t1=t1, t2=t2, fp=fp, cov=cov_col, roof=roof, box=box, A1=A1, A2=A2, N1=N1, N2=N2, dug=dug, rub=rub_xy, h=h)
def hcol(val, lo, hi):
    t = np.clip((val - lo) / max(1, hi - lo), 0, 1)
    stops = np.array([[40, 40, 120], [40, 140, 200], [90, 190, 120], [230, 220, 90], [200, 110, 60], [250, 250, 250]], float)
    p = t * (len(stops) - 1); i = np.clip(p.astype(int), 0, len(stops) - 2); f = (p - i)[..., None]
    return (stops[i] * (1 - f) + stops[i + 1] * f).astype(np.uint8)
def topmap(D, title, S=7):
    t1, t2, fp, cov, roof = D['t1'], D['t2'], D['fp'], D['cov'], D['roof']
    lo, hi = int(t2[fp | cov].min()) if (fp | cov).any() else int(t2.min()), int(np.percentile(t1, 90)) + 2
    img = hcol(t2.astype(float), lo, hi)
    shade = np.ones(t2.shape)
    gz, gx = np.gradient(t2.astype(float)); shade = np.clip(1 - 0.12 * (gx + gz), 0.6, 1.25)
    img = np.clip(img * shade[..., None], 0, 255).astype(np.uint8)
    img[~(fp | cov) & (t2 == t1)] = (img[~(fp | cov) & (t2 == t1)] * 0.55 + 100).astype(np.uint8)
    im = Image.fromarray(img).resize((img.shape[1] * S, img.shape[0] * S), Image.NEAREST); d = ImageDraw.Draw(im)
    Hh, Ww = t2.shape
    for zz in range(Hh):                                                     # 높이 다른 이웃 사이 경계선 = 단 가장자리
        for xx in range(Ww):
            if xx + 1 < Ww and t2[zz, xx] != t2[zz, xx + 1] and (fp[zz, xx] or fp[zz, xx + 1] or cov[zz, xx] or cov[zz, xx + 1]):
                w = 1 if abs(int(t2[zz, xx]) - int(t2[zz, xx + 1])) == 1 else 3
                d.line(((xx + 1) * S, zz * S, (xx + 1) * S, (zz + 1) * S), fill=(0, 0, 0), width=w)
            if zz + 1 < Hh and t2[zz, xx] != t2[zz + 1, xx] and (fp[zz, xx] or fp[zz + 1, xx] or cov[zz, xx] or cov[zz + 1, xx]):
                w = 1 if abs(int(t2[zz, xx]) - int(t2[zz + 1, xx])) == 1 else 3
                d.line((xx * S, (zz + 1) * S, (xx + 1) * S, (zz + 1) * S), fill=(0, 0, 0), width=w)
    for zz, xx in np.argwhere(cov):                                          # 덮인 열(굴·방): 지붕 두께
        d.rectangle((xx * S + 1, zz * S + 1, xx * S + S - 2, zz * S + S - 2), outline=(255, 0, 255))
        if S >= 7: d.text((xx * S + 1, zz * S - 2), str(roof[zz, xx]) if roof[zz, xx] < 10 else '+', fill=(255, 0, 255), font=F(8))
    x0, z0 = D['box'][0], D['box'][1]
    for (X, Y, Z, n) in D['rub']:
        xx, zz = X - x0, Z - z0; d.ellipse((xx * S + 1, zz * S + 1, xx * S + S - 1, zz * S + S - 1), fill=(220, 0, 0))
    cv = Image.new('RGB', (im.width, im.height + 26), (255, 255, 255)); cv.paste(im, (0, 26)); ImageDraw.Draw(cv).text((4, 4), title, fill=(0, 0, 0), font=F(14))
    return cv
def section(D, P0, u, half, y_lo, y_hi, S=6):
    x0, z0, _, _, y0, _ = D['box']; A1, A2, N1, N2 = D['A1'], D['A2'], D['N1'], D['N2']
    cols = []
    for s in range(-half, half + 1):
        X, Z = int(round(P0[0] + u[0] * s)), int(round(P0[1] + u[1] * s)); cols.append((X, Z))
    img = np.zeros((y_hi - y_lo + 1, len(cols), 3), np.uint8)
    for j, (X, Z) in enumerate(cols):
        zz, xx = Z - z0, X - x0
        for Y in range(y_lo, y_hi + 1):
            yy = Y - y0; r = y_hi - Y
            if not (0 <= zz < A1.shape[1] and 0 <= xx < A1.shape[2] and 0 <= yy < A1.shape[0]): img[r, j] = (255, 255, 255); continue
            n1, n2 = N1[A1[yy, zz, xx]], N2[A2[yy, zz, xx]]
            so1, so2 = n1 not in NONSOL, n2 not in NONSOL
            if so2:
                c = (120, 120, 120) if n2 in ('stone', 'andesite', 'deepslate', 'tuff', 'diorite', 'granite') else (150, 105, 60) if n2 in ('dirt', 'coarse_dirt', 'rooted_dirt') else (80, 160, 60) if n2 == 'grass_block' else (100, 100, 100)
                if n2 in RUB and not so1: c = (220, 30, 30)
                img[r, j] = c
            else: img[r, j] = (255, 200, 120) if so1 else (205, 228, 246)
    return Image.fromarray(img).resize((img.shape[1] * S, img.shape[0] * S), Image.NEAREST)
for k in range(3):
    ims_top = []; secs = {}
    for v, z in VERS:
        ci = PLs[v]['틈'][k]; g = ci['이름']
        cl = [c for c in TPs[v] if c['왜'] == g]
        xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]
        box = (min(xs) - 5, min(zs) - 5, max(xs) + 5, max(zs) + 5, min(ys) - 4, max(ys) + 8)
        out, D = analyse(v, ci, box)
        res[f'{v}판 {g}'] = out; print(v, g, json.dumps({a: b for a, b in out.items() if a not in ('낙하6칸이상', '입구위턱', '무너진돌')}, ensure_ascii=False)[:1500], flush=True)
        ims_top.append(topmap(D, f'{v}판 {g} 위에서(위=북, 1칸={7}px) · 검은 선=단 가장자리(굵게=2칸↑) · 분홍 칸=덮인 굴·방(숫자=지붕 두께) · 빨강=무너진 돌'))
        # 가로 단면 6장(축에 수직)
        a = math.radians(ci['각']); ax = (math.cos(a), math.sin(a)); pe = (-ax[1], ax[0]); L = ci['길이']
        sl = []
        for f in (0.2, 0.35, 0.5, 0.65, 0.8, 0.93):
            s = f * L - L / 2; P0 = (ci['x'] + ax[0] * s, ci['z'] + ax[1] * s)
            sl.append(section(D, P0, pe, 22, ci['바닥최저'] - 2, int(np.percentile(D['t1'], 95)) + 3))
        secs[v] = sl
    Wt = sum(i.width for i in ims_top) + 10; Ht = max(i.height for i in ims_top)
    cv = Image.new('RGB', (Wt, Ht), (255, 255, 255)); x = 0
    for i in ims_top: cv.paste(i, (x, 0)); x += i.width + 10
    cv.save(HERE / f'위_틈{k + 1}.png')
    sw, sh = secs['7'][0].width, secs['7'][0].height
    cs = Image.new('RGB', (2 * sw + 30, 6 * (sh + 22) + 30), (255, 255, 255)); dc = ImageDraw.Draw(cs)
    dc.text((4, 4), f'틈{k + 1} 가로 단면(축에 수직, 비탈 시작 20%→방 앞 93%, 1칸=6px). 왼쪽 6판 / 오른쪽 7판. 살구=판 칸, 빨강=무너진 돌, 회색=돌, 갈색=흙, 초록=잔디', fill=(0, 0, 0), font=F(13))
    for i in range(6):
        for j, v in enumerate(('6', '7')):
            cs.paste(secs[v][i], (j * (sw + 30), 30 + i * (sh + 22) + 18))
        dc.text((4, 30 + i * (sh + 22)), f'{(0.2, 0.35, 0.5, 0.65, 0.8, 0.93)[i]:.0%}', fill=(0, 0, 0), font=F(12))
    cs.save(HERE / f'단면_틈{k + 1}.png'); print('그림', k + 1, flush=True)
json.dump(res, open(HERE / 'm1.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
