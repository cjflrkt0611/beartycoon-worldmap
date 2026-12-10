# ---------------------------------------------------------------- 2. 지킬 곳 (f1_가운데들설계.py 에 이어 붙임)
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ1, BX0:BX1] > 0
BOX = np.zeros(G.shape, bool); boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')); nbox = 0
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]
    if max(x1, x2) < BX0-4 or min(x1, x2) > BX1+4 or max(z1, z2) < BZ0-4 or min(z1, z2) > BZ1+4: continue
    BOX |= (XX >= min(x1, x2)-4) & (XX <= max(x1, x2)+4) & (ZZ >= min(z1, z2)-4) & (ZZ <= max(z1, z2)+4); nbox += 1
HOLE = np.zeros(G.shape, bool)
if REGN == '빈1':        # 큰 구멍(3230,2324): 둘레보다 20칸 넘게 낮은 칸 덩어리 + 2칸. 구멍 안은 손대지 않음(가장자리 땅은 골이 이어지게 둠)
    near_ = np.hypot(XX-3230, ZZ-2324) < 70
    hl_, nh_ = nd.label(near_ & (G < nd.median_filter(G, 61)-20))
    if nh_:
        hid = hl_[2324-BZ0, 3230-BX0] or int(np.argmax(nd.sum(np.ones(G.shape), hl_, range(1, nh_+1))))+1
        HOLE = nd.binary_dilation(hl_ == hid, np.ones((5, 5), bool))
PROT_SOFT = (nd.binary_dilation(WAT, np.ones((13, 13), bool)) | nd.binary_dilation(ART, np.ones((9, 9), bool)) | nd.binary_dilation(ROAD, np.ones((9, 9), bool)) | BOX)
PROT = PROT_SOFT | HOLE
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
Gs = nd.median_filter(G, 5).astype(float)
dP = nd.distance_transform_edt(~PROT_SOFT)
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(G.shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
def n1(seed, n, sig):
    o = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), sig, mode='wrap'); return o/(o.std()+1e-9)
def at(M, x, z): return M[int(np.clip(round(z)-BZ0, 0, SZ-1)), int(np.clip(round(x)-BX0, 0, SX-1))]
def path(ctrl, seed, amp, sig=30.0, step=2.0):
    """조절점을 2칸 간격으로 잇고 모서리를 둥글게 한 뒤, 옆으로 느리게(+작게) 굽이치게 함. 양 끝은 제자리."""
    P = np.array(ctrl, float); seg = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
    seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
    dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
    m = len(Q); g = np.random.default_rng(seed)
    o = nd.gaussian_filter1d(g.standard_normal(m), sig/step, mode='nearest'); o = o/(o.std()+1e-9)*amp
    o2 = nd.gaussian_filter1d(g.standard_normal(m), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
    i_ = np.arange(m); tp_ = sstep(i_/12)*sstep((m-1-i_)/12)
    return Q+nrm*((o+o2)*tp_)[:, None]
KS = 0.75*(1+0.3*fbm(41, (18, 6), (1, .5)))
WXg, WZg = 4*fbm(42, (10, 4), (1, .5)), 4*fbm(43, (10, 4), (1, .5))
def carve(H, Q, D0, D1, wb0, wb1, floor_min=None, stop=None):
    """마른 골: 바닥은 물 흐르는 쪽(경로 끝)으로 늘 내려감(닫힌 웅덩이 없음). 옆은 오목한 V자(바닥 폭 wb, 비탈 0.5–1)."""
    if stop is not None:
        k = next((i for i, (x, z) in enumerate(Q) if stop(x, z)), len(Q)); Q = Q[:max(k, 5)]
    m = len(Q); s_ = np.linspace(0, 1, m)
    Gp = nd.gaussian_filter1d(np.array([at(H, x, z) for x, z in Q]), 3, mode='nearest')
    F = np.minimum.accumulate(Gp-(D0+(D1-D0)*s_**0.9))
    if floor_min is not None: F = np.maximum(F, floor_min)
    wb = wb0+(wb1-wb0)*s_
    x0w, x1w = int(max(Q[:, 0].min()-40, BX0)), int(min(Q[:, 0].max()+40, BX1))
    z0w, z1w = int(max(Q[:, 1].min()-40, BZ0)), int(min(Q[:, 1].max()+40, BZ1))
    sl = (slice(z0w-BZ0, z1w-BZ0), slice(x0w-BX0, x1w-BX0)); xx, zz = XX[sl]+WXg[sl], ZZ[sl]+WZg[sl]; ks = KS[sl]
    Hg = np.full(xx.shape, 1e4)
    for (x, z), f_, w_ in zip(Q, F, wb):
        dd = np.hypot(xx-x, zz-z); Hg = np.minimum(Hg, f_+ks*np.maximum(dd-w_, 0)**1.25)
    H[sl] = np.minimum(H[sl], Hg)
    return Q, F
ROCKM = np.zeros(G.shape, bool); WLV = np.full(G.shape, -999, int); INFO = {}
def rocks(NEW, centers, seed):
    """바위 무더기: 큰 바위 3–6개(타원 덩이, 높이 3–9), 서로 다른 크기·간격. 돌로 채움."""
    g = np.random.default_rng(seed); out = []
    for (cx, cz) in centers:
        nb = int(g.integers(3, 7)); base = at(NEW, cx, cz)
        for _ in range(nb):
            bx, bz = cx+g.normal(0, 7), cz+g.normal(0, 7); a, b = g.uniform(2.5, 6), g.uniform(2, 4.5); hb = g.uniform(3, 9)*(a/6)**0.5; an = g.uniform(0, np.pi)
            x0r, z0r = int(bx-8)-BX0, int(bz-8)-BZ0
            if x0r < 0 or z0r < 0 or x0r+17 > SX or z0r+17 > SZ: continue
            sl = (slice(z0r, z0r+17), slice(x0r, x0r+17)); xx, zz = XX[sl]-bx, ZZ[sl]-bz
            u = (xx*np.cos(an)+zz*np.sin(an))/a; v = (-xx*np.sin(an)+zz*np.cos(an))/b
            h = hb*np.sqrt(np.clip(1-u*u-v*v, 0, None))*(1+0.25*g.standard_normal(u.shape).clip(-1, 1)*(u*u+v*v < 0.8))
            top = np.where(h >= 0.6, np.maximum(NEW[sl], np.round(np.minimum.reduce([NEW[sl]+h, np.full(h.shape, base+hb)]))), NEW[sl])
            ok = ~PROT[sl] & (WLV[sl] == -999)
            NEW[sl] = np.where(ok, top, NEW[sl]); ROCKM[sl] |= ok & (h >= 0.6)
        out.append((int(cx), int(cz), nb))
    return out
def pond(NEW, cx, cz, a, b, ang, seed, depth=3, search=60):
    """작은 못: 둘레에서 가장 낮은 곳을 찾아 비틀린 타원. 물 높이 = 둘레 테 최저 - 1(새지 않음), 바닥 1→depth."""
    Hs = nd.gaussian_filter(NEW.astype(float), 10)
    zs, xs = slice(max(int(cz-search)-BZ0, 0), min(int(cz+search)-BZ0, SZ)), slice(max(int(cx-search)-BX0, 0), min(int(cx+search)-BX0, SX))
    sub = np.where(dP[zs, xs] > a+25, Hs[zs, xs], 1e4); iz, ix = np.unravel_index(np.argmin(sub), sub.shape)
    cx, cz = BX0+xs.start+ix, BZ0+zs.start+iz
    w1, w2 = 0.18*fbm(seed, (8, 3), (1, .4)), 0.18*fbm(seed+1, (8, 3), (1, .4))
    u = ((XX-cx)*np.cos(ang)+(ZZ-cz)*np.sin(ang))/a+w1; v = (-(XX-cx)*np.sin(ang)+(ZZ-cz)*np.cos(ang))/b+w2
    rr = np.sqrt(u*u+v*v); PM = nd.binary_opening(rr < 1, np.ones((3, 3), bool)); PM &= ~PROT
    lb_, nl_ = nd.label(PM); PM = lb_ == (np.argmax(nd.sum(PM, lb_, range(1, nl_+1)))+1) if nl_ else PM
    rim = nd.binary_dilation(PM, np.ones((3, 3), bool)) & ~PM
    lvl = int(NEW[rim].min())-1
    bot = np.round(lvl-(1+(depth-1)*sstep(1-rr))).astype(int)
    NEW[PM] = np.minimum(NEW[PM], np.minimum(bot[PM], lvl-1)); WLV[PM] = lvl
    return dict(x=int(cx), z=int(cz), 칸=int(PM.sum()), 물높이=lvl, 깊이최대=int(lvl-NEW[PM].min()))
# ---------------------------------------------------------------- 3. 설계
H1 = Gs.copy()
if REGN == '빈1':
    HX, HZ = 3230, 2324; RH = np.hypot(XX-HX, ZZ-HZ); THh = np.degrees(np.arctan2(ZZ-HZ, XX-HX))
    # 굽은 벼랑: 구멍을 중심으로 한 굽은 줄(각도별 반지름), 각도 -66°(북북동)~+70°(남남동). 안쪽(구멍 쪽)이 10–13칸 내려앉음.
    A_c, R_c = [-90, -66, -25, 13, 41, 70, 95], [215, 200, 178, 205, 236, 290, 320]
    thf = np.arange(-180, 180.5, 0.5); rsf = np.interp(thf, A_c, R_c)+9*n1(51, len(thf), 10)+3*n1(52, len(thf), 3)
    drf = (11.5+1.5*n1(53, len(thf), 14))*sstep((thf+66)/20)*sstep((70-thf)/20)
    wf = 3+6*sstep(0.5+0.5*n1(54, len(thf), 6))
    RS, DR, WW = np.interp(THh, thf, rsf), np.interp(THh, thf, drf), np.interp(THh, thf, wf)
    inside = sstep((RS-RH)/WW)
    talus = DR*0.4*sstep(1-(RS-RH)/16)*(RS-RH > 0)*np.clip(fbm(55, (5, 2), (1, .5))+0.4, 0, 1.4)       # 벼랑 밑 무너진 흙(모나게)
    H1 = Gs-DR*inside+np.minimum(talus, DR*inside)
    INFO['벼랑'] = dict(각도=[-66, 70], 반지름=[int(rsf[(thf >= -66) & (thf <= 70)].min()), int(rsf[(thf >= -66) & (thf <= 70)].max())], 내려앉음최대=round(float(drf.max()), 1))
    H2 = H1.copy(); stopH = lambda x, z: at(HOLE, x, z)
    tgt = (HX, HZ)
    GULLY = [('북동', [(3700, 1985), (3580, 2090), (3430, 2210), (3320, 2280), tgt], 61, 18),
             ('동', [(3865, 2445), (3720, 2425), (3560, 2385), (3400, 2350), tgt], 62, 16),
             ('남동', [(3545, 2690), (3480, 2585), (3400, 2470), (3310, 2385), tgt], 63, 16)]
    INFO['골'] = []
    for nm_, ctrl, sd, amp in GULLY:
        Q = path(ctrl, sd, amp)
        stp = lambda x, z: at(HOLE, x, z) or at(dP, x, z) < 3
        Q, F = carve(H2, Q, 2.0, 5.5, 1.0, 2.5, stop=stopH)
        g = np.random.default_rng(sd+100); trib = []
        for tb in range(int(g.integers(1, 3))):       # 곁골 1–2: 본골 25–60% 자리로 들어옴, 바닥은 본골 바닥보다 높게 끝남
            j = int(len(Q)*g.uniform(0.25, 0.6)); dv = Q[min(j+5, len(Q)-1)]-Q[max(j-5, 0)]; dv /= np.linalg.norm(dv)+1e-9
            side = g.choice([-1, 1]); off = np.array([-dv[1], dv[0]])*side
            L_ = g.uniform(70, 130); st_ = Q[j]-dv*L_*0.6+off*L_*0.8; md = Q[j]-dv*L_*0.25+off*L_*0.35
            Qt = path([tuple(st_), tuple(md), tuple(Q[j])], sd+200+tb, 8, 20)
            Qt, Ft = carve(H2, Qt, 1.2, 2.5, 0.6, 1.2, floor_min=float(F[j])+0.5)
            trib.append(dict(시작=[int(st_[0]), int(st_[1])], 길이=int(len(Qt)*2)))
        INFO['골'].append(dict(이름=nm_, 길이=int(len(Q)*2), 시작=[int(Q[0][0]), int(Q[0][1])], 끝=[int(Q[-1][0]), int(Q[-1][1])], 바닥=[int(F[0]), int(F[-1])], 곁골=trib))
else:
    BXc, BZc = 2730, 2120        # 거인 뼈 가운데(밋밋함 지도 판독). 구릉은 뼈 쪽으로 길게 누움, 뼈 반대쪽 끝이 더 가파름(밀려 쌓인 흙)
    HILLS = [('북서', 2150, 2060, 210, 58, 12), ('북', 2420, 2050, 140, 40, 8), ('가운데', 2370, 2300, 240, 66, 17), ('동', 2520, 2235, 110, 34, 7), ('남서', 2185, 2420, 175, 50, 14)]
    D_h = np.zeros(G.shape); INFO['구릉'] = []
    for i, (nm_, cx, cz, Lh, Wh, Hh) in enumerate(HILLS):
        g = np.random.default_rng(80+i); an = np.arctan2(BZc-cz, BXc-cx)+g.normal(0, 0.12)
        wx, wz = 0.14*Wh*fbm(90+i, (Wh/2.5, Wh/7), (1, .5)), 0.14*Wh*fbm(95+i, (Wh/2.5, Wh/7), (1, .5))
        xx, zz = XX-cx+wx, ZZ-cz+wz
        u = (xx*np.cos(an)+zz*np.sin(an))/(Lh/2); v = (-xx*np.sin(an)+zz*np.cos(an))
        v = v-g.uniform(-0.25, 0.25)*Wh*u*u       # 살짝 굽은 바나나 꼴
        t = -u                                     # t=1: 뼈 반대쪽 끝
        pk = g.uniform(0.2, 0.45)
        a_ = np.where(t < pk, sstep((t+1)/(1+pk))**1.4, sstep((1-t)/(1-pk))**0.8)
        w_ = Wh*(0.55+0.45*sstep(1-np.abs(u)))*(1+0.12*fbm(100+i, (30, 10), (1, .5)))
        b_ = sstep(1-np.abs(v)/w_)
        hh = Hh*a_*b_*(1+0.12*fbm(105+i, (20, 7), (1, .5)))
        if Lh > 180: hh *= 1-0.18*np.exp(-((t+0.1)/0.18)**2)*(b_ > 0.5)          # 긴 구릉은 등에 얕은 안부
        D_h = np.maximum(D_h, hh*(np.abs(u) < 1.05))
        INFO['구릉'].append(dict(이름=nm_, x=cx, z=cz, 길이=Lh, 폭=2*Wh, 높이=Hh, 방향=round(float(np.degrees(an)), 1), 지킬곳까지=round(float(at(dP, cx, cz)), 1)))
    H2 = Gs+D_h
# ---------------------------------------------------------------- 4. 지킬 곳 둘레 줄임 → 새 지면
DPW = np.where(PROT_SOFT, 0, np.maximum(dP+10*fbm(990, (20, 8), (1, .5)), 0.5))
LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs), 6)
FADE = sstep(np.minimum(DPW, dP*1.6)/LF)*EF
DEL = nd.gaussian_filter((H2-Gs)*FADE, 1.0); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
NEW = np.where(PROT, G, G+np.round(DEL)).astype(int)
NEW = np.minimum(NEW, np.maximum(G, 235))
# 바위·못(마지막에 칸 단위로)
if REGN == '빈1':
    g = np.random.default_rng(301); rc_ = []
    for th_ in (-40, 22, 55):          # 벼랑 위 가장자리 바깥 2곳 + 남쪽 끝
        th_ += g.uniform(-6, 6); r_ = np.interp(th_, thf, rsf)+g.uniform(10, 22); rc_.append((HX+r_*np.cos(np.radians(th_)), HZ+r_*np.sin(np.radians(th_))))
    rc_ += [(3610, 2260), (3700, 2560)]
    INFO['바위'] = rocks(NEW, rc_, 302)
    INFO['못'] = [pond(NEW, 3480, 2615, 24, 15, 0.5, 310, 3), pond(NEW, 3640, 2160, 13, 9, -0.6, 312, 2, 45)]
else:
    INFO['바위'] = rocks(NEW, [(2380, 2295), (2160, 2050), (2470, 2140), (2300, 2470)], 402)
NEW = np.where(PROT, G, NEW)
CHG = (NEW != G) | (WLV > -999)
OUTCROP = np.zeros(G.shape, bool)
MATN = fbm(77, (3, 1.2), (1, .5)); CDN = fbm(78, (4, 1.5), (1, .5))
# ---------------------------------------------------------------- 5. 검사
st = dict(구역=REGN, 설치상자=nbox, 바뀐열=int(CHG.sum()), 올림열=int((NEW > G).sum()), 깎음열=int((NEW < G).sum()), 올림최대=int((NEW-G).max()), 깎음최대=int((G-NEW).max()),
          새최고Y=int(NEW.max()), 옛최고Y=int(G.max()), 구멍칸=int(HOLE.sum()))
st['지킬곳_바뀐열'] = dict(물=int((CHG & WAT).sum()), 길=int((CHG & ROAD).sum()), 인공=int((CHG & ART).sum()), 건물상자=int((CHG & BOX).sum()), 구멍=int((CHG & HOLE).sum()))
leak = 0
for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_, 0), dx_, 1)
    leak += int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum())
    pl = np.roll(np.roll(WLV, dz_, 0), dx_, 1)
    leak += int(((WLV == -999) & (pl > -999) & (NEW < pl)).sum())
st['물샘'] = leak
def pits(H):
    mk = np.full(H.shape, 1e4); mk[0, :], mk[-1, :], mk[:, 0], mk[:, -1] = H[0, :], H[-1, :], H[:, 0], H[:, -1]
    for _ in range(5000):
        m2 = np.maximum(H, nd.minimum_filter(mk, 3))
        if np.array_equal(m2, mk): break
        mk = m2
    return mk-H
pt0, pt1 = pits(G.astype(float)), pits(NEW.astype(float)); CHd = nd.binary_dilation(CHG, np.ones((5, 5), bool))
st['새닫힌웅덩이_2칸이상'] = int(((pt1 >= 2) & (pt0 < 2) & CHd & (WLV == -999) & ~HOLE).sum())
stp_ = lambda H: np.pad(np.abs(np.diff(H, axis=0)) >= 3, ((0, 1), (0, 0))) | np.pad(np.abs(np.diff(H, axis=1)) >= 3, ((0, 0), (0, 1)))
CH9 = nd.binary_dilation(CHG, np.ones((9, 9), bool))
def straight(M): return sum(int((nd.binary_erosion(M, k) & CH9).sum()) for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]])
st['곧은턱16칸'] = dict(전=straight(stp_(G) & CH9), 후=straight(stp_(NEW) & CH9), 새로=straight(stp_(NEW) & ~stp_(G) & CH9))
dz = np.abs(np.diff(NEW, axis=0)); dx = np.abs(np.diff(NEW, axis=1)); cz2 = CHG[1:] | CHG[:-1]; cx2 = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dz[cz2], dx[cx2]].clip(0, 8).tolist()).items()))
st['나무열_바뀜'] = int((TREE & CHG).sum()); st['바위칸'] = int(ROCKM.sum()); st['못칸'] = int((WLV > -999).sum())
st.update(INFO)
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, PROT=PROT, WLV=WLV, ROCKM=ROCKM, origin=np.array([BX0, BZ0]))
json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
