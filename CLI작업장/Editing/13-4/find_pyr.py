"""정본 높이 지도에서 피라미드 봉우리 찾기(읽기만)"""
import os, sys, struct
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as N
from scipy import ndimage as nd
W = os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')
X0, X1, Z0, Z1 = 0, 6144, 0, 6144
H = np.full((Z1//4, X1//4), -64, np.int16)
def hm(longs, n=256, bits=9):
    vals = []; per = 64 // bits
    for L in longs:
        for k in range(per):
            vals.append((L >> (bits * k)) & ((1 << bits) - 1))
            if len(vals) == n: return vals
    return vals
for f in os.listdir(W):
    if not f.endswith('.mca'): continue
    _, rx, rz, _ = f.split('.'); rx, rz = int(rx), int(rz)
    if not (0 <= rx < 12 and 0 <= rz < 12): continue
    raw = open(os.path.join(W, f), 'rb').read()
    for i in range(1024):
        pl = N.payload(raw, i)
        if pl is None: continue
        _, r = N.parse(pl)
        try: d = r['Heightmaps'][1]['WORLD_SURFACE'][1]
        except Exception: continue
        longs = struct.unpack('>%dq' % (len(d)//8), d)
        v = np.array(hm([l & ((1 << 64)-1) for l in longs])).reshape(16, 16) - 65
        cx, cz = rx*32 + i % 32, rz*32 + i//32
        H[cz*4:cz*4+4, cx*4:cx*4+4] = v.reshape(4, 4, 4, 4).max(axis=(1, 3))
np.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\13-4\H4.npy', H)
from PIL import Image
a = np.clip((H.astype(float)+64)/320*255, 0, 255).astype(np.uint8)
Image.fromarray(a).save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\13-4\H4.png')
