import sys, os, zlib, struct, numpy as np
sys.path.insert(0, r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source"); import b31_io as io
R = os.path.expandvars(r"%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region")
def hmap(rx, rz):
    raw = open(os.path.join(R, f'r.{rx}.{rz}.mca'), 'rb').read()
    H = np.full((512, 512), -999, np.int32)
    for i in range(1024):
        off = int.from_bytes(raw[i*4:i*4+3], 'big')
        if not off: continue
        p = off*4096; ln = struct.unpack('>i', raw[p:p+4])[0]
        _, root = io.parse(zlib.decompress(raw[p+5:p+4+ln]))
        hm = root.get('Heightmaps', (10, {}))[1].get('MOTION_BLOCKING_NO_LEAVES')
        if not hm: continue
        words = np.frombuffer(hm[1], '>u8').astype(np.uint64)
        idx = np.arange(256); per = 7
        v = (words[idx//per] >> ((idx % per)*9).astype(np.uint64)) & np.uint64(511)
        cx, cz = i % 32, i // 32
        H[cz*16:cz*16+16, cx*16:cx*16+16] = v.reshape(16, 16).astype(np.int32) - 64
    return H
if __name__ == '__main__':
    for rx, rz in [(5,5),(6,6),(5,6),(6,5),(4,6),(7,6),(6,7)]:
        try: H = hmap(rx, rz)
        except Exception as e: print(rx, rz, e); continue
        print(rx, rz, np.percentile(H[H>-999], [5,50,95]))
