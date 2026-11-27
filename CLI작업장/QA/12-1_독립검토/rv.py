# 12-1 독립 검토 공통: 리전 읽기(읽기 전용)
import sys, struct, pathlib, gzip
import numpy as np
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장'/'Source'))
import b31_io as io
BASE = ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261127_1429'
PRE = BASE/'dimensions'/'minecraft'/'overworld'/'region'
POST = ROOT/'CLI작업장'/'월드'/'정본작업본_12-1'/'region'
OUT = ROOT/'CLI작업장'/'QA'/'12-1_독립검토'
_raw = {}
def raw(d, rx, rz):
    k = (str(d), rx, rz)
    if k not in _raw:
        p = d/f'r.{rx}.{rz}.mca'
        _raw[k] = p.read_bytes() if p.exists() else None
        if len(_raw) > 12: _raw.pop(next(iter(_raw)))
    return _raw[k]
def load_box(d, x0, x1, z0, z1):
    """[x0,x1) [z0,z1) → (384, dz, dx) int32 전역 id. 청크 없는 곳은 -1"""
    V = np.full((384, z1-z0, x1-x0), -1, np.int32)
    for cz in range(z0 >> 4, ((z1-1) >> 4)+1):
        for cx in range(x0 >> 4, ((x1-1) >> 4)+1):
            r = raw(d, cx >> 5, cz >> 5)
            if r is None: continue
            pl = io.payload(r, (cx & 31)+(cz & 31)*32)
            if pl is None: continue
            v = io.chunk_volume(io.parse(pl)[1])
            ax0, az0 = cx*16, cz*16
            sx0, sx1 = max(x0, ax0), min(x1, ax0+16); sz0, sz1 = max(z0, az0), min(z1, az0+16)
            V[:, sz0-z0:sz1-z0, sx0-x0:sx1-x0] = v[:, sz0-az0:sz1-az0, sx0-ax0:sx1-ax0]
    return V
def names(): return np.array(io.REG.names+['?'])
def tab(fn):
    """이름 조건 → bool 표 (id -1 은 False)"""
    t = np.array([bool(fn(n)) for n in io.REG.names]+[False]); return t
def boxes():
    b = gzip.decompress((BASE/'data'/'bt_place'/'command_storage.dat').read_bytes())
    name, root = io.parse(b)
    log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
    out = []
    for e in log:
        d = e['box'][1]; g = lambda k: struct.unpack('>i', d[k][1])[0]
        out.append([g('x1'), g('y1'), g('z1'), g('x2'), g('y2'), g('z2')])
    return out
def prime():
    import json
    for k in json.load(open(OUT/'regkeys.json', encoding='utf8')):
        if '[' in k:
            n, p = k[:-1].split('[', 1); pr = dict(x.split('=', 1) for x in p.split(','))
        else: n, pr = k, {}
        io.REG.get(n, **pr)
def cells():
    prime(); return np.load(OUT/'cells.npy')
ITEM = {'M14': ['r.0.0', 'r.0.1', 'r.0.2', 'r.0.3', 'r.1.0', 'r.2.0', 'r.3.0'], 'M15': ['r.2.2'], 'M12': ['r.2.7', 'r.3.7', 'r.4.7'],
        'M16': ['r.5.3', 'r.5.4', 'r.6.4'], 'M9': ['r.7.0'], 'M17': ['r.7.3', 'r.7.4'], 'M2': ['r.7.5', 'r.7.6']}
def item_of(C):
    r = {f'r.{a}.{b}': k for k, v in ITEM.items() for x in v for a, b in [x.split('.')[1:]]}
    return np.array([r[f'r.{x >> 9}.{z >> 9}'] for x, z in zip(C[:, 0], C[:, 2])])
SCR = pathlib.Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad')
BOX = {'M14N': (250, 1600, 80, 570, 40, 170), 'M14W': (70, 330, 600, 1720, 40, 170), 'M15': (1100, 1270, 1040, 1150, 170, 270),
       'M12': (1290, 2200, 3950, 4030, 50, 110), 'M16': (2680, 3180, 1990, 2320, 55, 120), 'M9': (3630, 3810, 320, 470, 200, 320),
       'M17': (3830, 3960, 1860, 2125, 45, 100), 'M2': (3560, 3840, 2960, 3190, 50, 190)}
def get(k):
    """(pre, post) int32 [y-y0, z-z0, x-x0], 상자"""
    prime(); x0, x1, z0, z1, y0, y1 = BOX[k]
    f = SCR/f'cache_{k}.npz'
    if f.exists():
        d = np.load(f); return d['a'].astype(np.int32), d['b'].astype(np.int32), BOX[k]
    a = load_box(PRE, x0, x1, z0, z1); b = load_box(POST, x0, x1, z0, z1)
    assert (a[:y0+64] == b[:y0+64]).all() and (a[y1+64:] == b[y1+64:]).all(), 'y 범위 밖 변경'
    print(k, '위쪽 공기 아님', int((~tab(lambda n: n == 'air')[a[y1+64:]]).sum()), flush=True)
    a = a[y0+64:y1+64]; b = b[y0+64:y1+64]
    import json; json.dump(io.REG.keys, open(OUT/'regkeys.json', 'w', encoding='utf8'), ensure_ascii=False)
    np.savez_compressed(f, a=a.astype(np.int16), b=b.astype(np.int16)); return a, b, BOX[k]
PLANT = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'wildflowers', 'pink_petals', 'snow', 'vine', 'moss_carpet', 'pale_moss_carpet', 'sugar_cane', 'cactus', 'cactus_flower', 'bamboo', 'sweet_berry_bush', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'lily_pad', 'pale_hanging_moss', 'hanging_roots', 'glow_lichen', 'eyeblossom', 'closed_eyeblossom', 'open_eyeblossom', 'resin_clump', 'cobweb') or n.endswith(('_tulip', '_sapling', '_mushroom', '_orchid', '_bluet', 'dandelion', 'poppy', 'allium', 'daisy', 'cornflower', 'lily_of_the_valley', 'torchflower', 'sunflower', 'lilac', 'rose_bush', 'peony', '_roots', '_fungus', '_sprouts', '_propagule', 'azalea', 'dripleaf', 'dripleaf_stem'))
TREE = lambda n: n.endswith(('_log', '_wood', '_leaves', '_stem', '_hyphae', 'mushroom_block', 'wart_block')) or n in ('mangrove_roots', 'shroomlight')
FLUID = lambda n: n in ('water', 'lava', 'bubble_column')
AIRF = lambda n: n in ('air', 'cave_air', 'void_air')
def ground(V):
    """수관·식물·유체·공기를 걷은 지면: 높이 인덱스(없으면 -1), 지표 id"""
    ok = ~tab(lambda n: AIRF(n) or PLANT(n) or TREE(n) or FLUID(n))[V]
    h = np.where(ok.any(0), V.shape[0]-1-np.argmax(ok[::-1], 0), -1)
    top = np.take_along_axis(V, np.maximum(h, 0)[None], 0)[0]
    return h, top
