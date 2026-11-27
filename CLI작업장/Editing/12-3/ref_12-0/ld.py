"""12-0 설계도 전수 검사: 공통 읽기(읽기만). 설계도 → {(x,y,z): 'name[props]'} (원점 = 붙일 때 발 칸, y=0 = 땅 높이)."""
import gzip, os, struct, sys, json
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
T = os.path.join(ROOT, 'review', 'claude', '07-2_마을건축')
S = os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물')
for p in (T, S, os.path.join(ROOT, 'CLI작업장', 'Source')):
    if p not in sys.path:
        sys.path.insert(0, p)
import b31_io as nbt  # noqa: E402

SCH = os.path.join(os.environ['APPDATA'], '.minecraft', 'shader-instance-26.2', 'config', 'worldedit', 'schematics')
ED = os.path.join(ROOT, 'CLI작업장', 'Editing')
OUT = os.path.dirname(os.path.abspath(__file__))


def file_list():
    out = {}
    for dp, _, fs in os.walk(SCH):
        for f in fs:
            if f.endswith('.schem'):
                out[f[:-6]] = os.path.join(dp, f)
    for sub in ('10-1', '10-2'):
        d = os.path.join(ED, sub, 'schem')
        for f in sorted(os.listdir(d)):
            if f.endswith('.schem') and f[:-6] not in out:
                out[f[:-6]] = os.path.join(d, f)
    return dict(sorted(out.items()))


def _num(t):
    tag, v = t
    if tag == 1: return struct.unpack('>b', v)[0] if isinstance(v, (bytes, bytearray)) else v
    if tag == 2: return struct.unpack('>h', v)[0] if isinstance(v, (bytes, bytearray)) else v
    if tag == 3: return struct.unpack('>i', v)[0] if isinstance(v, (bytes, bytearray)) else v
    return v


def load(path):
    name, r = nbt.parse(gzip.decompress(open(path, 'rb').read()))
    info = {'형식': 'v2'}
    if 'Schematic' in r and 'Width' not in r:                 # Sponge v3
        r = r['Schematic'][1]; info['형식'] = 'v3'
    W, H, L = _num(r['Width']), _num(r['Height']), _num(r['Length'])
    if 'Blocks' in r:                                          # v3
        blk = r['Blocks'][1]; pal_t = blk['Palette'][1]; data = blk['Data'][1]
        bes = blk.get('BlockEntities', (9, (10, [])))[1][1]
    else:
        pal_t = r['Palette'][1]; data = r['BlockData'][1]
        bes = r.get('BlockEntities', (9, (10, [])))[1][1] if 'BlockEntities' in r else []
    if 'Offset' in r:
        off = list(struct.unpack('>3i', r['Offset'][1]))
        info['원점'] = 'Offset'
    else:
        off = [0, 0, 0]; info['원점'] = '없음'
    md = r.get('Metadata', (10, {}))[1]
    if all(k in md for k in ('WEOffsetX', 'WEOffsetY', 'WEOffsetZ')):
        we = [_num(md[k]) for k in ('WEOffsetX', 'WEOffsetY', 'WEOffsetZ')]
        info['WEOffset'] = we
        if info['원점'] == '없음' or off == [0, 0, 0]:
            off = we; info['원점'] = 'WEOffset'
    info['Offset'] = off
    info['이름'] = md.get('Name', (8, ''))[1] if 'Name' in md else ''
    inv = {_num(tv): k for k, tv in pal_t.items()}
    out = {}
    i = p = 0
    n = len(data)
    while p < n:
        v = s = 0
        while True:
            b = data[p]; p += 1
            v |= (b & 0x7F) << s; s += 7
            if not b & 0x80:
                break
        k = inv[v]
        if not k.endswith((':air', ':cave_air', ':void_air', ':structure_void')):
            x = i % W; z = (i // W) % L; y = i // (W * L)
            out[(x + off[0], y + off[1], z + off[2])] = k.split(':', 1)[1] if ':' in k else k
        i += 1
    info['크기'] = [W, H, L]
    info['칸맞음'] = (i == W * H * L)
    info['블록엔티티'] = len(bes)
    return out, info
