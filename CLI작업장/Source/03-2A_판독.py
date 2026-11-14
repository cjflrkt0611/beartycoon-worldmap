"""03-2A 전체 판독 (읽기 전용): 작업장 월드 144리전 → 열 단위 지표 배열.

월드 파일은 열기만 한다(쓰기 없음). 03-1A 조사 판독기를 확장:
  g   int16  자연 지반 최상단 Y (식생·소품·눈층·유체 제외), 없음 -64
  gid uint16 지반 최상단 블록 이름 번호
  cov uint16 지반 바로 위 블록 이름 번호(눈층·풀·꽃·줄기 밑동 등, 공기=0)
  fl  int16  지반 위 유체 최상단 Y (없음 -64), flv bool 용암
  top int16  모든 블록 최상단 Y, tid uint16 그 블록 번호(수관 잎 종류)
  bio uint8  지반 높이의 바이옴 번호
이름 목록: Editing/03-2A_블록이름.json, 바이옴 목록: Editing/03-2A_바이옴이름.json
실행: python -I Source/03-2A_판독.py [작업자 수]
"""
from pathlib import Path
import sys, zlib, struct, json, time
import numpy as np
from multiprocessing import Pool

WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
ED = WS/'Editing'
W = H = 6000
NONE = -64

def _nbt(b, p, t):
    if t == 1: return struct.unpack_from('>b', b, p)[0], p+1
    if t == 2: return struct.unpack_from('>h', b, p)[0], p+2
    if t == 3: return struct.unpack_from('>i', b, p)[0], p+4
    if t == 4: return struct.unpack_from('>q', b, p)[0], p+8
    if t == 5: return struct.unpack_from('>f', b, p)[0], p+4
    if t == 6: return struct.unpack_from('>d', b, p)[0], p+8
    if t == 7:
        n = struct.unpack_from('>i', b, p)[0]; p += 4; return b[p:p+n], p+n
    if t == 8:
        n = struct.unpack_from('>H', b, p)[0]; p += 2; return b[p:p+n].decode('utf-8', 'replace'), p+n
    if t == 9:
        et = b[p]; n = struct.unpack_from('>i', b, p+1)[0]; p += 5; out = []
        for _ in range(n):
            v, p = _nbt(b, p, et); out.append(v)
        return out, p
    if t == 10:
        d = {}
        while True:
            tt = b[p]; p += 1
            if tt == 0: return d, p
            n = struct.unpack_from('>H', b, p)[0]; p += 2
            k = b[p:p+n].decode('utf-8', 'replace'); p += n
            d[k], p = _nbt(b, p, tt)
    if t == 11:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>i4', n, p), p+4*n
    if t == 12:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>u8', n, p).astype(np.uint64), p+8*n
    raise ValueError(t)

def parse(b):
    n = struct.unpack_from('>H', b, 1)[0]
    return _nbt(b, 3+n, 10)[0]

def chunks(raw):
    for i in range(1024):
        loc = int.from_bytes(raw[i*4:i*4+4], 'big')
        if not loc: continue
        pos = (loc >> 8)*4096
        size = int.from_bytes(raw[pos:pos+4], 'big'); comp = raw[pos+4]
        data = raw[pos+5:pos+4+size]
        if comp == 2: data = zlib.decompress(data)
        elif comp == 1:
            import gzip; data = gzip.decompress(data)
        elif comp != 3: raise ValueError(('압축형식', comp))
        yield parse(data)

def unpack(data, n, nval, minbits):
    bits = max(minbits, int(np.ceil(np.log2(n))))
    per = 64//bits
    idx = np.arange(nval)
    words = data[idx//per]
    sh = ((idx % per)*bits).astype(np.uint64)
    return ((words >> sh) & np.uint64((1 << bits)-1)).astype(np.int32)

PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium',
         'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower', 'bush', 'vine',
         'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner',
         'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate', 'frogspawn',
         'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter',
         'cactus_flower', 'firefly', 'shroomlight')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb',
               'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light'}
FLUID = {'water', 'lava', 'bubble_column'}

def kind_of(n):
    if n.endswith('air'): return 0
    if n in FLUID: return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3

def scan_region(args):
    rx, rz = args
    path = REGION/f'r.{rx}.{rz}.mca'
    S = 512
    g = np.full((S, S), NONE, np.int16); gid = np.zeros((S, S), np.uint16); cov = gid.copy()
    fl = g.copy(); flv = np.zeros((S, S), bool); top = g.copy(); tid = gid.copy(); bio = np.zeros((S, S), np.uint16)
    names = ['air']; nidx = {'air': 0}; bnames = ['?']; bidx = {'?': 0}
    if not path.exists(): return rx, rz, None
    raw = path.read_bytes()
    kcache = {}
    for root in chunks(raw):
        cx, cz = root['xPos'], root['zPos']
        lx0, lz0 = (cx-rx*32)*16, (cz-rz*32)*16
        if not (0 <= lx0 < S and 0 <= lz0 < S): continue
        cg = np.full((16, 16), NONE, np.int16); cgid = np.zeros((16, 16), np.int32); ccov = cgid.copy()
        cfl = cg.copy(); cflv = np.zeros((16, 16), bool); ctop = cg.copy(); ctid = cgid.copy(); cbio = cgid.copy()
        above = np.zeros((16, 16), np.int32)   # 바로 위 칸 블록 번호(전역)
        secs = sorted(root['sections'], key=lambda s: -s['Y'])
        for s in secs:
            bs = s.get('block_states')
            if not bs: continue
            pal = [p['Name'].split(':')[-1] for p in bs['palette']]
            gl = []
            for nm in pal:
                if nm not in nidx: nidx[nm] = len(names); names.append(nm)
                gl.append(nidx[nm])
            gl = np.array(gl, np.int32)
            kinds = np.array([kcache.setdefault(nm, kind_of(nm)) for nm in pal], np.int8)
            if (kinds == 0).all():
                above[:] = 0; continue
            ids = np.zeros(4096, np.int32) if len(pal) == 1 else unpack(bs['data'], len(pal), 4096, 4)
            ids = ids.reshape(16, 16, 16)
            k = kinds[ids]; gi = gl[ids]
            # 바이옴
            bpal = None
            bb = s.get('biomes')
            if bb:
                bl = []
                for nm in bb['palette']:
                    nm = nm.split(':')[-1]
                    if nm not in bidx: bidx[nm] = len(bnames); bnames.append(nm)
                    bl.append(bidx[nm])
                bl = np.array(bl, np.int32)
                bv = np.zeros(64, np.int32) if len(bl) == 1 else unpack(bb['data'], len(bl), 64, 1)
                bpal = bl[bv].reshape(4, 4, 4)   # y,z,x (4칸)
            ybase = s['Y']*16
            for ly in range(15, -1, -1):
                y = ybase+ly; kl = k[ly]; gl_ = gi[ly]
                m = (ctop == NONE) & (kl != 0); ctop[m] = y; ctid[m] = gl_[m]
                m = (cfl == NONE) & (cg == NONE) & (kl == 2); cfl[m] = y; cflv[m] = (gl_[m] == nidx.get('lava', -1))
                m = (cg == NONE) & (kl == 3)
                if m.any():
                    cg[m] = y; cgid[m] = gl_[m]; ccov[m] = above[m]
                    if bpal is not None:
                        bz = np.arange(16)//4
                        cb = bpal[ly//4][bz[:, None], bz[None, :]]
                        cbio[m] = cb[m]
                above = gl_.copy()
            if (cg != NONE).all(): break
        zs, xs = slice(lz0, lz0+16), slice(lx0, lx0+16)
        g[zs, xs] = cg; gid[zs, xs] = cgid; cov[zs, xs] = ccov; fl[zs, xs] = cfl; flv[zs, xs] = cflv
        top[zs, xs] = ctop; tid[zs, xs] = ctid; bio[zs, xs] = cbio
    return rx, rz, (g, gid, cov, fl, flv, top, tid, bio, names, bnames)

def main():
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    t0 = time.time()
    G = np.full((H+144, W+144), NONE, np.int16)  # 12*512=6144
    G = np.full((6144, 6144), NONE, np.int16); GID = np.zeros((6144, 6144), np.uint16); COV = GID.copy()
    FL = G.copy(); FLV = np.zeros((6144, 6144), bool); TOP = G.copy(); TID = GID.copy(); BIO = np.zeros((6144, 6144), np.uint8)
    names = ['air']; nidx = {'air': 0}; bnames = ['?']; bidx = {'?': 0}
    jobs = [(rx, rz) for rz in range(12) for rx in range(12)]
    done = 0
    with Pool(nw) as pool:
        for rx, rz, res in pool.imap_unordered(scan_region, jobs):
            done += 1
            if res is None: print('없음', rx, rz); continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = res
            lut = np.array([nidx.setdefault(n, len(nidx)) for n in ln], np.uint16)
            for n in ln:
                if n not in names: names.append(n)
            blut = np.array([bidx.setdefault(n, len(bidx)) for n in lb], np.uint8)
            for n in lb:
                if n not in bnames: bnames.append(n)
            sz, sx = slice(rz*512, rz*512+512), slice(rx*512, rx*512+512)
            G[sz, sx] = g; GID[sz, sx] = lut[gid]; COV[sz, sx] = lut[cov]; FL[sz, sx] = fl; FLV[sz, sx] = flv
            TOP[sz, sx] = top; TID[sz, sx] = lut[tid]; BIO[sz, sx] = blut[bio]
            print(f'{done}/144 r.{rx}.{rz}  {time.time()-t0:.0f}s', flush=True)
    names = sorted(nidx, key=nidx.get); bnames = sorted(bidx, key=bidx.get)
    np.savez_compressed(ED/'03-2A_판독.npz', g=G[:H, :W], gid=GID[:H, :W], cov=COV[:H, :W], fl=FL[:H, :W],
                        flv=FLV[:H, :W], top=TOP[:H, :W], tid=TID[:H, :W], bio=BIO[:H, :W])
    (ED/'03-2A_블록이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
    (ED/'03-2A_바이옴이름.json').write_text(json.dumps(bnames, ensure_ascii=False), encoding='utf8')
    print('끝', f'{time.time()-t0:.0f}s', len(names), '블록', len(bnames), '바이옴')

if __name__ == '__main__':
    main()
