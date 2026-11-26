"""09-4 로비마을 2번: 경유 구조물 설계도 15종을 두 배로 키운다(가로·세로·높이 ×2, 블록 1칸 → 2×2×2).
키우는 것(사람 크기 물건이 없어 커져도 어색하지 않은 기념물·폐허): 무너진 다리 1·2, 도로 사당 1·2, 수로 폐허 1·2, 전망 망루 1·2,
  순례자 제단, 거석 고리, 기사 성상, 돌무덤, 폐허 아치 문, 표석 1·2
빼는 것(사용자 지정 + 크면 이상한 것): 길가 우물, 여행자 오두막, 검문 초소, 여행자 야영지(천막·모닥불·상자), 마차 정류장(의자·통),
  쉼터 정자(앉는 곳), 갈림길 이정표(표지판 글씨), 물레방아(문·집 크기), 돌 아치 다리·나무 다리(건너는 길 높이·폭이 지형에 맞춰져 있음)
키우는 규칙: 꽉 찬 블록·물 = 8칸 / 반 블록 = 아래(또는 위) 한 층 꽉 참(같은 재료 이중 반 블록) / 계단 = 한 칸 높이 계단 두 단
  (아래 앞 = 계단, 아래 뒤 = 꽉 참, 위 뒤 = 계단 → 지붕 경사·걸어 오르는 계단 유지) / 울타리·담·쇠창살·판유리 = 한 칸 굵기 선 유지(이음 다시 계산)
  / 사슬·등불·양초·화분·꽃 = 한 칸 / 덩굴·사다리 = 붙은 벽 쪽 칸만 / 카펫·이끼 카펫 = 아래 층 4칸
원본은 백업/09-4/설계도_1배/ 에 두고 같은 이름으로 바꿔 씀(설치팩 번호·이름 그대로). 그림 Preview/09-4/경유2배_*.png
실행: python -I Source/09-4_경유2배.py [plan|write]"""
import sys, os, gzip, struct, shutil, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
TAG = '09-3d' if MODE == 'out' else '09-4'
BK = WS/'백업/09-4/설계도_1배'; PV = WS/f'Preview/{TAG}'; PV.mkdir(parents=True, exist_ok=True)
KEEP2X = ['bt_brokenbridge_a', 'bt_brokenbridge_b', 'bt_shrine_a', 'bt_shrine_b', 'bt_sluice_a', 'bt_sluice_b', 'bt_watchtower_a', 'bt_watchtower_b',
          'bt_way2_w11_pilgrim_altar', 'bt_way2_w13_stone_circle', 'bt_way2_w7_statue', 'bt_way2_w8_cairn', 'bt_way2_w9_ruin_arch', 'bt_waystone_a', 'bt_waystone_b']
EXCLUDE = {'bt_way2_w2_well': '길가 우물(사용자 지정 제외)', 'bt_way2_w14_hut': '여행자 오두막(사용자 지정 제외)', 'bt_way2_w12_checkpoint': '검문 초소(사용자 지정 제외)',
           'bt_way2_w4_camp': '여행자 야영지(천막·모닥불·상자가 사람 크기)', 'bt_way2_w10_coach_stop': '마차 정류장(의자·통이 사람 크기)',
           'bt_way2_w3_pavilion': '쉼터 정자(앉아 쉬는 곳)', 'bt_way2_w1_signpost': '갈림길 이정표(표지판 글씨는 못 키움)',
           'bt_way2_w15_waterwheel': '물레방아(문·창이 있는 집 크기)', 'bt_way2_w5_stone_bridge': '돌 아치 다리(건너는 길 높이·폭)',
           'bt_way2_w6_plank_bridge': '나무 다리(건너는 길 높이·폭)'}
# ---------------------------------------------------------------- 읽기·쓰기
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1]+1]; posin = np.arange(len(a))-start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64)*(2.0**(7*posin))), minlength=int(end.sum())).astype(np.int64)
def enc_varints(v):
    out = bytearray()
    for x in v.tolist():
        while True:
            b = x & 0x7f; x >>= 7
            if x: out.append(b | 0x80)
            else: out.append(b); break
    return bytes(out)
def parse_key(k):
    if '[' not in k: return k, {}
    n, p = k[:-1].split('[', 1)
    return n, dict(kv.split('=', 1) for kv in p.split(','))
def mk(n, p): return n if not p else n + '[' + ','.join(f'{a}={b}' for a, b in sorted(p.items())) + ']'
def load(stem):
    name, r = io.parse(gzip.decompress((SCH/f'{stem}.schem').read_bytes()))
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal)+1)]
    V = varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W)
    return name, r, keys, V
# ---------------------------------------------------------------- 블록 종류
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped', 'pale_oak')
def short(n): return n.replace('minecraft:', '')
THIN = lambda n: n.endswith(('_fence', '_wall', '_pane')) or n in ('iron_bars', 'glass_pane') or n.endswith('_bars')
SINGLE = lambda n: (n in ('candle', 'lantern', 'soul_lantern', 'torch', 'soul_torch', 'lever', 'iron_chain', 'chain', 'cauldron', 'water_cauldron', 'flower_pot', 'bell',
                          'short_grass', 'fern', 'dead_bush', 'end_rod', 'lightning_rod', 'cobweb', 'sea_pickle', 'grindstone', 'campfire', 'soul_campfire')
                    or n.endswith(('_candle', '_button', '_pressure_plate', '_sapling', '_mushroom', 'tulip', 'orchid')) or n.startswith('potted_')
                    or n in ('dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley'))
CARPET = lambda n: n.endswith('_carpet') or n == 'snow'
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
SIDE_CELLS = {'north': lambda dz, dx: dz == 0, 'south': lambda dz, dx: dz == 1, 'west': lambda dz, dx: dx == 0, 'east': lambda dz, dx: dx == 1}
def scale(keys, V, ay=None, thin=True):
    H, L, W = V.shape
    O = np.empty((2*H, 2*L, 2*W), object); O[:] = 'minecraft:air'
    # 판 모양(한 방향으로 1칸 두께인 벽·난간·아치 면·바닥판) 찾기: 그 방향 양옆이 빈칸인 꽉 찬 칸 → 2배에서도 1칸 두께로
    fullk = np.array([not (short(parse_key(k)[0]) in ('air', 'cave_air', 'void_air', 'structure_void') or THIN(short(parse_key(k)[0])) or SINGLE(short(parse_key(k)[0]))
                           or short(parse_key(k)[0]).endswith(('_slab', '_stairs', '_carpet')) or short(parse_key(k)[0]) in ('vine', 'ladder', 'water')) for k in keys])
    SOL = fullk[V]
    Pd = np.pad(SOL, 1, constant_values=False)
    thin_x = SOL & ~Pd[1:-1, 1:-1, :-2] & ~Pd[1:-1, 1:-1, 2:]
    thin_z = SOL & ~Pd[1:-1, :-2, 1:-1] & ~Pd[1:-1, 2:, 1:-1]
    thin_y = SOL & ~Pd[:-2, 1:-1, 1:-1] & ~Pd[2:, 1:-1, 1:-1]
    post = thin_x & thin_z                                  # 기둥(가로세로 다 1칸) = 2×2 그대로
    # 남길 쪽(11/25 09-4b 검증: 사다리·쇠창살·레버가 떨어짐): 무엇이 붙어 있는 쪽 층을 남김
    NA = ~np.array([short(parse_key(k)[0]) in ('air', 'cave_air', 'void_air', 'structure_void') for k in keys])[V]
    Pn = np.pad(NA, 1, constant_values=False)
    keep_hi_x = Pn[1:-1, 1:-1, 2:] & ~Pn[1:-1, 1:-1, :-2]          # +x 쪽에만 이웃 → dx=1 층 남김
    keep_hi_z = Pn[1:-1, 2:, 1:-1] & ~Pn[1:-1, :-2, 1:-1]
    keep_lo_y = Pn[:-2, 1:-1, 1:-1] & ~Pn[2:, 1:-1, 1:-1]           # 아래에만 이웃 → dy=0 층 남김
    if ay is not None: thin_x[:ay] = thin_z[:ay] = thin_y[:ay] = False
    if not thin: thin_x[:] = thin_z[:] = thin_y[:] = False          # 나무 망루: 벽 두께 그대로(사다리 벽이 떨어져 나가지 않게)
    for y in range(H):
        for z in range(L):
            for x in range(W):
                k = keys[V[y, z, x]]; n, p = parse_key(k); s = short(n)
                cells = {}
                def put(dy, dz, dx, kk): cells[(dy, dz, dx)] = kk
                def allc(kk):
                    for dy in (0, 1):
                        for dz in (0, 1):
                            for dx in (0, 1): put(dy, dz, dx, kk)
                if s in ('air', 'cave_air', 'void_air', 'structure_void'): allc(k)
                elif s.endswith('_slab'):
                    full = mk(n, {'type': 'double', 'waterlogged': 'false'})
                    t = p.get('type', 'bottom')
                    for dz in (0, 1):
                        for dx in (0, 1):
                            if t in ('bottom', 'double'): put(0, dz, dx, full)
                            if t in ('top', 'double'): put(1, dz, dx, full)
                elif s.endswith('_stairs'):
                    full = mk(n.replace('_stairs', '_slab').replace('minecraft:stone_slab', 'minecraft:stone_slab'), {'type': 'double', 'waterlogged': 'false'})
                    f = p.get('facing', 'north'); half = p.get('half', 'bottom')
                    back = SIDE_CELLS[f]                              # 계단 높은 쪽 = facing 쪽
                    lo, hi = (0, 1) if half == 'bottom' else (1, 0)
                    st_ = mk(n, dict(p, waterlogged='false'))
                    for dz in (0, 1):
                        for dx in (0, 1):
                            if back(dz, dx): put(lo, dz, dx, full); put(hi, dz, dx, st_)
                            else: put(lo, dz, dx, st_)
                elif THIN(s):
                    # 이음은 설계도 속성이 비어 있을 때가 있어(쇠창살) 1배 이웃으로 판단: 동·남 이웃이 같은 종류 얇은 블록이거나 꽉 찬 블록이면 그쪽 칸도 채움
                    def _con(yy, zz, xx):
                        if not (0 <= zz < L and 0 <= xx < W): return False
                        s2 = short(parse_key(keys[V[yy, zz, xx]])[0])
                        return (THIN(s2) and s2.split('_')[-1] == s.split('_')[-1]) or bool(SOL[yy, zz, xx])
                    # 11/26 B(09-3d): 1배 난간 틈 n칸 → 2배 2n칸(틈 앞 칸을 채움, 망루 1 꼭대기 입구 3칸 → 2칸)
                    def _gap(zz, xx, dz_, dx_):
                        for _i in range(4):
                            if not (0 <= zz < L and 0 <= xx < W): return False
                            s2 = short(parse_key(keys[V[y, zz, xx]])[0])
                            if s2 not in ('air', 'cave_air', 'void_air', 'structure_void'):
                                return THIN(s2) and s2.split('_')[-1] == s.split('_')[-1] and _i > 0
                            zz += dz_; xx += dx_
                        return False
                    ce = p.get('east', 'false') not in ('false', 'none') or _con(y, z, x+1) or _gap(z, x+1, 0, 1)
                    cs = p.get('south', 'false') not in ('false', 'none') or _con(y, z+1, x) or _gap(z+1, x, 1, 0)
                    for dy in (0, 1):
                        put(dy, 0, 0, k)
                        if ce: put(dy, 0, 1, k)
                        if cs: put(dy, 1, 0, k)
                elif s in ('iron_chain', 'chain'):
                    ax = p.get('axis', 'y')
                    for d in (0, 1): put(*{'y': (d, 0, 0), 'x': (0, 0, d), 'z': (0, d, 0)}[ax], k)
                elif s in ('lantern', 'soul_lantern'):
                    put(1 if p.get('hanging') == 'true' else 0, 0, 0, k)
                elif s == 'vine':
                    for dy in (0, 1):
                        for dz in (0, 1):
                            for dx in (0, 1):
                                q = {f: ('true' if p.get(f) == 'true' and SIDE_CELLS[f](dz, dx) else 'false') for f in ('north', 'south', 'east', 'west')}
                                q['up'] = 'true' if p.get('up') == 'true' and dy == 1 else 'false'
                                if any(v == 'true' for v in q.values()): put(dy, dz, dx, mk(n, q))
                elif s == 'ladder' or s.endswith(('_wall_sign', '_wall_banner', 'wall_torch', '_wall_hanging_sign')):
                    side = OPP[p.get('facing', 'north')]
                    for dy in (0, 1) if s == 'ladder' else (0,):
                        for dz in (0, 1):
                            for dx in (0, 1):
                                if SIDE_CELLS[side](dz, dx) and (s == 'ladder' or (dz, dx) in ((0, 0), (1, 1), (0, 1), (1, 0)) and not cells.get((dy, 1-dz if side in ('north', 'south') else dz, 1-dx if side in ('east', 'west') else dx))):
                                    put(dy, dz, dx, k)
                                    if s != 'ladder': break
                elif CARPET(s):
                    for dz in (0, 1):
                        for dx in (0, 1): put(0, dz, dx, k)
                elif (s == 'lever' or s.endswith('_button')) and p.get('face') == 'wall':
                    # 11/26 B(09-3d): 벽 붙이 레버·버튼은 붙은 벽 쪽 칸에(facing 반대쪽이 벽)
                    f = p.get('facing', 'north')
                    put(0, 1 if f == 'north' else 0, 1 if f == 'west' else 0, k)
                elif SINGLE(s): put(0, 0, 0, k)
                elif s in ('tall_grass', 'large_fern', 'sunflower', 'lilac', 'rose_bush', 'peony'):
                    if p.get('half') == 'lower': put(0, 0, 0, k); put(1, 0, 0, mk(n, dict(p, half='upper')))
                else:
                    allc(k)
                    if s not in ('air', 'cave_air', 'void_air', 'structure_void'):
                        tx_, tz_, ty_ = thin_x[y, z, x] and not post[y, z, x], thin_z[y, z, x] and not post[y, z, x], thin_y[y, z, x]
                        for kk_ in list(cells):
                            dy, dz, dx = kk_
                            if (tx_ and dx != int(keep_hi_x[y, z, x])) or (tz_ and dz != int(keep_hi_z[y, z, x])) or (ty_ and dy != (0 if keep_lo_y[y, z, x] else 1)): del cells[kk_]
                for (dy, dz, dx), kk in cells.items(): O[2*y+dy, 2*z+dz, 2*x+dx] = kk
    # 얇은 블록 이음 다시 계산
    H2, L2, W2 = O.shape
    fam = lambda s: 'fence' if s.endswith('_fence') else 'wall' if s.endswith('_wall') else 'pane' if (s.endswith('_pane') or s.endswith('_bars') or s == 'iron_bars') else None
    def fullish(s): return not (s in ('air', 'cave_air', 'structure_void', 'water') or THIN(s) or s.endswith(('_slab', '_stairs', '_carpet', 'vine', 'ladder')) or SINGLE(s) or s.endswith('_trapdoor'))
    D4 = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
    for y in range(H2):
        for z in range(L2):
            for x in range(W2):
                n, p = parse_key(O[y, z, x]); s = short(n)
                if not THIN(s): continue
                f0 = fam(s); q = dict(p)
                for d, (ddx, ddz) in D4.items():
                    xx, zz = x+ddx, z+ddz; c = False
                    if 0 <= xx < W2 and 0 <= zz < L2:
                        n2, _ = parse_key(O[y, zz, xx]); s2 = short(n2)
                        c = (fam(s2) == f0) or (f0 == 'fence' and s2.endswith('_fence_gate')) or fullish(s2) or (f0 == 'wall' and fam(s2) in ('fence', 'pane'))
                    q[d] = ('low' if c else 'none') if f0 == 'wall' else ('true' if c else 'false')
                if f0 == 'wall':
                    above = short(parse_key(O[y+1, z, x])[0]) if y+1 < H2 else 'air'
                    q['up'] = 'true' if not ((q['north'] == 'low' and q['south'] == 'low' and q['east'] == 'none' and q['west'] == 'none') or
                                             (q['east'] == 'low' and q['west'] == 'low' and q['north'] == 'none' and q['south'] == 'none')) or fam(above) == 'wall' else 'false'
                O[y, z, x] = mk(n, q)
    return O

# ---------------------------------------------------------------- 자연스럽게 다듬기(11/23 사용자 "비율만 늘리면 어색"): 1칸 단위 세부를 다시 넣음
FAMS = [('stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'), ('cobblestone', 'mossy_cobblestone'), ('stone', 'andesite'),
        ('stone_brick_slab', 'mossy_stone_brick_slab'), ('cobblestone_slab', 'mossy_cobblestone_slab'), ('stone_brick_stairs', 'mossy_stone_brick_stairs'),
        ('cobblestone_stairs', 'mossy_cobblestone_stairs'), ('stone_brick_wall', 'mossy_stone_brick_wall'), ('cobblestone_wall', 'mossy_cobblestone_wall'),
        ('dirt', 'coarse_dirt'), ('spruce_planks',), ('spruce_log', 'stripped_spruce_log')]
MASON = {'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone', 'mossy_cobblestone', 'stone', 'andesite', 'chiseled_stone_bricks', 'polished_andesite'}
FULLOF = {'stone_bricks': 'stone_brick_slab', 'mossy_stone_bricks': 'mossy_stone_brick_slab', 'cracked_stone_bricks': 'stone_brick_slab', 'cobblestone': 'cobblestone_slab',
          'mossy_cobblestone': 'mossy_cobblestone_slab', 'stone': 'stone_slab', 'andesite': 'andesite_slab', 'polished_andesite': 'polished_andesite_slab'}
def naturalize(O, foot, seed=0, ruin=True):
    from scipy import ndimage as nd
    rng = np.random.default_rng(seed)
    H2, L2, W2 = O.shape
    nm = np.vectorize(lambda k: short(parse_key(k)[0]), otypes=[object])
    N_ = nm(O)
    st = {}
    # 1) 재료 변형을 1칸 단위로 다시 섞음(2×2 무늬 없앰). 비율은 원래대로
    for fam in FAMS:
        if len(fam) < 2: continue
        m = np.isin(N_, fam)
        if m.sum() < 8: continue
        cnt = np.array([(N_[m] == f).sum() for f in fam], float); pr = np.cumsum(cnt / cnt.sum())
        nz = nd.gaussian_filter(rng.standard_normal(O.shape), 0.8)
        v = nz[m]; q = np.quantile(v, pr[:-1]) if len(fam) > 1 else []
        idx = np.searchsorted(q, v)
        olds = O[m]; new = []
        for k_, i_ in zip(olds.tolist(), idx.tolist()):
            n_, p_ = parse_key(k_); new.append(mk('minecraft:' + fam[i_], p_))
        O[m] = np.array(new, object)
        st['재료섞음_' + fam[0]] = int(m.sum())
    N_ = nm(O)
    air = np.isin(N_, ['air', 'cave_air', 'structure_void'])
    # 1b) 맨 윗 땅(잔디·자갈·거친 흙, 위가 빈칸)도 1칸 단위로 섞음
    up_a = np.zeros_like(air); up_a[:-1] = air[1:]
    gm = np.isin(N_, ['grass_block', 'gravel', 'coarse_dirt']) & up_a
    if gm.sum() > 8:
        fam = ['grass_block', 'gravel', 'coarse_dirt']
        cnt = np.array([(N_[gm] == f).sum() for f in fam], float) + 1e-6; pr = np.cumsum(cnt / cnt.sum())
        v = nd.gaussian_filter(rng.standard_normal(O.shape), 1.1)[gm]; q = np.quantile(v, pr[:-1])
        O[gm] = np.array(['minecraft:grass_block[snowy=false]' if fam[i] == 'grass_block' else 'minecraft:' + fam[i] for i in np.searchsorted(q, v)], object)
        st['윗땅섞음'] = int(gm.sum())
    N_ = nm(O)
    if ruin:
        mason = np.isin(N_, list(MASON))
        up_air = np.zeros_like(air); up_air[:-1] = air[1:]
        sides = sum(np.roll(air, s_, ax) for ax in (1, 2) for s_ in (1, -1))
        edge_top = mason & up_air & (sides >= 2)
        edge_top[:foot+1] = False                                         # 바닥·받침은 그대로
        r = rng.random(O.shape)
        # 2) 위 가장자리를 1칸 단위로 들쭉날쭉하게: 빼기 / 반 블록 / 한 칸 더
        below_solid = np.zeros_like(air); below_solid[1:] = ~air[:-1]
        rem = edge_top & (r < 0.20) & below_solid
        O[rem] = 'minecraft:air'; st['위모서리_뺌'] = int(rem.sum())
        half = edge_top & ~rem & (r >= 0.20) & (r < 0.34)
        for y, z, x in zip(*np.nonzero(half)):
            n_ = N_[y, z, x]
            if n_ in FULLOF: O[y, z, x] = f'minecraft:{FULLOF[n_]}[type=bottom,waterlogged=false]'
        st['위모서리_반블록'] = int(half.sum())
        add = edge_top & ~rem & ~half & (r > 0.90)
        cnt = 0
        for y, z, x in zip(*np.nonzero(add)):
            if y+1 < H2 and N_[y+1, z, x] in ('air',):
                O[y+1, z, x] = O[y, z, x] if '[' not in O[y, z, x] else 'minecraft:' + N_[y, z, x]; cnt += 1
        st['위모서리_한칸더'] = cnt
        # 3) 바닥 둘레 돌무더기(발 높이 한 층, 건물 칸 옆 2칸 안)
        N_ = nm(O); air = np.isin(N_, ['air', 'cave_air', 'structure_void'])
        if foot + 1 < H2:
            lay = air[foot+1] & ~air[foot]
            near = nd.binary_dilation(~air[foot+1:foot+4].all(0) & ~lay, iterations=2) & lay
            pick = near & (rng.random(lay.shape) < 0.10)
            ch = ['minecraft:cobblestone', 'minecraft:mossy_cobblestone', 'minecraft:stone_brick_slab[type=bottom,waterlogged=false]',
                  'minecraft:mossy_cobblestone_slab[type=bottom,waterlogged=false]', 'minecraft:moss_carpet']
            for z, x in zip(*np.nonzero(pick)): O[foot+1, z, x] = ch[int(rng.integers(len(ch)))]
            st['돌무더기'] = int(pick.sum())
    # 4) 덩굴·이끼 카펫은 1칸 단위로 성기게
    N_ = nm(O)
    vm = (N_ == 'vine') & (rng.random(O.shape) < 0.40); O[vm] = 'minecraft:air'; st['덩굴_줄임'] = int(vm.sum())
    cm = (N_ == 'moss_carpet') & (rng.random(O.shape) < 0.45); O[cm] = 'minecraft:air'
    # 이끼 낀 블록 위 빈칸에 이끼 카펫 조금
    air = np.isin(nm(O), ['air']); mossy = np.vectorize(lambda n: n.startswith('mossy_'))(nm(O))
    on = np.zeros_like(air); on[1:] = mossy[:-1] & air[1:]
    on[:foot+1] = False
    mc = on & (rng.random(O.shape) < 0.18); O[mc] = 'minecraft:moss_carpet'; st['이끼카펫_더함'] = int(mc.sum())
    # 5) 양초는 1–3개
    N_ = nm(O)
    for y, z, x in zip(*np.nonzero(N_ == 'candle')):
        n_, p_ = parse_key(O[y, z, x]); p_['candles'] = str(int(rng.integers(2, 5))); O[y, z, x] = mk(n_, p_)
    return O, st

# ---------------------------------------------------------------- 붙을 곳·받침 고치기(11/25 09-4b 검증 결과)
def fixup(O, foot):
    from scipy import ndimage as nd
    H2, L2, W2 = O.shape
    st = {}
    AIRS = ('air', 'cave_air', 'void_air', 'structure_void')
    def nm(y, z, x): return short(parse_key(O[y, z, x])[0]) if 0 <= y < H2 and 0 <= z < L2 and 0 <= x < W2 else 'air'
    def full(n): return not (n in AIRS or n == 'water' or THIN(n) or SINGLE(n) or n.endswith(('_slab', '_stairs', '_carpet', '_trapdoor', '_door')) or n in ('vine', 'ladder', 'iron_chain', 'chain', 'moss_carpet'))
    def solidish(n): return n not in AIRS and n not in ('vine', 'water')
    D = {'north': (0, -1, 0), 'south': (0, 1, 0), 'west': (0, 0, -1), 'east': (0, 0, 1), 'up': (1, 0, 0), 'down': (-1, 0, 0)}
    OPP2 = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
    c = dict(내림=0, 지움=0, 덩굴고침=0, 덩굴지움=0, 뜬덩어리칸=0)
    for _ in range(3):
        for y in range(1, H2):
            for z in range(L2):
                for x in range(W2):
                    n, p = parse_key(O[y, z, x]); s_ = short(n)
                    if s_ in AIRS: continue
                    below = nm(y-1, z, x)
                    if THIN(s_) or (s_ in ('iron_chain', 'chain') and p.get('axis', 'y') == 'y'):
                        if below in AIRS and solidish(nm(y-2, z, x)): O[y-1, z, x] = O[y, z, x]; c['내림'] += 1
                        if s_ in ('iron_chain', 'chain') and nm(y+1, z, x) in AIRS and full(nm(y+2, z, x)): O[y+1, z, x] = O[y, z, x]; c['사슬올림'] = c.get('사슬올림', 0) + 1
                    elif s_ in ('lantern', 'soul_lantern'):
                        if p.get('hanging') == 'true':
                            if not solidish(nm(y+1, z, x)):
                                if solidish(below): O[y, z, x] = mk(n, dict(p, hanging='false'))
                                else: O[y, z, x] = 'minecraft:air'; c['지움'] += 1
                        elif not solidish(below):
                            if solidish(nm(y-2, z, x)): O[y-1, z, x] = O[y, z, x]; O[y, z, x] = 'minecraft:air'; c['내림'] += 1
                            else: O[y, z, x] = 'minecraft:air'; c['지움'] += 1
                    elif SINGLE(s_) or CARPET(s_):
                        if s_ in ('lever',) or s_.endswith('_button'):
                            if p.get('face') == 'wall':
                                dz, dx = {'north': (1, 0), 'south': (-1, 0), 'east': (0, -1), 'west': (0, 1)}[p.get('facing', 'north')]
                                if not full(nm(y, z+dz, x+dx)): O[y, z, x] = 'minecraft:air'; c['지움'] += 1
                                continue
                        if not solidish(below) or below in ('iron_chain', 'chain') and s_ not in ('lantern',):
                            if below in AIRS and solidish(nm(y-2, z, x)): O[y-1, z, x] = O[y, z, x]; O[y, z, x] = 'minecraft:air'; c['내림'] += 1
                            else: O[y, z, x] = 'minecraft:air'; c['지움'] += 1
                    elif s_ == 'vine':
                        q = {f: ('true' if full(nm(y+D[f][0], z+D[f][1], x+D[f][2])) else 'false') for f in ('north', 'south', 'east', 'west')}
                        q['up'] = 'true' if full(nm(y+1, z, x)) else 'false'
                        if not any(v == 'true' for v in q.values()):
                            O[y, z, x] = 'minecraft:air'; c['덩굴지움'] += 1
                        elif q != {k: p.get(k, 'false') for k in q}:
                            O[y, z, x] = mk(n, q); c['덩굴고침'] += 1
                    elif s_ == 'ladder':
                        f = p.get('facing', 'north'); dy_, dz, dx = D[OPP2[f]]
                        if not full(nm(y, z+dz, x+dx)): O[y, z, x] = 'minecraft:air'; c['지움'] += 1
    # 땅(받침)에 이어지지 않은 덩어리(32칸 이하) 지움
    NAm = np.vectorize(lambda k: short(parse_key(k)[0]) not in AIRS)(O)
    lab, n_ = nd.label(NAm, np.ones((3, 3, 3)))
    ground = set(np.unique(lab[:foot+1])) - {0}
    for i in range(1, n_+1):
        if i in ground: continue
        m = lab == i
        if m.sum() <= 32: O[m] = 'minecraft:air'; c['뜬덩어리칸'] += int(m.sum())
    # 모서리로만 닿은 작은 조각(면으로 이어진 덩어리 기준 8칸 이하)도 지움
    NAm = np.vectorize(lambda k: short(parse_key(k)[0]) not in AIRS)(O)
    lab, n_ = nd.label(NAm)
    ground = set(np.unique(lab[:foot+1])) - {0}
    for i in range(1, n_+1):
        if i in ground: continue
        m = lab == i
        if m.sum() <= 8: O[m] = 'minecraft:air'; c['뜬덩어리칸'] += int(m.sum())
    return O, c
RUINLESS = {'bt_watchtower_a', 'bt_watchtower_b'}              # 나무 망루: 위 모서리 깎기·돌무더기 안 함(재료 섞기·덩굴만)
def save(stem, name, r, O):
    H2, L2, W2 = O.shape
    flat = O.reshape(-1)
    uniq = list(dict.fromkeys(flat.tolist()))
    idx = {k: i for i, k in enumerate(uniq)}
    data = np.array([idx[k] for k in flat.tolist()], np.int64)
    r = dict(r)
    r['Width'] = (2, struct.pack('>h', W2)); r['Height'] = (2, struct.pack('>h', H2)); r['Length'] = (2, struct.pack('>h', L2))
    off = struct.unpack('>3i', r['Offset'][1]); L1 = L2//2
    off2 = [2*off[0], 2*off[1], (2*off[2]-1) if off[2] == -(L1-1) else 2*off[2]]      # 앞 가장자리 기준이면 새 앞 가장자리로
    r['Offset'] = (11, struct.pack('>3i', *off2))
    md = dict(r['Metadata'][1])
    for kk in ('WEOffsetX', 'WEOffsetY', 'WEOffsetZ'):
        if kk in md: md[kk] = (3, struct.pack('>i', 2*io.gint(md, kk)))
    r['Metadata'] = (10, md)
    r['PaletteMax'] = (3, struct.pack('>i', len(uniq)))
    r['Palette'] = (10, {k: (3, struct.pack('>i', i)) for k, i in idx.items()})
    r['BlockData'] = (7, enc_varints(data))
    r['BlockEntities'] = (9, (10, []))
    return gzip.compress(io.serialize(name, r))
# ---------------------------------------------------------------- 그림(정면 비스듬히 본 블록 점 그림)
COL = {'stone_bricks': (128, 128, 128), 'mossy_stone_bricks': (110, 125, 95), 'cracked_stone_bricks': (118, 118, 118), 'cobblestone': (115, 115, 115), 'mossy_cobblestone': (100, 118, 90),
       'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'dirt': (134, 96, 67), 'grass_block': (95, 159, 53), 'coarse_dirt': (119, 85, 59), 'gravel': (130, 124, 122),
       'spruce_planks': (114, 84, 48), 'spruce_log': (60, 45, 28), 'dark_oak_log': (60, 46, 26), 'vine': (60, 120, 40), 'moss_carpet': (90, 110, 45), 'water': (50, 90, 200)}
def render(O):
    H, L, W = O.shape; sc = max(2, int(360 / max(W + L, H*1.4)))
    img = np.full(((H + L//2 + 4)*sc, (W + L//2 + 4)*sc, 3), 245, np.uint8)
    for z in range(L-1, -1, -1):
        for y in range(H):
            for x in range(W):
                s = short(parse_key(O[y, z, x])[0])
                if s in ('air', 'cave_air', 'structure_void'): continue
                base = s.replace('_slab', '').replace('_stairs', '')
                c = np.array(COL.get(s, COL.get(base + 's', COL.get(base, (150, 140, 120)))), float)
                c *= 0.75 + 0.25 * (1 - z / max(L, 1))
                px, py = (x + (L - z)//2 + 2)*sc, (H - y + z//2 + 1)*sc
                img[py-sc:py, px:px+sc] = c.astype(np.uint8)
    from PIL import Image
    return Image.fromarray(img)
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    rep = []
    for stem in KEEP2X:
        name, r, keys, V = load(stem)
        if name != 'Schematic' and False: pass
        H, L, W = V.shape
        if (BK/f'{stem}.schem').exists():                              # 이미 키운 뒤 다시 돌릴 때는 백업(1배)에서
            name, r, keys, V = (lambda t: t)(load.__wrapped__(stem) if hasattr(load, '__wrapped__') else None) if False else (None, None, None, None)
            _n, _r = io.parse(gzip.decompress((BK/f'{stem}.schem').read_bytes()))
            W, H, L = io.gint(_r, 'Width'), io.gint(_r, 'Height'), io.gint(_r, 'Length')
            pal = {io.gint(_r['Palette'][1], k): k for k in _r['Palette'][1]}; keys = [pal[i] for i in range(max(pal)+1)]
            V = varints(_r['BlockData'][1])[:W*H*L].reshape(H, L, W); name, r = _n, _r
        O = scale(keys, V, ay=-struct.unpack('>3i', r['Offset'][1])[1], thin=stem not in RUINLESS)
        foot2 = 2*(-struct.unpack('>3i', r['Offset'][1])[1]) - 1
        O, nst = naturalize(O, foot2, seed=__import__('zlib').crc32(stem.encode()), ruin=stem not in RUINLESS)
        O, fst = fixup(O, foot2); nst.update({'고침_'+k: v for k, v in fst.items()})
        print('  다듬기', nst)
        import b94_render as BR
        a, b = BR.render_iso(np.array(keys, object)[V], 6), BR.render_iso(O, 3)
        cv = Image.new('RGB', (a.width + b.width + 20, max(a.height, b.height) + 20), (255, 255, 255)); cv.paste(a, (0, 20)); cv.paste(b, (a.width + 20, 20))
        ImageDraw.Draw(cv).text((4, 4), f'{stem}  {W}x{L}x{H} -> {2*W}x{2*L}x{2*H}', fill=(0, 0, 0))
        cv.save(PV/f'경유2배_{stem}.png')
        rep.append(dict(stem=stem, before=[W, L, H], after=[2*W, 2*L, 2*H]))
        print(stem, (W, L, H), '→', O.shape[::-1][:1], (2*W, 2*L, 2*H), '블록 종류', len(set(O.reshape(-1).tolist())))
        if MODE == 'out':                                              # 11/26 B: 설계도 폴더 대신 Editing\09-3d\schem\ 에 씀(교체는 A 승인 뒤)
            OD = WS/'Editing/09-3d/schem'; OD.mkdir(parents=True, exist_ok=True)
            (OD/f'{stem}.schem').write_bytes(save(stem, name, r, O))
        if MODE == 'write':
            BK.mkdir(parents=True, exist_ok=True)
            if not (BK/f'{stem}.schem').exists(): shutil.copy2(SCH/f'{stem}.schem', BK/f'{stem}.schem')
            (SCH/f'{stem}.schem').write_bytes(save(stem, name, r, O))
    (WS/f'QA/{TAG}').mkdir(parents=True, exist_ok=True)
    json.dump(dict(키움=rep, 뺌=EXCLUDE), open(WS/f'QA/{TAG}/경유2배.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
