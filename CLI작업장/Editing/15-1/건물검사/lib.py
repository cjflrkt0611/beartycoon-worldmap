"""15-1 건물 전수 검사 공용(읽기만). 건물 칸(설계 마스크) 만들기 + 세계 상자 검사.
세계·설계도·설치 기록은 읽기만 한다. 쓰는 곳은 이 폴더와 QA/15-1, Preview/15-1, review/claude/15-1_건물전수검사.md 뿐."""
import sys, gzip, json, re, os, glob, struct, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
RV = WS.parent/'review/claude/07-2_마을건축'
sys.path.insert(0, str(WS/'Source'))
for p in (str(RV), str(RV.parent/'07-1_경유구조물')):
    if p not in sys.path: sys.path.append(p)
import b31_io as io, b94_lib as L

DP = Path(L.AW)/'datapacks/bt_place/data/bt_place'
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
OUT = WS/'Editing/15-1/건물검사'

# ------------------------------------------------------------------ 블록 분류
AIRN = {'air', 'cave_air', 'void_air', 'structure_void'}
LIQ = {'water', 'lava', 'bubble_column'}
THIN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'moss_carpet', 'wildflowers', 'dandelion', 'poppy',
        'snow', 'sweet_berry_bush', 'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'brown_mushroom', 'red_mushroom',
        'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'allium', 'blue_orchid', 'pale_moss_carpet', 'cactus_flower', 'pale_hanging_moss', 'vine',
        'glow_lichen', 'sugar_cane', 'pitcher_plant', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant',
        'lily_pad', 'sunflower', 'lilac', 'rose_bush', 'peony', 'cobweb', 'hanging_roots', 'cave_vines', 'cave_vines_plant', 'twisting_vines',
        'twisting_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'sculk_vein', 'nether_sprouts', 'crimson_roots', 'warped_roots', 'wheat',
        'carrots', 'potatoes', 'beetroots', 'pitcher_crop', 'torchflower_crop', 'melon_stem', 'pumpkin_stem', 'attached_melon_stem',
        'attached_pumpkin_stem', 'fire', 'soul_fire', 'powder_snow', 'string', 'tripwire', 'tripwire_hook', 'ladder', 'lever', 'rail', 'powered_rail',
        'detector_rail', 'activator_rail', 'redstone_wire', 'light', 'scaffolding', 'flower_pot', 'sea_pickle', 'spore_blossom', 'small_dripleaf',
        'resin_clump', 'cactus_flower', 'sculk_vein'}
THIN_END = ('_carpet', '_pressure_plate', '_button', 'torch', '_banner', '_sign', '_sapling', 'tulip', '_coral_fan', '_coral', 'candle',
            '_mushroom', 'potted_')
NATN = {'grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'mud', 'moss_block', 'podzol', 'rooted_dirt',
        'clay', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'deepslate', 'calcite', 'snow_block', 'powder_snow', 'packed_ice', 'ice', 'blue_ice',
        'dripstone_block', 'pale_moss_block', 'mycelium', 'smooth_basalt', 'basalt', 'blackstone', 'magma_block', 'suspicious_sand', 'suspicious_gravel',
        'dirt_path', 'farmland', 'obsidian', 'bedrock', 'netherrack', 'water', 'lava', 'bubble_column'}
DECOR = ('lantern', 'chain', 'candle', 'torch', 'flower_pot', 'potted', 'barrel', 'chest', 'crafting_table', 'furnace', 'smoker', 'blast_furnace',
         'cauldron', 'brewing_stand', 'lectern', 'loom', 'composter', '_bed', 'hay_block', 'decorated_pot', 'bookshelf', 'anvil', 'grindstone',
         'stonecutter', 'smithing_table', 'cartography_table', 'fletching_table', 'bell', 'campfire', 'fence', 'pressure_plate', 'carpet', 'cobweb',
         'sea_pickle', 'skull', '_head', 'cake', 'jukebox', 'note_block', 'beehive', 'azalea', 'moss_carpet', 'leaves', 'vine', 'lily_pad', 'end_rod',
         'iron_bars', 'amethyst_cluster', 'banner', 'sign', 'button', 'lever', 'trapdoor', 'scaffolding', 'pointed_dripstone', 'armor_stand',
         'target', 'bee_nest', 'chiseled_bookshelf', 'crafter', 'pot', 'heavy_core', 'conduit', 'dragon', 'shelf')
LIGHTS = ('lantern', 'torch', 'glowstone', 'shroomlight', 'campfire', 'candle', 'copper_bulb', 'froglight', 'redstone_lamp', 'end_rod', 'beacon',
          'lava', 'magma_block', 'glow_lichen', 'respawn_anchor', 'sea_pickle', 'sea_lantern', 'jack_o_lantern', 'light', 'fire', 'conduit', 'crying_obsidian')
FURN = ('_bed', 'chest', 'barrel', 'crafting_table', 'bookshelf', 'furnace', 'smoker', 'anvil', 'lectern', 'loom', 'cartography', 'smithing',
        'brewing_stand', 'cauldron', '_carpet', 'potted_', 'composter', 'grindstone', 'stonecutter', 'bell', 'decorated_pot')
WAY_STEMS = ('bt_way2_', 'bt_waystone_', 'bt_shrine_', 'bt_watchtower_', 'bt_brokenbridge_', 'bt_sluice_', 'bt_kd_', 'bt_maya_great', 'bt_way3_')


def key(i): return io.REG.keys[i].replace('minecraft:', '')
def base(i): return io.REG.names[i]


def is_pass(n, k):
    if n in AIRN or n in THIN or n == 'water' or n == 'bubble_column': return True
    if n.endswith('_door'): return True
    if n.endswith('_trapdoor') or n.endswith('fence_gate'): return 'open=true' in k
    if n.endswith(THIN_END): return True
    return False


class LUT:
    """REG 이 자랄 때마다 다시 만든다."""
    def __init__(self): self.n = -1

    def get(self):
        if self.n == len(io.REG.names): return self
        N = io.REG.names; K = io.REG.keys; self.n = len(N)
        f = lambda c: np.array([bool(c(N[i], K[i])) for i in range(self.n)])
        self.air = f(lambda n, k: n in AIRN)
        self.pas = f(is_pass)
        self.liq = f(lambda n, k: n in LIQ)
        self.water = f(lambda n, k: n == 'water' or n == 'bubble_column' or 'waterlogged=true' in k and n in ('water',))
        self.tall = f(lambda n, k: (n.endswith('_fence') or n.endswith('_wall') or n.endswith('fence_gate')) and not n.endswith('_sign'))
        self.floor = ~self.pas & ~self.liq & ~self.tall
        self.ladder = f(lambda n, k: n == 'ladder')
        self.doorlow = f(lambda n, k: n.endswith('_door') and 'half=lower' in k)
        self.door = f(lambda n, k: n.endswith('_door'))
        self.light = f(lambda n, k: (n in ('light', 'fire', 'soul_fire') or any(t in n for t in LIGHTS)) and 'lit=false' not in k
                       and not n.endswith(('_light_gray', 'light_gray_wool')) and not n.startswith(('light_', 'lightning')) or n == 'light')
        self.nat = f(lambda n, k: n in NATN or n in THIN or n.endswith('_leaves') or (n.endswith('terracotta') and 'glazed' not in n) or n.endswith('_ore')
                     or n in AIRN)
        self.path = f(lambda n, k: n == 'dirt_path')
        self.decor = f(lambda n, k: any(t in n for t in DECOR))
        self.furn = f(lambda n, k: any(t in n for t in FURN) and n != 'moss_carpet')
        self.stairs = f(lambda n, k: n.endswith('_stairs'))
        return self


LU = LUT()
D4 = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}       # (dx, dz)
FACING_IN = {'north': (0, 1), 'south': (0, -1), 'east': (-1, 0), 'west': (1, 0)}  # 사다리가 붙은 벽 쪽


def prop(k, p):
    m = re.search(p + r'=([a-z0-9_]+)', k)
    return m.group(1) if m else None


# ------------------------------------------------------------------ 설계 마스크: 설치 데이터팩 구조 타일
_TPL = {}


def _tile(t):
    if t in _TPL: return _TPL[t]
    name, r = io.parse(gzip.decompress((DP/'structure'/f'{t}.nbt').read_bytes()))
    pal = [e['Name'][1].replace('minecraft:', '') for e in r['palette'][1][1]]
    P = []; S = []
    for b in r['blocks'][1][1]:
        pos = [struct.unpack('>i', v)[0] for v in b['pos'][1][1]]
        P.append(pos); S.append(struct.unpack('>i', b['state'][1])[0])
    P = np.array(P, np.int32).reshape(-1, 3); S = np.array(S, np.int32)
    _TPL[t] = (P, S, pal); return _TPL[t]


PLACE = re.compile(r'place template bt_place:(\w+) ~(-?\d+) ~(-?\d+) ~(-?\d+) (\w+) (\w+)')


def tpl_cells(n, r, mir):
    """설치 데이터팩이 놓는 칸(땅 타일 g 빼고): 표식 기준 상대 좌표 (dx,dy,dz), 이름, 공기 여부."""
    fs = glob.glob(str(DP/'function/q'/f'{n}_r{r}_{"m" if mir else "a"}_*.mcfunction'))
    XS = []; NM = []; AI = []
    for f in fs:
        for m in PLACE.finditer(open(f, encoding='utf8').read()):
            t, ox, oy, oz, rot, mi = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), m.group(6)
            if re.match(r'b\d+_g\d+', t): continue
            P, S, pal = _tile(t)
            x, y, z = P[:, 0].copy(), P[:, 1].copy(), P[:, 2].copy()
            if mi == 'left_right': z = -z
            elif mi == 'front_back': x = -x
            if rot == 'clockwise_90': x, z = -z, x
            elif rot == 'counterclockwise_90': x, z = z, -x
            elif rot == 'clockwise_180': x, z = -x, -z
            XS.append(np.stack([x + ox, y + oy, z + oz], 1))
            nm = np.array(pal, dtype=object)[S]; NM.append(nm); AI.append(np.array([s in AIRN for s in nm]))
    if not XS: return None
    return np.concatenate(XS), np.concatenate(NM), np.concatenate(AI)


# ------------------------------------------------------------------ 설계 마스크: WorldEdit 설계도(15-0 스크립트와 같은 꼴)
def varints(b):
    a = np.frombuffer(b, np.uint8); end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]; start = np.r_[0, np.nonzero(end)[0][:-1] + 1]; posin = np.arange(len(a)) - start[gid]
    return np.bincount(gid, weights=((a & 0x7f).astype(np.float64) * (2.0 ** (7 * posin))), minlength=int(end.sum())).astype(np.int64)


def schem_cells(stem, A, R):
    """15-0_도적협곡설치.cells_of 와 같은 좌표: A + rot(xx-ax, zz-az), y = A_y + yy - ay. 반환 (xyz 절대, 이름, 공기)."""
    name, r = io.parse(gzip.decompress((SCH/f'{stem}.schem').read_bytes()))
    W, H, Lz = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i].replace('minecraft:', '').split('[')[0] for i in range(max(pal) + 1)]
    V = varints(r['BlockData'][1])[:W * H * Lz].reshape(H, Lz, W)
    off = struct.unpack('>3i', r['Offset'][1])
    ax, ay, az = -off[0], -off[1], Lz - 1
    isair = np.array([k in AIRN for k in keys])
    ly, lz, lx = np.nonzero(np.ones_like(V, bool)); v = V[ly, lz, lx]
    keep = ~((ly < ay) & isair[v]); ly, lz, lx, v = ly[keep], lz[keep], lx[keep], v[keep]
    x, z = lx - ax, lz - az
    x, z = [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
    xyz = np.stack([A[0] + x, A[1] + ly - ay, A[2] + z], 1)
    return xyz, np.array(keys, dtype=object)[v], isair[v]


# ------------------------------------------------------------------ 세계 읽기(상자 + 여유)
def read_region(x0, z0, x1, z1, y0, y1):
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    V = V[y0 + 64:y1 + 64 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    return np.ascontiguousarray(V)


# ------------------------------------------------------------------ 걸어서 닿는 칸
def reach(V, lu, block_seed=None):
    """V[y,z,x]. 섬 = 발·머리 빔 + 발밑 단단(울타리·담 위 제외). 한 칸 오르내림(오를 때 머리 위 한 칸 더 빔), 사다리 위아래.
    씨앗 = 상자 테두리의 하늘이 트인 섬. 반환: (닿는 섬 bool 배열, 섬 배열)."""
    P = lu.pas[V]; F = lu.floor[V]; LAD = lu.ladder[V]
    Y, Z, X = V.shape
    S = np.zeros_like(P)
    S[1:-1] = P[1:-1] & P[2:] & F[:-2]
    N = S | LAD
    idx = -np.ones(V.shape, np.int64); nz = np.flatnonzero(N); idx.flat[nz] = np.arange(len(nz))
    ea = []; eb = []

    def add(m, a_sl, b_sl):
        a = idx[a_sl][m]; b = idx[b_sl][m]; ea.append(a); eb.append(b)
    full = slice(None)
    # 같은 높이 옆
    for ax_ in (1, 2):
        s0 = [full] * 3; s1 = [full] * 3; s0[ax_] = slice(0, -1); s1[ax_] = slice(1, None)
        m = N[tuple(s0)] & N[tuple(s1)]; add(m, tuple(s0), tuple(s1))
    # 한 칸 오름(4방향): A(y) → B(y+1) 옆. A 머리 위(y+2) 빔
    Ph2 = np.zeros_like(P); Ph2[:-2] = P[2:]
    for ax_ in (1, 2):
        for sgn in (1, -1):
            sa = [slice(0, -1), full, full]; sb = [slice(1, None), full, full]
            if sgn == 1: sa[ax_] = slice(0, -1); sb[ax_] = slice(1, None)
            else: sa[ax_] = slice(1, None); sb[ax_] = slice(0, -1)
            m = N[tuple(sa)] & S[tuple(sb)] & Ph2[tuple(sa)]; add(m, tuple(sa), tuple(sb))
    # 사다리 위아래, 사다리 꼭대기 → 바로 위 섬
    m = LAD[:-1] & N[1:]; add(m, (slice(0, -1), full, full), (slice(1, None), full, full))
    m = S[:-1] & LAD[1:]; add(m, (slice(0, -1), full, full), (slice(1, None), full, full))
    a = np.concatenate(ea); b = np.concatenate(eb)
    n = len(nz)
    G = coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(n, n))
    nc, lab = connected_components(G, directed=False)
    # 씨앗: 테두리 + 하늘 트임
    solid_above = np.flip(np.maximum.accumulate(np.flip(~P, 0), 0), 0)   # 그 칸 위(자기 포함)에 막힌 칸이 있음
    sky = np.zeros_like(P); sky[:-1] = ~solid_above[1:]; sky[-1] = True
    edge = np.zeros((Z, X), bool); edge[0, :] = edge[-1, :] = edge[:, 0] = edge[:, -1] = True
    seed = S & sky & edge[None]
    if block_seed is not None: seed &= ~block_seed
    sl = np.unique(lab[idx[seed]])
    R = np.zeros(V.shape, bool); R.flat[nz] = np.isin(lab, sl)
    return R, S


# ------------------------------------------------------------------ 뜬 덩어리
def floating(V, lu, M, conn=6):
    """M = 건물 칸. 공기·물 아닌 칸 6방 연결, 상자 바닥·옆면(위 제외)에 닿지 않는 덩어리 중 건물 칸 포함."""
    so = ~lu.air[V] & ~lu.liq[V]
    lab, nl = nd.label(so, structure=np.ones((3, 3, 3)) if conn == 26 else None)
    face = np.zeros(nl + 1, bool)
    for a in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): face[np.unique(a)] = True
    face[0] = True
    bad = ~face[lab] & M
    ls = np.unique(lab[bad])
    out = []
    for l in ls:
        w = np.argwhere(lab == l)
        out.append(w)
    return out
