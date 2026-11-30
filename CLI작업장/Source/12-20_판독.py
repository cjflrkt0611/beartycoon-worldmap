# -*- coding: utf-8 -*-
"""12-20 유성의 폭포 점검: 정본(20261130_1502)을 읽기만 해서 두 동굴 상자의 블록·저장된 블록빛·하늘빛을 3차원으로 뽑는다.
세계에는 쓰지 않는다. 결과: CLI작업장\\Editing\\12-20\\판독_C1.npz, 판독_C2.npz
사용: python -I -X utf8 12-20_판독.py [C1|C2|all]"""
import sys, struct
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
REGION = ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261130_1502'/'dimensions'/'minecraft'/'overworld'/'region'
ED = ROOT/'CLI작업장'/'Editing'/'12-20'; ED.mkdir(parents=True, exist_ok=True)
BOX = {'C1': (4270, 1860, 4500, 2040, 60, 256), 'C2': (5300, 2070, 5610, 2300, 60, 256)}

def nib(b):
    a = np.frombuffer(b, np.uint8)
    out = np.empty(4096, np.uint8); out[0::2] = a & 15; out[1::2] = a >> 4
    return out.reshape(16, 16, 16)

def read(name):
    x0, z0, x1, z1, y0, y1 = BOX[name]
    V = np.zeros((y1-y0, z1-z0, x1-x0), np.int32)
    BL = np.zeros(V.shape, np.uint8); SL = np.zeros(V.shape, np.uint8)
    lighton = []
    for rz in range(z0//512, (z1-1)//512+1):
        for rx in range(x0//512, (x1-1)//512+1):
            raw = (REGION/f'r.{rx}.{rz}.mca').read_bytes()
            for i in range(1024):
                cx = rx*32+(i % 32); cz = rz*32+(i//32)
                if cx*16+16 <= x0 or cx*16 >= x1 or cz*16+16 <= z0 or cz*16 >= z1: continue
                d = io.payload(raw, i)
                if d is None: continue
                _, root = io.parse(d)
                v = io.chunk_volume(root)
                bl = np.zeros((384, 16, 16), np.uint8); sl = np.full((384, 16, 16), 0, np.uint8)
                for s in root['sections'][1][1]:
                    n = struct.unpack('>b', s['Y'][1])[0]+4
                    if not 0 <= n < 24: continue
                    if 'BlockLight' in s: bl[n*16:n*16+16] = nib(s['BlockLight'][1])
                    if 'SkyLight' in s: sl[n*16:n*16+16] = nib(s['SkyLight'][1])
                    else: sl[n*16:n*16+16] = 15 if n > 20 else 0
                lighton.append(int(struct.unpack('>b', root['isLightOn'][1])[0]) if 'isLightOn' in root else -1)
                bx0, bz0 = max(x0, cx*16), max(z0, cz*16); bx1, bz1 = min(x1, cx*16+16), min(z1, cz*16+16)
                sel = (slice(y0+64, y1+64), slice(bz0-cz*16, bz1-cz*16), slice(bx0-cx*16, bx1-cx*16))
                dst = (slice(None), slice(bz0-z0, bz1-z0), slice(bx0-x0, bx1-x0))
                V[dst] = v[sel]; BL[dst] = bl[sel]; SL[dst] = sl[sel]
    keys = np.array(io.REG.keys)
    np.savez_compressed(ED/f'판독_{name}.npz', V=V, BL=BL, SL=SL, keys=keys, box=np.array(BOX[name]))
    print(name, V.shape, 'isLightOn', {k: lighton.count(k) for k in set(lighton)}, '블록종류', len(keys), flush=True)

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for n in (['C1', 'C2'] if which == 'all' else [which]): read(n)
