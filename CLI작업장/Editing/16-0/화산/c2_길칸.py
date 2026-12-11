"""16-0 화산 길 칸 설계(읽기만). 길노선.json(c1) → 1칸 단위 길(큰길 4, 가지 3, 가장자리 잡음) → 높이(노선 따라 부드럽게,
깎기 4·쌓기 3 안, 한 칸에 1단까지) → 블록(재질 안 A/B/C, 한 단 오름 = 반블록, 가파른 곳(1:1.7보다 급함) = 계단) → 길 둑(밖 1–3칸, 1:1).
+ 화산 안 흙길(마을 안 + R4 가운데 화산 지면 위 구간) → 같은 재질. 건물·폐레일·물·용암·나무 줄기 열은 건너뜀.
인자: 재질 안(A|B|C). 출력: 길설계_<안>.npz/json (X,Y,Z,B,A + 열쇠), 길칸_<안>.npz(그림용 길 칸·높이)"""
import sys, json, math, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
OPT = sys.argv[1] if len(sys.argv) > 1 else 'B'
J = json.load(open(hc.HERE/'길노선.json', encoding='utf8'))
AX0, AZ0, AX1, AZ1 = J['상자']; SZ, SX = AZ1-AZ0, AX1-AX0
d = np.load(hc.HERE/'판독.npz'); BX, BZ = [int(v) for v in d['origin']]
sl = (slice(AZ0-BZ, AZ1-BZ), slice(AX0-BX, AX1-BX))
HG = d['HG'][sl].astype(np.float32)
BIOK = json.load(open(hc.HERE/'판독_표.json', encoding='utf8'))
keys0 = BIOK['keys'] if 'keys' in BIOK else BIOK['열쇠']
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32), sig); return a/(a.std()+1e-6)
# ---------------------------------------------------------------- 재질 안
PAL = {
 'A': dict(이름='반들 흑암 + 흑암 벽돌', main=[('polished_blackstone', .55), ('polished_blackstone_bricks', .27), ('cracked_polished_blackstone_bricks', .08), ('blackstone', .10)],
           slab='polished_blackstone_slab', stairs='polished_blackstone_stairs', edge=[('blackstone', .5), ('gravel', .25), ('basalt[axis=y]', .25)], fill='stone'),
 'B': dict(이름='반들 현무암 + 매끈한 현무암, 흑암 반블록', main=[('polished_basalt[axis=y]', .55), ('smooth_basalt', .25), ('polished_blackstone', .12), ('basalt[axis=y]', .08)],
           slab='polished_blackstone_slab', stairs='polished_blackstone_stairs', edge=[('gravel', .4), ('basalt[axis=y]', .3), ('tuff', .3)], fill='stone'),
 'C': dict(이름='반들 안산암 + 돌 벽돌', main=[('polished_andesite', .5), ('stone_bricks', .22), ('andesite', .14), ('cracked_stone_bricks', .14)],
           slab='polished_andesite_slab', stairs='polished_andesite_stairs', edge=[('gravel', .4), ('andesite', .4), ('cobblestone', .2)], fill='stone'),
}
P = PAL[OPT]
def pick(lst, u):
    acc = 0
    for k, w in lst:
        acc += w
        if u < acc: return k
    return lst[-1][0]
def mk(k):
    k = k if k.startswith('minecraft:') else 'minecraft:'+k
    return k
# ---------------------------------------------------------------- 1) 중심선 다듬기 + 칸
seed = np.zeros((SZ, SX), bool); RID = np.full((SZ, SX), -1, np.int32); SS = np.zeros((SZ, SX), np.float32); WW = np.zeros((SZ, SX), np.float32)
routes = []
for k, r in enumerate(J['노선']):
    pts = np.array(r['점'], np.float32)
    if len(pts) > 8:
        sm = np.stack([nd.gaussian_filter1d(pts[:, 0], 4.5, mode='nearest'), nd.gaussian_filter1d(pts[:, 1], 4.5, mode='nearest')], 1)
        w8 = np.clip(np.minimum(np.arange(len(pts)), np.arange(len(pts))[::-1])/7.0, 0, 1)[:, None]
        pts = pts*(1-w8)+sm*w8
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = int(np.ceil(np.abs(b-a).max()*2))+1
        for t in np.linspace(0, 1, n+1)[1:]: dense.append(a+(b-a)*t)
    dense = np.array(dense)
    seg = np.hypot(*np.diff(dense, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    cx = np.round(dense[:, 0]).astype(int)-AX0; cz = np.round(dense[:, 1]).astype(int)-AZ0
    # 앞 노선과 겹치는 앞부분 잘라냄(갈림목)
    start = 0
    if k > 0:
        while start < len(cx)-1 and seed[max(cz[start]-2, 0):cz[start]+3, max(cx[start]-2, 0):cx[start]+3].any(): start += 1
    routes.append(dict(k=k, 이름=r['이름'], 종류=r['종류'], 계단=r['계단'], cx=cx, cz=cz, s=s, start=start, w=4 if r['종류'] == '큰길' else 3))
    for i in range(start, len(cx)):
        if not seed[cz[i], cx[i]]:
            seed[cz[i], cx[i]] = True; RID[cz[i], cx[i]] = k; SS[cz[i], cx[i]] = s[i]; WW[cz[i], cx[i]] = routes[-1]['w']
dist, (iz, ix) = nd.distance_transform_edt(~seed, return_indices=True)
wn = noise(3.0, 1611)
ROAD = dist <= WW[iz, ix]/2-0.2+0.30*wn
ROAD = nd.binary_closing(ROAD, np.ones((3, 3))) | seed
# 용암 2칸 안은 길에서 뺌(다듬은 중심선이 굽이를 질러 용암에 붙는 곳)
LSURF = (d['LN'][sl] > 0) & (d['LTOP'][sl] >= d['HG'][sl]-5)
LGUARD = nd.binary_dilation(LSURF, iterations=2)
lava_cut = int((ROAD & LGUARD).sum()); ROAD &= ~LGUARD
NR = RID[iz, ix]; NS = SS[iz, ix]
_cut_conf = None
# ---------------------------------------------------------------- 2) 높이(노선마다)
RPmap = {}
lavaN = (d['LN'][sl] > 0) & (d['LTOP'][sl] >= d['HG'][sl]-3)
for r in routes:
    cx, cz, s = r['cx'], r['cz'], r['s']; st = r['start']
    h = HG[cz, cx].astype(np.float64)
    # 물·용암 열(높이 없음 처리) — 이웃 값으로
    bad = h < -500
    if bad.any(): h[bad] = np.interp(np.nonzero(bad)[0], np.nonzero(~bad)[0], h[~bad])
    pin = None
    if st > 0:
        j = st-1
        pin = float(np.round(HG[cz[j], cx[j]]))
        for q in routes[:r['k']]:
            if (q['k'], cz[j], cx[j]) in RPmap: pin = RPmap[(q['k'], cz[j], cx[j])]; break
        else:
            # 앞 노선의 가장 가까운 칸 높이
            best = None
            for q in routes[:r['k']]:
                dd = (q['cx']-cx[j])**2+(q['cz']-cz[j])**2; i0 = int(np.argmin(dd))
                if best is None or dd[i0] < best[0]: best = (dd[i0], q['RP'][i0])
            pin = best[1]
    smax = np.full(len(h), 1.0 if r['계단'] == 'yes' else 0.34)
    for rnd in range(3):
        Pp = nd.gaussian_filter1d(h, 4.0, mode='nearest')
        for it in range(60):
            Pp = np.clip(Pp, h-4, h+3)
            endz = s >= s[-1]-12                     # 노선 끝 12칸은 땅을 따름(성문 앞 등 목적지 높이)
            Pp[endz] = np.clip(Pp[endz], h[endz]-1, h[endz]+0.4)
            if pin is not None: Pp[:st+1] = pin
            for i in range(1, len(Pp)):
                ds = s[i]-s[i-1]; Pp[i] = np.clip(Pp[i], Pp[i-1]-smax[i]*ds, Pp[i-1]+smax[i]*ds)
            for i in range(len(Pp)-2, -1, -1):
                ds = s[i+1]-s[i]; Pp[i] = np.clip(Pp[i], Pp[i+1]-smax[i+1]*ds, Pp[i+1]+smax[i+1]*ds)
        viol = np.maximum(h-4-Pp, Pp-(h+3))
        if (viol <= 0.5).all(): break
        bad = nd.binary_dilation(viol > 0.5, iterations=14)
        smax = np.where(bad, np.minimum(smax*2.0, 1.0), smax)
    RP = np.round(Pp)
    # 한 칸에 1단까지(정수로 다시)
    for i in range(1, len(RP)):
        if abs(s[i]-s[i-1]) > 0 and abs(RP[i]-RP[i-1]) > 1: RP[i] = RP[i-1]+np.sign(RP[i]-RP[i-1])
    r['RP'] = RP; r['h'] = h; r['smax'] = smax
    for i in range(len(cx)): RPmap.setdefault((r['k'], cz[i], cx[i]), RP[i])
# 칸 높이 = 가까운 중심선 점 높이
RH = np.zeros((SZ, SX), np.int32); GRADE = np.zeros((SZ, SX), np.float32); TAN = np.zeros((SZ, SX, 2), np.float32)
for r in routes:
    m = ROAD & (NR == r['k'])
    if not m.any(): continue
    ii = np.searchsorted(r['s'], NS[m]).clip(0, len(r['s'])-1)
    RH[m] = r['RP'][ii]
    g = np.abs(np.gradient(r['RP'], r['s'], edge_order=1)) if len(r['s']) > 2 else np.zeros(len(r['s']))
    g = nd.uniform_filter1d(g, 3)
    GRADE[m] = g[ii]
    t = np.gradient(np.stack([r['cx'], r['cz']], 1).astype(float), axis=0); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-6)[:, None]
    TAN[m] = t[ii]
# 굽잇길 두 가닥이 붙어 2단 이상 차이 나는 칸 → 중심선 아닌 쪽을 길에서 뺌(둑이 비탈로 이음)
trim = 0
for _ in range(6):
    conf = np.zeros_like(ROAD)
    for ax in (0, 1):
        for sh in (1, -1):
            nb = np.roll(ROAD, sh, ax); dh = np.abs(RH-np.roll(RH, sh, ax))
            conf |= ROAD & nb & (dh >= 2)
    rm = conf & ~seed
    if not rm.any(): break
    ROAD &= ~rm; trim += int(rm.sum())
conf_left = int(conf.sum()) if 'conf' in dir() else 0
# 6칸 창 경사
def grade6(r):
    s, RP = r['s'], r['RP']; out_ = np.zeros(len(s))
    for i in range(len(s)):
        a = np.searchsorted(s, s[i]-3); b = min(np.searchsorted(s, s[i]+3), len(s)-1)
        if s[b]-s[a] > 0: out_[i] = abs(RP[b]-RP[a])/(s[b]-s[a])
    return out_
# ---------------------------------------------------------------- 3) 흙길 바꿀 곳(마을 안 + 화산 지면 위 R4)
TOPB = d['TOPB'][sl]; GB = d['GB'][sl]
isp = np.array(['dirt_path' in k for k in keys0]+[False]); isg = np.array([k.split('[')[0].endswith(('grass_block', 'podzol', 'moss_block')) for k in keys0]+[False])
DP = isp[np.where(TOPB < 0, len(keys0), TOPB)]
GRASS = isg[np.where(GB < 0, len(keys0), GB)]
INB = np.load(hc.HERE/'화산경계.npy')[sl]
gfrac = nd.uniform_filter((GRASS & ~DP).astype(np.float32), 15)/np.maximum(nd.uniform_filter((~DP).astype(np.float32), 15), 1e-3)
VILLAGE = np.zeros((SZ, SX), bool); VILLAGE[1430-AZ0:1700-AZ0, 830-AX0:1130-AX0] = True
DPCONV = DP & INB & (VILLAGE | (gfrac < 0.5))
DPKEEP = DP & INB & ~DPCONV
# 성문 동쪽 흙 띠(지면 맨 위가 흙)
isd = np.array([k.split('[')[0] == 'minecraft:dirt' for k in keys0]+[False])
GATEDIRT = np.zeros((SZ, SX), bool); GATEDIRT[1244-AZ0:1257-AZ0, 1213-AX0:1245-AX0] = True
GATEDIRT &= isd[np.where(TOPB < 0, len(keys0), TOPB)]
# ---------------------------------------------------------------- 4) 칸마다 블록(타일로 읽기)
dout, (oz, ox) = nd.distance_transform_edt(~ROAD, return_indices=True)
SHOULDER = (dout > 0) & (dout <= 3.2) & ~LGUARD
WORK = ROAD | SHOULDER | DPCONV | GATEDIRT
rng = np.random.default_rng(1621)
U = rng.random((SZ, SX)); U2 = rng.random((SZ, SX)); cl = noise(1.3, 1622)
EDGE = ROAD & (nd.distance_transform_edt(ROAD) <= 1)
out = collections.OrderedDict()   # (x,y,z) -> (before, after)
def setb(V, RX, RZ, x, y, z, key):
    b = io.REG.keys[V[y+64, z-RZ, x-RX]]
    if b == key: return
    if (x, y, z) in out: out[(x, y, z)] = (out[(x, y, z)][0], key)
    else: out[(x, y, z)] = (b, key)
    V[y+64, z-RZ, x-RX] = io.REG.get(*parse(key))
def parse(k):
    nm_ = k.split('[')[0].replace('minecraft:', ''); pr = {}
    if '[' in k: pr = dict(p.split('=') for p in k[k.index('[')+1:-1].split(','))
    return (nm_,), pr
_get = io.REG.get
def regget(k):
    (n_,), pr = parse(k); return _get(n_, **pr)
def setk(V, RX, RZ, x, y, z, key):
    b = io.REG.keys[V[y+64, z-RZ, x-RX]]
    if b == key: return
    if (x, y, z) in out: out[(x, y, z)] = (out[(x, y, z)][0], key)
    else: out[(x, y, z)] = (b, key)
    V[y+64, z-RZ, x-RX] = regget(key)
SKIPAT = []
st = collections.Counter(); skips = collections.Counter(); cutmax = 0; fillmax = 0
TS = 128
tiles = sorted({(int((z+AZ0)//TS), int((x+AX0)//TS)) for z, x in zip(*np.nonzero(WORK))})
FACE = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
for (tz, tx) in tiles:
    x0, z0 = tx*TS, tz*TS; x1, z1 = x0+TS-1, z0+TS-1
    V, (RX, RZ) = L.read_box(max(x0-1, AX0), max(z0-1, AZ0), min(x1+1, AX1-1), min(z1+1, AZ1-1)); CAT.refresh()
    names = io.REG.names
    solid = ~(CAT.air | CAT.plant | CAT.tree | CAT.fluid)
    def col_info(x, z):
        CAT.refresh()   # 새로 등록한 블록 번호까지 표를 늘림
        c = V[:, z-RZ, x-RX]
        nat = CAT.natural[c]; t = np.nonzero(nat)[0]
        g = int(t.max())-64 if len(t) else -999
        return c, g
    zs, xs = np.nonzero(WORK[max(z0-AZ0, 0):z1-AZ0+1, max(x0-AX0, 0):x1-AX0+1])
    zs = zs+max(z0-AZ0, 0); xs = xs+max(x0-AX0, 0)
    # 길 칸 먼저, 둑은 뒤
    order = np.argsort(~ROAD[zs, xs])
    for i_, j_ in zip(zs[order], xs[order]):
        x, z = j_+AX0, i_+AZ0
        c, g = col_info(x, z)
        if g < -500: skips['땅 없음'] += 1; continue
        # 지킬 것: 인공물(건물·레일·흙길 아닌 것), 나무 줄기, 물, 용암
        win = slice(max(g-3+64, 0), min(g+8+64, 384))
        cw = c[win]
        art = CAT.art[cw] & ~np.isin(np.array(names)[cw], ['dirt_path'])
        if art.any(): skips['인공물 열'] += 1; SKIPAT.append(('인공물', x, z)); continue
        if CAT.water[c[max(g-2+64, 0):g+6+64]].any(): skips['물 열'] += 1; SKIPAT.append(('물', x, z)); continue
        if CAT.lava[c[max(g-5+64, 0):g+6+64]].any(): skips['용암 열'] += 1; SKIPAT.append(('용암', x, z, g, int(ROAD[i_, j_]))); continue
        if np.array([n.endswith(('_log', '_wood')) for n in np.array(names)[cw]]).any(): skips['나무 줄기'] += 1; continue
        if DPCONV[i_, j_] and not ROAD[i_, j_]:
            # 흙길 → 길 재질(같은 높이)
            top = int(np.nonzero(c != io.REG.get('air'))[0].max())-64 if False else None
            yy = np.nonzero(np.array(names)[c] == 'dirt_path')[0]
            if len(yy):
                y = int(yy.max())-64
                setk(V, RX, RZ, x, y, z, mk(pick(P['main'], U[i_, j_]) if not EDGE[i_, j_] else pick(P['main'], U[i_, j_]))); st['흙길 바꿈'] += 1
            continue
        if GATEDIRT[i_, j_] and not ROAD[i_, j_]:
            setk(V, RX, RZ, x, g, z, mk(pick(P['main'], U[i_, j_]))); st['성문 앞 흙 띠'] += 1; continue
        if ROAD[i_, j_]:
            r = int(RH[i_, j_])
            if g > r+4 or g < r-4: skips['깎기·쌓기 4 넘음'] += 1; continue
            # 위 비움: r+1..max(g, r)+3 의 자연·풀 → 공기
            for y in range(r+1, max(g, r)+4):
                b = c[y+64]
                if CAT.natural[b] or CAT.plant[b] or names[b] == 'dirt_path': setk(V, RX, RZ, x, y, z, 'minecraft:air')
            cutmax = max(cutmax, g-r)
            # 아래 채움
            for y in range(g+1, r): setk(V, RX, RZ, x, y, z, mk(P['fill']))
            fillmax = max(fillmax, r-g)
            # 윗면
            edge = EDGE[i_, j_] and U2[i_, j_] < 0.35
            key = mk(pick(P['edge'], U[i_, j_])) if edge else mk(pick(P['main'], (U[i_, j_]*0.6+0.4*(cl[i_, j_] > 0.8))))
            # 한 단 오름 칸: 더 낮은 이웃 길 칸
            low = [(dx, dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= i_+dz < SZ and 0 <= j_+dx < SX and ROAD[i_+dz, j_+dx] and RH[i_+dz, j_+dx] == r-1]
            if low:
                if GRADE[i_, j_] > 0.6:
                    tx_, tz_ = TAN[i_, j_]
                    # 오르는 방향 = 낮은 이웃에서 이 칸으로
                    dx, dz = low[0]
                    up = (-dx, -dz)
                    if abs(tx_) > abs(tz_): up2 = (int(np.sign(tx_)), 0)
                    else: up2 = (0, int(np.sign(tz_)))
                    if (-up2[0], -up2[1]) in [(a, b) for a, b in low]: up = up2
                    key = mk(P['stairs'])+f'[facing={FACE[up]},half=bottom,shape=straight,waterlogged=false]'; st['계단'] += 1
                else:
                    key = mk(P['slab'])+'[type=bottom,waterlogged=false]'; st['반블록'] += 1
            gravel_bad = 'gravel' in key and r-1 < g and False
            if 'gravel' in key and CAT.air[c[r-1+64]] and r-1 >= g: key = mk('blackstone')
            setk(V, RX, RZ, x, r, z, key); st['길 칸'] += 1
            if g > r: st['깎은 칸'] += 1
            elif g < r: st['쌓은 칸'] += 1
            continue
        # 둑(길 밖)
        oi, oj = oz[i_, j_], ox[i_, j_]
        if not ROAD[oi, oj]: continue
        ro = int(RH[oi, oj]); dd = float(dout[i_, j_])
        hi = ro+int(math.ceil(dd)); lo = ro-int(math.ceil(dd))-1
        topb = c[g+64]
        if g > hi and g-hi <= 8:
            for y in range(hi+1, g+4):
                b = c[y+64]
                if CAT.natural[b] or CAT.plant[b]: setk(V, RX, RZ, x, y, z, 'minecraft:air')
            if c[hi+64] != topb: setk(V, RX, RZ, x, hi, z, io.REG.keys[topb])
            st['둑 깎음'] += 1
        elif g < lo and lo-g <= 5:
            under = io.REG.keys[c[g-1+64]] if CAT.natural[c[g-1+64]] else 'minecraft:stone'
            plant_above = c[g+1+64]
            if CAT.plant[plant_above]: setk(V, RX, RZ, x, g+1, z, 'minecraft:air')
            for y in range(g, lo): setk(V, RX, RZ, x, y, z, under if names[topb] in ('grass_block', 'podzol') else io.REG.keys[topb])
            setk(V, RX, RZ, x, lo, z, io.REG.keys[topb])
            st['둑 쌓음'] += 1
    print('타일', tx, tz, len(out), flush=True)
# 바뀐 게 없는 칸 정리
items = [(k, v) for k, v in out.items() if v[0] != v[1]]
kl = sorted({v[0] for k, v in items} | {v[1] for k, v in items}); ki = {k: i for i, k in enumerate(kl)}
X = np.array([k[0] for k, v in items], np.int32); Y = np.array([k[1] for k, v in items], np.int32); Z = np.array([k[2] for k, v in items], np.int32)
B = np.array([ki[v[0]] for k, v in items], np.int32); A = np.array([ki[v[1]] for k, v in items], np.int32)
np.savez_compressed(hc.HERE/f'길설계_{OPT}.npz', X=X, Y=Y, Z=Z, B=B, A=A)
ch = collections.Counter((v[0].split('[')[0].replace('minecraft:', ''), v[1].split('[')[0].replace('minecraft:', '')) for k, v in items)
rs = []
for r in routes:
    L_ = float(r['s'][-1]-r['s'][r['start']]); seg = r['RP'][r['start']:]; ds = np.diff(r['s'][r['start']:])
    g6 = grade6(r)[r['start']:]; dsp = np.concatenate([[0], ds])
    rise = float(np.abs(np.diff(seg)).sum())
    rs.append(dict(이름=r['이름'], 종류=r['종류'], 길이=round(L_), 높이=[int(seg.min()), int(seg.max())], 오르내림합=int(rise), 평균경사=f'1:{L_/max(1, rise):.1f}',
                   경사_1대3넘는_길이=round(float(dsp[g6 > 0.34].sum())), 경사_1대1_7넘는_길이_계단=round(float(dsp[g6 > 0.6].sum())), 최대경사_6칸=round(float(g6.max()), 2), 시작높이고정=bool(r['start'] > 0)))
res = dict(안=OPT, 재질=P['이름'], 칸=len(items), 용암곁_뺀칸=lava_cut, 굽잇길_뺀칸=trim, 남은_2단차이=conf_left, 건너뛴자리=SKIPAT[:200], 통계=dict(st), 건너뜀=dict(skips), 최대깎기=int(cutmax), 최대쌓기=int(fillmax),
           흙길_바꿈열=int(DPCONV.sum()), 흙길_남김열_잔디위=int(DPKEEP.sum()), 노선=rs, 바뀜=[(f'{a}→{b}', n) for (a, b), n in ch.most_common(30)], 열쇠=kl)
json.dump(res, open(hc.HERE/f'길설계_{OPT}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0, default=int)
np.savez_compressed(hc.HERE/f'길칸_{OPT}.npz', ROAD=ROAD, RH=RH, DPCONV=DPCONV, DPKEEP=DPKEEP, origin=np.array([AX0, AZ0]))
print('끝')
