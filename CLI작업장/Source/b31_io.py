"""03-1B 입출력: 타입 보존 NBT 코덱 + 리전(.mca) 읽기·쓰기 + 블록 상태 팔레트(전역 번호).
외부 모듈(W01/W02 base·common) 없이 numpy·zlib만 쓴다. 바꾸지 않은 청크는 바이트 그대로 옮긴다.
"""
import struct, zlib, json, hashlib
import numpy as np

# ---------------- NBT (타입 보존) ----------------
# 값 표현: (tag, value). compound → dict(name → (tag, value)), list → (elemtag, [value...]),
# 배열(7/11/12) → bytes(빅엔디언 원본), 문자열 → str
def _rd(b, p, t):
    if t == 1: return b[p:p+1], p+1
    if t == 2: return b[p:p+2], p+2
    if t == 3: return b[p:p+4], p+4
    if t == 4: return b[p:p+8], p+8
    if t == 5: return b[p:p+4], p+4
    if t == 6: return b[p:p+8], p+8
    if t == 7:
        n = struct.unpack_from('>i', b, p)[0]; return bytes(b[p+4:p+4+n]), p+4+n
    if t == 8:
        n = struct.unpack_from('>H', b, p)[0]; return bytes(b[p+2:p+2+n]).decode('utf-8', 'surrogatepass'), p+2+n
    if t == 9:
        et = b[p]; n = struct.unpack_from('>i', b, p+1)[0]; p += 5; out = []
        for _ in range(n):
            v, p = _rd(b, p, et); out.append(v)
        return (et, out), p
    if t == 10:
        d = {}
        while True:
            tt = b[p]; p += 1
            if tt == 0: return d, p
            n = struct.unpack_from('>H', b, p)[0]; k = bytes(b[p+2:p+2+n]).decode('utf-8', 'surrogatepass'); p += 2+n
            v, p = _rd(b, p, tt); d[k] = (tt, v)
    if t == 11:
        n = struct.unpack_from('>i', b, p)[0]; return bytes(b[p+4:p+4+4*n]), p+4+4*n
    if t == 12:
        n = struct.unpack_from('>i', b, p)[0]; return bytes(b[p+4:p+4+8*n]), p+4+8*n
    raise ValueError(('tag', t))

def _wr(out, t, v):
    if t in (1, 2, 3, 4, 5, 6): out.append(v)
    elif t == 7: out.append(struct.pack('>i', len(v))); out.append(v)
    elif t == 8:
        e = v.encode('utf-8', 'surrogatepass'); out.append(struct.pack('>H', len(e))); out.append(e)
    elif t == 9:
        et, items = v; out.append(struct.pack('>bi', et if items else (et or 0), len(items)))
        for it in items: _wr(out, et, it)
    elif t == 10:
        for k, (tt, vv) in v.items():
            e = k.encode('utf-8', 'surrogatepass'); out.append(struct.pack('>bH', tt, len(e))); out.append(e); _wr(out, tt, vv)
        out.append(b'\x00')
    elif t == 11: out.append(struct.pack('>i', len(v)//4)); out.append(v)
    elif t == 12: out.append(struct.pack('>i', len(v)//8)); out.append(v)
    else: raise ValueError(('tag', t))

def parse(b):
    assert b[0] == 10
    n = struct.unpack_from('>H', b, 1)[0]
    name = bytes(b[3:3+n]).decode('utf-8')
    v, p = _rd(b, 3+n, 10)
    return name, v

def serialize(name, root):
    out = [b'\x0a']; e = name.encode('utf-8'); out.append(struct.pack('>H', len(e))); out.append(e)
    _wr(out, 10, root)
    return b''.join(out)

def I(v, t): return v[1] if False else struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}[t], v)[0]
def gint(c, k):
    t, v = c[k]; return struct.unpack('>'+{1: 'b', 2: 'h', 3: 'i', 4: 'q'}[t], v)[0]

# ---------------- 리전 ----------------
def payload(raw, i):
    loc = int.from_bytes(raw[i*4:i*4+4], 'big')
    if not loc: return None
    pos = (loc >> 8)*4096
    size = int.from_bytes(raw[pos:pos+4], 'big'); comp = raw[pos+4]
    data = raw[pos+5:pos+4+size]
    if comp == 2: return zlib.decompress(data)
    if comp == 1:
        import gzip; return gzip.decompress(data)
    if comp == 3: return bytes(data)
    raise ValueError(('압축', comp))

def build_region(raw, patches):
    """write_region 과 같은 바이트를 메모리에서만 만든다(해시 대조용)."""
    data = bytearray(raw[:8192])
    for i in range(1024):
        oldloc = int.from_bytes(raw[i*4:i*4+4], 'big')
        if not oldloc: continue
        if i in patches:
            comp = zlib.compress(patches[i], 6)
            rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
        else:
            start = (oldloc >> 8)*4096; rec = raw[start:start+(oldloc & 255)*4096]; rec += bytes(-len(rec) % 4096)
        data[i*4:i*4+4] = struct.pack('>I', (len(data)//4096 << 8)+len(rec)//4096); data.extend(rec)
    return bytes(data)

def write_region(path, raw, patches):
    """patches: {i: 새 NBT 바이트}. 나머지 청크는 원본 레코드를 그대로 옮긴다. 임시 파일로 쓰고 다시 읽어 확인한 뒤 바꾼다."""
    data = bytearray(raw[:8192])
    for i in range(1024):
        oldloc = int.from_bytes(raw[i*4:i*4+4], 'big')
        if not oldloc: continue
        if i in patches:
            comp = zlib.compress(patches[i], 6)
            rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
        else:
            start = (oldloc >> 8)*4096; rec = raw[start:start+(oldloc & 255)*4096]; rec += bytes(-len(rec) % 4096)
        assert len(rec)//4096 < 256
        data[i*4:i*4+4] = struct.pack('>I', (len(data)//4096 << 8)+len(rec)//4096); data.extend(rec)
    tmp = path.with_suffix('.b31tmp'); tmp.write_bytes(bytes(data)); check = tmp.read_bytes()
    for i in range(1024):
        if i in patches: assert payload(check, i) == patches[i], ('검증 실패', path.name, i)
        else: assert payload(check, i) == payload(raw, i), ('원본 청크 불일치', path.name, i)
    tmp.replace(path)

# ---------------- 블록 상태(전역 번호) ----------------
class Reg:
    def __init__(self):
        self.keys = []; self.idx = {}; self.names = []; self.props = []
    def key_of(self, name, props):
        return name if not props else name+'['+','.join(f'{k}={v}' for k, v in sorted(props.items()))+']'
    def get(self, name, **props):
        if ':' not in name: name = 'minecraft:'+name
        props = {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in props.items()}
        k = self.key_of(name, props)
        i = self.idx.get(k)
        if i is None:
            i = len(self.keys); self.idx[k] = i; self.keys.append(k); self.names.append(name.split(':')[-1]); self.props.append(props)
        return i
    def from_nbt(self, entry):
        name = entry['Name'][1]
        props = {k: v[1] for k, v in entry['Properties'][1].items()} if 'Properties' in entry else {}
        if ':' not in name: name = 'minecraft:'+name
        return self.get(name, **props)
    def to_nbt(self, i):
        name = self.keys[i].split('[')[0]
        d = {'Name': (8, name)}
        if self.props[i]:
            d['Properties'] = (10, {k: (8, v) for k, v in sorted(self.props[i].items())})
        return d
REG = Reg()
AIR = REG.get('air')

def unpack_states(bs):
    pal = [REG.from_nbt(e) for e in bs['palette'][1][1]]
    if len(pal) == 1 or 'data' not in bs:
        return np.full(4096, pal[0], np.int32)
    bits = max(4, int(np.ceil(np.log2(len(pal)))))
    per = 64//bits
    words = np.frombuffer(bs['data'][1], '>u8').astype(np.uint64)
    idx = np.arange(4096)
    vals = (words[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)
    return np.array(pal, np.int32)[vals.astype(np.int64)]

def pack_states(arr):
    """arr: (4096,) 전역 번호 → block_states compound"""
    uniq, inv = np.unique(arr, return_inverse=True)
    pal = (9, [REG.to_nbt(int(u)) for u in uniq])
    if len(uniq) == 1:
        return {'palette': (9, (10, pal[1]))}
    bits = max(4, int(np.ceil(np.log2(len(uniq)))))
    per = 64//bits; n = -(-4096//per)
    v = np.zeros(n*per, np.uint64); v[:4096] = inv.astype(np.uint64)
    v = v.reshape(n, per) << (np.arange(per, dtype=np.uint64)*np.uint64(bits))[None, :]
    words = np.bitwise_or.reduce(v, axis=1)
    return {'palette': (9, (10, pal[1])), 'data': (12, words.astype('>u8').tobytes())}

def chunk_volume(root):
    """(384,16,16) 전역 번호 [y+64, z, x]. 섹션 없음 = 공기."""
    v = np.full((384, 16, 16), AIR, np.int32)
    for s in root['sections'][1][1]:
        y = struct.unpack('>b', s['Y'][1])[0]
        n = y+4
        if not 0 <= n < 24 or 'block_states' not in s: continue
        v[n*16:n*16+16] = unpack_states(s['block_states'][1]).reshape(16, 16, 16)
    return v

def store_volume(root, v, old):
    """바뀐 섹션만 block_states 를 다시 쓴다. 반환: 바뀐 섹션 수"""
    changed = 0
    for s in root['sections'][1][1]:
        y = struct.unpack('>b', s['Y'][1])[0]; n = y+4
        if not 0 <= n < 24: continue
        sl = slice(n*16, n*16+16)
        if (v[sl] != old[sl]).any():
            s['block_states'] = (10, pack_states(v[sl].reshape(4096))); changed += 1
    # 섹션이 아예 없는 높이에 블록이 생기면 실패로 본다(여기 월드는 -4..19 섹션이 모두 있다)
    have = {struct.unpack('>b', s['Y'][1])[0]+4 for s in root['sections'][1][1]}
    for n in range(24):
        if n not in have and (v[n*16:n*16+16] != AIR).any():
            raise ValueError(('섹션 없음', n-4))
    return changed

# ---------------- 바이옴(섹션마다 4×4×4 = 64칸 팔레트) ----------------
class BReg:
    def __init__(self): self.names = []; self.idx = {}
    def get(self, n):
        if ':' not in n: n = 'minecraft:'+n
        i = self.idx.get(n)
        if i is None: i = len(self.names); self.idx[n] = i; self.names.append(n)
        return i
BIO = BReg()

def unpack_biomes(bc):
    """biomes compound → (64,) 전역 바이옴 번호. 순서: (y<<4)|(z<<2)|x (4칸 단위)."""
    pal = [BIO.get(s) for s in bc['palette'][1][1]]
    if len(pal) == 1 or 'data' not in bc: return np.full(64, pal[0], np.int32)
    bits = max(1, int(np.ceil(np.log2(len(pal))))); per = 64//bits
    words = np.frombuffer(bc['data'][1], '>u8').astype(np.uint64); idx = np.arange(64)
    vals = (words[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)
    return np.array(pal, np.int32)[vals.astype(np.int64)]

def pack_biomes(arr, order=None):
    """(64,) 전역 바이옴 번호 → biomes compound. order: 팔레트 순서(전역 번호 목록, 없으면 처음 나온 순)."""
    if order is None:
        order = list(dict.fromkeys(int(v) for v in arr))
    pos = {b: i for i, b in enumerate(order)}
    pal = (9, (8, [BIO.names[b] for b in order]))
    if len(order) == 1: return {'palette': pal}
    bits = max(1, int(np.ceil(np.log2(len(order))))); per = 64//bits; n = -(-64//per)
    inv = np.array([pos[int(v)] for v in arr], np.uint64)
    v = np.zeros(n*per, np.uint64); v[:64] = inv
    v = v.reshape(n, per) << (np.arange(per, dtype=np.uint64)*np.uint64(bits))[None, :]
    return {'palette': pal, 'data': (12, np.bitwise_or.reduce(v, axis=1).astype('>u8').tobytes())}

def chunk_biomes(root):
    """(24, 64) 전역 바이옴 번호 [섹션 0=Y-64, 칸]. 바이옴 없는 섹션은 -1."""
    out = np.full((24, 64), -1, np.int32)
    for s in root['sections'][1][1]:
        n = struct.unpack('>b', s['Y'][1])[0]+4
        if 0 <= n < 24 and 'biomes' in s: out[n] = unpack_biomes(s['biomes'][1])
    return out

def store_biomes(root, b, old):
    """바뀐 섹션만 biomes 를 다시 쓴다(원래 팔레트 순서를 앞에 두고 새 바이옴을 뒤에). 반환: 바뀐 섹션 수"""
    changed = 0
    for s in root['sections'][1][1]:
        n = struct.unpack('>b', s['Y'][1])[0]+4
        if not 0 <= n < 24 or 'biomes' not in s or (b[n] == old[n]).all(): continue
        orig = [BIO.get(x) for x in s['biomes'][1]['palette'][1][1]]
        used = set(int(v) for v in b[n])
        order = [o for o in orig if o in used]+[u for u in dict.fromkeys(int(v) for v in b[n]) if u not in orig]
        s['biomes'] = (10, pack_biomes(b[n], order)); changed += 1
    return changed

def pack_heightmap(h, bits=9):
    per = 64//bits; n = -(-256//per)
    v = np.zeros(n*per, np.uint64); v[:256] = h.reshape(256).astype(np.uint64)
    v = v.reshape(n, per) << (np.arange(per, dtype=np.uint64)*np.uint64(bits))[None, :]
    return np.bitwise_or.reduce(v, axis=1).astype('>u8').tobytes()

def digest(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
