"""26-0 넓은 받침 창기둥 제단(제단4): 돌 마당 반지름 44→54, 계단밭 턱을 넓히고 밑에 흙 둔덕. 낡은기둥설계.py(제단3)에서 받침만 바꿈.
창기둥 제단(뱀 없음). 아래는 앞 시안 설명: 기둥 신전을 걷고 '깃털 뱀의 바람 제단'으로.
마추픽추(굽은 계단밭·드러난 바위·사다리꼴 벽감·인티와타나·물 계단) + 잉카 우슈누(네모 돌단 위 열린 제단) + 케찰코아틀(둥근 바람 단·깃털 뱀·소라 바람 장식).
좌표: 가운데 (5062, 1780), 잔디밭 윗면 Y184. 신전설계.py <이름>"""
import sys, math; from 공통 import *
CX, CZ, B = 5062, 1780, 184
ROCK = {'stone_bricks': 4, 'andesite': 3, 'polished_andesite': 2, 'mossy_stone_bricks': 1.4, 'tuff_bricks': 1.2, 'cracked_stone_bricks': .7}
class Bd:
    def __init__(s, V):
        s.V = V; s.V0 = V.copy(); s.x0, s.x1, s.z0, s.z1, s.y0, s.y1 = BOX['신전']; s.rng = np.random.default_rng(2612); s.zz, s.xx = np.mgrid[s.z0:s.z1, s.x0:s.x1]; s.dx, s.dz = s.xx-CX, s.zz-CZ; s.c = {}
    def id(s, t):
        if t not in s.c: n = t.split('[')[0]; pr = dict(q.split('=') for q in t[:-1].split('[')[1].split(',')) if '[' in t else {}; s.c[t] = R(n, **pr)
        return s.c[t]
    def p(s, x, y, z, t): s.V[int(round(y))+B-s.y0, int(round(z))+CZ-s.z0, int(round(x))+CX-s.x0] = s.id(t)      # 가운데 기준, y는 잔디 위(0 = 잔디 블록)
    def g(s, x, y, z): return io.REG.names[s.V[int(round(y))+B-s.y0, int(round(z))+CZ-s.z0, int(round(x))+CX-s.x0]]
    def mix(s, w=ROCK): k = list(w); q = np.array(list(w.values())); return k[s.rng.choice(len(k), p=q/q.sum())]
def st(m, f, half='bottom'): return f'{m}_stairs[facing={f},half={half},shape=straight,waterlogged=false]'
def slab(m, t='bottom'): return f'{m}_slab[type={t},waterlogged=false]'
TIERS = [((90, 78), 6, '밭'), ((72, 66), 6, '밭'), ((54, 54), 8, '돌단')]      # ((동서, 남북) 반지름, 오름, 꼴)
RD = lambda k, d: TIERS[k][0][0 if d in '동서' else 1]
OLDR = (68, 56, 44)
def RA(k, a, n=2.7): rx, rz = TIERS[k][0]; return (np.abs(np.cos(a)/rx)**n+np.abs(np.sin(a)/rz)**n)**(-1/n)
def RO(k, a, n=2.7): return (np.abs(np.cos(a))**n+np.abs(np.sin(a))**n)**(-1/n)*OLDR[k]
TOP = np.cumsum([t[1] for t in TIERS]).tolist()          # 6 12 18 26 32
DIRS = {'남': (0, 1, 'north', 8), '북': (0, -1, 'south', 4), '동': (1, 0, 'west', 4), '서': (-1, 0, 'east', 4)}
DX = {'남': 1, '북': 4, '동': 2, '서': 6}
def P(d, u, v): ax, az = DIRS[d][:2]; return (ax*u+(v if ax == 0 else 0), az*u+(v if az == 0 else 0))     # u 바깥 거리, v 옆
def build(V):
    b = Bd(V); rng = b.rng; T = C.tables(); y0 = b.y0; dx, dz = b.dx, b.dz; sh = dx.shape; AIR, GR, DI, ST = R('air'), R('grass_block', snowy='false'), R('dirt'), R('stone')
    # 1) 옛 신전 걷기, 큰길을 가운데까지 이음
    hi = (ground(V)+y0 > B) & (dx >= -73) & (dx <= 92) & (dz >= -73) & (dz <= 74); lb, _ = ndi.label(hi); old = ndi.binary_dilation(lb == lb[CZ-b.z0, CX-b.x0], iterations=2); q = old & ~ndi.binary_erosion(old, iterations=2); keep = (V[B-y0] != GR) & q & (np.abs(dx) > 6) & (np.abs(dz) > 6) & ~hi; old &= ~keep; b.old = old; print('옛 터', int(old.sum()), '다른 솟은 덩이', [(int((lb == i).sum())) for i in range(1, _+1) if i != lb[CZ-b.z0, CX-b.x0]][:12]); V[B+1-y0:, old] = AIR
    top = V[B-y0]; road = (np.abs(dx) <= 5) | (np.abs(dz) <= 5); top[old & ~road] = GR; V[B-1-y0][old] = DI; V[B-2-y0][old] = DI; top[old & road] = R('smooth_stone')
    # 2) 단 윤곽
    ang = np.arctan2(dz, dx); r = np.hypot(dx, dz); f1 = ndi.gaussian_filter(rng.standard_normal(sh), 14); f1 /= f1.std(); axis = np.minimum(np.abs(dx), np.abs(dz)); w = np.clip((axis-20)/24, 0, 1); r3 = np.random.default_rng(41); f3 = [(lambda q: q/q.std())(ndi.gaussian_filter(r3.standard_normal(sh), 7)) for _ in range(3)]; H = np.zeros(sh, int); IN = []; b.IN = IN; g0 = ground(b.V0)+y0; flat = (g0 == B) | b.old; fl_, _ = ndi.label(flat); flat = fl_ == fl_[CZ-b.z0+75, CX-b.x0+30]; LD = ndi.distance_transform_edt(ndi.binary_closing(flat, iterations=2)); LD = ndi.gaussian_filter(LD, 3); b.LD = LD
    for k, ((rx, rz), rise, kind) in enumerate(TIERS):
        rad = (rx+rz)/2
        if kind == '밭': q = r/RA(k, ang)*rad+w*(f1*2.2+f3[k]*2.6+4.5*np.sin(3*ang+k*.9)+3*np.sin(5*ang+1+k*1.7)); ins = np.where(axis <= 20, (np.abs(dx) <= rx) & (np.abs(dz) <= rz), (q <= rad+.5) & ((LD >= 11+3*f1) if k == 0 else True))
        elif kind == '돌단': m = np.maximum(np.abs(dx), np.abs(dz)); ins = (m <= rad) & (np.hypot(np.maximum(np.abs(dx)-rad+7, 0), np.maximum(np.abs(dz)-rad+7, 0)) <= 7.4)
        else: ins = r <= rad+.4
        if IN: ins = ins & ndi.binary_erosion(IN[-1], iterations=7)
        IN.append(ins); H[ins] = TOP[k]
    names = list(ROCK); wt = np.array(list(ROCK.values())); wt = wt/wt.sum(); idr = np.array([R(n) for n in names]); noise = lambda: idr[rng.choice(len(names), size=sh, p=wt)]
    for k, ins in enumerate(IN):
        lo = TOP[k-1] if k else 0; hi = TOP[k]; kind = TIERS[k][2]; edge = ins & ~ndi.binary_erosion(ins)
        for y in range(lo, hi+1):
            L_ = V[y+B-y0]; L_[ins] = ST
            if y == lo: continue
            n = noise()
            if y == lo+1: n = np.where(rng.random(sh) < .45, R('mossy_stone_bricks'), n)
            if kind != '밭': n = np.where(rng.random(sh) < .8, R('polished_andesite') if y in (lo+1, hi) else R('stone_bricks'), n)
            L_[edge] = n[edge]
        t = V[hi+B-y0]
        if kind == '밭': inn = ins & ~edge; t[inn] = GR; V[hi-1+B-y0][inn] = DI; t[edge] = np.where(rng.random(sh) < .75, R('polished_andesite'), R('andesite'))[edge]
        else: pv = np.array([R(n) for n in ('polished_andesite', 'andesite', 'stone_bricks', 'smooth_stone')]); t[ins] = pv[rng.choice(4, size=sh, p=[.62, .16, .12, .10])][ins]; t[edge] = R('smooth_stone')
    # 3) 계단밭에 드러난 바위: 큰길 밖 귀퉁이에만
    sm = lambda k: (lambda q: q/q.std())(ndi.gaussian_filter(rng.standard_normal(sh), k))
    for a, rr, s1, h1 in ((-.74, 60, 10, 14), (2.30, 61, 11, 15), (2.66, 50, 6, 10), (3.86, 60, 9, 12), (.70, 64, 8, 10), (-.98, 47, 5, 9)):
        rr *= float(RA(0, a)/RO(0, a)); hh = np.zeros(sh); th = a+math.pi/2+rng.uniform(-.5, .5)
        for _ in range(7):                                                              # 비스듬히 선 판석 무리
            u_, v_ = rng.normal(0, s1*.62), rng.normal(0, s1*.28); ox, oz = rr*math.cos(a)+u_*math.cos(th)-v_*math.sin(th), rr*math.sin(a)+u_*math.sin(th)+v_*math.cos(th); p_, q_ = (dx-ox)*math.cos(th)+(dz-oz)*math.sin(th), -(dx-ox)*math.sin(th)+(dz-oz)*math.cos(th); L1, W1 = rng.uniform(3, 6.5), rng.uniform(1.8, 3.4)
            m = np.maximum(np.abs(p_)/L1, np.abs(q_)/W1)+np.abs(p_/L1*.35+q_/W1*.35); top_ = h1*rng.uniform(.45, 1.)*(1-.35*np.hypot(u_, v_)/s1)+p_*rng.uniform(-.5, .5)-q_*rng.uniform(0, .7); hh = np.maximum(hh, np.where(m < 1.08, top_, 0))
        t2 = np.where((hh > 1) & (axis > 24), np.rint(H*.6+hh+sm(1.)*.7).astype(int), 0); up = (t2 > H) & (H < 20)
        for z, x in np.argwhere(up):
            for y in range(H[z, x], t2[z, x]+1): V[y+B-y0, z, x] = R(('stone', 'andesite', 'stone', 'tuff', 'stone')[int(y*.6+x*.35+z*.2+rng.random()*1.4) % 5])
            if rng.random() < .25: V[t2[z, x]+B-y0, z, x] = R('moss_block') if rng.random() < .6 else R('mossy_cobblestone')
            H[z, x] = t2[z, x]
    for a, k, w_ in ((.62, 0, 7), (2.05, 1, 6), (2.55, 0, 6), (-2.5, 0, 8), (-2.2, 1, 6), (-.45, 1, 6), (-1.02, 0, 7), (1.02, 1, 5), (.5, 2, 6), (-2.4, 2, 6), (-.62, 2, 5)):
        ins = IN[k]; sd = ndi.distance_transform_edt(ins)-ndi.distance_transform_edt(~ins); al_ = np.abs(np.angle(np.exp(1j*(ang-a))))*r; lo = TOP[k-1] if k else 0; rise = TOP[k]-lo; m = (al_+sm(3.)*1.2 < w_) & (np.abs(sd) < 7) & (axis > 22); hh_ = np.rint(lo+rise*np.clip(.5+(sd+al_*.35-1.5)/9, 0, 1)+sm(1.2)*.5).astype(int)
        for z, x in np.argwhere(m):
            t_ = min(max(hh_[z, x], lo), TOP[k])
            if H[z, x] not in (lo, TOP[k]): continue
            for y in range(lo+1, TOP[k]+1): V[y+B-y0, z, x] = R(b.mix({'cobblestone': 3, 'mossy_cobblestone': 2.4, 'andesite': 2, 'stone': 1.4, 'coarse_dirt': .4})) if y <= t_ else AIR
            H[z, x] = t_
    banks(b, IN, H, sm, axis)
    # 4) 계단 네 줄: 6칸 오르고 6칸 쉼. 남쪽 폭 13, 나머지 9
    for d, (ax, az, fc, hw) in DIRS.items():
        for k, (_, rise, _) in enumerate(TIERS):
            rad = RD(k, d); lo = TOP[k]-rise; west = 0                 # 남쪽 서편은 뱀이 타고 내려올 비탈 받침
            for i in range(rise):
                u = rad+rise-i; y = lo+i+1
                for v in range(-max(hw+2, west), hw+3):
                    x, z = P(d, u, v)
                    for yy in range(lo, y+1): b.p(x, yy, z, 'stone_bricks')
                    if abs(v) <= hw: b.p(x, y, z, st(b.mix({'stone_brick': 4, 'andesite': 2, 'cobblestone': .8, 'mossy_stone_brick': 1.2+(abs(v) > hw-3)*1.6}), fc)); a_ = y+1
                    elif abs(v) <= hw+2: b.p(x, y, z, b.mix(OLD)); a_ = y+1; bk_ = (i*7+k*5+(v > 0)*3+DX[d]) % 9 < 2; a_ += 0 if bk_ else 1; (None if bk_ else b.p(x, y+1, z, b.mix(OLD)))
                    else: b.p(x, y, z, b.mix()); a_ = y+1
                    for yy in range(a_, y+10): b.p(x, yy, z, 'air')
            for v in (-hw-2, -hw-1, hw+1, hw+2): x, z = P(d, rad+rise+1, v); b.p(x, lo+1, z, 'polished_andesite'); b.p(x, lo+2, z, 'chiseled_stone_bricks' if abs(v) == hw+1 else 'polished_andesite')
        for k in range(len(TIERS)-1):                                                 # 쉼참 바닥
            for u in range(RD(k+1, d)+TIERS[k+1][1]+1, RD(k, d)+1):
                for v in range(-hw, hw+1): x, z = P(d, u, v); b.p(x, TOP[k], z, b.mix(OLD))
    np.savez_compressed(ED/'_단윤곽.npz', a=np.array(IN), LD=LD)
    niches(b); temple(b); altar(b); return b
LT = {'bone_block[axis=y]': 5, 'mushroom_stem[down=true,east=true,north=true,south=true,up=true,west=true]': 2.4, 'diorite': 1.3, 'polished_diorite': .7}      # 볕 바랜 돌
GV_ = {'andesite': 4, 'tuff': 2.4, 'polished_andesite': 1.4, 'stone': .7}                      # 골
LOW = {'tuff': 3, 'andesite': 3, 'mossy_cobblestone': 2.2, 'diorite': 1.6}                      # 때 탄 밑동
OLD = {'stone_bricks': 3, 'cracked_stone_bricks': 2, 'mossy_stone_bricks': 1.8, 'tuff_bricks': 2, 'andesite': 2, 'polished_andesite': 1.2}
PT = TOP[-1]          # 돌 마당 바닥(잔디 위 높이)
def banks(b, IN, H, sm, axis):
    """벽 밑에 흙이 쌓여 풀이 덮인 낮은 둔덕: 폭과 높이가 들쭉날쭉, 큰길·물 계단 앞은 비움"""
    V, y0 = b.V, b.y0; GR, DI, AIR = R('grass_block', snowy='false'), R('dirt'), R('air'); T = C.tables()
    for k, (h_, w0, w1) in enumerate(((3.4, 9, 5), (2.3, 6, 3), (2.6, 6, 3))):
        lo = TOP[k-1] if k else 0; d = ndi.distance_transform_edt(~IN[k]); W = np.clip(w0+w1*sm(9.), 2.5, None); hh = np.rint(np.clip(h_+.9*sm(7.), 0, h_+1)*np.clip(1-(d-1)/W, 0, 1)*np.clip((axis-20)/9, 0, 1)+sm(2.)*.18).astype(int)
        m = (d > 0) & (hh > 0) & (H == lo) & (V[lo+B-y0] == GR)
        m &= (b.LD >= 4) if k == 0 else (ndi.distance_transform_edt(IN[k-1]) > 3)
        for z, x in np.argwhere(m):
            t = hh[z, x]; g = lo+B-y0; V[g:g+t, z, x] = DI; V[g+t, z, x] = GR; H[z, x] = lo+t
            for y in range(g+t+1, g+t+3):
                if T['plant'][V[y, z, x]]: V[y, z, x] = AIR
def niches(b):
    """돌단 벽: 사다리꼴 벽감과 그 위 번개·바람 꺾인 무늬 띠"""
    SD = {'남': ('west', 'east'), '북': ('west', 'east'), '동': ('north', 'south'), '서': ('north', 'south')}; R_, lo = TIERS[-1][0][0], TOP[-2]; n = 0
    for d in DIRS:
        for v0 in range(-36, 37, 6):
            if abs(v0) < 12 or (d == '남' and 10 < v0 < 22): continue
            for q in (-1, 0, 1):
                for y in (2, 3, 4): x, z = P(d, R_, v0+q); b.p(x, lo+y, z, 'air'); x, z = P(d, R_-1, v0+q); b.p(x, lo+y, z, 'tuff_bricks')
            for q, f in ((-1, SD[d][0]), (1, SD[d][1])): x, z = P(d, R_, v0+q); b.p(x, lo+4, z, st('stone_brick', f, 'top'))
            for q in range(-2, 3): x, z = P(d, R_, v0+q); b.p(x, lo+5, z, 'smooth_stone')
            n += 1; x, z = P(d, R_, v0)
            if n % 3 == 1: b.p(x, lo+2, z, 'lantern[hanging=false,waterlogged=false]')
def stone(b, y, fl):
    p = b.rng.random(); low = max(0, .75-.17*(y-2)); return b.mix(LOW) if p < low else b.mix(GV_ if fl else LT)
def column(b, x, z, h, kind, y0=None, r=3):
    """낡은 창기둥. kind: 창(창끝) 부(수정처럼 뾰족하게 깨짐) 토(모난 돌을 쌓은 문기둥)"""
    rng = b.rng; y0 = PT if y0 is None else y0
    if kind == '토':
        for y in range(1, h+3):
            w = r+1 if y <= 1 or y > h else r; jog = (rng.random() < .22, int(rng.integers(4)))
            for q in range(-w, w+1):
                for e in range(-w, w+1):
                    cor = abs(q) == w and abs(e) == w
                    if y <= h and ((cor and rng.random() < .3) or (jog[0] and (q, -q, e, -e)[jog[1]] == w and rng.random() < .75)): continue
                    if y == h+2 and max(abs(q), abs(e)) == w and rng.random() < .25: continue
                    b.p(x+q, y0+y, z+e, stone(b, y, y % 4 == 0 and y <= h))
        return
    a0 = rng.uniform(0, 6.3); pk = [(r*.75*math.cos(a0+k*2.2+rng.uniform(-.4, .4)), r*.75*math.sin(a0+k*2.2+rng.uniform(-.4, .4)), h-(0, 2.2, 3.8)[k]+rng.uniform(-.8, .8)) for k in range(3)]
    for q in range(-r-1, r+2):
        for e in range(-r-1, r+2):
            d_ = math.hypot(q, e)
            if d_ <= r+1.45 and rng.random() < .93: b.p(x+q, y0+1, z+e, b.mix(LOW))
            if d_ <= r+.85: b.p(x+q, y0+2, z+e, stone(b, 2, False))
            if d_ > r+.35: continue
            rim = d_ > r-.7; fl = rim and (q+e) % 2 == 0; top = h if kind == '창' else max(h-6.2+.35*(q*math.cos(a0)+e*math.sin(a0)), max(c-1.9*math.hypot(q-u, e-v) for u, v, c in pk))
            for y in range(3, int(round(top))+1): b.p(x+q, y0+y, z+e, stone(b, y, fl) if y < top-1.6 or kind == '창' else b.mix({'bone_block[axis=y]': 3, 'calcite': 1, 'diorite': 1}))
    if kind == '창':
        for t in range(-1, 11):
            R2 = r+.75 if t < 1 else (r+.3)*(1-(t-1)/9.6)
            for q in range(-r-1, r+2):
                for e in range(-r-1, r+2):
                    if max(abs(q), abs(e), (abs(q)+abs(e))*.72) <= max(R2, .2) and not (t < 1 and rng.random() < .12): b.p(x+q, y0+h+t, z+e, stone(b, 20, t > 1 and (q == 0 or e == 0) and t % 3 == 0))
    if h > 11:                                                            # 금 간 자리: 겉돌이 떨어져 나감
        for _ in range(3):
            a = rng.uniform(0, 6.3); y = rng.uniform(4, max(5, h-7)); 
            for q in range(-r, r+1):
                for e in range(-r, r+1):
                    for yy in range(3, h-5):
                        if math.hypot(q, e) > r-.8 and abs(yy-y-1.2*(q*math.sin(a)-e*math.cos(a))) < .8 and q*math.cos(a)+e*math.sin(a) > r*.45: b.p(x+q, y0+yy, z+e, 'air')
        side = {'east': (-1, 0), 'west': (1, 0), 'north': (0, 1), 'south': (0, -1)}
        for f, (u, v) in side.items():                                   # 덩굴
            if rng.random() < .45:
                w = int(rng.integers(-1, 2)); X, Z = x+u*(r+1)+(w if u == 0 else 0), z+v*(r+1)+(w if v == 0 else 0); X2, Z2 = X-u, Z-v; yt = int(rng.integers(6, max(7, h-7)))
                for y in range(yt, max(2, yt-int(rng.integers(3, 8))), -1):
                    if b.g(X, y0+y, Z) != 'air' or b.g(X2, y0+y, Z2) in ('air', 'vine'): break
                    b.p(X, y0+y, Z, 'vine['+','.join(f"{k}={'true' if k == f else 'false'}" for k in ('east', 'north', 'south', 'up', 'west'))+']')
def fallen(b, x, z, yaw, n, y0, r=3, gap=()):
    """쓰러진 기둥 토막: 벌어지고 비틀리고 반쯤 묻힘"""
    c, s_ = math.cos(yaw), math.sin(yaw); ax = 'x' if abs(c) > abs(s_) else 'z'
    for t in np.arange(0, n, .5):
        if int(t/6) in gap or (t % 6) < 1: continue
        sg = int(t/6); off = (sg*37 % 5-2)*.45; px, pz = x+c*t-s_*off, z+s_*t+c*off; sink = (sg*13 % 3)*.6
        for q in np.arange(-r, r+.1, .5):
            for y in range(0, 2*r+1):
                if math.hypot(q, y-r) > r+.3 or (t % 6 > 5 and b.rng.random() < .35): continue
                Y = y-1-int(sink); 
                if Y >= 0: b.p(int(round(px-s_*q)), y0+1+Y, int(round(pz+c*q)), b.mix(GV_) if (y+int(round(q))) % 2 == 0 and math.hypot(q, y-r) > r-.8 else b.mix({f'bone_block[axis={ax}]': 5, 'diorite': 1.5, 'mossy_cobblestone': .7, 'tuff': .8}))
def rubble(b, x, z, n, s, y0):
    for _ in range(n):
        q, e = int(round(x+b.rng.normal(0, s))), int(round(z+b.rng.normal(0, s)))
        if b.g(q, y0+1, e) == 'air' and b.g(q, y0, e) != 'air' and max(abs(q), abs(e)) < 52 and min(abs(q), abs(e)) > 9:
            b.p(q, y0+1, e, b.mix({'diorite': 3, 'bone_block[axis=y]': 2, 'cobblestone': 2, 'mossy_cobblestone': 1.5}))
            if b.rng.random() < .3: b.p(q, y0+2, e, slab('diorite' if b.rng.random() < .5 else 'cobblestone'))
def bracket(b, x, z, y, dr, n):
    """끊어진 들보: 문기둥 위에서 안쪽으로 n칸 내밀다 부러짐"""
    for t in range(-4, n+3):
        for k in range(3):
            for e in range(-3, 4):
                if t <= n-k*1.7*(-1 if k == 0 else 1)*.5+b.rng.uniform(-1.3, 1.3) and t <= n+1-k and not (abs(e) == 3 and b.rng.random() < .18): b.p(x+dr*t, y+k, z+e, stone(b, 20, k == 1 and b.rng.random() < .5))
def temple(b):
    rng = b.rng; f = ndi.gaussian_filter(rng.standard_normal((112, 112)), 2.8); f /= f.std(); f2 = ndi.gaussian_filter(rng.standard_normal((112, 112)), 5); f2 /= f2.std(); RL = TIERS[-1][0][0]
    for x in range(-RL, RL+1):                                            # 해진 돌바닥: 빠진 판석 자리는 흙·이끼·풀
        for z in range(-RL, RL+1):
            if b.g(x, PT, z) in ('air', 'grass_block') or b.g(x, PT+1, z) != 'air': continue
            way = min(abs(x), abs(z)); g = f[x+55, z+55]-(1.1 if way <= 4 else 0)+.3*(max(abs(x), abs(z)) > 47)
            if g > 1.15: m = 'grass_block[snowy=false]' if g > 1.5 else b.mix({'coarse_dirt': 2, 'moss_block': 2, 'mossy_cobblestone': 2}); b.p(x, PT-1, z, 'dirt')
            elif g > .75: m = b.mix({'mossy_stone_bricks': 3, 'mossy_cobblestone': 2, 'cobblestone': 1})
            elif (x+(3 if (z//2) % 2 else 0)) % 6 == 0 and rng.random() < .8: m = 'tuff'
            else: m = b.mix({'tuff_bricks': 3.5, 'polished_tuff': 2, 'andesite': 1.6, 'cracked_stone_bricks': 1.3, 'stone_bricks': 1.3} if f2[x+55, z+55] > -.2 else {'polished_andesite': 2.5, 'andesite': 2.4, 'stone_bricks': 1.6, 'cracked_stone_bricks': 1.6, 'tuff_bricks': 1})
            b.p(x, PT, z, m)
    for x in range(-RL, RL+1):                                            # 허물어진 마당 가장자리
        for z in range(-RL, RL+1):
            e = RL-max(abs(x), abs(z)); a = f2[x+55, z+55]
            if min(abs(x), abs(z)) > 13 and a > .55 and e < (a-.55)*5 and b.g(x, PT+1, z) == 'air' and not (z > 0 and 8 < x < 24):
                for k in range(int(min(5, (a-.55)*6-e*1.1))+1): b.p(x, PT-k, z, 'air')
                y = PT; 
                while b.g(x, y, z) == 'air': y -= 1
                b.p(x, y, z, b.mix({'cobblestone': 3, 'mossy_cobblestone': 3, 'andesite': 2}))
    j = lambda: int(rng.integers(-1, 2))
    # 큰길 양옆으로 두 줄, 바깥에 성글게. 키가 제각각이고 대부분 부러짐
    for x, z, h, k in ((-15, 30, 16, '부'), (15, 30, 20, '창'), (-17, 18, 22, '창'), (17, 18, 14, '부'), (-17, -19, 17, '부'), (17, -19, 27, '창'), (-15, -32, 29, '창'), (15, -32, 19, '부'),
                       (-40, 33, 18, '창'), (41, 30, 13, '부'), (-42, 14, 11, '부'), (41, 13, 16, '부'), (-40, -14, 21, '부'), (42, -16, 13, '부'), (-38, -37, 15, '부'), (39, -37, 23, '창'), (30, 43, 10, '부')): column(b, x+j()*(abs(x) > 20), z+j()*(abs(z) < 34 and abs(z) > 10 and abs(x) > 20), h, k)
    for sg, h in ((-1, 16), (1, 16)): column(b, sg*15, 44, h, '토'); bracket(b, sg*15, 44, PT+h+3, -sg, 7 if sg < 0 else 5)
    for sg, h in ((-1, 22), (1, 22)): column(b, sg*14, -45, h, '토'); bracket(b, sg*14, -45, PT+h+3, -sg, 5 if sg > 0 else 9)
    fallen(b, -36, 44, math.radians(-14), 12, PT); fallen(b, 25, 29, math.radians(-52), 16, PT, gap=(1,)); fallen(b, -31, -12, math.radians(-62), 13, PT); fallen(b, 28, -45, math.radians(80), 11, PT)
    for x, z, n, s in ((-14, 36, 14, 2.4), (17, 24, 20, 3), (-18, -25, 24, 3.5), (16, -37, 18, 3), (40, 26, 20, 3), (-41, 9, 18, 3), (41, -10, 20, 3), (-38, -31, 18, 3), (-10, -46, 14, 1.5), (10, 47, 8, 1.5), (31, 39, 18, 3)): rubble(b, x, z, n, s, PT)
def altar(b):
    """가운데 제단: 닳은 둥근 돌단, 희미한 소라 바람 무늬, 해 묶는 돌, 이끼 낀 물그릇"""
    y0 = PT; rng = b.rng; S1 = {'andesite': 3, 'polished_andesite': 2, 'tuff_bricks': 2, 'cracked_stone_bricks': 1.5, 'mossy_stone_bricks': 1.3}
    for x in range(-18, 19):
        for z in range(-18, 19):
            q = math.hypot(x, z)
            for k, r_ in enumerate((17.4, 15.4, 13.4)):
                if q <= r_ and not (q > r_-1 and rng.random() < .12 and min(abs(x), abs(z)) > 5): b.p(x, y0+1+k, z, b.mix(S1))
            if q <= 12.2: a = (math.atan2(z, x)+math.pi)/(2*math.pi); g = (q/4.6-a) % 1.; b.p(x, y0+3, z, b.mix({'tuff_bricks': 3, 'polished_tuff': 2, 'mossy_cobblestone': .8}) if g < .30 and q > 3 else b.mix({'bone_block[axis=y]': 2, 'diorite': 2, 'andesite': 1.2}) if g < .44 and q > 3 else b.mix({'polished_andesite': 4, 'andesite': 2, 'cracked_stone_bricks': .8}))
    for d, (ax, az, fc, hw) in DIRS.items():
        for k, u in enumerate((17, 15, 13)):
            for v in range(-4, 5): x, z = P(d, u, v); b.p(x, y0+1+k, z, st(b.mix({'andesite': 2, 'stone_brick': 2, 'cobblestone': .7, 'mossy_stone_brick': .8}), fc))
    y1 = y0+4
    for z in range(-8, 9):
        for x in range(-8, 9):
            h = 0
            if max(abs(x*.92+z*.25), abs(z*1.12-x*.18), abs(x+z)*.72) <= 5.6: h = 1
            if max(abs(x*.95+z*.2-.4), abs(z*1.25-x*.12+.5)) <= 3.9: h = 2
            if max(abs(x-.5), abs(z*1.3+1)) <= 2.6: h = 4
            for y in range(h): b.p(x, y1+y, z, b.mix({'stone': 4, 'andesite': 2, 'smooth_stone': 1.6, 'mossy_cobblestone': .35}))
    for x in (0, 1):
        for z in (-2, -1):
            for y in range(4, 10): b.p(x, y1+y, z, b.mix({'smooth_stone': 3, 'stone': 2, 'andesite': 1}))
    b.p(0, y1+10, -2, 'stone'); b.p(1, y1+10, -2, slab('stone'))
    for x in range(-2, 3):
        for z in range(7, 11): b.p(x, y1, z, b.mix({'mossy_stone_bricks': 2, 'stone_bricks': 2, 'mossy_cobblestone': 1}) if abs(x) == 2 or z in (7, 10) else 'water[level=0]')
    for x, z in ((-8, 28), (8, 28), (-8, -28), (8, -28)):                   # 낮은 돌 화로
        for q in (-1, 0, 1):
            for e in (-1, 0, 1): b.p(x+q, y0+1, z+e, b.mix(OLD))
        for q, e, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south'), (0, 1, 'north')): b.p(x+q, y0+2, z+e, st('cobblestone', f))
        b.p(x, y0+2, z, 'hay_block[axis=y]'); b.p(x, y0+3, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
def fountains(b):
    """물 계단: 남쪽 계단 동편. 단마다 벽 구멍에서 물줄기가 떨어져 수반에 고임"""
    x = 16
    for k, (_, rise, _) in enumerate(TIERS):
        rad = RD(k, '남'); lo = TOP[k]-rise; zf = rad+1; yT = TOP[k]-1
        for X in range(x-3, x+4):
            for Y in range(lo+1, TOP[k]+1): b.p(X, Y, rad, b.mix({'stone_bricks': 4, 'polished_andesite': 3, 'mossy_stone_bricks': 1.5})); b.p(X, Y, rad-1, 'stone_bricks') if Y < TOP[k] else None
            for Z in range(rad+1, rad+7):
                for Y in range(lo+1, TOP[k]+4): b.p(X, Y, Z, 'air')
        for X in range(x-2, x+3):
            for Z in range(zf, zf+5): b.p(X, lo, Z, 'stone_bricks'); b.p(X, lo+1, Z, 'polished_andesite' if abs(X-x) == 2 or Z == zf+4 else 'water[level=0]')
        for X in (x-2, x+2): b.p(X, lo+2, zf+4, 'chiseled_stone_bricks')
        b.p(x, yT, rad, 'water[level=0]'); b.p(x, yT, rad-1, 'stone_bricks'); b.p(x-1, yT, rad, 'chiseled_stone_bricks'); b.p(x+1, yT, rad, 'chiseled_stone_bricks'); b.p(x, yT+1, rad, 'smooth_stone'); b.p(x, yT, zf, 'water[level=1]')
        for Y in range(lo+2, yT): b.p(x, Y, zf, 'water[level=8]')
        if k:
            for Z in range(rad+6, RD(k-1, '남')): b.p(x, TOP[k-1], Z, 'chiseled_stone_bricks' if Z % 3 == 0 else 'smooth_stone')
def plants(b):
    out = (np.abs(b.dx) < 110) & (np.abs(b.dz) < 100) & ~((b.dx >= -73) & (b.dx <= 92) & (b.dz >= -73) & (b.dz <= 74)); L0 = b.V0[B-b.y0] == R('grass_block', snowy='false'); GD = float((b.V0[B-b.y0+1][out & L0] == R('short_grass')).mean()); print('둘레 잔디 풀 비율', round(GD, 2))
    V, y0 = b.V, b.y0; sh = b.dx.shape; rng = b.rng; GR = R('grass_block', snowy='false'); f = ndi.gaussian_filter(rng.standard_normal(sh), 5); f /= f.std(); AIR = R('air'); sg = [R('short_grass')]*10+[R('fern')]*2; fl = [R('wildflowers', facing='north', flower_amount='3'), R('azure_bluet'), R('dandelion'), R('oxeye_daisy')]
    for z, x in np.argwhere(((V != b.V0).any(0) | b.old) & (np.abs(b.dx) < 125) & (np.abs(b.dz) < 110)):
        g = np.nonzero(V[B-y0:B-y0+34, z, x] == GR)[0]
        if not len(g): continue
        y = B-y0+int(g[-1])
        if V[y+1, z, x] != AIR: continue
        p = rng.random(); lawn = y == B-y0
        if p < (GD if lawn else .5): V[y+1, z, x] = sg[rng.integers(12)]
        elif not lawn and p < .72 and f[z, x] > .35: V[y+1, z, x] = fl[int(abs(f[z, x])*1.7) % 4]
def vines(b):
    """계단밭 벽에 드문 덩굴 무리"""
    V, y0 = b.V, b.y0; rng = b.rng; AIR = R('air'); wall = np.isin(V, [R(n) for n in ROCK]); f = ndi.gaussian_filter(rng.standard_normal(b.dx.shape), 3); f /= f.std(); lawn = (np.abs(b.dx) < 100) & (np.abs(b.dz) < 90) & (np.minimum(np.abs(b.dx), np.abs(b.dz)) > 17)
    for (oz, ox), side in (((0, 1), 'east'), ((0, -1), 'west'), ((1, 0), 'south'), ((-1, 0), 'north')):
        vn = R('vine', **{k: 'true' if k == side else 'false' for k in ('east', 'north', 'south', 'up', 'west')})
        for t in (6, 12, 18):
            y = t+B-y0; m = lawn & (f > 1.1) & (V[y] == AIR) & np.roll(wall[y], (-oz, -ox), (0, 1)) & (rng.random(f.shape) < .6)
            for z, x in np.argwhere(m):
                for q in range(int(rng.integers(1, 5))):
                    if V[y-q, z, x] != AIR or not wall[y-q, z+oz, x+ox]: break
                    V[y-q, z, x] = vn
if __name__ == '__main__':
    nm = sys.argv[1]; V = snap('신전').copy(); V0 = V.copy(); b = build(V); fountains(b); vines(b); plants(b); d = V != V0; print(nm, '바뀐 칸', int(d.sum()), '높이', int(np.nonzero(d.any((1, 2)))[0].min())+b.y0, int(np.nonzero(d.any((1, 2)))[0].max())+b.y0)
    u, i = np.unique(V, return_inverse=True); np.savez_compressed(ED/f'새_{nm}.npz', v=i.reshape(V.shape).astype(np.uint16), keys=np.array([io.REG.keys[k] for k in u]))
