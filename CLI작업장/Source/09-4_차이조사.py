"""09-4 로비마을: 건축배치 세계(지금)와 작업장 세계(설치 전 지형)를 로비 리전 r.5–7 × r.5–7 에서 청크·섹션 단위로 비교해
바뀐 칸(x, y, z, 옛 블록, 새 블록)을 Editing/09-4/차이.npz 로 남긴다. 같은 섹션은 바이트 비교로 건너뛴다.
실행: python -I Source/09-4_차이조사.py"""
import sys, os, time, struct, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
if os.environ.get('BT_AR'): AR = Path(os.environ['BT_AR'])
OR = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
OUT = WS/'Editing/09-4'; OUT.mkdir(parents=True, exist_ok=True)
REGS = [(rx, rz) for rx in (5, 6, 7) for rz in (5, 6, 7)]
t0 = time.time()
xs, ys, zs, a, b = [], [], [], [], []
def secs(root):
    d = {}
    for s in root['sections'][1][1]:
        y = struct.unpack('>b', s['Y'][1])[0]
        if 'block_states' in s: d[y] = s['block_states'][1]
    return d
def vol(bs):
    return io.unpack_states(bs).reshape(16, 16, 16)
for rx, rz in REGS:
    rc, ro = (AR/f'r.{rx}.{rz}.mca').read_bytes(), (OR/f'r.{rx}.{rz}.mca').read_bytes()
    n = 0
    for i in range(1024):
        pc, po = io.payload(rc, i), io.payload(ro, i)
        if pc == po: continue
        if pc is None or po is None: print('청크 한쪽 없음', rx, rz, i); continue
        sc, so = secs(io.parse(pc)[1]), secs(io.parse(po)[1])
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        for y in sorted(set(sc) | set(so)):
            if io.serialize('', sc.get(y, {})) == io.serialize('', so.get(y, {})): continue
            vc = vol(sc[y]) if y in sc else np.full((16, 16, 16), io.AIR)
            vo = vol(so[y]) if y in so else np.full((16, 16, 16), io.AIR)
            m = vc != vo
            if not m.any(): continue
            yy, zz, xx = np.nonzero(m)
            xs.append(xx+X); zs.append(zz+Z); ys.append(yy+y*16); a.append(vo[m]); b.append(vc[m]); n += int(m.sum())
    print(f'[{time.time()-t0:5.0f}s] r.{rx}.{rz} 바뀐 칸 {n}', flush=True)
cat = lambda l: np.concatenate(l) if l else np.zeros(0, np.int32)
np.savez_compressed(OUT/'차이.npz', x=cat(xs).astype(np.int16), y=cat(ys).astype(np.int16), z=cat(zs).astype(np.int16), old=cat(a).astype(np.int32), new=cat(b).astype(np.int32))
json.dump(io.REG.keys, open(OUT/'차이_keys.json', 'w', encoding='utf8'))
print('끝', len(cat(xs)))
