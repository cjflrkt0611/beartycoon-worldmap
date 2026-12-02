"""배포용 level.dat 에서 개인 정보 키를 뺀다(정본은 건드리지 않고 사본 파일만).
python -I -X utf8 레벨개인정보빼기.py <level.dat 사본> [키 ...]   (기본 키: singleplayer_uuid, Player)
gzip NBT 를 읽어 Data 안의 해당 키를 지우고 다시 쓴다. 지운 키를 출력.
"""
import gzip, struct, sys

p = sys.argv[1]
KEYS = set(sys.argv[2:]) or {'singleplayer_uuid', 'Player'}
raw = gzip.decompress(open(p, 'rb').read())
pos = 0


def rd(n):
    global pos
    b = raw[pos:pos + n]; pos += n; return b


def rstr():
    n = struct.unpack('>H', rd(2))[0]; return rd(n).decode('utf-8', 'surrogatepass')


def payload(t):
    if t == 1: return rd(1)
    if t == 2: return rd(2)
    if t == 3: return rd(4)
    if t == 4: return rd(8)
    if t == 5: return rd(4)
    if t == 6: return rd(8)
    if t == 7: n = struct.unpack('>i', rd(4))[0]; return (n, rd(n))
    if t == 8: return rstr()
    if t == 9:
        et = rd(1)[0]; n = struct.unpack('>i', rd(4))[0]; return (et, [payload(et) for _ in range(n)])
    if t == 10:
        items = []
        while True:
            tt = rd(1)[0]
            if tt == 0: return items
            items.append((tt, rstr(), payload(tt)))
    if t == 11: n = struct.unpack('>i', rd(4))[0]; return (n, rd(4 * n))
    if t == 12: n = struct.unpack('>i', rd(4))[0]; return (n, rd(8 * n))
    raise ValueError(t)


def wstr(s):
    b = s.encode('utf-8', 'surrogatepass'); return struct.pack('>H', len(b)) + b


def wpay(t, v):
    if t in (1, 2, 3, 4, 5, 6): return v
    if t == 7 or t == 11 or t == 12: return struct.pack('>i', v[0]) + v[1]
    if t == 8: return wstr(v)
    if t == 9: return bytes([v[0]]) + struct.pack('>i', len(v[1])) + b''.join(wpay(v[0], x) for x in v[1])
    if t == 10: return b''.join(bytes([tt]) + wstr(k) + wpay(tt, x) for tt, k, x in v) + b'\x00'
    raise ValueError(t)


rt = rd(1)[0]; rname = rstr(); root = payload(rt)
removed = []
for tt, k, v in root:
    if k == 'Data':
        keep = [(a, b, c) for a, b, c in v if b not in KEYS]
        removed = [b for a, b, c in v if b in KEYS]
        v[:] = keep
out = bytes([rt]) + wstr(rname) + wpay(rt, root)
open(p, 'wb').write(gzip.compress(out))
print('지운 키', removed)
