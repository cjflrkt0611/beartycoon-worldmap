"""12-7 공통: 경로, 설계도 원본 그대로 읽고 '해당 칸만' 고쳐 쓰기(나머지 NBT 는 손대지 않음), light 구멍 보정."""
import gzip, os, struct, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.join(os.path.dirname(HERE), '12-3')
for p in (P3, os.path.join(P3, 'ref_12-0')):
    if p not in sys.path:
        sys.path.insert(0, p)
from common import ROOT, SCH, ED, OUT, FONT, schemlib  # noqa
import b31_io as nbt  # noqa
OUT7 = os.path.join(HERE, 'schem')
JAR = os.path.join(os.environ['APPDATA'], '.minecraft', 'versions', '26.2', '26.2.jar')


def src_path(key):
    for d in (SCH, os.path.join(ED, '10-1', 'schem'), os.path.join(ED, '10-2', 'schem')):
        p = os.path.join(d, key + '.schem')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(key)


def jar_blocks():
    z = zipfile.ZipFile(JAR)
    return {os.path.basename(n)[:-5] for n in z.namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json')}


class Schem:
    """Sponge v2 설계도(이 프로젝트 schemlib.save_schem 꼴)를 NBT 그대로 들고 칸만 바꾼다."""

    def __init__(self, path):
        self.path = path
        self.rootname, self.r = nbt.parse(gzip.decompress(open(path, 'rb').read()))
        r = self.r
        g = lambda k: struct.unpack('>' + {2: 'h', 3: 'i'}[r[k][0]], r[k][1])[0]
        self.W, self.H, self.L = g('Width'), g('Height'), g('Length')
        md = r['Metadata'][1]
        self.off = [struct.unpack('>i', md[k][1])[0] for k in ('WEOffsetX', 'WEOffsetY', 'WEOffsetZ')]
        self.offset_tag = list(struct.unpack('>3i', r['Offset'][1])) if 'Offset' in r else None
        self.name = md['Name'][1] if 'Name' in md else ''
        self.pal = {k: struct.unpack('>i', tv[1])[0] for k, tv in r['Palette'][1].items()}
        data = r['BlockData'][1]
        ids = []
        p = 0
        while p < len(data):
            v = s = 0
            while True:
                b = data[p]; p += 1
                v |= (b & 0x7F) << s; s += 7
                if not b & 0x80:
                    break
            ids.append(v)
        assert len(ids) == self.W * self.H * self.L
        self.ids = ids
        self.nbe = len(r['BlockEntities'][1][1]) if 'BlockEntities' in r else 0

    def idx(self, x, y, z):
        x -= self.off[0]; y -= self.off[1]; z -= self.off[2]
        if not (0 <= x < self.W and 0 <= y < self.H and 0 <= z < self.L):
            raise IndexError((x, y, z))
        return x + z * self.W + y * self.W * self.L

    def get(self, x, y, z):
        inv = getattr(self, '_inv', None)
        if inv is None or len(inv) != len(self.pal):
            inv = self._inv = {v: k for k, v in self.pal.items()}
        k = inv[self.ids[self.idx(x, y, z)]]
        return None if k == 'minecraft:air' else k.split(':', 1)[1]

    def set(self, x, y, z, state):
        key = 'minecraft:' + (state or 'air')
        if key not in self.pal:
            self.pal[key] = max(self.pal.values()) + 1
        self.ids[self.idx(x, y, z)] = self.pal[key]

    def rename(self, old, new):
        """팔레트 이름만 바꿈(속성은 그대로). 반환: 바뀐 팔레트 항목 수."""
        n = 0
        for k in list(self.pal):
            base = k.split('[')[0]
            if base == 'minecraft:' + old:
                nk = 'minecraft:' + new + k[len(base):]
                if nk in self.pal:                                            # 올바른 이름이 이미 팔레트에 있으면 그 번호로 합침
                    a, c = self.pal.pop(k), self.pal[nk]
                    self.ids = [c if v == a else v for v in self.ids]
                else:
                    self.pal[nk] = self.pal.pop(k)
                n += 1
        self._inv = None
        return n

    def blocks(self):
        inv = {v: k for k, v in self.pal.items()}
        out = {}
        W, L = self.W, self.L
        for i, v in enumerate(self.ids):
            k = inv[v]
            if k != 'minecraft:air':
                out[(i % W + self.off[0], i // (W * L) + self.off[1], (i // W) % L + self.off[2])] = k.split(':', 1)[1]
        return out

    def save(self, path):
        order = sorted(self.pal.items(), key=lambda kv: kv[1])                # 번호를 0부터 빈틈없이 다시 매김
        remap = {v: i for i, (k, v) in enumerate(order)}
        if any(a != c for a, c in remap.items()):
            self.pal = {k: remap[v] for k, v in order}
            self.ids = [remap[v] for v in self.ids]
        self._inv = None
        data = bytearray()
        for i in self.ids:
            while True:
                b7 = i & 0x7F
                i >>= 7
                data.append(b7 | (0x80 if i else 0))
                if not i:
                    break
        I = lambda v: (3, struct.pack('>i', v))
        self.r['Palette'] = (10, {k: I(v) for k, v in self.pal.items()})
        self.r['PaletteMax'] = I(max(self.pal.values()) + 1)
        self.r['BlockData'] = (7, bytes(data))
        with open(path, 'wb') as f:
            f.write(gzip.compress(nbt.serialize(self.rootname, self.r)))


def diff(A, B):
    """칸 단위 비교: 바뀐 칸 [(칸, 전, 후)]."""
    out = []
    for p in set(A) | set(B):
        if A.get(p) != B.get(p):
            out.append((p, A.get(p), B.get(p)))
    return sorted(out)


def fix_light():
    """entrycheck.passable 의 'light' 낱말 구멍 보정판을 검사 모듈들에 끼운다(원본 파일은 안 고침). 반환: 원래 함수."""
    import entrycheck as E
    orig = E.passable
    PASS2 = tuple(t for t in E.PASS if t != 'light')

    def passable(s):
        if s is None:
            return True
        n = E.nm(s)
        if n.endswith('_door'):
            return True
        if n.endswith('_trapdoor') and 'open=true' in s:
            return True
        if n == 'light':
            return True
        return any(t in s for t in PASS2)
    for m in list(sys.modules.values()):
        if m is not None and getattr(m, 'passable', None) is orig:
            m.passable = passable
    return orig, passable
