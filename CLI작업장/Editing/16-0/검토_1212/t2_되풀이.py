from draw import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
R = {}
def eye_pick(nm):
    return json.load(open(E16/'섬나무/보기자리.json', encoding='utf8'))[nm]
for nm in ('아칼라', '멜레멜레', '포니'):
    j = json.load(open(E16/f'섬나무/나무_{nm}.json', encoding='utf8'))['나무']; r = {}
    t = collections.Counter(k['t'] for k in j); r['그루'] = len(j); r['모양 가짓수'] = len(t); r['많이 쓴 모양'] = t.most_common(6); r['키 목록'] = sorted(j[0])
    sp_ = collections.defaultdict(collections.Counter); [sp_[k['수종']].update([k['t']]) for k in j]; r['수종별 가짓수·최다'] = {a: [sum(c.values()), len(c), c.most_common(3)] for a, c in sp_.items()}
    P = np.array([(k['x'], k['z']) for k in j]); T = np.array([k['t'] for k in j]); tr = cKDTree(P); d, i = tr.query(P, k=2); r['밑동 간격 최소·중앙'] = [float(d[:, 1].min()), float(np.median(d[:, 1]))]; r['가장 가까운 나무가 같은 모양 비율'] = float((T[i[:, 1]] == T).mean()); r['20칸 안 같은 모양 이웃 있는 나무 비율'] = float(np.mean([any(T[q] == T[a] for q in tr.query_ball_point(P[a], 20) if q != a) for a in range(len(P))]))
    # 격자·줄: 간격 벡터 방향 쏠림 (축 방향 ±5도)
    v = P[i[:, 1]]-P; an = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 90; r['이웃 방향 축쏠림(±5도, 고르면 0.11)'] = float(((an < 5) | (an > 85)).mean())
    x0, z0 = P.min(0)-40; x1, z1 = P.max(0)+40; V, (X0, Z0) = box(SNAP, int(x0), int(z0), int(x1), int(z1)); ylo = 50; U = V[ylo+64:170+64]
    # 같은 방향까지 같은 모양: 밑동 둘레 11x11 원목 모양(줄기·가지)으로 비교
    w = lut(lambda n: n.endswith(('_log', '_wood')))[U]; sig = collections.defaultdict(list)
    for k in j:
        a, b, c = k['y']-ylo, k['z']-Z0, k['x']-X0; s = w[a:a+9, b-2:b+3, c-2:c+3].tobytes(); sig[s].append((k['x'], k['z'], k['t']))
    g = sorted(sig.values(), key=len, reverse=True); r['방향까지 같은 줄기꼴 최다 묶음'] = [len(q) for q in g[:8]]; r['방향까지 다른 줄기꼴 수'] = len(g)
    # 심은 것이 기록대로인지(밑동 원목)
    r['기록 자리에 원목 있음'] = sum(bool(w[k['y']-ylo:k['y']-ylo+3, k['z']-Z0-1:k['z']-Z0+2, k['x']-X0-1:k['x']-X0+2].any()) for k in j)
    # 드러난 맨 흙
    dirt = [c for c in cells('섬나무_'+nm) if c['후'] == 'minecraft:dirt']; bare = sum(N[V[c['y']+65, c['z']-Z0, c['x']-X0]] in ('air',)+tuple(PLANT) for c in dirt); r['밑동 흙 중 하늘로 드러난 칸'] = bare
    lf = lut(lambda n: n.endswith('_leaves')); cov = (lf[U].any(0)); land = (kinds(U) == 1).any(0); r['수관 덮개(섬 상자 땅)'] = round(float((cov & land).sum()/land.sum()), 3)
    # 떨어진 잎 조각 크기
    lw = lf[U] | w; lab, n = nd.label(lw); sz = np.bincount(lab.ravel()); has = np.unique(lab[w]); q = np.setdiff1d(np.arange(1, n+1), has); r['떨어진 잎 조각 크기 분포(1,2,3-5,6-10,11+)'] = [int(((sz[q] >= a) & (sz[q] <= b)).sum()) for a, b in ((1,1),(2,2),(3,5),(6,10),(11,9999))]; r['떨어진 조각/잎'] = round(float(sz[q].sum()/lf[U].sum()), 3)
    R[nm] = r; print(nm, json.dumps(r, ensure_ascii=False))
    im, h = top(V); e = eye_pick(nm); ims = [label(Image.fromarray(im).resize((im.shape[1]*3//2, im.shape[0]*3//2), 0), f'{nm} 지금 위에서 x{X0} z{Z0}')]; ims[0].save(PRE/f'검토1212_섬나무_{nm}_위.png')
    B = V.copy()
    for c in cells('섬나무_'+nm): B[c['y']+64, c['z']-Z0, c['x']-X0] = ps(c['전'])
    L_ = []
    cams = [(e['x'], e['y'], e['z'], e['마크_yaw'], 0)]; k = j[int(np.argmax([len(tr.query_ball_point(p, 25)) for p in P]))]
    # 숲 안 자리: 나무 많은 곳에서 12칸 떨어진 트인 잔디
    hh = kinds(U); best = None
    for a in range(0, 360, 15):
        x, z = int(k['x']+18*np.cos(np.radians(a))), int(k['z']+18*np.sin(np.radians(a))); col_ = hh[:, z-Z0, x-X0]; y = np.nonzero(col_ == 1)[0]
        if len(y) and not lf[U][:, z-Z0, x-X0].any(): best = (x, int(y[-1]+ylo+1), z, int(np.degrees(np.arctan2(-(k['x']-x), k['z']-z))), -5); break
    if best: cams.append(best)
    for c in cams:
        for W_, s in ((B, '전'), (V, '지금')): L_.append(label(eye(W_, (X0, Z0), (c[0]+.5, c[1]+1.62, c[2]+.5), c[3], c[4]), f'{nm} {s} /tp {c[0]} {c[1]} {c[2]} {c[3]} {c[4]}'))
    grid(L_, 2).save(PRE/f'검토1212_섬나무_{nm}_눈.png')
json.dump(R, open(HERE/'t2_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
