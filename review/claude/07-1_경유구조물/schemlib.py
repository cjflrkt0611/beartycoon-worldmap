"""경유 구조물용 작은 도구: 블록 모음 → 풍화 → 이음(담장·울타리·철창) 계산 → Sponge v2 .schem 쓰기 → 검사 → 시안 그림.

좌표: (x, y, z). +X 동, +Z 남, +Y 위. 원점 (0,0,0) = //paste 할 때 내 발 칸.
y = -1 이 땅 윗면, y <= -1 은 땅에 묻히는 기초.
NBT 코덱은 `CLI작업장/Source/b31_io.py`를 쓴다(읽기 전용 import).
"""
import gzip, json, os, random, struct, sys, zipfile
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
import b31_io as nbt  # noqa: E402

DATA_VERSION = 4903  # 26.2 (W07 건축배치 level.dat)

# ---------------- 블록 분류 ----------------
FULL_EXTRA = {
    'stone', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks',
}
NONFULL_END = ('_stairs', '_slab', '_wall', '_fence', '_fence_gate', '_pane', '_bars', '_door', '_trapdoor', '_carpet',
               '_button', 'lantern', 'chain', '_rod', '_pot', 'candle', '_sign', 'vine', 'ladder', 'lever', 'torch',
               'campfire', 'anvil', 'grindstone', 'stonecutter', 'cauldron', 'composter', '_bush', 'flower_pot',
               '_plate', 'cobweb', 'air', '_layer', 'snow', 'bell', 'chest', 'dead_bush', 'lichen', 'water', 'lava')


class _Full:
    def __contains__(self, nm):
        if nm is None:
            return False
        if nm == 'sea_lantern':
            return True
        return not nm.endswith(NONFULL_END) and not nm.startswith('potted_')


FULL = _Full()
class _Suffix:
    def __init__(self, *ends):
        self.ends = ends

    def __contains__(self, nm):
        return nm is not None and nm.endswith(self.ends) and not nm.endswith('_gate')


WALLS = _Suffix('_wall')
FENCES = _Suffix('_fence')
BARS = _Suffix('_bars', 'glass_pane')
GRAVITY = ('concrete_powder', 'gravel', 'sand')
STONE_FAMILY = {'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone', 'mossy_cobblestone'}
# 땅에 닿지 않아도 되는 것(매달리거나 붙는 것)은 뜬 블록 검사에서 따로 본다
class _Att:
    def __contains__(self, nm):
        return nm is not None and nm != 'sea_lantern' and (nm.endswith(('lantern', 'chain', 'vine', 'ladder', 'lever', 'lichen', '_carpet', 'candle',
                                                '_trapdoor', '_button', '_rod')) and nm != 'lightning_rod_base')


ATTACHED = _Att()


def name_of(state):
    return state.split('{')[0].split('[')[0]


def props_of(state):
    state = state.split('{')[0]
    if '[' not in state:
        return {}
    return dict(kv.split('=') for kv in state[state.index('[') + 1:-1].split(','))


# 표지판 글(11/21 매단 간판): 블록 상태 끝에 '{T=첫줄|둘째줄|...}' 를 붙여 두면 저장할 때 블록 엔티티 글로 씀
def sign_text(state):
    if '{T=' not in state:
        return None
    return state.split('{T=', 1)[1].rstrip('}').split('|')


def bare(state):
    return state.split('{')[0]


def sign_nbt(lines, with_id=False):
    """표지판(일반·매단) 블록 엔티티 NBT: 앞뒤 같은 글, 글자 빛남(밤에도 보임)."""
    msgs = (lines + ['', '', '', ''])[:4]
    face = lambda: (10, {'messages': (9, (8, list(msgs))), 'color': (8, 'black'), 'has_glowing_text': (1, b'')})
    d = {'front_text': face(), 'back_text': face(), 'is_waxed': (1, b'')}
    return d


def st(name, **p):
    if not p:
        return name
    return name + '[' + ','.join(f'{k}={str(v).lower() if isinstance(v, bool) else v}' for k, v in sorted(p.items())) + ']'


# 자주 쓰는 상태(26.2 실제 팔레트에서 확인한 속성 이름 그대로)
def stairs(mat, facing, half='bottom', shape='straight'):
    return st(mat + '_stairs', facing=facing, half=half, shape=shape, waterlogged=False)


def slab(mat, t='bottom'):
    return st(mat + '_slab', type=t, waterlogged=False)


def log(mat, axis='y'):
    return st(mat, axis=axis)


def ladder(facing):
    return st('ladder', facing=facing, waterlogged=False)


def lantern(hanging):
    return st('lantern', hanging=hanging, waterlogged=False)


def chain(axis='y'):
    return st('iron_chain', axis=axis, waterlogged=False)


def candle(n=1):
    return st('candle', candles=n, lit=False, waterlogged=False)


def trapdoor(mat, facing, half='top', open_=False):
    return st(mat + '_trapdoor', facing=facing, half=half, open=open_, powered=False, waterlogged=False)


def lever(face, facing):
    return st('lever', face=face, facing=facing, powered=False)


DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


class Build:
    def __init__(self, name, seed):
        self.name = name
        self.b = {}
        self.rng = random.Random(seed)

    # ---- 기본 ----
    def set(self, x, y, z, state):
        if state in (None, 'air'):
            self.b.pop((x, y, z), None)
        else:
            self.b[(x, y, z)] = state

    def get(self, x, y, z):
        return self.b.get((x, y, z))

    def n(self, x, y, z):
        s = self.b.get((x, y, z))
        return name_of(s) if s else None

    def box(self, x0, y0, z0, x1, y1, z1, state):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, state() if callable(state) else state)

    def pick(self, weights):
        """{'stone_bricks': 5, ...} 에서 하나"""
        r = self.rng.random() * sum(weights.values())
        for k, w in weights.items():
            r -= w
            if r <= 0:
                return k
        return k

    def is_full(self, x, y, z):
        return self.n(x, y, z) in FULL

    # ---- 풍화 ----
    def weather(self, moss=0.25, crack=0.12, low_bias=True):
        """돌 블록을 이끼·금 간 블록으로. 아래쪽일수록 이끼가 많다."""
        ys = [p[1] for p in self.b] or [0]
        top = max(ys)
        for p, s in list(self.b.items()):
            nm = name_of(s)
            h = max(0.0, 1 - (p[1] + 1) / max(1, top + 1)) if low_bias else 0.5
            m = moss * (0.6 + 0.8 * h)
            r = self.rng.random()
            if nm == 'stone_bricks':
                if r < m:
                    self.b[p] = 'mossy_stone_bricks'
                elif r < m + crack:
                    self.b[p] = 'cracked_stone_bricks'
            elif nm == 'cobblestone' and r < m:
                self.b[p] = 'mossy_cobblestone'
            elif nm in ('stone_brick_stairs', 'stone_brick_slab', 'stone_brick_wall') and r < m:
                self.b[p] = s.replace('stone_brick', 'mossy_stone_brick', 1)
            elif nm in ('cobblestone_stairs', 'cobblestone_slab', 'cobblestone_wall') and r < m:
                self.b[p] = s.replace('cobblestone', 'mossy_cobblestone', 1)

    def erode_tops(self, cells, chance=0.35, max_depth=2):
        """cells: 깎을 수 있는 (x,z) 열. 맨 위 블록이 돌 계열이고 위·옆에 기대는 블록이 없을 때만 지운다."""
        for (x, z) in cells:
            col = sorted([p[1] for p in self.b if p[0] == x and p[2] == z])
            d = 0
            while col and d < max_depth and self.rng.random() < chance:
                y = col.pop()
                nm = name_of(self.b[(x, y, z)])
                if nm.replace('mossy_', '').replace('cracked_', '') not in ('stone_bricks', 'cobblestone', 'stone_brick_slab', 'cobblestone_slab'):
                    break
                # 옆에서 이 블록에 기대는 것(들보·지붕·문틀)이 있으면 그대로 둔다
                lean = False
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = self.b.get((x + dx, y, z + dz))
                    if q and name_of(q) not in STONE_FAMILY and name_of(q) not in WALLS:
                        lean = True
                if lean or (x, y + 1, z) in self.b:
                    break
                self.b.pop((x, y, z), None)
                d += 1

    def shift(self, dx, dz):
        """원점(붙일 때 발 칸)을 옮긴다: 모든 블록을 (dx, dz)만큼 민다."""
        self.b = {(x + dx, y, z + dz): s for (x, y, z), s in self.b.items()}

    def vines(self, count, max_len=4, y_min=0, y_max=99):
        """바깥 벽면에 늘어진 덩굴. 칸마다 붙는 면이 단단한 블록이어야 한다."""
        cand = []
        for (x, y, z), s in self.b.items():
            if name_of(s) not in FULL or y < y_min + 1 or y > y_max:
                continue
            for d, (dx, _, dz) in DIRS.items():
                q = (x + dx, y, z + dz)
                if q not in self.b:
                    cand.append((q, OPP[d]))
        self.rng.shuffle(cand)
        placed = 0
        for (q, face) in cand:
            if placed >= count:
                break
            x, y, z = q
            L = self.rng.randint(1, max_len)
            put = 0
            for k in range(L):
                c = (x, y - k, z)
                dx, _, dz = DIRS[face]
                if c in self.b or c[1] < y_min or name_of(self.b.get((c[0] + dx, c[1], c[2] + dz), 'air')) not in FULL:
                    break
                self.b[c] = st('vine', east=face == 'east', north=face == 'north', south=face == 'south', west=face == 'west', up=False)
                put += 1
            placed += 1 if put else 0

    def moss_carpets(self, chance, y_min=-1):
        for (x, y, z), s in list(self.b.items()):
            if y >= y_min and name_of(s) in FULL and (x, y + 1, z) not in self.b and self.rng.random() < chance:
                self.b[(x, y + 1, z)] = 'moss_carpet'

    def rubble(self, count, mats, near=1, far=3):
        """구조물 바깥 땅 위(y=0)에 흩어진 돌 조각. 땅 위 블록(y 0–1)에서 near–far 칸 떨어진 빈 칸만."""
        foot = {(x, z) for (x, y, z) in self.b if 0 <= y <= 1}
        cand = []
        for (fx, fz) in foot:
            for dx in range(-far, far + 1):
                for dz in range(-far, far + 1):
                    c = (fx + dx, fz + dz)
                    if c in foot:
                        continue
                    dmin = min(max(abs(c[0] - a), abs(c[1] - b2)) for (a, b2) in foot)
                    if near <= dmin <= far:
                        cand.append(c)
        cand = sorted(set(cand))
        self.rng.shuffle(cand)
        for (x, z) in cand:
            if count <= 0:
                break
            if (x, 0, z) in self.b or ((x, -1, z) in self.b and name_of(self.b[(x, -1, z)]) not in FULL):
                continue
            self.b[(x, 0, z)] = self.rng.choice(mats)
            count -= 1

    # ---- 담장·울타리·철창 이음 ----
    def connect(self):
        def joins(fam, q):
            s = self.b.get(q)
            if not s:
                return False
            nm = name_of(s)
            if nm in FULL:
                return True
            if fam == 'wall':
                return nm in WALLS or nm.endswith('_fence_gate') or nm in BARS
            if fam == 'fence':
                return nm in FENCES or nm.endswith('_fence_gate')
            if fam == 'bars':
                return nm in BARS or nm in WALLS
            return False
        for (x, y, z), s in list(self.b.items()):
            nm = name_of(s)
            fam = 'wall' if nm in WALLS else 'fence' if nm in FENCES else 'bars' if nm in BARS else None
            if not fam:
                continue
            c = {d: joins(fam, (x + dx, y, z + dz)) for d, (dx, _, dz) in DIRS.items()}
            if fam == 'wall':
                straight = (c['north'] and c['south'] and not c['east'] and not c['west']) or \
                           (c['east'] and c['west'] and not c['north'] and not c['south'])
                above = self.b.get((x, y + 1, z))
                up = not straight or (above is not None and name_of(above) not in ('air',))
                tall = above is not None and name_of(above) in FULL
                v = {d: ('tall' if tall else 'low') if c[d] else 'none' for d in c}
                self.b[(x, y, z)] = st(nm, up=up, waterlogged=False, **v)
            else:
                self.b[(x, y, z)] = st(nm, waterlogged=False, **c)

    # ---- 검사 ----
    def floating(self):
        """땅(y<=0 칸)에서 6방향으로 이어지지 않는 블록 덩어리. 붙는 블록은 붙는 면만 본다."""
        # 사슬·등도 잇는 다리로 친다. 모서리끼리 닿는 것(계단식 지붕·원형 단)도 이어진 것으로 본다.
        solid = {p for p, s in self.b.items() if name_of(s) not in ATTACHED or name_of(s).endswith('chain')}
        seen = set()
        dq = deque(p for p in solid if p[1] <= 0)
        seen.update(dq)
        N26 = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]
        while dq:
            x, y, z = dq.popleft()
            for dx, dy, dz in N26:
                q = (x + dx, y + dy, z + dz)
                if q in solid and q not in seen:
                    seen.add(q)
                    dq.append(q)
        bad = sorted(solid - seen)
        # 붙는 블록: 받침 확인
        for p, s in self.b.items():
            nm = name_of(s)
            x, y, z = p
            pr = props_of(s)
            ok = True
            if nm.endswith('lantern'):
                ok = (x, y + 1, z) in self.b if pr.get('hanging') == 'true' else (x, y - 1, z) in self.b or y <= 0
            elif nm.endswith('chain'):
                ok = (x, y + 1, z) in self.b or (x, y - 1, z) in self.b if pr.get('axis', 'y') == 'y' else True
            elif nm.endswith('_rod') or nm.endswith('_trapdoor') or nm.endswith('_button') or nm.endswith('_carpet'):
                ok = any((x + dx, y + dy, z + dz) in self.b for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) or y <= 0
            elif nm.endswith(GRAVITY):
                ok = y <= 0 or name_of(self.b.get((x, y - 1, z), 'air')) in FULL
            elif nm == 'ladder':
                dx, _, dz = DIRS[OPP[pr['facing']]]
                ok = self.is_full(x + dx, y, z + dz)
            elif nm == 'candle':
                ok = (x, y - 1, z) in self.b or y <= 0
            elif nm == 'vine':
                face = [d for d in DIRS if pr.get(d) == 'true'][0]
                dx, _, dz = DIRS[face]
                ok = self.is_full(x + dx, y, z + dz)
            if not ok:
                bad.append(p)
        return bad

    def bounds(self):
        xs, ys, zs = zip(*self.b)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    # ---- 저장 ----
    def save_schem(self, path):
        (x0, y0, z0), (x1, y1, z1) = self.bounds()
        W, H, L = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
        pal = {'minecraft:air': 0}
        data = bytearray()
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1):
                    s = self.b.get((x, y, z))
                    key = 'minecraft:' + bare(s) if s else 'minecraft:air'
                    i = pal.setdefault(key, len(pal))
                    while True:  # varint
                        b7 = i & 0x7F
                        i >>= 7
                        data.append(b7 | (0x80 if i else 0))
                        if not i:
                            break
        I = lambda v: (3, struct.pack('>i', v))
        S = lambda v: (2, struct.pack('>h', v))
        bes = []
        for (x, y, z), s in self.b.items():
            t = s and sign_text(s)
            if t:
                e = sign_nbt(t)
                e['Pos'] = (11, struct.pack('>3i', x - x0, y - y0, z - z0))
                e['Id'] = (8, 'minecraft:' + ('hanging_sign' if 'hanging_sign' in s else 'sign'))
                bes.append(e)
        root = {
            'Version': I(2), 'DataVersion': I(DATA_VERSION),
            'Width': S(W), 'Height': S(H), 'Length': S(L),
            'Offset': (11, struct.pack('>3i', x0, y0, z0)),
            'Metadata': (10, {'WEOffsetX': I(x0), 'WEOffsetY': I(y0), 'WEOffsetZ': I(z0),
                              'Name': (8, self.name), 'Author': (8, 'BearTycoon review')}),
            'PaletteMax': I(len(pal)),
            'Palette': (10, {k: I(v) for k, v in pal.items()}),
            'BlockData': (7, bytes(data)),
            'BlockEntities': (9, (10, bes)),
        }
        raw = nbt.serialize('Schematic', root)
        with open(path, 'wb') as f:
            f.write(gzip.compress(raw))
        return W, H, L, len(pal)


# ---------------- 다시 읽기(왕복 확인) ----------------
def read_schem(path):
    name, r = nbt.parse(gzip.decompress(open(path, 'rb').read()))
    g = lambda k: struct.unpack('>' + {2: 'h', 3: 'i'}[r[k][0]], r[k][1])[0]
    W, H, L = g('Width'), g('Height'), g('Length')
    md = r['Metadata'][1]
    off = [struct.unpack('>i', md[k][1])[0] for k in ('WEOffsetX', 'WEOffsetY', 'WEOffsetZ')]
    inv = {struct.unpack('>i', tv[1])[0]: k for k, tv in r['Palette'][1].items()}
    data = r['BlockData'][1]
    out = {}
    i = p = 0
    while p < len(data):
        v = s = 0
        while True:
            b = data[p]; p += 1
            v |= (b & 0x7F) << s; s += 7
            if not b & 0x80:
                break
        x = i % W; z = (i // W) % L; y = i // (W * L)
        k = inv[v]
        if k != 'minecraft:air':
            out[(x + off[0], y + off[1], z + off[2])] = k.split(':', 1)[1]
        i += 1
    assert i == W * H * L, (i, W * H * L)
    for e in r.get('BlockEntities', (10, []))[1][1]:                # 표지판 글 되살림(왕복 확인용)
        if 'front_text' in e:
            px, py, pz = struct.unpack('>3i', e['Pos'][1])
            p = (px + off[0], py + off[1], pz + off[2])
            msgs = list(e['front_text'][1]['messages'][1][1])
            while msgs and msgs[-1] == '':
                msgs.pop()
            if p in out and any(msgs):
                out[p] = out[p] + '{T=' + '|'.join(msgs) + '}'
    return out


# ---------------- 블록 이름·속성 검사 (26.2 jar + 실제 팔레트) ----------------
def validate(states, jar, props_json):
    real = json.load(open(props_json, encoding='utf-8'))
    z = zipfile.ZipFile(jar)
    names = {os.path.basename(n)[:-5] for n in z.namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json')}
    errs = []
    for s in sorted(set(states)):
        nm, pr = name_of(s), props_of(s)
        if nm not in names:
            errs.append(f'없는 블록 {nm}')
            continue
        keys = sorted(pr)
        if nm in real:
            if keys not in real[nm]:
                errs.append(f'속성 다름 {s} (실제 {real[nm]})')
        else:
            d = json.loads(z.read(f'assets/minecraft/blockstates/{nm}.json'))
            ks = set()
            for v in d.get('variants', {}):
                ks |= {kv.split('=')[0] for kv in v.split(',') if '=' in kv}
            for part in d.get('multipart', []):
                w = part.get('when', {})
                for c in (w.get('OR') or w.get('AND') or [w]):
                    ks |= set(c)
            if not set(ks) <= set(keys) or not set(keys) - set(ks) <= {'waterlogged', 'powered', 'signal_fire'}:
                errs.append(f'속성 확인 필요 {s} (모델 {sorted(ks)})')
    return errs


# ---------------- 시안 그림 ----------------
COL = {
    'stone': (125, 125, 125), 'cobblestone': (118, 118, 118), 'mossy_cobblestone': (100, 118, 92),
    'stone_bricks': (132, 130, 128), 'mossy_stone_bricks': (104, 122, 96), 'cracked_stone_bricks': (120, 116, 112),
    'chiseled_stone_bricks': (145, 142, 138), 'andesite': (136, 136, 138), 'polished_andesite': (150, 150, 150),
    'tuff': (108, 109, 102), 'gravel': (128, 122, 118), 'spruce_planks': (114, 84, 48), 'spruce_log': (60, 42, 26),
    'stripped_spruce_log': (116, 89, 52), 'dark_oak_log': (52, 40, 24), 'spruce_fence': (100, 74, 42),
    'spruce_stairs': (110, 80, 46), 'spruce_slab': (114, 84, 48), 'spruce_trapdoor': (104, 76, 44),
    'ladder': (150, 118, 66), 'lantern': (240, 190, 90), 'iron_chain': (60, 64, 72), 'iron_bars': (150, 150, 155),
    'vine': (52, 110, 40), 'moss_carpet': (90, 120, 50), 'candle': (226, 214, 180), 'lever': (110, 100, 90),
    'spruce_leaves': (50, 82, 50),
}


KEYCOL = [
    ('oxidized', (88, 160, 140)), ('weathered', (104, 150, 120)), ('exposed', (164, 120, 92)), ('copper', (222, 136, 84)),
    ('lightning_rod', (196, 112, 80)), ('red_terracotta', (150, 66, 52)), ('terracotta', (160, 96, 70)),
    ('chiseled_tuff', (112, 116, 104)), ('tuff', (106, 110, 100)), ('deepslate', (72, 72, 78)), ('nether_brick', (60, 30, 34)),
    ('mud_brick', (140, 110, 86)), ('stone_brick', (130, 128, 126)), ('brick', (136, 58, 48)), ('red_', (170, 40, 40)), ('carpet', (220, 220, 220)), ('blackstone', (44, 38, 44)),
    ('basalt', (76, 76, 82)), ('magma', (190, 80, 30)), ('glass', (170, 205, 225)), ('deepslate', (72, 72, 78)),
    ('iron', (196, 196, 200)), ('light_gray_concrete_powder', (170, 170, 166)), ('gray_concrete_powder', (100, 102, 104)),
    ('dark_oak', (66, 44, 26)), ('hay', (200, 170, 50)), ('cauldron', (70, 70, 74)), ('anvil', (70, 70, 74)),
    ('grindstone', (140, 140, 140)), ('quartz', (230, 226, 218)), ('calcite', (222, 222, 216)), ('diorite', (200, 200, 200)),
    ('smooth_stone', (160, 160, 160)), ('polished_andesite', (150, 150, 150)), ('gravel', (128, 122, 118)),
    ('campfire', (120, 70, 30)), ('piston', (150, 130, 100)), ('observer', (90, 90, 90)), ('crafting', (140, 100, 60)),
    ('table', (120, 90, 60)), ('loom', (150, 120, 90)), ('stonecutter', (120, 120, 120)), ('pot', (150, 90, 60)),
    ('water', (60, 100, 200)), ('mud', (110, 90, 72)), ('white', (230, 230, 230)), ('sea_lantern', (200, 230, 230)),
]


def color(nm):
    for k in (nm, nm.replace('_stairs', '').replace('_slab', '').replace('_wall', '')):
        if k in COL:
            return COL[k]
        if k + 's' in COL:
            return COL[k + 's']
    for k, c in KEYCOL:
        if k in nm:
            return c
    if 'mossy' in nm:
        return (104, 122, 96)
    if 'stone' in nm or 'cobble' in nm or 'andesite' in nm:
        return (128, 126, 124)
    if 'spruce' in nm or 'oak' in nm or 'planks' in nm:
        return (114, 84, 48)
    return (200, 0, 200)


def shape(s):
    nm = name_of(s)
    pr = props_of(s)
    if nm.endswith('_slab'):
        return (0, 0.5) if pr.get('type') == 'bottom' else (0.5, 1) if pr.get('type') == 'top' else (0, 1)
    if nm in ('moss_carpet',):
        return (0, 0.1)
    if nm in ('candle', 'lever'):
        return (0, 0.35)
    if nm in ('lantern',):
        return (0.15, 0.65)
    if nm.endswith('_trapdoor'):
        return (0.8, 1) if pr.get('half') == 'top' else (0, 0.2)
    return (0, 1)


THIN = ('_fence', '_wall', '_bars', 'chain', 'lantern', 'candle', 'lever', 'vine', 'ladder', '_pane', '_rod', 'flower_pot', 'potted_')


def render(blocks, path, title='', a=14):
    """남동·북서 두 방향 등각 그림 + 위에서 본 그림을 한 장으로."""
    from PIL import Image, ImageDraw
    views = []
    for rot in (0, 2):
        bl = {}
        for (x, y, z), s in blocks.items():
            if rot == 2:
                x, z = -x, -z
            bl[(x, y, z)] = s
        views.append(bl)

    def iso(bl):
        xs, ys, zs = zip(*bl)
        X0, X1, Z0, Z1, Y0, Y1 = min(xs), max(xs), min(zs), max(zs), min(ys), max(ys)
        w = int((X1 - X0 + Z1 - Z0 + 4) * a)
        h = int(((X1 - X0 + Z1 - Z0) / 2 + (Y1 - Y0) + 4) * a)
        im = Image.new('RGB', (w, h), (236, 238, 240))
        d = ImageDraw.Draw(im)
        ox = (Z1 - Z0 + 2) * a
        oy = (Y1 - Y0 + 2) * a

        def P(x, y, z):
            return (ox + (x - X0 - (z - Z0)) * a, oy + ((x - X0) + (z - Z0)) * a / 2 - (y - Y0) * a)
        # 땅 윗면 표시(y=-1 윗면 = y0 면)
        g = [P(X0 - 1, 0, Z0 - 1), P(X1 + 2, 0, Z0 - 1), P(X1 + 2, 0, Z1 + 2), P(X0 - 1, 0, Z1 + 2)]
        d.polygon(g, fill=(196, 206, 180), outline=(170, 180, 150))
        for (x, y, z) in sorted(bl, key=lambda p: (p[0] + p[2], p[1], p[0])):
            if y < 0:
                continue  # 묻히는 기초는 그리지 않음
            s = bl[(x, y, z)]
            nm = name_of(s)
            c = color(nm)
            lo, hi = shape(s)
            inset = 0.35 if any(t in nm for t in THIN) else 0
            x0, x1, z0, z1 = x + inset, x + 1 - inset, z + inset, z + 1 - inset
            if nm == 'vine':  # 붙은 면 쪽 얇은 판
                pr = props_of(s)
                x0, x1, z0, z1 = x, x + 1, z, z + 1
                if pr.get('east') == 'true': x0 = x + 0.88
                if pr.get('west') == 'true': x1 = x + 0.12
                if pr.get('south') == 'true': z0 = z + 0.88
                if pr.get('north') == 'true': z1 = z + 0.12
            yl, yh = y + lo, y + hi
            top = [P(x0, yh, z0), P(x1, yh, z0), P(x1, yh, z1), P(x0, yh, z1)]
            east = [P(x1, yl, z0), P(x1, yh, z0), P(x1, yh, z1), P(x1, yl, z1)]
            south = [P(x0, yl, z1), P(x1, yl, z1), P(x1, yh, z1), P(x0, yh, z1)]
            sh = lambda f: tuple(int(v * f) for v in c)
            ol = sh(0.55)
            d.polygon(south, fill=sh(0.72), outline=ol)
            d.polygon(east, fill=sh(0.86), outline=ol)
            d.polygon(top, fill=sh(1.08 if max(c) < 230 else 1.0), outline=ol)
        return im

    def topview(bl, s=10):
        xs, ys, zs = zip(*bl)
        X0, X1, Z0, Z1 = min(xs), max(xs), min(zs), max(zs)
        im = Image.new('RGB', ((X1 - X0 + 3) * s, (Z1 - Z0 + 3) * s), (196, 206, 180))
        d = ImageDraw.Draw(im)
        tops = {}
        for (x, y, z), st_ in bl.items():
            if y >= 0 and ((x, z) not in tops or y > tops[(x, z)][0]):
                tops[(x, z)] = (y, st_)
        Ymax = max(v[0] for v in tops.values()) if tops else 1
        for (x, z), (y, st_) in tops.items():
            c = color(name_of(st_))
            f = 0.7 + 0.45 * y / max(1, Ymax)
            d.rectangle([(x - X0 + 1) * s, (z - Z0 + 1) * s, (x - X0 + 2) * s - 1, (z - Z0 + 2) * s - 1],
                        fill=tuple(min(255, int(v * f)) for v in c))
        # 원점(발 칸) 표시
        d.ellipse([(0 - X0 + 1) * s + 2, (0 - Z0 + 1) * s + 2, (0 - X0 + 2) * s - 3, (0 - Z0 + 2) * s - 3], outline=(220, 30, 30), width=2)
        return im

    a_ = iso(views[0])
    b_ = iso(views[1])
    t_ = topview(blocks)
    W = a_.width + b_.width + t_.width + 40
    H = max(a_.height, b_.height, t_.height) + 34
    from PIL import ImageFont
    im = Image.new('RGB', (W, H), (250, 250, 250))
    im.paste(a_, (10, 30)); im.paste(b_, (a_.width + 20, 30)); im.paste(t_, (a_.width + b_.width + 30, 30))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('malgun.ttf', 15)
    except OSError:
        f = ImageFont.load_default()
    d.text((10, 6), title + '   (왼쪽: 남동에서 / 가운데: 북서에서 / 오른쪽: 위에서, 빨간 원 = 붙일 때 발 칸, 위쪽 = 북)', fill=(30, 30, 30), font=f)
    im.save(path)
    return im.size
