"""26-0 하늘 제단: 기둥 신전을 걷고 '깃털 뱀의 바람 제단'으로.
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
TIERS = [(66, 6, '밭'), (54, 6, '밭'), (42, 6, '밭'), (30, 8, '돌단'), (18, 6, '둥근')]      # (반지름, 오름, 꼴)
TOP = np.cumsum([t[1] for t in TIERS]).tolist()          # 6 12 18 26 32
DIRS = {'남': (0, 1, 'north', 6), '북': (0, -1, 'south', 4), '동': (1, 0, 'west', 4), '서': (-1, 0, 'east', 4)}
def P(d, u, v): ax, az = DIRS[d][:2]; return (ax*u+(v if ax == 0 else 0), az*u+(v if az == 0 else 0))     # u 바깥 거리, v 옆
def build(V):
    b = Bd(V); rng = b.rng; T = C.tables(); y0 = b.y0; dx, dz = b.dx, b.dz; sh = dx.shape; AIR, GR, DI, ST = R('air'), R('grass_block', snowy='false'), R('dirt'), R('stone')
    # 1) 옛 신전 걷기, 큰길을 가운데까지 이음
    hi = (ground(V)+y0 > B) & (dx >= -73) & (dx <= 92) & (dz >= -73) & (dz <= 74); lb, _ = ndi.label(hi); old = ndi.binary_dilation(lb == lb[CZ-b.z0, CX-b.x0], iterations=2); q = old & ~ndi.binary_erosion(old, iterations=2); keep = (V[B-y0] != GR) & q & (np.abs(dx) > 6) & (np.abs(dz) > 6) & ~hi; old &= ~keep; b.old = old; print('옛 터', int(old.sum()), '다른 솟은 덩이', [(int((lb == i).sum())) for i in range(1, _+1) if i != lb[CZ-b.z0, CX-b.x0]][:12]); V[B+1-y0:, old] = AIR
    top = V[B-y0]; road = (np.abs(dx) <= 5) | (np.abs(dz) <= 5); top[old & ~road] = GR; V[B-1-y0][old] = DI; V[B-2-y0][old] = DI; top[old & road] = R('smooth_stone')
    # 2) 단 윤곽
    ang = np.arctan2(dz, dx); r = np.hypot(dx, dz); f1 = ndi.gaussian_filter(rng.standard_normal(sh), 14); f1 /= f1.std(); axis = np.minimum(np.abs(dx), np.abs(dz)); w = np.clip((axis-14)/12, 0, 1); H = np.zeros(sh, int); IN = []
    for k, (rad, rise, kind) in enumerate(TIERS):
        if kind == '밭': sq = (np.abs(dx)**2.7+np.abs(dz)**2.7)**(1/2.7); q = sq+w*(f1*3.4+4*np.sin(3*ang+k*.9)+2.6*np.sin(5*ang+1+k*1.7)); ins = np.where(axis <= 14, np.maximum(np.abs(dx), np.abs(dz)) <= rad, q <= rad+.5)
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
        t2 = np.where((hh > 1) & (axis > 17), np.rint(H*.6+hh+sm(1.)*.7).astype(int), 0); up = (t2 > H) & (H < 26)
        for z, x in np.argwhere(up):
            for y in range(H[z, x], t2[z, x]+1): V[y+B-y0, z, x] = R(('stone', 'andesite', 'stone', 'tuff', 'stone')[int(y*.6+x*.35+z*.2+rng.random()*1.4) % 5])
            if rng.random() < .25: V[t2[z, x]+B-y0, z, x] = R('moss_block') if rng.random() < .6 else R('mossy_cobblestone')
            H[z, x] = t2[z, x]
    # 4) 계단 네 줄: 6칸 오르고 6칸 쉼. 남쪽 폭 13, 나머지 9
    for d, (ax, az, fc, hw) in DIRS.items():
        for k, (rad, rise, _) in enumerate(TIERS):
            lo = TOP[k]-rise; west = 13 if d == '남' and k < 4 else 0                 # 남쪽 서편은 뱀이 타고 내려올 비탈 받침
            for i in range(rise):
                u = rad+rise-i; y = lo+i+1
                for v in range(-max(hw+2, west), hw+3):
                    x, z = P(d, u, v)
                    for yy in range(lo, y+1): b.p(x, yy, z, 'stone_bricks')
                    if abs(v) <= hw: b.p(x, y, z, st('polished_andesite' if abs(v) == hw or v == 0 else 'stone_brick', fc)); a_ = y+1
                    elif abs(v) <= hw+2: b.p(x, y, z, 'polished_andesite'); b.p(x, y+1, z, 'andesite' if abs(v) == hw+1 else 'stone_bricks'); a_ = y+2
                    else: b.p(x, y, z, b.mix()); a_ = y+1
                    for yy in range(a_, y+10): b.p(x, yy, z, 'air')
            for v in (-hw-2, -hw-1, hw+1, hw+2): x, z = P(d, rad+rise+1, v); b.p(x, lo+1, z, 'polished_andesite'); b.p(x, lo+2, z, 'chiseled_stone_bricks' if abs(v) == hw+1 else 'polished_andesite')
        for k in range(len(TIERS)-1):                                                 # 쉼참 바닥
            for u in range(TIERS[k+1][0]+TIERS[k+1][1]+1, TIERS[k][0]+1):
                for v in range(-hw, hw+1): x, z = P(d, u, v); b.p(x, TOP[k], z, b.mix({'polished_andesite': 5, 'andesite': 1, 'smooth_stone': 1.5}))
    # 5) 돌단 사다리꼴 벽감
    n = 0; SD = {'남': ('west', 'east'), '북': ('west', 'east'), '동': ('north', 'south'), '서': ('north', 'south')}
    for d in DIRS:
        for v0 in range(-20, 21, 5):
            if abs(v0) < 10 or (d == '남' and v0 == -10): continue
            for q in (-1, 0, 1):
                for y in (20, 21, 22): b.p(*[P(d, 30, v0+q)[0], y, P(d, 30, v0+q)[1]], 'air'); xi, zi = P(d, 29, v0+q); b.p(xi, y, zi, 'tuff_bricks')
            for q, f in ((-1, SD[d][0]), (1, SD[d][1])): x, z = P(d, 30, v0+q); b.p(x, 22, z, st('stone_brick', f, 'top'))
            for q in (-2, -1, 0, 1, 2): x, z = P(d, 30, v0+q); b.p(x, 23, z, 'smooth_stone')
            n += 1; x, z = P(d, 30, v0)
            if n % 3 == 1: b.p(x, 20, z, 'lantern[hanging=false,waterlogged=false]')
    # 6) 우슈누 문: 남쪽 계단이 돌단 위에 닿는 자리, 두 겹 사다리꼴
    for z, o in ((29, 0), (28, 1), (27, 0)):
        for y in range(27, 37):
            t = (y-27)//4
            for x in range(-10, 11):
                if 7-t-o <= abs(x) <= 10-(y-27)//4: b.p(x, y, z, b.mix({'stone_bricks': 4, 'polished_andesite': 2, 'andesite': 1.5}))
        for x in range(-9, 10): b.p(x, 37, z, 'smooth_stone')
        for x in range(-8, 9): b.p(x, 38, z, 'polished_andesite')
        for x in range(-6, 7): b.p(x, 39, z, slab('polished_andesite'))
    # 7) 꼭대기: 소라 단면(바람 장식) 바닥 무늬, 낮은 턱, 인티와타나, 봉헌 그릇, 화로
    for z in range(-18, 19):
        for x in range(-18, 19):
            rr = math.hypot(x, z)
            if rr <= 16.2: a = (math.atan2(z, x)+math.pi)/(2*math.pi); g = (rr/5.2-a) % 1.; b.p(x, 32, z, 'calcite' if g < .30 and rr > 4 else 'dark_prismarine' if g < .42 and rr > 4 else b.mix({'polished_andesite': 6, 'andesite': 1}))
            if 17. < rr <= 18.4 and min(abs(x), abs(z)) > (7 if z > 0 and abs(x) < abs(z) else 5): b.p(x, 33, z, 'polished_andesite' if (x*3+z) % 7 else 'chiseled_stone_bricks')
    for z in range(-8, 9):
        for x in range(-8, 9):
            h = 0
            if max(abs(x*.92+z*.25), abs(z*1.12-x*.18), abs(x+z)*.72) <= 6.2: h = 1
            if max(abs(x*.95+z*.2-.4), abs(z*1.25-x*.12+.5)) <= 4.2: h = 2
            if max(abs(x-.5), abs(z*1.3+1)) <= 2.6: h = 4
            for y in range(33, 33+h): b.p(x, y, z, b.mix({'smooth_stone': 5, 'polished_andesite': 1.6, 'andesite': .8}))
    for x in (0, 1):
        for z in (-2, -1):
            for y in range(37, 43): b.p(x, y, z, 'smooth_stone')
    b.p(0, 43, -2, 'smooth_stone'); b.p(1, 43, -2, slab('smooth_stone')); b.p(0, 43, -1, slab('smooth_stone'))
    for x in range(-2, 3):
        for z in range(9, 13): b.p(x, 33, z, 'polished_andesite' if abs(x) == 2 or z in (9, 12) else 'water[level=0]')
    for ax, az in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x, z = ax*10, az*10
        for q in (-1, 0, 1):
            for e in (-1, 0, 1): b.p(x+q, 33, z+e, 'polished_andesite' if q or e else 'chiseled_stone_bricks')
        for q, e, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south'), (0, 1, 'north')): b.p(x+q, 34, z+e, st('polished_andesite', f))
        b.p(x, 34, z, 'hay_block[axis=y]'); b.p(x, 35, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    return b
def serpent(b):
    """깃털 뱀 한 마리: 꼬리는 둥근 단 남동, 단을 감고(동·북·서 계단 위는 솟아 문이 됨) 남쪽 계단 서편을 타고 내려와 머리가 앞마당에"""
    pts = []; R0 = 23.4
    for a in np.linspace(math.radians(58), math.radians(-226), 420):
        bump = 0
        for c in (0, -90, -180): dd = abs(math.degrees(a)-c); bump = max(bump, 10.5*(.5+.5*math.cos(math.pi*min(dd/36, 1))))
        pts.append((R0*math.cos(a), 28.4+bump, R0*math.sin(a)))
    def prof(zv):
        h = 26.
        for k in range(3, -1, -1):
            rad, rise, _ = TIERS[k]; lo = TOP[k]-rise
            if zv <= rad: break
            h = lo+max(0, rad+rise-zv)
        return h
    x, y, z = pts[-1]; tx = -11.
    for t in np.linspace(0, 1, 40)[1:]: s_ = t*t*(3-2*t); pts.append((x+(tx-x)*s_, 28.4+.8*math.sin(math.pi*t), z+(31-z)*t))
    n0 = len(pts)
    for zv in np.arange(31, 74, .35): pts.append((tx, prof(zv)+2.8, zv))
    q = np.array(pts); q[n0-10:, 1] = ndi.gaussian_filter1d(q[n0-10:, 1], 4, mode='nearest')
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; tot = L_[-1]; prev = None; fe = []
    for i, (x, y, z) in enumerate(q):
        s = L_[i]; rad = float(np.interp(s, [0, 14, 45, tot-30, tot], [.8, 1.4, 2.2, 2.7, 2.6])); d = q[min(i+2, len(q)-1)]-q[max(i-2, 0)]; d = d/np.linalg.norm(d); side = np.cross(d, [0, 1, 0]); side /= np.linalg.norm(side)+1e-9; up = np.cross(side, d); m_ = int(math.ceil(rad))+1
        for X in range(int(x)-m_-1, int(x)+m_+2):
            for Y in range(int(y)-m_, int(y)+m_+2):
                for Z in range(int(z)-m_-1, int(z)+m_+2):
                    e = np.array((X-x, Y-y, Z-z)); 
                    if abs(e@d) > .8: continue
                    a, c = e@side, e@up
                    if a*a+c*c > (rad+.25)**2: continue
                    k_ = int(s/2.6+abs(math.atan2(c, a)-math.pi/2)*1.1) % 3; b.p(X, Y, Z, 'calcite' if c < -.55*rad else 'dark_prismarine' if k_ == 0 else 'oxidized_cut_copper' if k_ == 1 else 'prismarine_bricks')
        if prev is None or s-prev > 2.1: prev = s; fe.append((x, y, z, rad, d, up, int(s/2.1)))
    for x, y, z, rad, d, up, j in fe:
        hg = 1 if rad < 1.6 else 2 if j % 2 else 3
        for h in np.arange(0, hg-.4, .5): b.p(*(np.array((x, y, z))+up*(rad+.4+h*.9)-d*(h*.45)), 'calcite' if h > 1.7 else 'red_terracotta' if h > .7 else 'oxidized_cut_copper')
    head(b, -11, 74)
def head(b, cx, cz):
    """머리: 남쪽을 봄. 벌린 입·송곳니·눈·목깃 깃털·갈라진 혀"""
    J, K, W, RD = 'dark_prismarine', 'oxidized_cut_copper', 'calcite', 'red_terracotta'
    for rr, (zz, r0, r1) in enumerate(((cz-1, 4., 9.6), (cz+1, 4.4, 7.8))):                       # 목깃 깃털
        for i in range(15):
            a = math.radians(-20+i*15.7); L1 = r1-(1.6 if i % 2 else 0)
            for t in np.arange(r0, L1, .4):
                X, Y = cx+math.cos(a)*t, 4.6+math.sin(a)*t
                if Y >= 1: f = (t-r0)/(L1-r0); b.p(X, Y, zz-round(f*2.2), W if f > .82 else RD if f > .6 and rr == 0 else (J if (i+rr) % 2 else K))
    sk = lambda X, Y, Z: J if (X+Z*2+Y) % 5 == 0 else K if (X*2+Z+Y) % 4 == 0 else 'prismarine_bricks'
    def ell(x0, y0, z0, rx, ry, rz, cond=lambda Y: True):
        for X in range(int(x0-rx)-1, int(x0+rx)+2):
            for Y in range(max(1, int(y0-ry)-1), int(y0+ry)+2):
                for Z in range(int(z0-rz)-1, int(z0+rz)+2):
                    if ((X-x0)/rx)**2+((Y-y0)/ry)**2+((Z-z0)/rz)**2 <= 1 and cond(Y): b.p(X, Y, Z, sk(X, Y, Z))
    ell(cx, 4.4, cz+3, 4.6, 4.3, 5.2); ell(cx, 6.2, cz+8.5, 4.2, 2.6, 6.6, lambda Y: Y >= 6); ell(cx, 1.6, cz+7.5, 3.6, 1.9, 6.2, lambda Y: Y <= 2)
    for Z in range(cz+4, cz+14):                                                                # 입속
        for X in range(cx-3, cx+4):
            for Y in (3, 4, 5): 
                if Z > cz+6: b.p(X, Y, Z, 'air')
                elif abs(X-cx) < 3: b.p(X, Y, Z, RD)
            if abs(X-cx) < 3 and b.g(X, 2, Z) != 'air': b.p(X, 2, Z, RD)
    for X in (cx-3, cx+3): b.p(X, 5, cz+11, W); b.p(X, 4, cz+11, W); b.p(X, 5, cz+8, W); b.p(X, 3, cz+10, W)      # 송곳니
    for X in (cx-1, cx+1): b.p(X, 5, cz+14, W)
    for Z in range(cz+8, cz+15): b.p(cx, 3, Z, RD)
    for X, Z in ((cx-1, cz+15), (cx+1, cz+15), (cx-2, cz+16), (cx+2, cz+16), (cx, cz+15)): b.p(X, 3, Z, RD)
    for sg in (-1, 1):
        X = cx+sg*4
        for Y, Z, m in ((7, cz+6, 'gold_block'), (7, cz+7, 'black_concrete'), (7, cz+5, W), (8, cz+6, W), (8, cz+7, W), (6, cz+6, W), (6, cz+7, W), (7, cz+8, W)): b.p(X, Y, Z, m)
        for Z in range(cz+3, cz+10): b.p(cx+sg*4, 9, Z, J); b.p(cx+sg*3, 9, Z, K)
        b.p(cx+sg*2, 8, cz+13, 'black_concrete')
        for Y, Z in ((4, cz+1), (4, cz+2), (5, cz+3), (3, cz+3), (4, cz+4), (3, cz+1)): b.p(cx+sg*5, Y, Z, W)      # 소라 귀장식
        b.p(cx+sg*5, 4, cz+3, 'gold_block')
def fountains(b):
    """물 계단: 남쪽 계단 동편. 단마다 벽 구멍에서 물줄기가 떨어져 수반에 고임"""
    x = 13
    for k, (rad, rise, _) in enumerate(TIERS[:4]):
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
    nm = sys.argv[1]; V = snap('신전').copy(); V0 = V.copy(); b = build(V); fountains(b); serpent(b); vines(b); plants(b); d = V != V0; print(nm, '바뀐 칸', int(d.sum()), '높이', int(np.nonzero(d.any((1, 2)))[0].min())+b.y0, int(np.nonzero(d.any((1, 2)))[0].max())+b.y0)
    u, i = np.unique(V, return_inverse=True); np.savez_compressed(ED/f'새_{nm}.npz', v=i.reshape(V.shape).astype(np.uint16), keys=np.array([io.REG.keys[k] for k in u]))
