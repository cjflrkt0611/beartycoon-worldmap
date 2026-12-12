r"""리전 파일(프로젝트 안 복사본)에 칸 목록을 씀: put(리전파일, [{x,y,z,전,후}]) — 던전반복/넣기2.py 의 쓰기 부분을 함수로. 작업장 밖이면 거부."""
import sys, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L


def parse_state(s):
    s = s.strip()
    if '[' in s: nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)


def put(f, cells):
    f = Path(f).resolve(); assert (WS / 'Editing/16-0/던전3').resolve() in f.parents, '던전3 폴더 안 복사본에만'
    raw = f.read_bytes(); patches = {}; res = dict(씀=0, 같음=0, 건너뜀=0, 청크=0, 예=[]); ch = collections.defaultdict(list)
    for x in cells: ch[((x['z'] & 511) >> 4) * 32 + ((x['x'] & 511) >> 4)].append(x)
    for i, cl in ch.items():
        name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root); new = v.copy(); d_ = np.zeros(v.shape, bool)
        for x in cl:
            yy, zz, xx = x['y'] + 64, x['z'] & 15, x['x'] & 15; cur = v[yy, zz, xx]; tgt = parse_state(x['후'])
            if cur == tgt: res['같음'] += 1; continue
            if cur != parse_state(x['전']):
                res['건너뜀'] += 1
                if len(res['예']) < 5: res['예'].append((x['x'], x['y'], x['z'], x['전'], str(io.REG.keys[cur])))
                continue
            new[yy, zz, xx] = tgt; d_[yy, zz, xx] = True
        if not d_.any(): continue
        res['씀'] += int(d_.sum()); res['청크'] += 1
        for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
            if t in root:
                et, arr = root[t][1]; root[t] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        io.store_volume(root, new, v)
        air = L.lut(lambda i_, n: n in ('air', 'cave_air', 'void_air')); na = ~air[new]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00'); patches[i] = io.serialize(name, root)
    if patches: io.write_region(f, raw, patches)
    return res
