"""26-0 쌍둥이 산을 따로 선 산 두 개로: 제단·해자를 걷고 두 봉우리를 바깥으로 벌려 저마다 온전한 산으로, 사이는 강이 흐르는 골짜기.
두산설계.py <이름> 가까이|멀리"""
import sys; from 공통 import *; import 산길 as M; from scipy.interpolate import PchipInterpolator as PI
def field(rng, sh, s, amp=1.): a = ndi.gaussian_filter(rng.standard_normal(sh), s, mode='nearest'); return a/a.std()*amp
PK = {'오름': dict(W=(1684, 3766, 147, 1.32), E=(1893, 3738, 133, 1.2), s1=.95, s2=1.75, w=15), '멀리': dict(W=(1684, 3766, 176, 1.75), E=(1893, 3738, 163, 1.55), s1=1.05, s2=2.05, w=15), '가까이': dict(W=(1716, 3768, 176, 1.9), E=(1864, 3764, 163, 1.75), s1=1.25, s2=2.75, w=12)}
hang_ = lambda V: np.array([any(u in s for u in ('vine', 'lichen', 'roots', 'dripstone')) for s in io.REG.names]+[False])[V]
def trails(N, G, c, rng, zz, xx, prot, V, T, x0, z0, y0):
    """봉우리 마루를 9×9로 고르고, 골짜기·산자락·연못 턱·정상을 잇는 완만한 길턱을 냄"""
    sh = N.shape; cap = np.full(sh, 999.)
    for px, pz, ph, sl in (c['W'], c['E']): r = np.hypot(xx-px, zz-pz); near = r < 118; cap = np.where(near, np.minimum(cap, ph-.34*np.maximum(r-6, 0)), cap)
    N = np.where(prot, N, np.minimum(N, np.maximum(cap, 62)))
    for px, pz, ph, sl in (c['W'], c['E']): r = np.hypot(xx-px, zz-pz)+field(rng, sh, 4, .5); N = np.where(r < 6, ph, np.where(r < 16, np.clip(N, ph-1.3*(r-6), ph-.3*(r-6)), N))
    P = lambda x, z: (z-z0, x-x0); at = lambda x, z: float(ndi.gaussian_filter(N, 1.2)[z-z0, x-x0]); wat = (V[-14-y0] == R('water', level='0')) & (G < 0); tree = ndi.binary_dilation(T['tree'][V].any(0) & prot, iterations=3); pond = (T['water'][V][50-y0:70-y0]).any(0)
    bad = np.zeros(sh); bad[ndi.binary_dilation(wat, iterations=4)] = 60; bad[tree] += 25; bad[ndi.binary_dilation(pond, iterations=3)] += 60; bad[(zz < 3565) | (zz > 4035) | (xx < 1565) | (xx > 2035)] += 200
    Yy = np.arange(V.shape[0])[:, None, None]+y0; near_g = np.abs(Yy-G[None]) < 3; prot_r = ndi.binary_dilation((T['tree'][V] & near_g).any(0) & prot, iterations=2) | ndi.binary_dilation(pond, iterations=3) | ndi.binary_dilation((T['art'][V] & near_g & (Yy < 130)).any(0) & (np.hypot(xx-1770, zz-3853) > 66) & ~((xx > 1690) & (xx < 1728) & (zz > 3700) & (zz < 3728)), iterations=1) | (prot & (G < 0)) | ((zz > 3985) & prot) | ((xx > 1950) & prot); N_a = N.copy()
    out = []
    def run(nm, pts, ends=(None, None), g=.24, w=2.4, bad2=None):
        nonlocal N
        print(' ', nm); b = bad.copy()
        for q in out: b[np.hypot(0, 0) + ndi.distance_transform_edt(~q['mask']) < 13] += 1.5
        for x, z in pts: b[(np.hypot(xx-x, zz-z) < 22)] = np.minimum(b[(np.hypot(xx-x, zz-z) < 22)], 60)
        Q = M.Router(N, b).go([P(*p) for p in pts]); h = M.level(N, Q, g, ends); L_ = len(Q); wv = w+ndi.gaussian_filter1d(rng.standard_normal(L_), 14)*3.2; wv = np.clip(wv, 1.9, 3.6)
        for f in (.36, .72): k = np.arange(L_); wv += 3.6*np.exp(-((k-f*L_)/6.)**2)           # 쉬어 가는 전망 턱
        N2, t, near = M.carve(N, Q, h, wv); keep = prot_r.copy()
        for q in out: keep |= ndi.binary_dilation(q['mask'], iterations=1)
        N = np.where(keep, N, N2); t &= ~keep; out.append(dict(nm=nm, Q=Q, h=h, mask=t, w=wv)); return Q, h
    (wx, wz, wh, _), (ex, ez, eh, _) = c['W'], c['E']
    cE, cW = (1722, 3752), (1634, 3782); yc = 80.                                            # 서쪽 산 굴의 두 입구
    run('서쪽 산: 골짜기 → 굴 동쪽 입구', [(1766, 3856)]+([(1742, int(OPT[2]))] if OPT[2] != 3856 else [])+[cE], (at(1766, 3856), yc), g=OPT[1]); q0 = out[0]; j = int(np.argmin(np.hypot(q0['Q'][:, 0]+z0-3718, q0['Q'][:, 1]+x0-1712)+np.abs(q0['h']-78)*2)); J = (int(round(q0['Q'][j, 1]))+x0, int(round(q0['Q'][j, 0]))+z0); print('   만나는 곳', J, round(q0['h'][j], 1)); run('서쪽 산: 북쪽 산자락 → 옛 돌계단 → 골짜기 길과 만남', [(1652, 3612), (1668, 3634), J], (at(1652, 3612), q0['h'][j])); run('서쪽 산: 굴 서쪽 입구 → 정상', [cW, (wx, wz)], (yc, wh))
    run('동쪽 산: 옛 돌길 끝 → 벚나무 연못', [(1957, 3872), (1920, 3888)], (at(1957, 3872), at(1920, 3888))); run('동쪽 산: 골짜기 → 벚나무 연못', [(1806, 3934), (1862, 3922)], (at(1806, 3934), at(1862, 3922))); run('동쪽 산: 벚나무 연못 → 정상', [(1908, 3846), (ex, ez)], (at(1908, 3846), eh))
    prot[np.abs(N-N_a) > .5] = False
    return N, dict(run=out, cave=(cE, cW, yc))
def dress(V, W_, N, chg, rock, rng, x0, z0, y0):
    """굴 뚫기, 길의 흔적 조각, 돌무더기 표식, 굴 속 이끼·빛 덩굴"""
    T = C.tables(); AIR = R('air'); GR = R('grass_block', snowy='false'); sh = N.shape; (ax, az), (bx, bz), yc = W_['cave']; n = 260; t = np.linspace(-.10, 1.10, n); L_ = np.hypot(bx-ax, bz-az); nx_, nz_ = -(bz-az)/L_, (bx-ax)/L_
    off = 9*np.sin(np.pi*np.clip(t, 0, 1)*2)*1.; px, pz = ax+(bx-ax)*t+nx_*off, az+(bz-az)*t+nz_*off; yf = yc+1.5*np.sin(np.pi*np.clip(t, 0, 1)); rad = 3.6+7*np.exp(-((t-.52)/.13)**2)+1.6*np.exp(-(t/.07)**2)+1.6*np.exp(-((t-1)/.07)**2); rad *= 1+.10*ndi.gaussian_filter1d(rng.standard_normal(n), 6)*3
    yy = np.arange(V.shape[0]); cut = np.zeros(V.shape, bool); fl = np.full(sh, 999); wob = ndi.gaussian_filter(rng.standard_normal((60,)+(sh[0]//2+1, sh[1]//2+1)), 1.6); wob /= wob.std()
    for X, Z, Y, r in zip(px, pz, yf, rad):
        a, b = int(Z-r-4)-z0, int(Z+r+5)-z0; c_, d = int(X-r-4)-x0, int(X+r+5)-x0; f = int(round(Y))-y0; q = np.mgrid[f+1:f+22, a:b, c_:d]; hh = 4.6+r*.62; e = ((q[1]+z0-Z)/r)**2+((q[2]+x0-X)/r)**2+((q[0]-f-1)/hh)**2+.16*wob[(q[0]-f)//2, q[1]//2, q[2]//2]; m = e < 1; cut[f+1:f+22, a:b, c_:d] |= m; g = m[0]; fl[a:b, c_:d] = np.where(g, np.minimum(fl[a:b, c_:d], f), fl[a:b, c_:d])
    chm = cut & ~T['air'][V]; V[cut] = AIR; k = fl < 900; zi, xi = np.nonzero(k); V[fl[k], zi, xi] = rock[fl[k], zi, xi]; T = C.tables()
    for q in range(1, 4): bb = fl[k]-q; o = T['air'][V[bb, zi, xi]] | T['plant'][V[bb, zi, xi]]; V[bb[o], zi[o], xi[o]] = rock[bb[o], zi[o], xi[o]]
    cov = np.zeros(sh, bool); G2 = ground(V); cov[zi, xi] = G2[zi, xi] > fl[k]+3; W_['굴'] = k; pat = field(rng, sh, 4.)
    mo = k & cov & (pat > .1); V[fl[mo], np.nonzero(mo)[0], np.nonzero(mo)[1]] = np.where(rng.random(int(mo.sum())) < .7, R('moss_block'), R('mossy_cobblestone')); cz, cx = np.nonzero(k & cov)
    vb = [R('cave_vines_plant', berries=b) for b in ('true', 'false')]; tip = R('cave_vines', age='25', berries='true'); lich = R('glow_lichen', down='false', east='false', north='false', south='false', up='true', waterlogged='false', west='false')
    for z, x in zip(cz, cx):
        f = fl[z, x]; col = V[f+1:f+24, z, x]; s = np.nonzero(col != AIR)[0]
        if not len(s): continue
        ce = f+1+int(s[0]); h = ce-f-1; p = rng.random()
        if not T['ground'][V[ce, z, x]] : continue
        if h >= 7 and p < .045:
            ln = int(rng.integers(1, min(4, h-4)+1))
            for q in range(1, ln): V[ce-q, z, x] = vb[int(rng.random() < .4)]
            V[ce-ln, z, x] = tip
        elif p < .13: V[ce-1, z, x] = lich
        elif p > .93 and V[f, z, x] == R('moss_block'): V[f+1, z, x] = R('moss_carpet')
    # 길의 흔적 조각(이어진 길 아님): 굵은 무리로만
    pn = field(rng, sh, 5.); top = ground(V); wear = np.zeros(sh, bool)
    for q in W_['run']:
        Q, h = q['Q'], q['h']; m = q['mask'] & chg & ~k; wear |= m
        for i in range(24, len(Q)-12, 62):                                              # 돌무더기 표식
            d = Q[min(i+3, len(Q)-1)]-Q[i-3]; d = d/np.hypot(*d); z, x = np.rint(Q[i]+np.array([d[1], -d[0]])*(q['w'][i]-.4)).astype(int); y = top[z, x]
            if k[z, x] or not chg[z, x] or V[y+1, z, x] not in (AIR, R('short_grass'), R('fern')) or V[y+2, z, x] != AIR: continue
            V[y+1, z, x] = R('mossy_cobblestone'); V[y+2, z, x] = R('cobblestone_wall', east='none', north='none', south='none', up='true', waterlogged='false', west='none')
    zi, xi = np.nonzero(wear & (pn > .75)); y = top[zi, xi]; ok = np.isin(V[y, zi, xi], [GR, R('stone'), R('andesite'), R('tuff')]); zi, xi, y = zi[ok], xi[ok], y[ok]; V[y, zi, xi] = np.where(rng.random(len(y)) < .62, R('coarse_dirt'), R('gravel')); a = V[y+1, zi, xi]; pl = T['plant'][a]; V[y[pl]+1, zi[pl], xi[pl]] = AIR
    zi, xi = np.nonzero(wear & (pn < .2)); y = top[zi, xi]; ok = np.isin(V[y, zi, xi], [R('stone'), R('andesite'), R('tuff'), R('cobblestone'), R('gravel')]); zi, xi, y = zi[ok], xi[ok], y[ok]; V[y, zi, xi] = GR; V[y-1, zi, xi] = R('dirt')
    # 여울 디딤돌: 골짜기 동쪽 둑 ↔ 서쪽 산 길 어귀
    W = R('water', level='0'); zc = 3856; ln = V[-14-y0, zc-z0-6:zc-z0+7]; row = np.nonzero(V[-14-y0, zc-z0] == W)[0]; row = row[(row+x0 > 1740) & (row+x0 < 1815)]
    for x in range(row.min()-1, row.max()+2):
        if x % 3 == 0: continue                                       # 디딤돌 사이 한 칸 물
        c_ = zc+1.6*np.sin(x/2.6)
        for z in range(int(np.floor(c_-1)), int(np.floor(c_+1))+1):
            for y in (-14, -15, -16):                                 # 바닥에서 선 돌
                if V[y-y0, z-z0, x] == W: V[y-y0, z-z0, x] = R(('mossy_cobblestone', 'cobblestone', 'andesite', 'stone')[int(rng.integers(4))])
def main(nm, kind):
    c = PK[kind]; V = snap('쌍둥이').copy(); V0 = V.copy(); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); rng = np.random.default_rng(27)
    G = (ground(V)+y0).astype(float); sh = G.shape; zz, xx = np.mgrid[z0:z1, x0:x1].astype(float); zs = np.arange(z0, z1); yy = np.arange(y0, y1)[:, None, None]
    RX = PI([3440, 3600, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3798, 3815, 3835, 3855, 3875, 3900, 3920, 3950, 3980, 4010, 4176], [1784, 1784, 1786, 1786, 1788, 1797, 1798.5, 1796, 1792.5, 1786, 1785, 1779, 1772, 1770, 1775, 1784, 1786, 1788, 1789, 1790, 1790])(zs)
    VX = ndi.gaussian_filter1d(RX, 14)+4        # 골짜기 가운데(강 동쪽 둑이 조금 넓음)
    # 두 산: 정상에서 뻗는 굽은 능선
    F_ = np.full(sh, -99.)
    for q, (px, pz, ph, sl) in enumerate((c['W'], c['E'])):
        wx, wz = xx-px+field(rng, sh, 11, 5.), zz-pz+field(rng, sh, 11, 5.); r = np.hypot(wx, wz); a = np.arctan2(wz, wx)+field(rng, sh, 26, .22)
        k = .5+.5*np.cos(a*3+(.7, 2.1)[q]); k2 = .5+.5*np.cos(a*7+(1.9, .4)[q]); rid = (k**2)*.34+(k2**2)*.14; hh = ph-sl*(1.16-rid)*np.maximum(np.sqrt(r*r+30)-6.5, 0)-np.clip(r-62, 0, 200)**2*.022; F_ = np.maximum(F_, hh)
    amp = np.clip((F_+10)/50, 0, 1); rib = 1-np.abs(field(rng, sh, 8)); fine = field(rng, sh, 1.7, 1.0)+2.0*np.round(field(rng, sh, 4.5)); F_ = F_+amp*(rib*4+fine-2)
    peak = np.minimum(np.hypot(xx-c['W'][0], zz-c['W'][1]), np.hypot(xx-c['E'][0], zz-c['E'][1])); 
    # 골짜기: 바닥 → 너덜 비탈 → 벼랑. 폭·기울기가 자리마다 다름
    d = np.abs(xx-VX[:, None]+field(rng, sh, 10, 4.)); d = d+(kind == '오름')*field(rng, sh, 21, 11.)*np.clip((d-14)/30, 0, 1); w = c['w']+np.interp(zs, [3640, 3720, 3800, 3850, 3900, 3990], [6, 0, 5, 16, 6, 8])[:, None]+field(rng, sh, 20, 3.); e = np.maximum(d-w, 0); t1 = 24+field(rng, sh, 16, 6.)
    CUT = -12+np.minimum(e, t1)*c['s1']+np.maximum(e-t1, 0)*(c['s2']+field(rng, sh, 14, .22))+np.clip(e/20, 0, 1)*((1-np.abs(field(rng, sh, 7)))*5+fine-1.5)
    zone = (zz > 3560) & (zz < 4040) & (xx > 1560) & (xx < 2040); CUT = CUT+np.clip(d-95, 0, 99)*4
    shelf = ndi.distance_transform_edt(~((((xx-1893)/60)**2+((zz-3868)/56)**2+field(rng, sh, 8, .06)) < 1)); F_ = F_-np.clip(1-shelf/10, 0, 1)*200; prot = shelf < 1; CUT = np.maximum(CUT, 60-1.6*np.maximum(shelf-3, 0)+field(rng, sh, 4, 2.))
    stairs = ndi.binary_dilation((T['art'][V] & (yy > 20)).any(0) & ((zz < 3700) | ((xx > 1822) & (zz > 3850))), iterations=3); prot |= ndi.binary_dilation((T['art'][V] & (yy < 45) & (yy > -13)).any(0) & ((zz > 3985) | (xx > 1935)), iterations=4); prot |= stairs | ndi.binary_dilation((V[-20-y0:] == R('dirt_path')).any(0) & (np.take_along_axis(V, (G.astype(int)-y0)[None], 0)[0] == R('dirt_path')), iterations=2) | ndi.binary_dilation((T['art'][V] & (yy < 20) & (yy >= G[None]-1)).any(0) & (np.hypot(xx-1770, zz-3853) > 66), iterations=2) | (ndi.binary_dilation(T['tree'][V].any(0), iterations=2) & (np.hypot(xx-1770, zz-3853) > 66)); pd = np.clip((ndi.distance_transform_edt(~prot)-1)/9, 0, 1); pd = pd*pd*(3-2*pd)
    river = T['water'][V[-14-y0]] & ((zz < 3796) | (zz > 3906)) & (np.abs(xx-RX[:, None]) < 16); wet = ndi.distance_transform_edt(~river)
    Gx = G.copy()
    if kind == '오름':                       # 능선에서 공중으로 내민 바위 판: 밑 빈 곳의 바닥을 땅으로 봄
        so = T['ground'][V]; Yi = np.arange(V.shape[0])[:, None, None]; ga = ~so & (Yi < (G-y0)[None]) & (Yi > 30); has = ga.any(0); tp = V.shape[0]-1-np.argmax(ga[::-1], 0); below = so & (Yi < tp[None]); fl_ = V.shape[0]-1-np.argmax(below[::-1], 0); slab = has & (tp-fl_ >= 3) & (G-y0-tp < 26) & (zz > 3690) & (zz < 3920) & (xx > 1640) & (xx < 1835); slab = ndi.binary_opening(slab, iterations=1); Gx = np.where(slab, np.minimum(fl_+y0, G), G); near = np.clip(1-ndi.distance_transform_edt(~slab)/22, 0, 1); near = np.clip(near*2.2, 0, 1); disk = np.hypot(*np.mgrid[-10:11, -10:11]) < 10.2; op = ndi.gaussian_filter(ndi.grey_opening(Gx, footprint=disk), 2.5); Gx = np.where((near > 0) & (G > 20), np.minimum(Gx, Gx+(op-Gx)*near), Gx); print('내민 판 열', int(slab.sum()))
    N = np.minimum(np.maximum(Gx, F_), CUT); basin = (np.hypot(xx-1770, zz-3853) < 62) & (G < 4); mw = np.interp(zs, [3780, 3815, 3850, 3885, 3915], [13, 17, 25, 18, 13])[:, None]+field(rng, sh, 12, 3.5); mw = mw-9*np.clip((xx-VX[:, None])/12, 0, 1); e2 = np.maximum(d-mw, 0); LL = -12+field(rng, sh, 9, .5)+e2*.45+np.minimum(e2, 40)**2*.028+np.clip(e2/8, 0, 1)*(rib*3+fine); reg = ndi.gaussian_filter((np.hypot(xx-1770, zz-3853) < 74).astype(float), 5); LL = np.where(reg > .02, LL-(1-np.clip(reg*1.6, 0, 1))*60, -99); N = np.maximum(N, np.minimum(LL, 96)-2.6*np.maximum(xx-1808+field(rng, sh, 7, 4.), 0)); basin = basin & (N < 30)
    N = np.where(zone, G+(N-G)*pd, G); ch0 = np.abs(N-G) > .6; touch = ndi.binary_dilation(ch0, iterations=2) & zone & ~prot; N = np.where(touch, .6*ndi.gaussian_filter(N, .9)+.4*N, G)
    N = np.where(wet < 4, np.where(G < 0, G, np.maximum(N, -13)), N); path = (V == R('dirt_path')).any(0) & (G < 0); N = np.where(path, G, N); med = ndi.median_filter(N, 25); spire = zone & (zz < 3985) & (d < 46+field(rng, sh, 6, 5.)) & (zz > 3640) & (N > med+4) & (N > -10); N = np.where(spire & ~path, np.maximum(med+1+field(rng, sh, 2, .6), -12), N); prot &= ~spire
    if kind == '오름': prot = prot | path; N, W_ = trails(N, G, c, rng, zz, xx, prot, V, T, x0, z0, y0)
    N = np.rint(N).astype(int); Gi = G.astype(int); chg = zone & ((N != Gi) | basin) & ~prot & ~path & ~((wet < 1) & (G < 0))
    # 재질
    ST, AN, TU, CO, MC, GV, DI, CA, MO, AIR = [R(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'gravel', 'dirt', 'calcite', 'moss_block', 'air')]; GR, W = R('grass_block', snowy='false'), R('water', level='0')
    q = np.clip(yy+(.32*(xx-1790)+.18*(zz-3780)+field(rng, sh, 14, 7.))[None]+300, 0, 899).astype(int); prof = field(rng, (900,), 6); up = lambda s, k: ndi.zoom(field(rng, (V.shape[0]//k+2, sh[0]//k+2, sh[1]//k+2), s), k, order=0)[:V.shape[0], :sh[0], :sh[1]]
    n4 = up(.8, 2); m3 = up(2.2, 2)+.45*prof[q]+.35*n4; rock = np.where(m3 > .75, AN, np.where(m3 < -.85, TU, np.where(n4 > 2.4, CA, ST))).astype(np.int32)
    slope = np.hypot(*np.gradient(ndi.gaussian_filter(N.astype(float), 1.5))); gn = field(rng, sh, 7)+field(rng, sh, 2.5, .35); grass = chg & ((gn-(slope-.8)*1.5 > 0) | ((N < 6) & (slope < .7))); tal = chg & ~grass & (ndi.gaussian_laplace(N.astype(float), 3.) > .5) & (field(rng, sh, 3) > .2)
    solid = T['ground'][V]; cutm = chg & (N < Gi); fil = chg[None] & (yy <= N[None]) & ~solid & ((yy > Gi[None]) | (yy > -12)); V[fil] = rock[fil]; V[cutm[None] & (yy > N[None])] = AIR
    hole = chg[None] & cutm[None] & (yy <= N[None]) & ~T['ground'][V] & (yy > N[None]-4); V[hole] = rock[hole]
    old = zone & (zz > 3792) & (zz < 3916) & (xx > 1705) & (xx < 1832) & ~river; T = C.tables(); lo = old[None] & (T['art'][V] | T['fluid'][V]) & (yy < 14) & (yy > -22); V[lo] = rock[lo]
    zi, xi = np.nonzero(chg); n = N[zi, xi]-y0; g, t = grass[zi, xi], tal[zi, xi]; V[n, zi, xi] = np.where(g, GR, np.where(t, np.where(rng.random(len(n)) < .5, GV, CO), rock[n, zi, xi]))
    for k in (1, 2): V[n-k, zi, xi] = np.where(g, DI, rock[n-k, zi, xi])
    # 옛 분지 자리 새 물길
    ch = zone & (zz > 3788) & (zz < 3918) & (np.abs(xx-RX[:, None]+field(rng, sh, 5, .9)) < 5.4+1.6*np.sin(zs/17.)[:, None]) & ~river; pn = field(rng, sh, 5)
    for y in range(-13, 6): V[y-y0][ch] = AIR
    for y in (-14, -15, -16): V[y-y0][ch] = W
    V[-17-y0][ch] = np.where(pn > .2, GV, ST)[ch]; bank = ndi.binary_dilation(ch, iterations=2) & ~ch & ~river & zone & (N < 0) & chg
    for y in range(-17, -13): V[y-y0][bank] = DI if y > -16 else ST
    V[-13-y0][bank] = np.where(pn > .8, GV, GR)[bank]
    for y in range(-12, 0): V[y-y0][bank] = AIR
    # 풀·꽃, 받침 없는 풀 걷기
    T = C.tables(); nr = ndi.binary_dilation(chg | ch, iterations=3)[None]
    for _ in range(3): pl = T['plant'][V] & nr; bad = pl.copy(); bad[1:] &= T['air'][V[:-1]]; hang = np.array([any(u in s for u in ('vine', 'lichen')) for s in io.REG.names]+[False])[V]; bad &= ~hang | cutm[None]; V[bad] = AIR
    top = ground(V); zi, xi = np.nonzero(chg | bank); y = top[zi, xi]; ok = (V[y, zi, xi] == GR) & (V[y+1, zi, xi] == AIR); p = rng.random(len(y)); pat = field(rng, sh, 10)[zi, xi]; fl = np.array([R('dandelion'), R('azure_bluet'), R('oxeye_daisy')]); v = np.where(p < .44, R('short_grass'), np.where(p < .51, R('fern'), np.where(p < .53, R('bush'), AIR))); v = np.where((p > .57) & (p < .63) & (pat > .6), fl[rng.integers(0, 3, len(y))], v); V[y[ok]+1, zi[ok], xi[ok]] = v[ok]
    if kind == '오름': dress(V, W_, N, chg, rock, rng, x0, z0, y0)
    # 이웃이 하나도 없는 칸(허공에 남은 덩굴·풀·조각) 걷기
    T = C.tables(); a = ~T['air'][V]; nb = np.zeros(V.shape, np.int8)
    for ax in (0, 1, 2):
        for q_ in (1, -1): nb += np.roll(a, q_, ax)
    ap = np.broadcast_to(nr, a.shape) & ~T['tree'][V]; la, _ = ndi.label(a, np.ones((3, 3, 3))); ca = np.bincount(la.ravel()); lone = ap & a & ((nb == 0) | (ca[la] < 12)); print('외톨이', int(lone.sum()), {io.REG.names[i]: int((V[lone] == i).sum()) for i in np.unique(V[lone])}); hv = np.array([any(u in s for u in ('vine', 'lichen')) for s in io.REG.names]+[False])[V]; side = np.zeros(V.shape, bool); so = T['ground'][V] | T['tree'][V]
    for ax, q_ in ((1, 1), (1, -1), (2, 1), (2, -1), (0, -1)): side |= np.roll(so, q_, ax)
    loose = hv & nr & ~side; loose[:-1] &= ~hv[1:]; V[lone | loose] = AIR
    for _ in range(2): T = C.tables(); pl = T['plant'][V] & nr & ~hang_(V); pl[1:] &= T['air'][V[:-1]] | T['plant'][V[:-1]] & (V[:-1] == V[1:]) & False; V[pl] = AIR
    if kind == '오름': T = C.tables(); q_ = ndi.binary_dilation(chg, iterations=1)[None] & T['art'][V0] & (V == V0) & (yy > 70) & (yy < 90) & (np.abs(xx-1709) < 18)[None] & (np.abs(zz-3714) < 14)[None]; print('옛 계단 조각 걷음', int(q_.sum())); V[q_] = AIR
    # 떠 남은 돌 조각 걷기
    T = C.tables(); s = ~(T['air'][V] | T['plant'][V] | T['fluid'][V]); lab, m = ndi.label(s, np.ones((3, 3, 3))); cn = np.bincount(lab.ravel()); cn[0] = 0; cn[np.unique(lab[0])] = 0; b0 = ~(T['air'][V0] | T['plant'][V0] | T['fluid'][V0]); l0, m0 = ndi.label(b0, np.ones((3, 3, 3))); c0 = np.bincount(l0.ravel()); c0[0] = 0; c0[np.unique(l0[0])] = 0; new = (cn[lab] > 0) & ~(c0[l0] > 0); V[new] = AIR
    np.savez(ED/f'길_{nm}.npz', **({'mask': np.any([q['mask'] for q in W_['run']], 0) | ndi.binary_dilation(W_['굴'], iterations=1), **{f'q{i}': np.c_[q['Q'], q['h']] for i, q in enumerate(W_['run'])}} if kind == '오름' else {})); df = V != V0; print(nm, kind, '바뀐 칸', int(df.sum()), '열', int(df.any(0).sum()), '걷은 조각', int(new.sum()), '최고', int(ground(V).max())+y0, flush=True); u, i = np.unique(V, return_inverse=True); np.savez_compressed(ED/f'새_{nm}.npz', v=i.reshape(V.shape).astype(np.uint16), keys=np.array([io.REG.keys[k] for k in u]))
OPT = [float(q) for q in sys.argv[3:]] or [1.2, .24, 3856]; M.FILL = OPT[0]; main(*sys.argv[1:3])
