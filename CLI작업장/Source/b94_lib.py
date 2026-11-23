"""09-4 공용: 건축배치 세계 상자 읽기·쓰기(b31_io 위). 상자 = 세계 좌표 x0..x1, z0..z1 (청크 정렬로 넓혀 읽음), y 전체.
read_box(x0, z0, x1, z1) → (V[y+64, z, x], (X0, Z0)),  write_box(V, V0, origin) → 바뀐 청크만 다시 씀(빛·높이지도는 게임이 다시 계산)."""
import os, sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
AR = AW/'dimensions/minecraft/overworld/region'
if os.environ.get('BT_AR'): AR = Path(os.environ['BT_AR'])
def read_box(x0, z0, x1, z1, base=None):
    base = Path(base) if base else AR
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            f = base/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
def lut(f): return np.array([bool(f(i, n)) for i, n in enumerate(io.REG.names)])
def write_box(V, V0, origin, base=None, log=print):
    base = Path(base) if base else AR
    X0, Z0 = origin; SZ, SX = V.shape[1], V.shape[2]
    D = V != V0
    air = lut(lambda i, n: n in ('air', 'cave_air', 'void_air'))
    regs = sorted({(X//512, Z//512) for X in range(X0, X0+SX, 16) for Z in range(Z0, Z0+SZ, 16)})
    nchunk = 0
    for rx, rz in regs:
        f = base/f'r.{rx}.{rz}.mca'; raw = f.read_bytes(); patches = {}
        for i in range(1024):
            cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
            if not (X0 <= X < X0+SX and Z0 <= Z < Z0+SZ): continue
            sl = (slice(None), slice(Z-Z0, Z-Z0+16), slice(X-X0, X-X0+16))
            d_ = D[sl]
            if not d_.any(): continue
            name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root)
            assert (v == V0[sl]).all(), ('읽은 뒤 세계가 바뀜', X, Z)
            new = V[sl].astype(np.int32)
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
            if 'block_entities' in root:
                et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
            io.store_volume(root, new, v)
            na = ~air[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
            hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
            for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
            for s in root['sections'][1][1]:
                for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
            root['isLightOn'] = (1, b'\x00')
            patches[i] = io.serialize(name, root)
        if patches: io.write_region(f, raw, patches); log('씀', f.name, '청크', len(patches)); nchunk += len(patches)
    return nchunk
def name_at(V, origin, x, y, z):
    return io.REG.keys[V[y+64, z-origin[1], x-origin[0]]]
