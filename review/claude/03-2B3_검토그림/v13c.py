import os, sys, numpy as np
from multiprocessing import Pool
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
BK = os.path.join(C, '백업', '03-2B3'); W = os.path.join(C, '월드', 'BearTycoon_W07_6000', 'dimensions', 'minecraft', 'overworld', 'region')
SN = os.path.join(D, 'b3snap')
SKIP = ('air', 'cave_air', 'void_air')
def src(tag, f):
    if tag == 'a': return os.path.join(BK, f)
    p = os.path.join(SN, f); return p if os.path.exists(p) else os.path.join(W, f)
def work(args):
    tag, f = args
    raw = open(src(tag, f), 'rb').read()
    top = np.zeros((512, 512), object); grd = np.zeros((512, 512), object); bio = np.zeros((512, 512), object); H = np.zeros((512, 512), np.int16)
    top[:] = ''; grd[:] = ''; bio[:] = ''
    for i in range(1024):
        try: _, r = io.parse(io.payload(raw, i))
        except Exception: continue
        v = io.chunk_volume(r); bb = io.chunk_biomes(r)
        u = np.unique(v); nm = {k: io.REG.names[k] for k in u}
        lut = np.vectorize(lambda k: 0 if nm[k] in SKIP else (2 if ('leaves' in nm[k] or nm[k].endswith('_log') or any(p in nm[k] for p in ('grass', 'fern', 'bush', 'flower', 'cactus', 'snow', 'carpet', 'tulip', 'poppy', 'dandelion', 'petals'))) and nm[k] not in ('grass_block', 'snow_block') else 1), otypes=[np.int8])
        kv = lut(v)
        cx, cz = i % 32, i // 32
        has = kv > 0; t = 383 - np.argmax(has[::-1], 0)
        g1 = kv == 1; g = 383 - np.argmax(g1[::-1], 0)
        for lz in range(16):
            for lx in range(16):
                Z, X = cz*16+lz, cx*16+lx
                top[Z, X] = nm[v[t[lz, lx], lz, lx]] if has[:, lz, lx].any() else ''
                grd[Z, X] = nm[v[g[lz, lx], lz, lx]] if g1[:, lz, lx].any() else ''
                H[Z, X] = g[lz, lx] - 64
                y = g[lz, lx] + 1; sec = min(y // 16, 23); cell = ((min(y, 383) % 16) // 4 << 4) | (lz // 4 << 2) | (lx // 4)
                b = bb[sec, cell]; bio[Z, X] = io.BIO.names[b].split(':')[-1] if b >= 0 else ''
    return tag, f, top, grd, bio, H
if __name__ == '__main__':
    fs = [l.strip() for l in open(os.path.join(C, '산출물', '03-2B3_변경리전.txt')) if l.strip()]
    out = {}
    with Pool(8) as p:
        for tag, f, top, grd, bio, H in p.imap_unordered(work, [(t, f) for t in 'ab' for f in fs]):
            out[(tag, f)] = (top, grd, bio, H)
    import pickle; pickle.dump(out, open(os.path.join(D, 'b3_cols.pkl'), 'wb'))
    print('ok', len(out))
