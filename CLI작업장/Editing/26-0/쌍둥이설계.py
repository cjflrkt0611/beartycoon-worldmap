"""26-0 쌍둥이 산: 보스 제단(룬 원판·해자)을 걷고 두 봉우리 사이 협곡·분지를 메워 안부(말안장)로 이어진 한 산으로.
강과 통로는 산 밑 물동굴로 남김. 쌍둥이설계.py <이름> <안부 높이>  → 새_<이름>.npz (칸 배열은 지금과 같은 상자)"""
import sys; from 공통 import *
def field(rng, sh, s, amp=1.): a = ndi.gaussian_filter(rng.standard_normal(sh), s, mode='nearest'); return a/a.std()*amp
def build(saddle=112, seed=26, V=None):
    V = (snap('쌍둥이') if V is None else V).copy(); V0 = V.copy(); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); rng = np.random.default_rng(seed)
    G = (ground(V)+y0).astype(float); sh = G.shape; zz, xx = np.mgrid[z0:z1, x0:x1].astype(float)
    zs = np.arange(z0, z1)
    # 가운데선(골): 협곡 바닥 가운데를 따르되 굽힘
    cz = [3440, 3620, 3660, 3700, 3740, 3775, 3800, 3840, 3880, 3910, 3950, 3990, 4176]; cx = [1786, 1790, 1797, 1800, 1801, 1796, 1789, 1779, 1778, 1784, 1789, 1791, 1791]
    k = saddle/112.; hz = [3440, 3655, 3662, 3669, 3680, 3704, 3738, 3768, 3782, 3806, 3840, 3880, 3920, 3948, 3957, 3963, 3980, 4176]; hy = [-60, -40, -14, 14, 27, 52*k, 86*k, 108*k, saddle, 104*k, 82*k, 60*k, 38, 20, 11, -14, -40, -80]
    from scipy.interpolate import PchipInterpolator as PI
    CX = PI(cz, cx)(zs)+3.5*np.sin(zs/23.)+2*np.sin(zs/9.7+1); CY = PI(hz, hy)(zs)
    A = np.interp(zs, [3640, 3700, 3775, 3830, 3900, 3990], [.75, .8, 1.15, .62, .55, .5]); d = np.abs(xx-CX[:, None]+field(rng, sh, 9, 4.)); b = np.interp(zs, [3640, 3700, 3775, 3830, 3990], [16, 12, 9, 22, 20])[:, None]
    zw = np.clip(zs[:, None]+field(rng, sh, 9, 5.)+field(rng, sh, 4, 1.6)+.12*(xx-1796)*np.sign(3780-zz), 3440, 4175); C2 = PI(hz, hy)(zw); S = C2+A[:, None]*(np.sqrt(d*d+b*b)-b)
    # 테두리보다 높이 쌓지 않게: 큰 붓으로 메운 높이(양옆 낮은 쪽 테두리)를 넘지 않음
    g2 = G[::4, ::4]; a_, b_ = np.mgrid[-15:16, -15:16]; disk = a_*a_+b_*b_ <= 15.5**2
    from scipy.ndimage import grey_dilation, grey_erosion
    oct_ = lambda f, h: f(f(h, size=(1, 1)), footprint=disk)
    cl = oct_(grey_erosion, oct_(grey_dilation, g2)); cl = np.repeat(np.repeat(cl, 4, 0), 4, 1)[:sh[0], :sh[1]]; cl = ndi.gaussian_filter(cl, 5)
    lim = np.interp(zs, [3700, 3790, 3830, 3900, 3940], [44, 52, 66, 60, 48])[:, None]; S = np.minimum(S, cl+3)-np.clip((d-lim)/10, 0, 6)**2*6
    shelf = ndi.distance_transform_edt(~((((xx-1893)/54)**2+((zz-3868)/54)**2+field(rng, sh, 8, .08)) < 1)); S = S-np.clip(1-shelf/16, 0, 1)**2*60
    # 능선·골 결: 굽은 갈래 + 잔기복(높이에 따라)
    r = 1-np.abs(field(rng, sh, 13)); r2 = 1-np.abs(field(rng, sh, 6)); amp = np.clip((S+16)/40, .25, 1); w1, w2 = field(rng, sh, 10, 6.), field(rng, sh, 10, 6.); lx = xx-CX[:, None]+w1
    rib = np.zeros(sh)
    for p_, a_r in ((17., 6.5), (8.3, 2.6)): rib += a_r*(1-2*np.abs(np.sin(np.pi*(lx/p_+field(rng, sh, 22, .35)))))      # 비탈을 타고 내려가는 굽은 바위 갈비
    led = field(rng, sh, 5); S = S+amp*(rib*np.interp(zs, [3680, 3770, 3800, 3840, 3950], [1, .7, .7, .45, .8])[:, None]+r*3.2+r2*2.4+field(rng, sh, 1.6, 1.0)+2.2*np.round(led)-1.5)
    zone = (xx > 1690) & (xx < 1862) & (zz > 3636) & (zz < 4000)
    # 벽 위쪽 깎기: 골에서 멀어질수록 가파르게 오르는 V보다 튀어나온 벽만. 정상 둘레 14칸·선반은 그대로
    keep = (np.hypot(xx-1749, zz-3775) < 15) | (np.hypot(xx-1838, zz-3787) < 14) | ((xx > 1826) & (zz > 3804))
    cut = C2+7+field(rng, sh, 7, 3.)+(1.75+field(rng, sh, 12, .18))*np.maximum(d-7, 0); fade = np.clip((zz-3688)/30, 0, 1)*np.clip((3850-zz)/30, 0, 1); cut = cut+(1-fade)*300; rim = zone & ~keep & (d < 74) & (zz > 3800) & (zz < 3925) & (xx < 1800); cut = np.where(rim, np.minimum(cut, S+9+field(rng, sh, 5, 3.)+np.clip(74-d, 0, 30)*0+np.clip(d-46, 0, 40)*.75), cut); cutm = zone & ~keep & (G > cut) & (d < 74)
    N = G.copy(); N = np.where(cutm, np.maximum(cut, S), N); fillm = zone & (S > N); N = np.where(fillm, S, N); 
    near = ndi.binary_dilation(fillm, iterations=9) & zone & ~keep; near |= (xx > 1734) & (xx < 1786) & (zz > 3690) & (zz < 3740)      # 남은 좁은 틈·네모 홈 메움
    k_ = np.hypot(*np.mgrid[-7:8, -7:8]) <= 7.5; nc = grey_erosion(grey_dilation(N, footprint=k_), footprint=k_)+field(rng, sh, 2, .8)-1; m_ = near & (nc > N+1.5) & (shelf > 3); N = np.where(m_, nc, N); fillm |= m_
    e = ndi.gaussian_filter(N, .9); touch = ndi.binary_dilation(cutm | fillm, iterations=2) & zone & ~keep; art0 = ndi.binary_dilation((T['art'][V]).any(0) & (G > 10), iterations=3); touch &= ~art0; cutm &= ~art0
    N = np.where(touch, e*.6+N*.4, G); N = np.rint(N).astype(int); chg = touch & ((N != G) | fillm)
    # 물동굴: 옛 협곡 바닥 위 아치 속만 비워 둠
    wt = -14; RX = PI([3600, 3640, 3660, 3680, 3700, 3720, 3740, 3760, 3780, 3798, 3815, 3835, 3855, 3875, 3900, 3920, 3950, 3980, 4010], [1784, 1786, 1786, 1788, 1797, 1798.5, 1796, 1792.5, 1786, 1785, 1779, 1772, 1770, 1775, 1784, 1786, 1788, 1789, 1790])(zs)
    PX = RX+np.interp(zs, [3640, 3700, 3790, 3850, 3900, 3990], [12, 9, 9, 4, 5, 3]); hw = np.interp(zs, [3640, 3700, 3790, 3820, 3850, 3880, 3910, 3990], [22, 17, 14, 21, 26, 21, 15, 20])+field(rng, (len(zs),), 7, 1.6); ch = np.interp(zs, [3640, 3680, 3720, 3780, 3850, 3900, 3990], [30, 22, 17, 16, 27, 17, 24])+field(rng, (len(zs),), 8, 2.)
    yy = np.arange(y0, y1)[:, None, None]; u = np.abs(xx-PX[:, None]+field(rng, sh, 4, 1.4))/hw[:, None]; arch = (-13+ch[:, None]*np.sqrt(np.clip(1-u**2.3, 0, None))+field(rng, sh, 2.5, .8)); 
    rv = T['water'][V[-14-y0]] & zone & ((zz < 3796) | (zz > 3906)) & (np.abs(xx-RX[:, None]) < 16)      # 지금 강: 위 9칸은 늘 비움
    rv2 = ndi.distance_transform_edt(~rv); arch = np.maximum(arch, np.where(rv2 < 3, -13+9.5-rv2*2, -99)); u = np.where(rv2 < 3, np.minimum(u, .9), u)
    lowr = (rv2 < 5) & (N < -2); N = np.where(lowr, G.astype(int), N); chg &= ~lowr; fillm &= ~lowr      # 물동굴 입 앞 강은 그대로
    gr = T['ground'][V]; opened = ~gr; inside = opened & (yy <= N[None]) & zone[None]
    # 협곡에서 이어진 빈칸만 메움(산 속 다른 굴은 그대로)
    lab, n = ndi.label(opened & zone[None] & (yy <= np.maximum(N, S.astype(int))[None])); core = set(np.unique(lab[:, 3700-z0:3900-z0:7, 1770-x0:1812-x0:3]))-{0}; inside &= np.isin(lab, list(core))
    cave = (yy < arch[None]) & (u < 1)[None] & zone[None] & (yy > -14-3); fill = inside & ~cave & ((yy > G[None]) | (d < 42)[None])
    fill |= opened & (yy <= N[None]) & (m_ & (N > G))[None] & (yy > G[None]) & (yy > 20) & ~cave
    return dict(V=V, V0=V0, G=G.astype(int), N=N, S=S, chg=chg, fill=fill, cave=cave, RX=RX, rv=rv, PX=PX, zone=zone, cutm=cutm & touch, u=u, arch=arch, rng=rng, sh=sh, hw=hw)
def paint(D):
    V, N, G, rng, sh = D['V'], D['N'], D['G'], D['rng'], D['sh']; x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; T = C.tables(); yy = np.arange(y0, y1)[:, None, None]; zz, xx = np.mgrid[z0:z1, x0:x1]; zone = D['zone']
    ST, AN, TU, CO, MC, GV, DI, GR, AIR, W, MO = [R(n) for n in ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'gravel', 'dirt')]+[R('grass_block', snowy='false'), R('air'), R('water', level='0'), R('moss_block')]
    # 기울어진 바위 층(같은 간격 띠 아님)
    st = yy+(.32*(xx-1790)+.18*(zz-3780)+field(rng, sh, 14, 7.))[None]; q = np.clip(st*1.0+300, 0, 899).astype(int); prof = field(rng, (900,), 6); n3 = ndi.zoom(field(rng, (V.shape[0]//4+2, sh[0]//4+2, sh[1]//4+2), 1.3), 4, order=1)[:V.shape[0], :sh[0], :sh[1]]; n4 = ndi.zoom(field(rng, (V.shape[0]//2+2, sh[0]//2+2, sh[1]//2+2), .8), 2, order=0)[:V.shape[0], :sh[0], :sh[1]]
    m3 = n3+.45*prof[q]+.35*n4; CA = R('calcite'); rock = np.where(m3 > .75, AN, np.where(m3 < -.85, TU, np.where((n4 > 2.3), CA, ST))).astype(np.int32)
    slope = np.hypot(*np.gradient(ndi.gaussian_filter(N.astype(float), 1.5))); gn = field(rng, sh, 7)+field(rng, sh, 2.5, .35)
    grass = D['chg'] & (gn-(slope-.8)*1.5 > .0); lap = ndi.gaussian_laplace(N.astype(float), 3.); tal = D['chg'] & ~grass & (lap > .55) & (field(rng, sh, 3) > .4)
    # 1) 깎기
    chg = D['chg']; cutc = chg & (N < G); V[(yy > N[None]) & cutc[None]] = AIR
    # 2) 메우기(물동굴 아치 밖)
    f = D['fill']; V[f] = rock[f]
    lowart = zone[None] & T['art'][V] & (yy < 6) & ((zz > 3792) & (zz < 3916) & (xx > 1708) & (xx < 1828))[None]; V[lowart] = rock[lowart]      # 룬 원판·둘레 돌벽돌
    # 3) 겉 재질
    zi, xi = np.nonzero(chg); n = N[zi, xi]-y0; g = grass[zi, xi]; t = tal[zi, xi]; rr = rock[n, zi, xi]
    V[n, zi, xi] = np.where(g, GR, np.where(t, np.where(rng.random(len(n)) < .55, GV, CO), rr)); 
    for q_ in (1, 2): V[n-q_, zi, xi] = np.where(g, DI, rock[n-q_, zi, xi])
    a = V[n+1:, :, :] if False else None
    for h in range(1, 4): b = V[np.minimum(n+h, V.shape[0]-1), zi, xi]; m = T['plant'][b]; V[(n+h)[m], zi[m], xi[m]] = AIR
    sg, fe, bu = R('short_grass'), R('fern'), R('bush'); fl = [R('dandelion'), R('azure_bluet'), R('oxeye_daisy')]; pat = field(rng, sh, 10); p = rng.random(len(n)); ok = g & (V[n+1, zi, xi] == AIR)
    c = np.where(p < .46, sg, np.where(p < .53, fe, np.where(p < .555, bu, AIR))); fm = (p > .57) & (p < .62) & (pat[zi, xi] > .7); c = np.where(fm, np.array(fl)[rng.integers(0, 3, len(n))], c); V[(n+1)[ok], zi[ok], xi[ok]] = c[ok]
    # 받침 없는 풀·눈 걷기(바뀐 곳 둘레)
    nr = ndi.binary_dilation(chg | D['fill'].any(0), iterations=3); pl = T['plant'][V] & nr[None]; hang = np.array(['vine' in n_ or 'lichen' in n_ or 'roots' in n_ or 'dripstone' in n_ for n_ in io.REG.names]+[False])[V]
    for _ in range(3): bad = pl & ~hang; bad[1:] &= T['air'][V[:-1]] | (T['fluid'][V[:-1]] & (yy[1:] > -13)); V[bad] = AIR; pl &= ~bad
    # 4) 분지 자리 물길(폭 9~12)과 동굴 바닥
    zc = np.arange(z0, z1); D['ch'] = ch = zone & (zz > 3790) & (zz < 3918) & (np.abs(xx-D['RX'][:, None]+field(rng, sh, 5, .8)) < 5.2); lowz = zone & (zz > 3786) & (zz < 3916) & (D['u'] < 1.12) & ~D['rv']; 
    fl_ = lowz & ~ch; ii = -13-y0; pn = field(rng, sh, 6); mat = np.where(pn > 1.0, GV, np.where(pn < -1.1, MO, ST)); lev = V[ii]
    V[ii][fl_] = mat[fl_]; V[ii-1][fl_ & (V[ii-1] == W)] = ST; 
    for yb in range(-17, -14+1): V[yb-y0][fl_ & T['fluid'][V[yb-y0]]] = ST
    V[ii][ch] = AIR
    for yb in (-14, -15, -16): V[yb-y0][ch] = W
    V[-17-y0][ch] = np.where(pn > .3, GV, ST)[ch]
    # 아치 밖에 남은 옛 해자 물 → 돌
    old = zone & (zz > 3796) & (zz < 3908) & ~ch & ~D['rv']; 
    for yb in range(-20, -13): m = old & T['fluid'][V[yb-y0]]; V[yb-y0][m] = ST
    # 5) 동굴 안: 이끼·종유석·빛 이끼·빛 열매 덩굴
    air = T['air'][V]; roof = (yy > N[None]); cav = air & D['cave'] & (yy < N[None]-3); D['cav'] = cav
    up = np.zeros_like(cav); up[:-1] = cav[:-1] & ~air[1:]; ci = np.argwhere(up & (yy > -6)); rng.shuffle(ci); used = np.zeros(sh, bool); nv = nd = 0
    BV = lambda **k: R('cave_vines', **k); BP = lambda **k: R('cave_vines_plant', **k)
    for y, z, x in ci:
        if used[max(0, z-6):z+7, max(0, x-6):x+7].any() or nv > 60: continue
        L_ = int(rng.integers(2, 6)); 
        if not cav[y-L_-2:y+1, z, x].all(): continue
        for j in range(L_): V[y-j, z, x] = BV(age='25', berries='true') if j == L_-1 else BP(berries='true' if rng.random() < .5 else 'false')
        used[z, x] = True; nv += 1
    PD = lambda t, d: R('pointed_dripstone', thickness=t, vertical_direction=d, waterlogged='false'); DB = R('dripstone_block'); used2 = used.copy()
    for y, z, x in ci:
        if used2[max(0, z-3):z+4, max(0, x-3):x+4].any() or nd > 110: continue
        if not cav[y-4:y+1, z, x].all(): continue
        V[y+1, z, x] = DB; s = ['frustum', 'tip'] if rng.random() < .6 else ['middle', 'frustum', 'tip'] if False else ['tip']
        for j, t_ in enumerate(s): V[y-j, z, x] = PD(t_, 'down')
        used2[z, x] = True; nd += 1
    D['nv'], D['nd'] = nv, nd; return V
if __name__ == '__main__':
    nm, sd = sys.argv[1], float(sys.argv[2]); D = build(sd); V = paint(D); d = V != D['V0']; print(nm, '바뀐 칸', int(d.sum()), '열', int(d.any(0).sum()), '메움', int(D['fill'].sum()), '깎은 열', int((D['chg'] & (D['N'] < D['G'])).sum()), '덩굴', D['nv'], '종유석', D['nd'])
    u, i = np.unique(V, return_inverse=True); np.savez_compressed(ED/f'새_{nm}.npz', v=i.reshape(V.shape).astype(np.uint16), keys=np.array([io.REG.keys[k] for k in u]), N=D['N'], chg=D['chg'], ch=D['ch'], cav=np.packbits(D['cav']))

