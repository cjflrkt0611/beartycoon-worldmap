"""16-0 마을길 칸 설계(세계 읽기만). python -I -X utf8 m4_설계.py <마을>
노선(중심선) → 길 바닥(폭·굽은 가장자리) → 높이(한 칸 1단, 2단 턱은 한 칸 메움) → 반블록(오르막 밑 칸) → 재질 무리(★안)
→ 마을 안 옛 흙길 중 새 길망 밖은 둘레 땅으로 되돌림 → 세계를 다시 읽어 칸마다 '전 블록'을 붙여 바꿀 칸 목록.
출력: 설계2d_<마을>.npz(그림용), 바꿀칸_<마을>.npz(X,Y,Z,전,후 + 열쇠표), 설계_<마을>.json(수치)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import mg_lib as M, route_lib as R
from cfg import CFG, PAL, STAR
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
VIL = sys.argv[1]; C = CFG[VIL]; HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.1f}s]', *a, flush=True)
D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
N = np.load(os.path.join(HERE, f'노선_{VIL}.npz'))
ENT = json.load(open(os.path.join(HERE, f'입구_{VIL}.json'), encoding='utf8'))
names = list(D['names']); keys = list(D['keys'])
GN = D['GN'].astype(np.int32); ART = D['ART']; TRK = D['TRK']; WAT = D['FLV'] > D['GN']
BR = N['BR']; ZONE = N['ZONE']; LINE = N['LINE']; KIND = N['KIND']; CNT = N['CNT']; PLAZA = N['PLAZA']; OLDNET = N['OLDNET']
isdp = np.array([n == 'dirt_path' for n in names]+[False])[D['GB']]
gl = np.array([('fence_gate' in n or n.endswith('_door')) for n in names]+[False]); GATE = gl[D['COVER']] & ART
PROT = np.zeros((SZ, SX), bool)
for (a, b, c, d) in C.get('protect', []):
    PROT[max(0, b-Z0):max(0, d+1-Z0), max(0, a-X0):max(0, c+1-X0)] = True
FORBID = ART | TRK | WAT | PROT | BR | GATE | (GN < -60)
if VIL == '바람': FORBID |= GN < 200
# ---------------------------------------------------------------- 1. 길 바닥
CL = LINE & ~FORBID
Rm = np.zeros((SZ, SX), np.float32)
Rm[CL & np.isin(KIND, [1, 3])] = 1.55          # 큰 길·고리: 폭 3–4
Rm[CL & (KIND == 2)] = np.where(CNT[CL & (KIND == 2)] >= 3, 1.3, 0.85)   # 가지: 여러 집이 지나면 3, 아니면 2
dist, (iz, ix) = nd.distance_transform_edt(~CL, return_indices=True)
jit = 0.5*R.noise((SZ, SX), 3, 1701)+0.25*R.noise((SZ, SX), 1.2, 1702)
ROADN = CL | (dist <= Rm[iz, ix]+jit)
Hc = GN[iz, ix]
ROADN &= (np.abs(GN-Hc) <= 1) | CL
ROADN |= PLAZA & ~FORBID
ROADN &= ~FORBID
ROADN &= ZONE | nd.binary_dilation(CL, iterations=3)
lab, n = nd.label(ROADN); keep = np.zeros(n+1, bool); keep[np.unique(lab[CL | PLAZA])] = True; keep[0] = False
ROADN = keep[lab]
OLDK = OLDNET & ~FORBID                       # 옛 흙길 망(재질만 바꿈)
ROAD = ROADN | OLDK
ROADN &= ~OLDK
log('길 바닥', int(ROAD.sum()), '새로', int(ROADN.sum()), '옛 길 재질만', int(OLDK.sum()))
# ---------------------------------------------------------------- 2. 높이(새 길만): 한 칸 1단. 2단 턱은 낮은 칸을 한 칸 메움(최대 +1)
H = GN.copy(); FILL = np.zeros((SZ, SX), bool)
# 문 앞: 문 바닥과 한 칸 낮으면 메움
for e in ENT:
    for f in e['입구']:
        if '문' not in f: continue
        z, x = f['z']-Z0, f['x']-X0
        if 0 <= z < SZ and 0 <= x < SX and ROADN[z, x] and f['문'][1]-1-GN[z, x] == 1: H[z, x] += 1; FILL[z, x] = True
def nbmax(A, m):
    out = np.full(A.shape, -9999, np.int32)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s = np.roll(np.where(m, A, -9999), (dz, dx), (0, 1)); out = np.maximum(out, s)
    return out
for it in range(3):
    mx = nbmax(H, ROAD)
    up = ROADN & ~FILL & (mx-H >= 2)
    H[up] += 1; FILL |= up
mx = nbmax(H, ROAD)
bad2 = ROAD & (mx-H >= 2)
log('메움', int(FILL.sum()), '남은 2단↑ 턱', int(bad2.sum()))
# ---------------------------------------------------------------- 3. 반블록: 오르막 밑 칸(이웃 중 +1이 있고 더 낮은 이웃은 없음)
def nbmin(A, m):
    out = np.full(A.shape, 9999, np.int32)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s = np.roll(np.where(m, A, 9999), (dz, dx), (0, 1)); out = np.minimum(out, s)
    return out
mx = nbmax(H, ROAD); mn = nbmin(H, ROAD)
SLAB = ROADN & (mx == H+1) & (mn >= H)
# ---------------------------------------------------------------- 4. 재질 무리(주 85%↑, 보조 둘, 10칸↑ 굽은 무리)
def clusters(seed, frac, base):
    nz = R.noise((SZ, SX), 4.5, seed)+0.35*R.noise((SZ, SX), 1.5, seed+1)
    v = nz[base]; q = np.quantile(v, 1-frac) if v.size else 9
    m = base & (nz > q)
    lab, n = nd.label(m); sz = nd.sum(m, lab, range(1, n+1)); ok = np.zeros(n+1, bool); ok[1:] = np.array(sz) >= 10
    return ok[lab]
MAT = np.zeros((SZ, SX), np.uint8)
S1 = clusters(1801, 0.06, ROAD); MAT[S1] = 1
S2 = clusters(1811, 0.045, ROAD & ~S1) & ~S1; MAT[S2] = 2
# 64칸 창(겹쳐 32칸씩 밀며)마다 주 재질 86%↑: 모자라면 그 창에 걸친 보조 무리를 하나씩 뺌
for it in range(4):
    changed = False
    for a in range(-32, SZ, 32):
        for b in range(-32, SX, 32):
            a0, b0 = max(0, a), max(0, b); r_ = ROAD[a0:a+64, b0:b+64]
            if r_.sum() < 30: continue
            while ((MAT[a0:a+64, b0:b+64] == 0) & r_).sum()/r_.sum() < 0.86:
                sec = (MAT > 0) & ROAD; lab, n = nd.label(sec)
                ids = [i for i in np.unique(lab[a0:a+64, b0:b+64]) if i > 0]
                if not ids: break
                ids.sort(key=lambda i: (lab == i).sum())
                MAT[lab == ids[0]] = 0; changed = True
    if not changed: break
# ---------------------------------------------------------------- 5. 되돌릴 옛 흙길(마을 안, 새 길망 밖)
REV = isdp & ZONE & ~ROAD & ~FORBID
OLDSTEP = D['STEP'] & ZONE & ~ROAD
# 둘레 땅: 흙길 아닌 이웃 땅 블록 중 가장 흔한 것
ground_ids = D['GB'].copy(); ok_g = ~isdp & ~WAT & ~ART
rv_block = {}
if REV.any():
    zz, xx = np.nonzero(REV)
    for z, x in zip(zz, xx):
        a, b, c, d = max(0, z-4), z+5, max(0, x-4), x+5
        g = ground_ids[a:b, c:d][ok_g[a:b, c:d]]
        rv_block[(z, x)] = int(np.bincount(g).argmax()) if g.size else -1
np.savez_compressed(os.path.join(HERE, f'설계2d_{VIL}.npz'), ROAD=ROAD, ROADN=ROADN, OLDK=OLDK, H=H, FILL=FILL, SLAB=SLAB, MAT=MAT, REV=REV, OLDSTEP=OLDSTEP, origin=np.array([X0, Z0]))
# ---------------------------------------------------------------- 6. 세계 다시 읽어 칸별 전·후
PALV = PAL[VIL][C.get('pal', STAR[VIL])]
mats = ['minecraft:'+m for m in PALV[0]]; slabs = [f'minecraft:{s}[type=bottom,waterlogged=false]' for s in PALV[1]]
PLANT_KEEP_OUT = ('air', 'cave_air')
def is_plant(n):
    return n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip',
                 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'dead_bush',
                 'snow', 'moss_carpet', 'pink_petals', 'leaf_litter', 'wildflowers', 'bush', 'short_dry_grass', 'tall_dry_grass', 'firefly_bush',
                 'brown_mushroom', 'red_mushroom', 'sweet_berry_bush', 'glow_lichen', 'vine', 'torchflower', 'pitcher_plant', 'closed_eyeblossom', 'open_eyeblossom',
                 'cactus_flower', 'pale_moss_carpet', 'hanging_roots', 'small_dripleaf', 'big_dripleaf', 'big_dripleaf_stem', 'spore_blossom', 'azalea', 'flowering_azalea') \
        or n.endswith('_leaves') or n.endswith('_sapling')
GRASSY = ('grass_block', 'podzol', 'mycelium', 'moss_block')
E = []   # (x, y, z, 전 열쇠, 후 열쇠, 까닭)
skip = {'세계가 판독과 다름': 0, '머리 위 막힘': 0}
work = ROAD | REV | OLDSTEP
zz, xx = np.nonzero(work)
T = 128
tiles = sorted({((x+X0)//T*T, (z+Z0)//T*T) for z, x in zip(zz, xx)})
log('읽을 타일', len(tiles))
rng = np.random.default_rng(1901)
for k, (tx, tz) in enumerate(tiles):
    V, (vx, vz) = L.read_box(tx, tz, tx+T-1, tz+T-1)
    KEYS = io.REG.keys; NM = io.REG.names
    def kat(x, y, z): return KEYS[V[y+64, z-vz, x-vx]]
    def nat(x, y, z): return NM[V[y+64, z-vz, x-vx]]
    sub = work[tz-Z0:tz-Z0+T, tx-X0:tx-X0+T] if tz-Z0 >= 0 and tx-X0 >= 0 else None
    lz, lx = np.nonzero(work[max(0, tz-Z0):tz-Z0+T, max(0, tx-X0):tx-X0+T])
    oz, ox = max(0, tz-Z0), max(0, tx-X0)
    for z, x in zip(lz+oz, lx+ox):
        wx, wz = int(x+X0), int(z+Z0); g = int(GN[z, x])
        if kat(wx, g, wz) != keys[D['GB'][z, x]]: skip['세계가 판독과 다름'] += 1; continue
        if REV[z, x]:
            bid = rv_block.get((z, x), -1); nb = keys[bid] if bid >= 0 else 'minecraft:grass_block[snowy=false]'
            E.append((wx, g, wz, kat(wx, g, wz), nb, '옛 흙길 되돌림'))
            if nat(wx, g+1, wz) == 'mud_brick_slab' and D['STEP'][z, x]: E.append((wx, g+1, wz, kat(wx, g+1, wz), 'minecraft:air', '옛 턱 반블록 걷음'))
            elif nat(wx, g+1, wz) in PLANT_KEEP_OUT and nb.startswith('minecraft:grass_block') and rng.random() < 0.22:
                E.append((wx, g+1, wz, kat(wx, g+1, wz), 'minecraft:short_grass', '되돌린 자리 풀'))
            continue
        if OLDSTEP[z, x] and not ROAD[z, x]:
            if nat(wx, g+1, wz) == 'mud_brick_slab': E.append((wx, g+1, wz, kat(wx, g+1, wz), 'minecraft:air', '옛 턱 반블록 걷음'))
            continue
        m = int(MAT[z, x]); h = int(H[z, x])
        if OLDK[z, x]:
            if nat(wx, g, wz) in ('dirt_path', 'grass_block', 'dirt', 'coarse_dirt', 'podzol'):
                mt = mats[m]
                if mt == 'minecraft:gravel' and nat(wx, g-1, wz) in PLANT_KEEP_OUT+('water',): mt = 'minecraft:cobblestone'
                E.append((wx, g, wz, kat(wx, g, wz), mt, '옛 흙길 → 마을 길'))
            if nat(wx, g+1, wz) == 'mud_brick_slab':
                E.append((wx, g+1, wz, kat(wx, g+1, wz), slabs[m], '옛 턱 반블록 → 마을 길 반블록'))
            continue
        # 새 길: 머리 위(h+1..h+3)가 풀·잎이거나 비어야 함
        top_need = h+3 if SLAB[z, x] else h+2
        blocked = False; clr = []
        for y in range(g+1 if not FILL[z, x] else g+2, top_need+1):
            n_ = nat(wx, y, wz)
            if n_ in PLANT_KEEP_OUT: continue
            if is_plant(n_):
                clr.append(y)
                if 'half=lower' in kat(wx, y, wz) and y+1 > top_need: clr.append(y+1)
            else: blocked = True; break
        if FILL[z, x]:
            n_ = nat(wx, g+1, wz)
            if not (n_ in PLANT_KEEP_OUT or is_plant(n_)): blocked = True
        if blocked: skip['머리 위 막힘'] += 1; continue
        mt = mats[m]
        if mt == 'minecraft:gravel' and nat(wx, g-1, wz) in PLANT_KEEP_OUT+('water', 'cave_air'): mt = mats[0] if mats[0] != 'minecraft:gravel' else 'minecraft:cobblestone'
        loc = {}
        if FILL[z, x]:
            gb = nat(wx, g, wz)
            if gb in GRASSY: loc[g] = (wx, g, wz, kat(wx, g, wz), 'minecraft:dirt', '메움 밑 흙')
            loc[g+1] = (wx, g+1, wz, kat(wx, g+1, wz), mt, '메움(한 칸)')
        else:
            loc[g] = (wx, g, wz, kat(wx, g, wz), mt, '길 바닥')
        for y in sorted(set(clr)):
            loc[y] = (wx, y, wz, kat(wx, y, wz), 'minecraft:air', '풀·잎 걷음')
        if SLAB[z, x]:
            loc[h+1] = (wx, h+1, wz, kat(wx, h+1, wz), slabs[m], '오르막 반블록')
        E.extend(loc.values())
    del V
    if k % 10 == 0: log('타일', k+1, '/', len(tiles), '칸', len(E))
# 같은 칸 두 번 → 마지막만
seen = {}
for e in E: seen[(e[0], e[1], e[2])] = e
E = [e for e in seen.values() if e[3] != e[4]]
KT = sorted({e[3] for e in E} | {e[4] for e in E}); ki = {k: i for i, k in enumerate(KT)}
arr = np.array([(e[0], e[1], e[2], ki[e[3]], ki[e[4]]) for e in E], np.int32).reshape(-1, 5)
why = np.array([e[5] for e in E])
np.savez_compressed(os.path.join(HERE, f'바꿀칸_{VIL}.npz'), E=arr, KT=np.array(KT), WHY=why)
regs = sorted({f'r.{x//512}.{z//512}.mca' for x, _, z, _, _ in arr})
# ---------------------------------------------------------------- 7. 수치
road_new = ROADN
cnt = {}
for e in E: cnt[e[5]] = cnt.get(e[5], 0)+1
mat_cnt = {PALV[0][i]: int(((MAT == i) & ROAD).sum()) for i in range(3)}
tot = int(ROAD.sum())
# 64칸 창 주재질 비율(길 칸 30칸↑인 창만)
wins = []
for a in range(-32, SZ, 32):
    for b in range(-32, SX, 32):
        a0, b0 = max(0, a), max(0, b); r_ = ROAD[a0:a+64, b0:b+64]
        if r_.sum() >= 30: wins.append(float(((MAT[a0:a+64, b0:b+64] == 0) & r_).sum()/r_.sum()))
lab1, n1 = nd.label(ROAD & (MAT == 1)); lab2, n2 = nd.label(ROAD & (MAT == 2))
cs = [int(v) for v in nd.sum(ROAD & (MAT == 1), lab1, range(1, n1+1))]+[int(v) for v in nd.sum(ROAD & (MAT == 2), lab2, range(1, n2+1))]
eff = H.astype(np.float32)+0.5*SLAB
mxd = 0.0; nstep = 0
for dz, dx in ((1, 0), (0, 1)):
    a = ROAD & np.roll(ROAD, (-dz, -dx), (0, 1))
    d_ = np.abs(eff-np.roll(eff, (-dz, -dx), (0, 1)))[a]
    if d_.size: mxd = max(mxd, float(d_.max())); nstep += int((d_ > 1.01).sum())
out = dict(마을=VIL, 재질안=C.get('pal', STAR[VIL]), 재질=PALV[2], 길칸=tot, 새길칸=int(ROADN.sum()), 옛길재질만=int(OLDK.sum()), 되돌림=int(REV.sum()),
           메움=int(FILL.sum()), 반블록=int(SLAB.sum()), 남은2단턱=int(bad2.sum()), 이웃높이차최대=mxd, 한칸넘는턱=nstep,
           재질칸=mat_cnt, 주재질비율=round(mat_cnt[PALV[0][0]]/max(1, tot), 3), 창64최저=round(min(wins), 3) if wins else None, 보조무리최소=min(cs) if cs else None,
           바꿀칸=len(E), 까닭별=cnt, 건너뜀=skip, 리전=regs)
json.dump(out, open(os.path.join(HERE, f'설계_{VIL}.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
log(json.dumps(out, ensure_ascii=False))
