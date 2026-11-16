"""07-0A 읽기만: 세이브의 상자 범위를 3D 블록 배열로 뽑는다(그림·판독용).
출력 Editing/07-0A_<세이브>_<이름>_vol.npz : vol int16 [y-Y0, z-Z0, x-X0] → keys 번호, keys(상태 문자열), X0,Y0,Z0
실행: python -I Source/07-0A_추출.py 바람 본체 -180 70 -110 100 100 210
"""
import sys, json, re, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import *

def extract(name, tag, x0, x1, z0, z1, y0, y1):
    p = SAVE[name]; t0 = time.time()
    keys = ['minecraft:air']; kid = {'minecraft:air': 0}
    vol = np.zeros((y1-y0+1, z1-z0+1, x1-x0+1), np.int16)
    for rx in range(x0 >> 9, (x1 >> 9)+1):
        for rz in range(z0 >> 9, (z1 >> 9)+1):
            f = dim(p)/f'r.{rx}.{rz}.mca'
            if not f.exists() or f.stat().st_size == 0: continue
            for i, root in chunks(f):
                if not str(root.get('Status', '')).endswith('full'): continue
                cx, cz = root['xPos']*16, root['zPos']*16
                if cx+15 < x0 or cx > x1 or cz+15 < z0 or cz > z1: continue
                for s in root.get('sections', []):
                    bs = s.get('block_states'); sy = s['Y']*16
                    if not bs or sy+15 < y0 or sy > y1: continue
                    pal = [state_key(e) for e in bs['palette']]
                    if len(pal) == 1 and pal[0] == 'minecraft:air': continue
                    m = np.array([kid.setdefault(k, len(kid)) for k in pal], np.int16)
                    for k in pal:
                        if len(keys) < len(kid): keys.append(k)
                    ids = (np.zeros(4096, np.int32) if len(pal) == 1 else unpack(bs['data'], len(pal))).reshape(16, 16, 16)
                    blk = m[ids]
                    # 겹치는 부분만
                    ya, yb = max(y0, sy), min(y1, sy+15); za, zb = max(z0, cz), min(z1, cz+15); xa, xb = max(x0, cx), min(x1, cx+15)
                    vol[ya-y0:yb-y0+1, za-z0:zb-z0+1, xa-x0:xb-x0+1] = blk[ya-sy:yb-sy+1, za-cz:zb-cz+1, xa-cx:xb-cx+1]
    keys = sorted(kid, key=kid.get)
    np.savez_compressed(WS/f'Editing/07-0A_{name}_{tag}_vol.npz', vol=vol, keys=np.array(keys), X0=x0, Y0=y0, Z0=z0)
    print(name, tag, vol.shape, len(keys), f'{time.time()-t0:.0f}s')

if __name__ == '__main__':
    a = sys.argv
    extract(a[1], a[2], *map(int, a[3:9]))
