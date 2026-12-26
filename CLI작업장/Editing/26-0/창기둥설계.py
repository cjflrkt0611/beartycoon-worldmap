"""26-0 창기둥 제단(뱀 없음). 아래는 앞 시안 설명: 기둥 신전을 걷고 '깃털 뱀의 바람 제단'으로.
마추픽추(굽은 계단밭·드러난 바위·사다리꼴 벽감·인티와타나·물 계단) + 잉카 우슈누(네모 돌단 위 열린 제단) + 케찰코아틀(둥근 바람 단·깃털 뱀·소라 바람 장식).
좌표: 가운데 (5062, 1780), 잔디밭 윗면 Y184. 신전설계.py <이름>"""
import sys, math; from 공통 import *
CX, CZ, B = 5062, 1780, 184
ROCK = {'stone_bricks': 4, 'andesite': 3, 'polished_andesite': 2, 'mossy_stone_bricks': 1.4, 'tuff_bricks': 1.2, 'cracked_stone_bricks': .7}
class Bd:
    def __init__(s, V):
        s.V = V; s.x0, s.x1, s.z0, s.z1, s.y0, s.y1 = BOX['신전']; s.rng = np.random.default_rng(2612); s.zz, s.xx = np.mgrid[s.z0:s.z1, s.x0:s.x1]; s.dx, s.dz = s.xx-CX, s.zz-CZ; s.c = {}
    def id(s, t):
        if t not in s.c: n = t.split('[')[0]; pr = dict(q.split('=') for q in t[:-1].split('[')[1].split(',')) if '[' in t else {}; s.c[t] = R(n, **pr)
        return s.c[t]
    def p(s, x, y, z, t): s.V[int(round(y))+B-s.y0, int(round(z))+CZ-s.z0, int(round(x))+CX-s.x0] = s.id(t)      # 가운데 기준, y는 잔디 위(0 = 잔디 블록)
    def g(s, x, y, z): return io.REG.names[s.V[int(round(y))+B-s.y0, int(round(z))+CZ-s.z0, int(round(x))+CX-s.x0]]
    def mix(s, w=ROCK): k = list(w); q = np.array(list(w.values())); return k[s.rng.choice(len(k), p=q/q.sum())]
def st(m, f, half='bottom'): return f'{m}_stairs[facing={f},half={half},shape=straight,waterlogged=false]'
def slab(m, t='bottom'): return f'{m}_slab[type={t},waterlogged=false]'
TIERS = [(68, 6, '밭'), (56, 6, '밭'), (44, 8, '돌단')]      # (반지름, 오름, 꼴)
TOP = np.cumsum([t[1] for t in TIERS]).tolist()          # 6 12 18 26 32
DIRS = {'남': (0, 1, 'north', 8), '북': (0, -1, 'south', 4), '동': (1, 0, 'west', 4), '서': (-1, 0, 'east', 4)}
def P(d, u, v): ax, az = DIRS[d][:2]; return (ax*u+(v if ax == 0 else 0), az*u+(v if az == 0 else 0))     # u 바깥 거리, v 옆
def build(V):
    b = Bd(V); rng = b.rng; T = C.tables(); y0 = b.y0; dx, dz = b.dx, b.dz; sh = dx.shape; AIR, GR, DI, ST = R('air'), R('grass_block', snowy='false'), R('dirt'), R('stone')
    # 1) 옛 신전 걷기, 큰길을 가운데까지 이음
    hi = (ground(V)+y0 > B) & (dx >= -73) & (dx <= 92) & (dz >= -73) & (dz <= 74); lb, _ = ndi.label(hi); old = ndi.binary_dilation(lb == lb[CZ-b.z0, CX-b.x0], iterations=2); q = old & ~ndi.binary_erosion(old, iterations=2); keep = (V[B-y0] != GR) & q & (np.abs(dx) > 6) & (np.abs(dz) > 6) & ~hi; old &= ~keep; b.old = old; print('옛 터', int(old.sum()), '다른 솟은 덩이', [(int((lb == i).sum())) for i in range(1, _+1) if i != lb[CZ-b.z0, CX-b.x0]][:12]); V[B+1-y0:, old] = AIR
    top = V[B-y0]; road = (np.abs(dx) <= 5) | (np.abs(dz) <= 5); top[old & ~road] = GR; V[B-1-y0][old] = DI; V[B-2-y0][old] = DI; top[old & road] = R('smooth_stone')
    # 2) 단 윤곽
    ang = np.arctan2(dz, dx); r = np.hypot(dx, dz); f1 = ndi.gaussian_filter(rng.standard_normal(sh), 14); f1 /= f1.std(); axis = np.minimum(np.abs(dx), np.abs(dz)); w = np.clip((axis-20)/12, 0, 1); H = np.zeros(sh, int); IN = []
    for k, (rad, rise, kind) in enumerate(TIERS):
        if kind == '밭': sq = (np.abs(dx)**2.7+np.abs(dz)**2.7)**(1/2.7); q = sq+w*(f1*3.4+4*np.sin(3*ang+k*.9)+2.6*np.sin(5*ang+1+k*1.7)); ins = np.where(axis <= 20, np.maximum(np.abs(dx), np.abs(dz)) <= rad, q <= rad+.5)
        elif kind == '돌단': m = np.maximum(np.abs(dx), np.abs(dz)); ins = (m <= rad) & (np.hypot(np.maximum(np.abs(dx)-rad+7, 0), np.maximum(np.abs(dz)-rad+7, 0)) <= 7.4)
        else: ins = r <= rad+.4
        if IN: ins = ins & ndi.binary_erosion(IN[-1], iterations=3)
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
        hh = np.zeros(sh); th = a+math.pi/2+rng.uniform(-.5, .5)
        for _ in range(7):                                                              # 비스듬히 선 판석 무리
            u_, v_ = rng.normal(0, s1*.62), rng.normal(0, s1*.28); ox, oz = rr*math.cos(a)+u_*math.cos(th)-v_*math.sin(th), rr*math.sin(a)+u_*math.sin(th)+v_*math.cos(th); p_, q_ = (dx-ox)*math.cos(th)+(dz-oz)*math.sin(th), -(dx-ox)*math.sin(th)+(dz-oz)*math.cos(th); L1, W1 = rng.uniform(3, 6.5), rng.uniform(1.8, 3.4)
            m = np.maximum(np.abs(p_)/L1, np.abs(q_)/W1)+np.abs(p_/L1*.35+q_/W1*.35); top_ = h1*rng.uniform(.45, 1.)*(1-.35*np.hypot(u_, v_)/s1)+p_*rng.uniform(-.5, .5)-q_*rng.uniform(0, .7); hh = np.maximum(hh, np.where(m < 1.08, top_, 0))
        t2 = np.where((hh > 1) & (axis > 24), np.rint(H*.6+hh+sm(1.)*.7).astype(int), 0); up = (t2 > H) & (H < 20)
        for z, x in np.argwhere(up):
            for y in range(H[z, x], t2[z, x]+1): V[y+B-y0, z, x] = R(('stone', 'andesite', 'stone', 'tuff', 'stone')[int(y*.6+x*.35+z*.2+rng.random()*1.4) % 5])
            if rng.random() < .25: V[t2[z, x]+B-y0, z, x] = R('moss_block') if rng.random() < .6 else R('mossy_cobblestone')
            H[z, x] = t2[z, x]
    # 4) 계단 네 줄: 6칸 오르고 6칸 쉼. 남쪽 폭 13, 나머지 9
    for d, (ax, az, fc, hw) in DIRS.items():
        for k, (rad, rise, _) in enumerate(TIERS):
            lo = TOP[k]-rise; west = 0                 # 남쪽 서편은 뱀이 타고 내려올 비탈 받침
            for i in range(rise):
                u = rad+rise-i; y = lo+i+1
                for v in range(-max(hw+2, west), hw+3):
                    x, z = P(d, u, v)
                    for yy in range(lo, y+1): b.p(x, yy, z, 'stone_bricks')
                    if abs(v) <= hw: b.p(x, y, z, st('polished_diorite' if abs(v) == hw else 'polished_andesite' if v == 0 else 'stone_brick', fc)); a_ = y+1
                    elif abs(v) <= hw+2: b.p(x, y, z, 'polished_andesite'); b.p(x, y+1, z, 'andesite' if abs(v) == hw+1 else 'stone_bricks'); a_ = y+2
                    else: b.p(x, y, z, b.mix()); a_ = y+1
                    for yy in range(a_, y+10): b.p(x, yy, z, 'air')
            for v in (-hw-2, -hw-1, hw+1, hw+2): x, z = P(d, rad+rise+1, v); b.p(x, lo+1, z, 'polished_andesite'); b.p(x, lo+2, z, 'chiseled_stone_bricks' if abs(v) == hw+1 else 'polished_andesite')
        for k in range(len(TIERS)-1):                                                 # 쉼참 바닥
            for u in range(TIERS[k+1][0]+TIERS[k+1][1]+1, TIERS[k][0]+1):
                for v in range(-hw, hw+1): x, z = P(d, u, v); b.p(x, TOP[k], z, b.mix({'polished_andesite': 5, 'andesite': 1, 'smooth_stone': 1.5}))
    niches(b); temple(b); altar(b); return b
WHITE = {'quartz_pillar[axis=y]': 8, 'calcite': 1.4, 'quartz_bricks': .9}
SHADE = {'polished_diorite': 7, 'diorite': .8}
PT = TOP[-1]          # 돌 마당 바닥(잔디 위 높이)
def niches(b):
    """돌단 벽: 사다리꼴 벽감과 그 위 번개·바람 꺾인 무늬 띠"""
    SD = {'남': ('west', 'east'), '북': ('west', 'east'), '동': ('north', 'south'), '서': ('north', 'south')}; R_, lo = TIERS[-1][0], TOP[-2]; n = 0
    for d in DIRS:
        for v0 in range(-32, 33, 6):
            if abs(v0) < 12 or (d == '남' and 10 < v0 < 22): continue
            for q in (-1, 0, 1):
                for y in (2, 3, 4): x, z = P(d, R_, v0+q); b.p(x, lo+y, z, 'air'); x, z = P(d, R_-1, v0+q); b.p(x, lo+y, z, 'tuff_bricks')
            for q, f in ((-1, SD[d][0]), (1, SD[d][1])): x, z = P(d, R_, v0+q); b.p(x, lo+4, z, st('stone_brick', f, 'top'))
            for q in range(-2, 3): x, z = P(d, R_, v0+q); b.p(x, lo+5, z, 'smooth_stone')
            n += 1; x, z = P(d, R_, v0)
            if n % 3 == 1: b.p(x, lo+2, z, 'lantern[hanging=false,waterlogged=false]')
def column(b, x, z, h, kind, y0=None, r=3):
    """창기둥 하나. kind: 온(머리받침) 창(창끝) 부(비스듬히 부러짐)"""
    rng = b.rng; y0 = PT if y0 is None else y0; R1 = r+.35; a0 = rng.uniform(0, 6.3); sl = rng.uniform(.7, 1.25)
    for q in range(-r-1, r+2):
        for e in range(-r-1, r+2):
            b.p(x+q, y0+1, z+e, b.mix({'polished_diorite': 4, 'andesite': 1, 'diorite': 1}))
            if math.hypot(q, e) <= r+1.05: b.p(x+q, y0+2, z+e, 'smooth_quartz')
    for q in range(-r, r+1):
        for e in range(-r, r+1):
            d_ = math.hypot(q, e)
            if d_ > R1: continue
            rim = d_ > R1-1.05; fl = rim and (q+e) % 2 == 0; top = h
            if kind == '부': top = h+sl*(q*math.cos(a0)+e*math.sin(a0))+rng.uniform(-1.3, 1.3)
            for y in range(3, int(round(top))+1):
                m = b.mix(SHADE if fl else WHITE)
                if y <= 4: m = 'dark_prismarine' if fl else 'prismarine_bricks'
                elif y <= 6 and (y == 5 or (q*3+e) % 2): m = 'prismarine_bricks' if not fl else 'prismarine'
                elif rim and y == 8+((q-e) % 4 == 0): m = 'gold_block'
                b.p(x+q, y0+y, z+e, m)
    if kind == '창':
        for q in range(-r-1, r+2):
            for e in range(-r-1, r+2):
                if math.hypot(q, e) <= r+1.1: b.p(x+q, y0+h, z+e, 'smooth_quartz')
                if max(abs(q), abs(e), (abs(q)+abs(e))*.72) <= r+.3: b.p(x+q, y0+h+1, z+e, 'prismarine_bricks')
        for t in range(12):
            R2 = (r+.4)*(1-t/11.5)
            for q in range(-r-1, r+2):
                for e in range(-r-1, r+2):
                    if max(abs(q), abs(e), (abs(q)+abs(e))*.72) <= max(R2, .2): b.p(x+q, y0+h+2+t, z+e, 'quartz_bricks' if (q+e) % 2 and R2 > 1 else 'smooth_quartz')
    if kind == '온':
        for k, w in ((1, r+1), (2, r+2)):
            for q in range(-w, w+1):
                for e in range(-w, w+1): b.p(x+q, y0+h+k, z+e, 'smooth_quartz' if k == 1 else b.mix({'polished_diorite': 4, 'smooth_quartz': 2}))
def fallen(b, x, z, yaw, n, y0, r=3, gap=()):
    """쓰러진 기둥: 토막 사이가 조금씩 벌어지고 비틀림"""
    c, s_ = math.cos(yaw), math.sin(yaw); ax = 'x' if abs(c) > abs(s_) else 'z'
    for t in np.arange(0, n, .5):
        if int(t/5) in gap or (t % 6) < .5: continue
        off = (int(t/6)*37 % 5-2)*.35; px, pz = x+c*t-s_*off, z+s_*t+c*off
        for q in np.arange(-r, r+.1, .5):
            for y in range(0, 2*r+1):
                if math.hypot(q, y-r) > r+.3: continue
                X, Z = int(round(px-s_*q)), int(round(pz+c*q)); f = (y+int(round(q))) % 2 == 0 and math.hypot(q, y-r) > r-.8
                b.p(X, y0+1+y, Z, b.mix(SHADE) if f else f'quartz_pillar[axis={ax}]' if b.rng.random() < .8 else 'calcite')
def rubble(b, x, z, n, s, y0):
    for _ in range(n):
        q, e = int(round(x+b.rng.normal(0, s))), int(round(z+b.rng.normal(0, s)))
        if b.g(q, y0+1, e) == 'air' and b.g(q, y0, e) != 'air' and max(abs(q), abs(e)) < 42 and min(abs(q), abs(e)) > 9:
            b.p(q, y0+1, e, b.mix({'calcite': 3, 'polished_diorite': 2, 'quartz_bricks': 1}))
            if b.rng.random() < .3: b.p(q, y0+2, e, slab('polished_diorite' if b.rng.random() < .5 else 'quartz'))
def beam(b, x0, x1, z, y, ends, w=3):
    """처마 돌보: 흰 돌 두 줄, 옥빛 줄, 튀어나온 갓돌. ends=(왼 부러짐, 오른 부러짐)"""
    for x in range(x0-6, x1+7):
        for k in range(5):
            for e in range(-w-1, w+2):
                l = x0-(b.rng.integers(0, 3)+(4-k) if ends[0] else 0); r_ = x1+(b.rng.integers(0, 3)+(4-k) if ends[1] else 0)
                if l <= x <= r_ and (abs(e) <= w or k == 4): b.p(x, y+k, z+e, ('quartz_bricks', 'smooth_quartz', 'prismarine_bricks', 'quartz_bricks', 'smooth_quartz')[k] if b.rng.random() < .9 else 'calcite')
def temple(b):
    PTf = PT
    # 바닥: 큰길은 매끈한 돌, 나머지는 판석. 이끼 낀 자리
    f = ndi.gaussian_filter(b.rng.standard_normal((90, 90)), 3.2); f /= f.std()
    for x in range(-43, 44):
        for z in range(-43, 44):
            if b.g(x, PTf, z) in ('air', 'grass_block') or b.g(x, PTf+1, z) != 'air': continue
            if min(abs(x), abs(z)) <= 5: m = 'smooth_stone' if min(abs(x), abs(z)) < 5 else 'polished_diorite'
            elif x % 7 == 0 or z % 7 == 3: m = 'andesite'
            else: m = b.mix({'polished_andesite': 6, 'smooth_stone': 1.2, 'stone_bricks': .8})
            if f[x+44, z+44] > 1.25 and min(abs(x), abs(z)) > 5: m = b.mix({'moss_block': 2, 'mossy_cobblestone': 1.2, 'mossy_stone_bricks': 1.5})
            b.p(x, PTf, z, m)
    # 북쪽: 남은 신전 앞면(기둥 여섯, 동쪽만 남은 처마와 박공)
    H = 24
    for x, k, h in ((-32, '부', 11), (-20, '온', H), (-9, '온', H), (9, '온', H), (20, '온', H), (32, '온', H)): column(b, x, -37, h, k)
    for x, k, h in ((32, '온', H), (-32, '부', 7)): column(b, x, -25, h, k)
    yb = PT+H+3; beam(b, -22, 37, -37, yb, (1, 0))
    for z in range(-37, -20):                                             # 동쪽 옆 처마 조각
        for k in range(5):
            for e in range(-4, 5):
                if z <= -23+b.rng.integers(0, 3)-k and (abs(e) <= 3 or k == 4) and b.g(32+e, yb+k, z) == 'air': b.p(32+e, yb+k, z, ('quartz_bricks', 'smooth_quartz', 'prismarine_bricks', 'quartz_bricks', 'smooth_quartz')[k])
    for x in range(-24, 38):                                              # 박공
        t = 13*(1-abs(x)/38.); cut = 99 if x > -8 else max(0, (x+22)*.95+(3, 0, -2, 1.5, -1)[(x//2) % 5]); tt = min(t, cut)
        for y in range(0, int(tt)+1):
            rf = y > t-2
            for e in range(-3, 4):
                if abs(e) <= 2 or rf: b.p(x, yb+5+y, -37+e, 'smooth_quartz' if rf else b.mix({'quartz_bricks': 4, 'calcite': 1.5, 'polished_diorite': 1}))
    for i in range(150):                                                  # 박공 가운데 소라 바람 무늬
        a = i*.075; q = .3+a*.47; X, Y = round(math.cos(a)*q), round(5.4+math.sin(a)*q)
        for zz in (-34, -40):
            if b.g(X, yb+5+Y, zz+(-1 if zz == -34 else 1)) != 'air': b.p(X, yb+5+Y, zz+(-1 if zz == -34 else 1), 'gold_block')
    # 제단을 둘러싼 창 넷
    for x, z, h in ((-21, -17, 30), (21, -17, 33), (-21, 17, 27), (21, 17, 24)): column(b, x, z, h, '창')
    # 바깥 줄: 창·부러진 것·그루터기, 남쪽은 낮게
    for x, z, h, k in ((-37, -8, 19, '창'), (-37, 9, 15, '부'), (-37, 23, 9, '부'), (37, -10, 21, '부'), (37, 9, 17, '창'), (37, 24, 6, '부'), (-31, 37, 17, '창'), (31, 37, 12, '부')): column(b, x, z, h, k)
    # 남쪽 들머리: 머리받침이 남은 기둥 둘, 처마는 끊어짐
    for sg in (-1, 1): column(b, sg*13, 37, 17, '온')
    beam(b, -17, -8, 37, PT+20, (0, 1), 2); beam(b, 11, 17, 37, PT+20, (1, 0), 2)
    fallen(b, -34, 30, math.radians(-28), 17, PT, gap=(2,)); fallen(b, 24, 31, math.radians(205), 11, PT); fallen(b, -33, -14, math.radians(-75), 9, PT)
    for x, z, n, s in ((-26, -35, 26, 3.5), (-16, 26, 20, 4), (28, 28, 22, 4), (-33, 4, 14, 3), (33, 0, 16, 4), (-28, -26, 24, 4), (8, 40, 6, 2)): rubble(b, x, z, n, s, PT)
def altar(b):
    """가운데 제단: 둥근 네 단, 소라 바람 무늬, 해 묶는 돌, 봉헌 물그릇, 화로 기둥"""
    y0 = PT
    for x in range(-18, 19):
        for z in range(-18, 19):
            q = math.hypot(x, z)
            for k, r_ in enumerate((17.4, 15.9, 14.4, 12.9)):
                if q <= r_: b.p(x, y0+1+k, z, 'polished_diorite' if q > r_-1.5 else 'stone_bricks')
            for y in range(1, 6):
                if q <= 17.4 and b.g(x, y0+y+4, z) != 'air' and y > 4: b.p(x, y0+y+4, z, 'air')
            if q <= 11.6: a = (math.atan2(z, x)+math.pi)/(2*math.pi); g = (q/4.6-a) % 1.; b.p(x, y0+4, z, 'prismarine_bricks' if g < .30 and q > 3 else 'smooth_quartz' if g < .44 and q > 3 else b.mix({'polished_andesite': 6, 'andesite': 1}))
            elif q <= 12.9: b.p(x, y0+4, z, 'gold_block' if (int(math.degrees(math.atan2(z, x))+180) % 45) < 5 else 'smooth_quartz')
    for d, (ax, az, fc, hw) in DIRS.items():
        for k, u in enumerate((17, 16, 14, 13)):
            for v in range(-4, 5):
                x, z = P(d, u, v); b.p(x, y0+1+k, z, st('quartz', fc))
                for uu in range(u-1, 11, -1): x, z = P(d, uu, v); (b.p(x, y0+1+k, z, 'polished_diorite') if b.g(x, y0+1+k, z) in ('air',) and uu > (17, 16, 14, 13)[min(k+1, 3)] else None)
    y1 = y0+5
    for z in range(-8, 9):
        for x in range(-8, 9):
            h = 0
            if max(abs(x*.92+z*.25), abs(z*1.12-x*.18), abs(x+z)*.72) <= 5.6: h = 1
            if max(abs(x*.95+z*.2-.4), abs(z*1.25-x*.12+.5)) <= 3.9: h = 2
            if max(abs(x-.5), abs(z*1.3+1)) <= 2.6: h = 4
            for y in range(h): b.p(x, y1+y, z, b.mix({'smooth_stone': 5, 'polished_andesite': 1.6, 'andesite': .8}))
    for x in (0, 1):
        for z in (-2, -1):
            for y in range(4, 11): b.p(x, y1+y, z, 'smooth_stone')
    b.p(0, y1+11, -2, 'smooth_stone'); b.p(1, y1+11, -2, slab('smooth_stone')); b.p(0, y1+11, -1, slab('smooth_stone'))
    for x in range(-2, 3):
        for z in range(7, 11): b.p(x, y1, z, 'smooth_quartz' if abs(x) == 2 or z in (7, 10) else 'water[level=0]')
    for x, z in ((-9, 24), (9, 24), (-9, -24), (9, -24)):                   # 가는 화로 기둥
        for q in (-1, 0, 1):
            for e in (-1, 0, 1): b.p(x+q, y0+1, z+e, 'polished_diorite'); b.p(x+q, y0+10, z+e, 'smooth_quartz' if q or e else 'quartz_bricks')
        for y in range(2, 10): b.p(x, y0+y, z, 'quartz_pillar[axis=y]')
        for q in range(-2, 3):
            for e in range(-2, 3):
                if abs(q)+abs(e) <= 3: b.p(x+q, y0+11, z+e, 'waxed_cut_copper' if max(abs(q), abs(e)) == 2 else 'hay_block[axis=y]' if not (q or e) else 'waxed_cut_copper')
        b.p(x, y0+12, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
def fountains(b):
    """물 계단: 남쪽 계단 동편. 단마다 벽 구멍에서 물줄기가 떨어져 수반에 고임"""
    x = 16
    for k, (rad, rise, _) in enumerate(TIERS):
        lo = TOP[k]-rise; zf = rad+1; yT = TOP[k]-1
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
            for Z in range(rad+6, TIERS[k-1][0]): b.p(x, TOP[k-1], Z, 'chiseled_stone_bricks' if Z % 3 == 0 else 'smooth_stone')
def plants(b):
    out = (np.abs(b.dx) < 110) & (np.abs(b.dz) < 100) & ~((b.dx >= -73) & (b.dx <= 92) & (b.dz >= -73) & (b.dz <= 74)); L0 = b.V[B-b.y0] == R('grass_block', snowy='false'); GD = float((b.V[B-b.y0+1][out & L0] == R('short_grass')).mean()); print('둘레 잔디 풀 비율', round(GD, 2))
    V, y0 = b.V, b.y0; sh = b.dx.shape; rng = b.rng; GR = R('grass_block', snowy='false'); f = ndi.gaussian_filter(rng.standard_normal(sh), 5); f /= f.std(); AIR = R('air'); sg = [R('short_grass')]*10+[R('fern')]*2; fl = [R('wildflowers', facing='north', flower_amount='3'), R('azure_bluet'), R('dandelion'), R('oxeye_daisy')]
    for z, x in np.argwhere((b.dx >= -73) & (b.dx <= 92) & (b.dz >= -73) & (b.dz <= 74)):
        g = np.nonzero(V[B-y0:B-y0+34, z, x] == GR)[0]
        if not len(g): continue
        y = B-y0+int(g[-1])
        if V[y+1, z, x] != AIR: continue
        p = rng.random(); lawn = y == B-y0
        if p < (GD if lawn else .5): V[y+1, z, x] = sg[rng.integers(12)]
        elif not lawn and p < .72 and f[z, x] > .35: V[y+1, z, x] = fl[int(abs(f[z, x])*1.7) % 4]
def vines(b):
    """계단밭 벽에 드문 덩굴 무리"""
    V, y0 = b.V, b.y0; rng = b.rng; AIR = R('air'); wall = np.isin(V, [R(n) for n in ROCK]); f = ndi.gaussian_filter(rng.standard_normal(b.dx.shape), 3); f /= f.std(); lawn = (np.abs(b.dx) < 74) & (np.abs(b.dz) < 74) & (np.minimum(np.abs(b.dx), np.abs(b.dz)) > 17)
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
