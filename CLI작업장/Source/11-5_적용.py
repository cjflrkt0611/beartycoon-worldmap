r"""11-5 바람 고원 지형 적용: Editing/11-5/design.npz → 작업장 월드(늘 백업/11-5 에서 다시 만듦)
 열(KIND): 1 호수 바닥+물(수면 YW) · 2 호숫가 비탈 · 3 계단밭(단 옆면 마른 돌담) · 4 폭포 물길(물 2칸) · 5 둑길 자리(수면+1 흙 둑) · 6 섬 둘레 비탈 · 7 물길 옆 둑
 3D: 바뀐 열에 뿌리 둔 나무는 통째로 걷음 · 폭포 2(물길 끝 → 절벽 밖 첫 빈 열에서 떨어지는 물, 밑 웅덩이) · 하늘기둥 모티브 돌기둥 · 물 둘레 막기
실행: python -I -X utf8 -B Source/11-5_적용.py [write]"""
import sys, json, time, math, hashlib, shutil, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS / 'Source'))
from b31_io import REG, AIR, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint
WRITE = 'write' in sys.argv
if WRITE and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
t0 = time.time()
def log(*a): print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
BK = WS / '백업/11-5'; RGN = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
BJ = json.loads((WS / 'QA/11-5/백업.json').read_text(encoding='utf8'))
D = np.load(WS / 'Editing/11-5/design.npz'); A = np.load(WS / 'Editing/11-5/wind.npz')
NG = D['NG'].astype(int); KIND = D['KIND']; YW = int(D['YW']); island = D['island']; lake = D['lake']
DSG = json.loads((WS / 'QA/11-5/설계.json').read_text(encoding='utf8'))
X0, Z0 = 4096, 1024
g = A['g'].astype(int)
YB0, YB1 = 40, 320
S = REG.get
WSRC = S('water', level='0'); WFALL = S('water', level='8')
STONE, DIRT, GRAVEL, SAND, CLAY, COBBLE, MCOBBLE, ANDES, TUFF = S('stone'), S('dirt'), S('gravel'), S('sand'), S('clay'), S('cobblestone'), S('mossy_cobblestone'), S('andesite'), S('tuff')
GRASS = S('grass_block', snowy='false'); PATH = S('dirt_path'); COARSE = S('coarse_dirt'); MOSS = S('moss_block'); MOSSC = S('moss_carpet')
SGRASS = S('short_grass'); FARM = S('farmland', moisture='7'); MUD = S('mud')
CROPS = [S('wheat', age='7'), S('potatoes', age='7'), S('carrots', age='7'), S('beetroots', age='3')]
STAT = {}
# ---------------------------------------------------------------- 표
TBL = {}
def T():
    n = len(REG.names)
    if TBL.get('n') == n: return TBL
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    lg = np.array([a.endswith('_log') or a.endswith('_wood') for a in nm]); lf = np.array([('leaves' in a) or a in ('vine', 'bee_nest', 'cocoa') for a in nm])
    plant = np.array([a in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'snow', 'dandelion', 'poppy', 'firefly_bush', 'oxeye_daisy', 'azure_bluet',
                            'cornflower', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'moss_carpet', 'allium', 'lily_of_the_valley',
                            'sunflower', 'lilac', 'rose_bush', 'peony', 'brown_mushroom', 'red_mushroom') or a.endswith('_tulip') or a.endswith('_sapling') for a in nm])
    art = np.array([any(k in a for k in ('planks', 'stairs', '_slab', 'fence', 'lantern', 'brick', 'chain', 'glass', 'stripped_', 'polished_', 'chiseled_', 'trapdoor', 'door', 'torch', 'campfire', 'barrel', 'banner', 'bell'))
                    for a in nm])
    terr = ~(air | wat | lg | lf | plant | art)
    TBL.update(n=n, air=air, wat=wat, log=lg, leaf=lf, plant=plant, art=art, terr=terr, soft=air | plant | wat)
    return TBL
# ---------------------------------------------------------------- 청크
CH = {}; RAW = {}
def chunk(cx, cz):
    k = (cx, cz)
    if k in CH: return CH[k]
    rn = f'r.{cx // 32}.{cz // 32}.mca'
    if rn not in BJ: CH[k] = None; return None
    if rn not in RAW: RAW[rn] = (BK / rn).read_bytes()
    pl = payload(RAW[rn], 32 * (cz % 32) + cx % 32)
    if pl is None: CH[k] = None; return None
    v = chunk_volume(parse(pl)[1])[YB0 + 64:YB1 + 64].astype(np.int16)
    CH[k] = dict(v=v, nv=v.copy()); return CH[k]
def col(x, z, key='nv'):
    c = chunk(x >> 4, z >> 4)
    return None if c is None else c[key][:, z & 15, x & 15]
def getb(x, y, z, key='nv'):
    c = chunk(x >> 4, z >> 4)
    if c is None or not (YB0 <= y < YB1): return None
    return int(c[key][y - YB0, z & 15, x & 15])
def setb(x, y, z, b):
    c = chunk(x >> 4, z >> 4)
    if c is None or not (YB0 <= y < YB1): return False
    c['nv'][y - YB0, z & 15, x & 15] = b; return True
def hsh(x, z, a=73856093, b=19349663): return (((x * a) ^ (z * b)) & 0xffff) / 65535.0
def Y(y): return y - YB0
# 덩어리 노이즈(바닥 재질 무리)
H_, W_ = g.shape
def noise(scale, seed):
    r = np.random.default_rng(seed).standard_normal((H_ // scale + 3, W_ // scale + 3))
    return nd.zoom(r, scale, order=3)[:H_, :W_]
NB1, NB2 = noise(7, 5501), noise(13, 5502)
def bed_mat(x, z, dep):
    a, b = NB1[z - Z0, x - X0], NB2[z - Z0, x - X0]
    if dep <= 1: return SAND if a > 0.3 else (DIRT if a > -0.6 else CLAY)
    if a > 0.55: return CLAY
    if b > 0.4: return GRAVEL
    if a < -0.5: return SAND
    return DIRT
# ---------------------------------------------------------------- ① 나무: 바뀌는 열(+2) 위 줄기 → 나무 통째로
MOD = KIND > 0
mz, mx = np.nonzero(MOD); MX, MZ = mx + X0, mz + Z0
for (cx, cz) in sorted(set(zip((MX >> 4).tolist(), (MZ >> 4).tolist()))): chunk(cx, cz)
log('청크', len(CH), '바뀌는 열', len(MX))
MOD2 = nd.binary_dilation(MOD, iterations=2)
tz, tx = np.nonzero(MOD2)
trunks = []
for z_, x_ in zip(tz.tolist(), tx.tolist()):
    x, z = x_ + X0, z_ + Z0; gy = int(g[z_, x_])
    b = getb(x, gy + 1, z, 'v')
    if b is not None and T()['log'][b]: trunks.append((x, gy + 1, z))
log('줄기 밑동', len(trunks))
TR = dict(나무=0, 걷은통나무=0, 걷은잎=0)
done = set()
for (x, y, z) in trunks:
    if (x, z) in done: continue
    R = 9; x0, z0, y0 = x - R, z - R, y - 2
    V = np.zeros((40, 2 * R + 1, 2 * R + 1), np.int32)
    # 작은 상자 읽기
    for dz in range(2 * R + 1):
        for dx in range(2 * R + 1):
            c_ = col(x0 + dx, z0 + dz)
            if c_ is None: continue
            V[:, dz, dx] = c_[Y(y0):Y(y0) + 40]
    t_ = T()
    lg = t_['log'][V]
    lab, _ = nd.label(lg, structure=np.ones((3, 3, 3), bool))
    cid = lab[2, R, R]
    if cid == 0: continue
    comp = lab == cid
    others = lg & ~comp
    dc = nd.distance_transform_edt(~comp); do = nd.distance_transform_edt(~others) if others.any() else np.full(V.shape, 99.0)
    leaves = t_['leaf'][V] & (dc <= 6.5) & (dc < do)
    ky, kz, kx = np.nonzero(comp | leaves)
    for a, b_, c_ in zip(ky.tolist(), kz.tolist(), kx.tolist()):
        setb(x0 + c_, y0 + a, z0 + b_, AIR)
    TR['나무'] += 1; TR['걷은통나무'] += int(comp.sum()); TR['걷은잎'] += int(leaves.sum())
    by, bz, bx = np.nonzero(comp)
    for b_, c_ in zip(bz.tolist(), bx.tolist()): done.add((x0 + c_, z0 + b_))
STAT['나무'] = TR; log('나무', TR)
# ---------------------------------------------------------------- ② 열
CST = {k: 0 for k in ('호수', '비탈', '계단밭', '물길', '둑길', '섬비탈', '둑', '돌담칸', '밭칸')}
KN = {1: '호수', 2: '비탈', 3: '계단밭', 4: '물길', 5: '둑길', 6: '섬비탈', 7: '둑'}
NGf = np.where(NG > -999, NG, g)
def nb_min(x, z):
    return min(int(NGf[z - Z0 + dz, x - X0 + dx]) for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
for z_, x_ in zip(mz.tolist(), mx.tolist()):
    x, z = x_ + X0, z_ + Z0; k = int(KIND[z_, x_]); n_ = int(NG[z_, x_]); g0 = int(g[z_, x_])
    c_ = col(x, z)
    if c_ is None: continue
    t_ = T()
    otop = int(c_[Y(g0)]) if YB0 <= g0 < YB1 else STONE
    CST[KN[k]] += 1
    # 위 비우기(새 지면 위 ~ 옛 지면+3): 땅·풀·물 → 공기 (통나무·잎은 ①에서 처리). 흙길 비탈 돌계단·반블록(길을 함께 내리므로 뜸)도 걷음
    for y in range(n_ + 1, max(g0, n_) + 4):
        b = c_[Y(y)]
        if t_['terr'][b] or t_['plant'][b] or t_['wat'][b] or (REG.names[b].startswith('stone_brick') or REG.names[b] in ('cobblestone_slab', 'cobblestone_stairs')) and k in (1, 2, 4, 5, 6):
            c_[Y(y)] = AIR; CST['길계단걷음'] = CST.get('길계단걷음', 0) + (0 if (t_['terr'][b] or t_['plant'][b] or t_['wat'][b]) else 1)
    # 아래 채우기(옛 지면보다 높이는 경우)
    for y in range(g0 + 1, n_ + 1):
        c_[Y(y)] = DIRT if y >= n_ - 3 else STONE
    if k in (1, 4):                                       # 물 바닥
        dep = YW - n_ if k == 1 else 2
        c_[Y(n_)] = bed_mat(x, z, dep)
        if not t_['terr'][c_[Y(n_ - 1)]]: c_[Y(n_ - 1)] = DIRT
        for y in range(n_ + 1, YW + 1): c_[Y(y)] = WSRC
    else:
        oname = REG.names[otop]
        if oname == 'dirt_path': top = PATH
        elif oname in ('stone', 'andesite', 'tuff', 'gravel', 'cobblestone', 'coarse_dirt', 'podzol', 'moss_block'): top = otop
        else: top = GRASS
        if k == 5: top = COARSE if hsh(x, z) < 0.35 else GRASS
        c_[Y(n_)] = top
        if top in (GRASS, PATH):
            for y in (n_ - 1, n_ - 2):
                if t_['terr'][c_[Y(y)]] and REG.names[c_[Y(y)]] in ('stone', 'andesite', 'tuff', 'gravel', 'sand'): c_[Y(y)] = DIRT
        if k == 3:                                        # 계단밭: 단 옆면(이웃이 2칸↑ 낮은 쪽으로 드러난 칸) 마른 돌담, 윗면 단 끝에서 1칸 뗀 곳 밭 줄
            lo = nb_min(x, z)
            if n_ - lo >= 2:
                for y in range(lo + 1, n_):
                    c_[Y(y)] = MCOBBLE if hsh(x + y, z, 2654435761, 97531) < 0.45 else COBBLE; CST['돌담칸'] += 1
            elif n_ - lo <= 0 and hsh(x // 3, z // 2, 1597334677, 3812015801) < 0.55:
                c_[Y(n_)] = FARM; c_[Y(n_ + 1)] = CROPS[int(hsh(x // 6, z // 6, 19349663, 83492791) * 4) % 4]; CST['밭칸'] += 1
        elif k in (2, 6) and top == GRASS and hsh(x, z, 1234567, 7654321) < 0.12:
            c_[Y(n_ + 1)] = SGRASS
STAT['열'] = CST; log('열', CST)
# ---------------------------------------------------------------- ③ 폭포 2
TICK = set(); FST = []
for f in DSG['폭포']:
    ex, ez = f['가장자리']; sx, sz = f['시작']
    L = math.hypot(ex - sx, ez - sz); ux, uz = (ex - sx) / L, (ez - sz) / L
    # 가장자리에서 바깥으로 0–12칸: 수면 ~ 저지대 땅 사이 바위가 가장 적은 열 = 떨어지는 열(fallfind.py와 같은 기준)
    gz0, gx0 = ez - Z0, ex - X0
    lowg = int(g[max(0, gz0 - 14):gz0 + 15, max(0, gx0 - 14):gx0 + 15].min())
    best = None; path = []
    for i in range(0, 13):
        px, pz = int(round(ex + ux * i)), int(round(ez + uz * i))
        path.append((px, pz))
        c_ = col(px, pz)
        if c_ is None: break
        rock = int(T()['terr'][c_[Y(lowg + 1):Y(YW + 1)]].sum())
        if best is None or rock < best[0]: best = (rock, i)
        if rock == 0: break
    if best is None: FST.append(dict(이름=f['이름'], 결과='떨어질 열 못 찾음')); continue
    lip = path[best[1]]; chan = path[:best[1]]
    if lip is None: FST.append(dict(이름=f['이름'], 결과='절벽 밖 빈 열 못 찾음')); continue
    # 가장자리 → 떨어지는 열 앞까지 물길 이어 냄(폭 3, 물 2칸)
    for (px, pz) in chan:
        for ox in (-1, 0, 1):
            qx, qz = px + int(round(-uz * ox)), pz + int(round(ux * ox))
            for y in range(YW + 1, YW + 8):
                b = getb(qx, y, qz)
                if b is not None and (T()['terr'][b] or T()['plant'][b]): setb(qx, y, qz, AIR)
            setb(qx, YW, qz, WSRC); setb(qx, YW - 1, qz, WSRC)
            bb = getb(qx, YW - 2, qz)
            if bb is not None and not T()['terr'][bb]: setb(qx, YW - 2, qz, STONE)
            # 물길 옆 둑
            for side in (-2, 2):
                rx, rz = px + int(round(-uz * side)), pz + int(round(ux * side))
                for y in (YW - 1, YW):
                    s_ = getb(rx, y, rz)
                    if s_ is not None and T()['soft'][s_] and not T()['wat'][s_]: setb(rx, y, rz, STONE)
    # 떨어지는 물기둥(폭 3): 절벽 밑 저지대 땅(떨어지는 열 둘레 14칸 최저 땅)까지 — 중간 선반 바위는 물이 판 좁은 홈으로 뚫음
    lx, lz = lip
    gz0, gx0 = lz - Z0, lx - X0
    base = int(g[max(0, gz0 - 14):gz0 + 15, max(0, gx0 - 14):gx0 + 15].min())
    slot = 0
    for ox in (-1, 0, 1):
        qx, qz = lx + int(round(-uz * ox)), lz + int(round(ux * ox))
        for y in range(YW, base, -1):
            b = getb(qx, y, qz)
            if b is None: break
            if T()['terr'][b]: slot += 1
            setb(qx, y, qz, WFALL); TICK.add((qx, y, qz))
    f['홈칸'] = slot
    # 밑 웅덩이(반지름 5, 깊이 3) — 땅에 떨어지면 파서 물, 둘레는 고체
    pool = 0
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            r2 = dx * dx + dz * dz
            if r2 > 30: continue
            qx, qz = lx + dx, lz + dz
            c_ = col(qx, qz)
            if c_ is None: continue
            gy_ = base
            for y in range(gy_ - 2 + (1 if r2 > 16 else 0), gy_ + 1):
                c_[Y(y)] = WSRC; pool += 1
            for y in range(gy_ + 1, gy_ + 6):
                if T()['terr'][c_[Y(y)]] or T()['plant'][c_[Y(y)]]:
                    if (dx, dz) != (0, 0): c_[Y(y)] = AIR
    FST.append(dict(이름=f['이름'], 떨어지는열=[lx, lz], 물길연장=len(chan), 낙차=YW - base, 웅덩이칸=pool, 밑높이=base, 바위홈칸=slot))
STAT['폭포'] = FST; log('폭포', FST)
# ---------------------------------------------------------------- ④ 돌기둥(하늘기둥 모티브: 이끼 낀 회녹색 돌기둥, 꼭대기 Y300)
sp = DSG['돌기둥']; SX, SZ = sp['가운데']; GB = sp['땅높이']; TOP = 300
rng = np.random.default_rng(5509)
ph = rng.uniform(0, 2 * math.pi, 6)
PST = dict(칸=0, 이끼=0)
def r_at(y, th):
    """겹겹이 쌓인 가는 돌기둥: 굵기 13→10, 밑동만 벌어짐, 16칸마다 단(위 단은 조금 들어감)과 튀어나온 선반, 세로 홈"""
    t = (y - GB) / (TOP - GB); h = y - GB
    tier = int((h + 2.5 * math.sin(th * 2 + ph[4])) // 16)
    core = 13 - 3 * t - 0.9 * tier + 1.2 * math.sin(t * 5 + ph[0])
    foot = 9 * math.exp(-max(h, 0) / 5.0)
    lobe = 1 + 0.16 * math.cos(2 * th + ph[1] + 1.2 * t) + 0.08 * math.cos(3 * th + ph[2]) + 0.05 * math.sin(5 * th + ph[3] + 3 * t)
    hm = (h + 2.5 * math.sin(th * 2 + ph[4])) % 16
    ledge = 2.6 if hm < 2.0 else (1.2 if hm < 3.0 else 0)
    groove = -1.6 if math.cos(7 * th + ph[5] + 0.6 * tier) > 0.82 and hm > 3 else 0
    return core * lobe + foot + ledge + groove
def lean(y):
    t = (y - GB) / (TOP - GB); return 4 * t * t, -3 * t * t                       # 북동으로 조금 기욺
def band(x, y, z):
    u_ = y + 0.18 * (x * 0.8 + z * 0.6) + 3 * (hsh(x // 9, z // 9, 2246822519, 3266489917) - 0.5)
    r = hsh(int(u_ // 6), 11, 668265263, 374761393)
    return STONE if r < 0.32 else (ANDES if r < 0.55 else (TUFF if r < 0.78 else (COBBLE if r < 0.88 else MCOBBLE)))
for y in range(GB - 4, TOP + 1):
    ox, oz = lean(y)
    for dx in range(-30, 31):
        for dz in range(-30, 31):
            x, z = SX + dx, SZ + dz
            ddx, ddz = dx - ox, dz - oz
            rr = math.hypot(ddx, ddz); th = math.atan2(ddz, ddx)
            if rr <= r_at(y, th) and (y < TOP - 2 or rr <= r_at(y, th) - 2 * (y - TOP + 3)):
                setb(x, y, z, band(x, y, z)); PST['칸'] += 1
# 이끼: 위가 비어 있고 밑이 기둥 돌인 칸(선반·꼭대기) → 이끼 블록, 그 위 일부 이끼 카펫 / 발치 낙석
for dx in range(-32, 33):
    for dz in range(-32, 33):
        x, z = SX + dx, SZ + dz
        c_ = col(x, z)
        if c_ is None: continue
        t_ = T()
        for y in range(GB + 2, TOP + 2):
            b, a_ = c_[Y(y)], c_[Y(y + 1)]
            if REG.names[b] in ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone') and t_['air'][a_] and hsh(x, z + y, 83492791, 2654435761) < 0.7:
                c_[Y(y)] = MOSS; PST['이끼'] += 1
                if hsh(x + 1, z, 2654435761, 83492791) < 0.35: c_[Y(y + 1)] = MOSSC
        r0 = math.hypot(dx, dz)
        if 18 <= r0 <= 26 and hsh(x, z, 15485863, 32452843) < 0.18 * (26 - r0) / 8:
            gy = GB
            for y in range(GB + 8, GB - 8, -1):
                if t_['terr'][c_[Y(y)]]: gy = y; break
            if t_['air'][c_[Y(gy + 1)]]: c_[Y(gy + 1)] = COBBLE if hsh(z, x) < 0.5 else MCOBBLE
STAT['돌기둥'] = dict(PST, 가운데=[SX, SZ], 밑=GB, 꼭대기=TOP); log('돌기둥', STAT['돌기둥'])
# ---------------------------------------------------------------- ④-2 뜬 잎 정리: 바뀐 청크에서 통나무 7칸 밖 잎 중 전에는 통나무 7칸 안이던 것만 걷음
LFX = 0
cks = [k for k, c in CH.items() if c is not None and (c['nv'] != c['v']).any()]
if cks:
    cxs = [k[0] for k in cks]; czs = [k[1] for k in cks]
    bx0, bz0 = (min(cxs) - 1) * 16, (min(czs) - 1) * 16; bw, bh = (max(cxs) - min(cxs) + 3) * 16, (max(czs) - min(czs) + 3) * 16
    ya, yb = 200, 300
    for key in ('v', 'nv'):
        Vb = np.full((yb - ya, bh, bw), AIR, np.int16)
        for (cx, cz), c in CH.items():
            if c is None or not (bx0 <= cx * 16 < bx0 + bw and bz0 <= cz * 16 < bz0 + bh): continue
            Vb[:, cz * 16 - bz0:cz * 16 - bz0 + 16, cx * 16 - bx0:cx * 16 - bx0 + 16] = c[key][Y(ya):Y(yb)]
        t_ = T()
        lgm = t_['log'][Vb]; lfm = t_['leaf'][Vb] & np.array(['leaves' in n for n in REG.names])[Vb]
        far = lfm & ~(nd.maximum_filter(lgm.astype(np.uint8), size=15) > 0)       # 통나무에서 7칸(정육면체) 밖
        if key == 'v': far0 = far
        else: far1 = far
    newfar = far1 & ~far0
    for yy, zz, xx in zip(*np.nonzero(newfar)):
        setb(bx0 + int(xx), ya + int(yy), bz0 + int(zz), AIR); LFX += 1
STAT['뜬잎걷음'] = LFX; log('뜬 잎', LFX)
# ---------------------------------------------------------------- ⑤ 물 둘레 막기: 새 물 칸 옆·아래가 비었으면 돌/흙
SEAL = 0
for (cx, cz), c in list(CH.items()):
    if c is None: continue
    t_ = T()
    neww = t_['wat'][c['nv']] & ~t_['wat'][c['v']]
    if not neww.any(): continue
    ys, zs, xs = np.nonzero(neww)
    for yy, zz, xx in zip(ys.tolist(), zs.tolist(), xs.tolist()):
        x, y, z = cx * 16 + xx, yy + YB0, cz * 16 + zz
        if c['nv'][yy, zz, xx] == WFALL: continue
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            b = getb(x + dx, y + dy, z + dz)
            if b is not None and (T()['air'][b] or T()['plant'][b]) and (x + dx, y + dy, z + dz) not in TICK:
                setb(x + dx, y + dy, z + dz, DIRT if y + dy >= YW - 2 else STONE); SEAL += 1
STAT['물둘레막은칸'] = SEAL; log('막기', SEAL)
# ---------------------------------------------------------------- 쓰기
TT = T()
byreg = {}
for (cx, cz), c in CH.items():
    if c is None or not (c['nv'] != c['v']).any(): continue
    byreg.setdefault(f'r.{cx // 32}.{cz // 32}.mca', []).append((cx, cz))
RST = {}
P3 = lambda v_: (3, int(v_).to_bytes(4, 'big', signed=True))
for rn, cl in sorted(byreg.items()):
    raw = RAW[rn]; patches = {}; nb_ = 0
    for (cx, cz) in cl:
        c = CH[(cx, cz)]; i = 32 * (cz % 32) + cx % 32
        name, root = parse(payload(raw, i))
        v = chunk_volume(root); nv = v.copy(); nv[YB0 + 64:YB1 + 64] = c['nv']
        d = nv != v; nb_ += int(d.sum())
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d[gint(e, 'y') + 64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d[gint(e, 'y') + 64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
        add = [{'i': (8, 'minecraft:water'), 'p': P3(0), 't': P3(2), 'x': P3(x), 'y': P3(y), 'z': P3(z)} for (x, y, z) in TICK if cx * 16 <= x < cx * 16 + 16 and cz * 16 <= z < cz * 16 + 16]
        if add:
            et, arr = root.get('fluid_ticks', (9, (10, [])))[1]; root['fluid_ticks'] = (9, (10, list(arr) + add))
        store_volume(root, nv, v)
        TT = T(); na = ~TT['air'][nv]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        patches[i] = serialize(name, root)
    RST[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb_)
    if WRITE:
        write_region(RGN / rn, raw, patches); RST[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((RGN / rn).stat().st_mtime))
        RST[rn]['새해시'] = hashlib.sha256((RGN / rn).read_bytes()).hexdigest()
    else:
        RST[rn]['시험바이트'] = len(build_region(raw, patches))
    log(rn, RST[rn])
STAT['리전'] = RST
(WS / 'QA/11-5' / ('적용_기록.json' if WRITE else '적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
if WRITE: (WS / '산출물/11-5_변경리전.txt').write_text('\n'.join(sorted(RST)) + '\n', encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
