"""03-1A 조사: 작업장 월드 북부(Z 리전 0-3) 높이맵 판독 — 읽기 전용.

외부 모듈(W01/W02 base·common) 없이 numpy+zlib만 쓴다. 월드 파일은 열기만 하고 쓰지 않는다.
출력 (작업장 안):
  Editing/03-1A_ground.npy   int16 [2048,6000]  자연 지반 최상단 Y (나무·풀·눈층·유체 제외), 없음=-64
  Editing/03-1A_top.npy      int16             모든 블록 최상단 Y (나무·구조물 포함)
  Editing/03-1A_fluid.npy    int16             유체(물·용암) 최상단 Y, 없음=-64
  Editing/03-1A_cls.npy      uint8             지반 최상단 재질 분류 (CLS 참고)
  Editing/03-1A_lava.npy     bool              최상단 유체가 용암
  Preview/03-1A_현황_평면고도.png
실행:  python -I Source/03-1A_조사.py
"""
from pathlib import Path
import sys, zlib, struct, json, time
import numpy as np

WS = Path(__file__).resolve().parents[1]
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
ED = WS/'Editing'; PV = WS/'Preview'
ZR = range(0, 4)            # 허용 리전 Z 0-3
XR = range(0, 12)
W, H = 6000, 2048
NONE = -64

# ---------------- 최소 NBT 파서 ----------------
def _nbt(b, p, t):
    if t == 1: return struct.unpack_from('>b', b, p)[0], p+1   # 부호 있는 바이트 (섹션 Y 음수)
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
    assert b[0] == 10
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

def unpack(data, n):
    bits = max(4, int(np.ceil(np.log2(n))))
    per = 64//bits
    idx = np.arange(4096)
    words = data[idx//per]
    sh = ((idx % per)*bits).astype(np.uint64)
    return ((words >> sh) & np.uint64((1 << bits)-1)).astype(np.int32)

# ---------------- 블록 분류 ----------------
PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium',
         'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower', 'bush', 'vine',
         'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner',
         'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate', 'frogspawn',
         'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter',
         'cactus_flower', 'firefly')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb',
               'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light'}
FLUID = {'water', 'lava', 'bubble_column'}
# 재질 분류(지반 최상단): 0 없음 1 눈 2 얼음 3 돌·암석 4 잔디·흙 5 모래·자갈 6 화산(현무암·흑암·마그마) 7 테라코타 8 인공(판재·벽돌·길) 9 기타
def cls_of(n):
    if n in ('snow_block', 'powder_snow'): return 1
    if 'ice' in n: return 2
    if n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'moss_block', 'mycelium', 'farmland'): return 4
    if n == 'dirt_path': return 8
    if 'sand' in n and 'stone' not in n or n in ('gravel', 'clay', 'suspicious_sand', 'suspicious_gravel'): return 5
    if n in ('basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian', 'crying_obsidian', 'tuff'): return 6
    if 'terracotta' in n: return 7
    if any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'polished', 'cut_', 'smooth_', 'chiseled', 'glass', 'wool', 'concrete')): return 8
    if any(k in n for k in ('stone', 'andesite', 'diorite', 'granite', 'deepslate', 'calcite', 'dripstone', 'ore', 'bedrock')): return 3
    return 9

def kind_of(n):
    """0 공기 1 식생·소품(무시) 2 유체 3 지반"""
    if n.endswith('air') or n == 'void_air': return 0
    if n in FLUID: return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3

_cache = {}
def classify(name):
    r = _cache.get(name)
    if r is None:
        r = _cache[name] = (kind_of(name), cls_of(name), name == 'lava')
    return r

# ---------------- 판독 ----------------
def main():
    ED.mkdir(exist_ok=True); PV.mkdir(exist_ok=True)
    ground = np.full((H, W), NONE, np.int16); top = ground.copy(); fluid = ground.copy()
    cls = np.zeros((H, W), np.uint8); lava = np.zeros((H, W), bool)
    t0 = time.time(); names_seen = {}
    for rz in ZR:
        for rx in XR:
            path = REGION/f'r.{rx}.{rz}.mca'
            if not path.exists(): print('없음', path.name); continue
            raw = path.read_bytes()
            for root in chunks(raw):
                cx, cz = root['xPos'], root['zPos']
                x0, z0 = cx*16, cz*16
                if x0 >= W or z0 >= H: continue
                g = np.full((16, 16), NONE, np.int16); tp = g.copy(); fl = g.copy()
                gc = np.zeros((16, 16), np.uint8); lv = np.zeros((16, 16), bool)
                secs = sorted(root['sections'], key=lambda s: -s['Y'])
                for s in secs:
                    bs = s.get('block_states')
                    if not bs: continue
                    pal = [p['Name'].split(':')[-1] for p in bs['palette']]
                    for nm in pal: names_seen[nm] = names_seen.get(nm, 0)+1
                    info = [classify(nm) for nm in pal]
                    kinds = np.array([i[0] for i in info], np.int8)
                    if (kinds == 0).all(): continue
                    if len(pal) == 1: ids = np.zeros(4096, np.int32)
                    else: ids = unpack(bs['data'], len(pal))
                    ids = ids.reshape(16, 16, 16)          # y,z,x
                    k = kinds[ids]
                    cl = np.array([i[1] for i in info], np.uint8)[ids]
                    il = np.array([i[2] for i in info], bool)[ids]
                    ybase = s['Y']*16
                    for ly in range(15, -1, -1):
                        y = ybase+ly; kl = k[ly]
                        m = (tp == NONE) & (kl != 0); tp[m] = y
                        m = (fl == NONE) & (g == NONE) & (kl == 2); fl[m] = y; lv[m] = il[ly][m]
                        m = (g == NONE) & (kl == 3); g[m] = y; gc[m] = cl[ly][m]
                    if (g != NONE).all(): break
                zs, xs = slice(z0, z0+16), slice(x0, min(x0+16, W))
                wx = xs.stop-xs.start
                ground[zs, xs] = g[:, :wx]; top[zs, xs] = tp[:, :wx]; fluid[zs, xs] = fl[:, :wx]
                cls[zs, xs] = gc[:, :wx]; lava[zs, xs] = lv[:, :wx]
            print(f'r.{rx}.{rz} 완료  {time.time()-t0:.0f}s', flush=True)
    np.save(ED/'03-1A_ground.npy', ground); np.save(ED/'03-1A_top.npy', top)
    np.save(ED/'03-1A_fluid.npy', fluid); np.save(ED/'03-1A_cls.npy', cls); np.save(ED/'03-1A_lava.npy', lava)
    (ED/'03-1A_블록이름.json').write_text(json.dumps(dict(sorted(names_seen.items())), ensure_ascii=False, indent=0), encoding='utf8')
    land = ground > NONE
    print('지반 열', int(land.sum()), 'Y범위', int(ground[land].min()), int(ground[land].max()))
    render(ground, fluid, lava)

def render(ground, fluid, lava):
    from PIL import Image, ImageDraw
    h = ground.astype(float); h[ground == NONE] = 0
    gz, gx = np.gradient(h)
    shade = np.clip(0.8-0.05*gx-0.07*gz, 0.45, 1.2)
    t = np.clip((h-40)/(320-40), 0, 1)
    stops = np.array([[0, 70, 120, 90], [0.15, 110, 150, 90], [0.35, 150, 140, 100], [0.6, 170, 165, 160], [0.8, 225, 225, 230], [1, 255, 255, 255]])
    rgb = np.stack([np.interp(t, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], -1)*shade[..., None]
    wet = (fluid > ground)
    rgb[wet & ~lava] = [50, 90, 170]; rgb[wet & lava] = [230, 90, 20]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    small = im.resize((W//4, H//4), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(small)
    # 등고선 40블록 간격(1/4 축소 격자에서)
    hs = h[::4, ::4]
    for lvl in range(80, 320, 40):
        e = (hs >= lvl); edge = e ^ np.roll(e, 1, 0) | e ^ np.roll(e, 1, 1)
        zz, xx = np.nonzero(edge)
        for z, x in zip(zz, xx): small.putpixel((int(x), int(z)), (40, 40, 40))
    small.save(PV/'03-1A_현황_평면고도.png')

if __name__ == '__main__':
    main()
