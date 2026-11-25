import sys, os, zlib, struct, numpy as np
sys.path.insert(0, r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source"); import b31_io as io
def box(path, x1, y1, z1, x2, y2, z2):
    raw = open(path, 'rb').read()
    out = np.zeros((y2-y1+1, z2-z1+1, x2-x1+1), np.int32)
    for cz in range(z1 >> 4, (z2 >> 4)+1):
        for cx in range(x1 >> 4, (x2 >> 4)+1):
            i = (cx & 31) + (cz & 31)*32
            off = int.from_bytes(raw[i*4:i*4+3], 'big'); p = off*4096; ln = struct.unpack('>i', raw[p:p+4])[0]
            _, root = io.parse(zlib.decompress(raw[p+5:p+4+ln]))
            v = io.chunk_volume(root)
            for z in range(max(z1, cz*16), min(z2, cz*16+15)+1):
                for x in range(max(x1, cx*16), min(x2, cx*16+15)+1):
                    out[:, z-z1, x-x1] = v[y1+64:y2+65, z & 15, x & 15]
    return out
def name(i): return io.REG.keys[i].replace('minecraft:', '')
