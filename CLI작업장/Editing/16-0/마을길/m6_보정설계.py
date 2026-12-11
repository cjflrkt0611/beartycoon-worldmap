"""16-0 마을길 정본 검토 뒤 보정 설계(세계 읽기만). python -I -X utf8 m6_보정설계.py
지금 정본을 다시 읽어(쓴 뒤 상태) 검토 고칠칸.json '다시설계' 항목을 칸 목록으로 만든다.
 1) 사막 잇기 셋: 서쪽 길망 끝 → 사당 북쪽 빈터, 안뜰 집 가지 → 빈터(사당 서쪽으로), 마을 문 북쪽 → 동서 길
 2) 사막·바람 1칸 폭 사슬 → 2×2 네모에 들게 옆 칸 더함(폭 2)
 3) 30칸 넘는 곧은 구간 6곳 → 가운데가 2–3.5칸 비낀 굽이 하나(새 칸 더하고, 굽이 밖으로 남는 옛 칸은 둘레 땅으로)
잠금: 설치 기록 상자(15-1 설치기록_목록) 안 칸은 어떤 것도 바꾸지 않음(오아시스 호수 48 상자는 모래 칸만 허용 — 1차와 같음).
출력: 보정칸.npz(E,KT,WHY), 보정설계.json, 보정2d_사막.npz(그림용)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import mg_lib as M, route_lib as R
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.1f}s]', *a, flush=True)
RV = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토_마을길\고칠칸.json', encoding='utf8'))
def is_plant(n):
    return n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip',
                 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'dead_bush',
                 'snow', 'moss_carpet', 'pink_petals', 'leaf_litter', 'wildflowers', 'bush', 'short_dry_grass', 'tall_dry_grass', 'firefly_bush',
                 'brown_mushroom', 'red_mushroom', 'glow_lichen', 'vine', 'torchflower', 'cactus_flower', 'pale_moss_carpet') or n.endswith('_leaves')
VIL = {  # 읽을 상자, 길 재질(온 블록·반블록), 땅 블록, 되돌릴 땅
    '사막': dict(box=(5070, 2985, 5310, 3195), road=('cut_red_sandstone', 'red_sandstone', 'smooth_sandstone'), ground=('sand', 'red_sand', 'sandstone'), back='minecraft:sand', open=[48]),
    '바람': dict(box=(4400, 1360, 5520, 2290), road=('gravel', 'cobblestone', 'andesite'), ground=('grass_block', 'dirt', 'coarse_dirt', 'podzol'), back='minecraft:grass_block[snowy=false]', open=[]),
    '로비': dict(box=(3050, 3150, 3130, 3190), road=('cobblestone', 'mossy_cobblestone', 'gravel'), ground=('grass_block', 'dirt', 'coarse_dirt', 'podzol'), back='minecraft:grass_block[snowy=false]', open=[]),
    '엘프': dict(box=(770, 2830, 855, 2870), road=('mossy_cobblestone', 'cobblestone', 'moss_block'), ground=('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'rooted_dirt'), back='minecraft:grass_block[snowy=false]', open=[]),
}
RECS = M.records()
E = []          # (x, y, z, 전, 후, 까닭)
REPORT = {}
def read_cols(box):
    """상자 칸마다 맨 위 단단한 블록(풀·잎 빼고) 높이 T, 그 블록·밑 블록·위 두 칸 열쇠(전역 번호로 모았다가 끝에 열쇠로)"""
    x0, z0, x1, z1 = box; SX, SZ = x1-x0+1, z1-z0+1
    T = np.full((SZ, SX), -999, np.int32); I = {k: np.zeros((SZ, SX), np.int64) for k in ('TB', 'BELOW', 'U1', 'U2')}
    Tt = 128
    for tz in range(z0//Tt*Tt, z1+1, Tt):
        for tx in range(x0//Tt*Tt, x1+1, Tt):
            a0, a1 = max(z0, tz), min(z1, tz+Tt-1); b0, b1 = max(x0, tx), min(x1, tx+Tt-1)
            if a0 > a1 or b0 > b1: continue
            V, (vx, vz) = L.read_box(tx, tz, tx+Tt-1, tz+Tt-1)
            solid = np.array([not (n in ('air', 'cave_air', 'void_air') or is_plant(n)) for n in io.REG.names])
            sub = V[:, a0-vz:a1-vz+1, b0-vx:b1-vx+1]
            sm = solid[sub]; top = 383-np.argmax(sm[::-1], 0); top[~sm.any(0)] = 1
            tk = lambda y: np.take_along_axis(sub, np.clip(y, 0, 383)[None], 0)[0]
            sl = (slice(a0-z0, a1-z0+1), slice(b0-x0, b1-x0+1))
            T[sl] = top-64; I['TB'][sl] = tk(top); I['BELOW'][sl] = tk(top-1); I['U1'][sl] = tk(top+1); I['U2'][sl] = tk(top+2)
            del V
    KY = np.array(io.REG.keys, object)
    TB, BELOW, U1, U2 = KY[I['TB']], KY[I['BELOW']], KY[I['U1']], KY[I['U2']]
    UP = np.stack([U1, U2], -1)
    return T, TB, BELOW, UP
def nm(k): return k.split('[')[0].replace('minecraft:', '')
for vname, cf in VIL.items():
    x0, z0, x1, z1 = cf['box']; SX, SZ = x1-x0+1, z1-z0+1
    T, TB, BELOW, UP = read_cols(cf['box']); log(vname, '읽음', SX, SZ)
    names = np.vectorize(nm, otypes=[object])(TB)
    roadset = set(cf['road']) | {r+'_slab' for r in cf['road']} | {'cobblestone_slab', 'mossy_cobblestone_slab', 'cut_red_sandstone_slab', 'red_sandstone_slab', 'smooth_sandstone_slab', 'andesite_slab'}
    ROAD = np.vectorize(lambda n: n in roadset)(names)
    SLABC = np.vectorize(lambda n: n.endswith('_slab'))(names) & ROAD
    GRD = np.vectorize(lambda n: n in cf['ground'])(names)
    okf = np.vectorize(lambda k: nm(k) in ('air', 'cave_air') or is_plant(nm(k)))
    HEADOK = okf(UP[..., 0]) & okf(UP[..., 1])
    LOCK = np.zeros((SZ, SX), bool); OPEN = np.zeros((SZ, SX), bool)
    for r in RECS:
        a, b, c, d = max(r['x0'], x0), max(r['z0'], z0), min(r['x1'], x1), min(r['z1'], z1)
        if a > c or b > d: continue
        (OPEN if r['i'] in cf['open'] else LOCK)[b-z0:d-z0+1, a-x0:c-x0+1] = True
    OPEN &= ~LOCK
    ROAD &= ~LOCK
    # 길 칸 = 1차에 이 작업이 길 재질로 쓴 칸(+검토 보정 칸)만. 바람 벼랑의 안산암·자갈 같은 자연 블록을 길로 읽지 않음
    WR = np.zeros((SZ, SX), bool)
    dd = np.load(os.path.join(HERE, f'바꿀칸_{vname}.npz')); KTv = [str(k) for k in dd['KT']]
    isr = np.array([nm(k) in roadset for k in KTv])
    for xq, yq, zq, bq, aq in dd['E']:
        if isr[aq] and x0 <= xq <= x1 and z0 <= zq <= z1: WR[zq-z0, xq-x0] = True
    for c in RV['칸']:
        if c['마을'] == vname and nm('minecraft:'+c['후']) in roadset and x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1: WR[c['z']-z0, c['x']-x0] = True
    ROAD &= WR
    SURF = T.astype(np.float32)+np.where(SLABC, -0.5, 0)+1      # 걷는 높이(반블록이면 반 칸 낮음)
    CANADD = GRD & HEADOK & ~LOCK & (~OPEN | np.vectorize(lambda n: n in ('sand', 'red_sand'))(names))
    ADD = np.zeros((SZ, SX), bool); ADDMAT = np.empty((SZ, SX), object); REVM = np.zeros((SZ, SX), bool)
    def matnear(z, x, rr=4):
        a, b, c, d = max(0, z-rr), z+rr+1, max(0, x-rr), x+rr+1
        zz, xx = np.nonzero(ROAD[a:b, c:d] & ~SLABC[a:b, c:d])
        if not len(zz): return 'minecraft:'+cf['road'][0]
        j = np.argmin((zz+a-z)**2+(xx+c-x)**2); k = TB[zz[j]+a, xx[j]+c]
        return k if '[' not in k else 'minecraft:'+cf['road'][0]
    def add(z, x, ref_surf, why):
        if not (0 <= z < SZ and 0 <= x < SX) or ROAD[z, x] or ADD[z, x] or not CANADD[z, x]: return False
        if abs((T[z, x]+1)-ref_surf) > 1.01: return False
        ADD[z, x] = True; ADDMAT[z, x] = why; return True
    rep = {}
    # ---------------------------------------------------- 1) 사막 잇기
    if vname == '사막':
        cost = 1.0+1.4*np.clip(R.noise((SZ, SX), 6, 2201)+1, 0, None)
        cost = np.where(ROAD, 0.4, cost)
        blk = ~(CANADD | ROAD)
        G = R.Grid(T, cost, blk)
        links = [('서쪽 길망 → 빈터', (5157, 3101), (5196, 3114), 10, 1.2), ('안뜰 집 가지 → 빈터(사당 서쪽)', (5188, 3173), (5200, 3124), 8, 0.8),
                 ('마을 문 북쪽 → 동서 길', (5262, 3127), (5262, 3110), 4, 0.8)]
        for nm_, s, t, rr, rad in links:
            zz, xx = np.mgrid[0:SZ, 0:SX]
            tgt = ROAD & (np.hypot(xx+x0-t[0], zz+z0-t[1]) <= rr)
            # 시작 = 시작점에서 가장 가까운 길 칸(같은 덩어리가 아닌 쪽)
            sz_, sx_ = np.nonzero((ROAD | CANADD) & ~tgt & (np.hypot(xx+x0-s[0], zz+z0-s[1]) <= 3))
            if not len(sz_) or not tgt.any(): rep[nm_] = '시작·끝 칸 없음'; continue
            j = np.argmin(np.hypot(sx_+x0-s[0], sz_+z0-s[1])+np.where(ROAD[sz_, sx_], 0, 1.5)); sp = (sz_[j], sx_[j])
            d, pred = G.from_sources(tgt)
            if not np.isfinite(d[sp]): rep[nm_] = '못 이음'; continue
            path = G.trace(pred, *sp); n0 = 0
            for (z, x) in path:
                for dz in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if np.hypot(dz, dx)*(1+0.25*np.sin(z*0.7+x*0.4)) <= rad+0.45: n0 += add(z+dz, x+dx, SURF[z, x], nm_)
                n0 += add(z, x, SURF[z, x], nm_)
            rep[nm_] = dict(길이=len(path), 더한칸=int(n0), 시작=(int(sp[1]+x0), int(sp[0]+z0)))
    # ---------------------------------------------------- 3) 곧은 구간 굽이
    STR = {'사막': [((5244, 3106), (5244, 3074))], '바람': [((4690, 1399), (4689, 1440)), ((5453, 1580), (5454, 1619)), ((4790, 1683), (4790, 1714))],
           '로비': [((3107, 3170), (3073, 3170))], '엘프': [((836, 2850), (786, 2850))]}[vname]
    rng = np.random.default_rng({'사막': 1, '바람': 2, '로비': 3, '엘프': 4}[vname])
    zz, xx = np.mgrid[0:SZ, 0:SX]
    for (a, b) in STR:
        a_ = np.array(a, float); b_ = np.array(b, float); Lg = np.hypot(*(b_-a_)); u = (b_-a_)/Lg; nrm = np.array([-u[1], u[0]])
        px, pz = xx+x0+0.5-a_[0], zz+z0+0.5-a_[1]
        t = px*u[0]+pz*u[1]; q = px*nrm[0]+pz*nrm[1]
        band_old = ROAD & (t >= -1) & (t <= Lg+1) & (np.abs(q) <= 3.5)
        w = int(np.clip(round(band_old.sum()/max(Lg, 1)), 2, 4))
        best = None
        for side in (1, -1):
            for A in (3.2, 2.5):
                Ai = A*side*rng.uniform(0.9, 1.1)
                f = Ai*np.sin(np.pi*np.clip(t/Lg, 0, 1))**1.3
                band_new = (t >= 0) & (t <= Lg) & (q >= f-w/2) & (q < f+w/2)
                need = band_new & ~ROAD
                ok = need & CANADD
                # 높이: 같은 t의 옛 길 걷는 높이와 1칸 안
                score = ok.sum()/max(1, need.sum())
                if best is None or score > best[0]+0.05: best = (score, Ai, band_new)
        score, Ai, band_new = best
        nm_ = f'곧은 구간 굽이 {a}→{b}'
        if score < 0.85: rep[nm_] = f'못 굽힘(더할 칸 중 막힌 칸 {1-score:.0%})'; continue
        ref = np.where(band_old, SURF, np.nan)
        n_add = 0
        for z, x in zip(*np.nonzero(band_new & ~ROAD)):
            ti = t[z, x]; m = band_old & (np.abs(t-ti) <= 1.5)
            rs = float(np.nanmedian(ref[m])) if m.any() else T[z, x]+1
            n_add += add(z, x, rs, nm_)
        rev = band_old & ~band_new & (t >= 2) & (t <= Lg-2)
        REVM |= rev
        rep[nm_] = dict(폭=w, 비낌=round(float(Ai), 1), 더한칸=int(n_add), 되돌린칸=int(rev.sum()))
    # ---------------------------------------------------- 2) 1칸 폭 사슬 넓힘(사막·바람)
    if vname in ('사막', '바람'):
        RR = (ROAD | ADD) & ~REVM
        def thin_mask(Rm):
            sq = Rm[:-1, :-1] & Rm[1:, :-1] & Rm[:-1, 1:] & Rm[1:, 1:]
            cov = np.zeros_like(Rm); cov[:-1, :-1] |= sq; cov[1:, :-1] |= sq; cov[:-1, 1:] |= sq; cov[1:, 1:] |= sq
            return Rm & ~cov
        th0 = thin_mask(RR); n_thin0 = int(th0.sum()); n_add = 0
        for z, x in zip(*np.nonzero(th0)):
            if not thin_mask(RR[max(0, z-1):z+2, max(0, x-1):x+2])[min(z, 1), min(x, 1)]: continue
            cands = []
            for dz in (-1, 0):
                for dx in (-1, 0):
                    cells = [(z+dz+i, x+dx+j) for i in (0, 1) for j in (0, 1)]
                    if any(not (0 <= c[0] < SZ and 0 <= c[1] < SX) for c in cells): continue
                    need = [c for c in cells if not RR[c]]
                    if all(CANADD[c] and not ROAD[c] and abs((T[c]+1)-SURF[z, x]) <= 1.01 for c in need): cands.append(need)
            if not cands: continue
            need = min(cands, key=len)
            for c in need:
                if add(c[0], c[1], SURF[z, x], '1칸 폭 → 폭 2'): RR[c] = True; n_add += 1
        rep['1칸 폭 사슬'] = dict(가는칸_전=n_thin0, 가는칸_후=int(thin_mask(RR).sum()), 길칸=int(RR.sum()), 더한칸=n_add)
    # ---------------------------------------------------- 칸 목록
    for z, x in zip(*np.nonzero(ADD)):
        X, Z = int(x+x0), int(z+z0); y = int(T[z, x])
        E.append((X, y, Z, TB[z, x], matnear(z, x), ADDMAT[z, x]))
        for k in (0, 1):
            u_ = UP[z, x, k]
            if is_plant(nm(u_)): E.append((X, y+1+k, Z, u_, 'minecraft:air', '풀·잎 걷음'))
    for z, x in zip(*np.nonzero(REVM)):
        X, Z = int(x+x0), int(z+z0); y = int(T[z, x])
        if SLABC[z, x]:
            E.append((X, y, Z, TB[z, x], 'minecraft:air', '굽이 밖 옛 칸 반블록 걷음'))
            if nm(BELOW[z, x]) in roadset: E.append((X, y-1, Z, BELOW[z, x], cf['back'], '굽이 밖 옛 칸 → 땅'))
        else:
            E.append((X, y, Z, TB[z, x], cf['back'], '굽이 밖 옛 칸 → 땅'))
    REPORT[vname] = rep; log(vname, json.dumps(rep, ensure_ascii=False))
    if vname == '사막':
        np.savez_compressed(os.path.join(HERE, '보정2d_사막.npz'), T=T, TB=np.array(TB.astype(str)), ADD=ADD, REV=REVM, ROAD=ROAD, LOCK=LOCK, origin=np.array([x0, z0]))
# 잠금 다시 확인: 설치 상자 안(48 모래 말고) 칸 0
bad = []
for e in E:
    for r in RECS:
        if r['x0'] <= e[0] <= r['x1'] and r['z0'] <= e[2] <= r['z1'] and not (r['i'] == 48 and nm(e[3]) in ('sand', 'red_sand', 'short_grass', 'dead_bush', 'air')):
            bad.append((e, r['i'])); break
assert not bad, ('설치 상자 안 칸', bad[:5])
seen = {}
for e in E: seen[(e[0], e[1], e[2])] = e
E = [e for e in seen.values() if e[3] != e[4]]
KT = sorted({e[3] for e in E} | {e[4] for e in E}); ki = {k: i for i, k in enumerate(KT)}
arr = np.array([(e[0], e[1], e[2], ki[e[3]], ki[e[4]]) for e in E], np.int32).reshape(-1, 5)
np.savez_compressed(os.path.join(HERE, '보정칸.npz'), E=arr, KT=np.array(KT), WHY=np.array([e[5] for e in E]))
cnt = {}
for e in E: cnt[e[5]] = cnt.get(e[5], 0)+1
REPORT['칸수'] = len(E); REPORT['까닭별'] = cnt; REPORT['설치상자안'] = 0
json.dump(REPORT, open(os.path.join(HERE, '보정설계.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log('끝', len(E), cnt)
