"""쌍둥이 산 바뀐 청크의 windswept_hills(기온 0.2, 높은 곳에 눈)를 meadow로. 바이옴고침.py plan|write"""
import sys, shutil, collections; from 공통 import *
G_ = mod('G', WS/'Source/15-1_고침.py'); TAG = '26-0_풀색조각'; b = BOX['쌍둥이']; V = load('두산오름')[0]; ch = (V != snap('쌍둥이')).any(0); OLD, NEW = 'minecraft:stony_peaks', 'minecraft:meadow'
zz_, xx_ = np.mgrid[3440:4176, 1440:2080]; G0 = ground(V)-40; ch = ((xx_ >= 1800) & (xx_ <= 1823) & (zz_ >= 3808) & (zz_ <= 3835)) | ((xx_ >= 1716) & (xx_ <= 1727) & (zz_ >= 3812) & (zz_ <= 3831))          # 남은 두 조각
def longs(d): return np.frombuffer(d, '>i8').astype(np.uint64) if isinstance(d, (bytes, bytearray)) else np.array(d, np.int64).astype(np.uint64)
def dec(bi):
    pal = [p.decode() if isinstance(p, bytes) else str(p) for p in bi['palette'][1][1]]
    if 'data' not in bi: return pal, np.zeros(64, int)
    w = longs(bi['data'][1]); n = max(1, int(np.ceil(np.log2(len(pal))))); k = 64//n; return pal, np.stack([(w >> np.uint64(n*j)) & np.uint64((1 << n)-1) for j in range(k)], 1).ravel()[:64].astype(int)
def enc(names, like, asb):
    pal = sorted(set(names)); q = np.array([pal.index(n) for n in names], np.uint64); o = {'palette': (9, (8, [p.encode() if asb else p for p in pal]))}
    if len(pal) > 1:
        n = int(np.ceil(np.log2(len(pal)))); k = 64//n; m = -(-64//k); w = np.zeros(m, np.uint64)
        for i, v in enumerate(q): w[i//k] |= v << np.uint64(n*(i % k))
        o['data'] = (12, w.astype('>u8').tobytes() if like in (bytes, bytearray) else [int(x) for x in w.astype(np.int64)])
    return o
def names_of(root): return {(i, j): v for i, sc in enumerate(root['sections'][1][1]) if 'biomes' in sc for pal, q in [dec(sc['biomes'][1])] for j, v in enumerate(pal[k] for k in q)}
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'write' and G_.game_on(): sys.exit('게임이 켜져 있음')
    if mode == 'write': G_.lock(TAG, True)
    try:
        for rz in (6, 7):
            f = Path(L.AR)/f'r.3.{rz}.mca'; raw = f.read_bytes(); Pp = {}; n = 0; types = set()
            for i in range(1024):
                X, Z = (96+i % 32)*16-1440, (rz*32+i//32)*16-3440
                if not (0 <= X < 640 and 0 <= Z < 736) or not ch[Z:Z+16, X:X+16].any(): continue
                nm, root = io.parse(io.payload(raw, i)); hit = 0
                dt = next((type(sc['biomes'][1]['data'][1]) for sc in root['sections'][1][1] if 'biomes' in sc and 'data' in sc['biomes'][1]), bytes)
                for sc in root['sections'][1][1]:
                    if 'biomes' not in sc: continue
                    bi = sc['biomes'][1]; pal, q = dec(bi); types.add(dt.__name__)
                    if OLD not in pal: continue
                    na = [pal[k] for k in q]; ok_ = [bool(ch[Z+(j//4 % 4)*4:Z+(j//4 % 4)*4+4, X+(j % 4)*4:X+(j % 4)*4+4].any()) for j in range(64)]; c = sum(v == OLD and o for v, o in zip(na, ok_)); 
                    if not c: continue
                    hit += c; new = [NEW if v == OLD and o else v for v, o in zip(na, ok_)]; asb = isinstance(bi['palette'][1][1][0], bytes); e = enc(new, dt, asb); p2, q2 = dec(e); assert [p2[k] for k in q2] == new; sc['biomes'] = (sc['biomes'][0], e)
                if hit: n += hit; Pp[i] = io.serialize(nm, root)
            print(mode, f.name, '청크', len(Pp), '바이옴 칸', n, types)
            if mode == 'write' and Pp:
                bk = WS/f'백업/15-1/{TAG}_전/region'; bk.mkdir(parents=True, exist_ok=True); (bk/f.name).exists() or shutil.copy2(f, bk); io.write_region(f, raw, Pp); r2 = f.read_bytes(); old = raw; bad = 0; left = 0
                for i in range(1024):
                    a, c_ = io.payload(old, i), io.payload(r2, i)
                    if i not in Pp: bad += a != c_; continue
                    A, B_ = io.parse(a)[1], io.parse(c_)[1]; bad += not (io.chunk_volume(A) == io.chunk_volume(B_)).all(); x, y = names_of(A), names_of(B_); bad += any(v != y[k] and not (v == OLD and y[k] == NEW) for k, v in x.items()) or x.keys() != y.keys(); left += sum(v == OLD for v in y.values())
                print('  다시 읽기 어긋난 청크', bad, '남은 추운 바이옴', left)
    finally:
        if mode == 'write': G_.lock(TAG, False)
