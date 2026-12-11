"""16-0 정본 독립 검토 공용(읽기만). 세계·백업에 쓰지 않는다."""
import sys, json, pathlib
import numpy as np
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
HERE = pathlib.Path(__file__).resolve().parent
PRE = WS/'Preview/16-0'
ED = WS/'Editing/16-0'
ORDER = ['16-0_고목조명', '16-0_쌍둥이산', '16-0_포니흙', '16-0_길정리', '15-2_가운데검토보정', '16-0_화산물', '16-0_화산지형', '16-0_화산길']
TAGS = [t for t in ORDER if t.startswith('16-0')]
def bkdir(t): return WS/'백업/16-0'/f'{t}_전'/'region'

def norm(s):
    """상태 문자열 → REG 번호(속성 순서 무관)."""
    s = str(s).strip()
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); props = dict(kv.split('=', 1) for kv in pr.split(',') if kv)
    else: nm, props = s, {}
    return io.REG.get(nm, **props)

def nm(i): return io.REG.names[i]
def key(i): return io.REG.keys[i]

def read_box_from(base, x0, z0, x1, z1):
    return L.read_box(x0, z0, x1, z1, base=base)

def state_box(stage, x0, z0, x1, z1):
    """stage: 'now' 정본, 또는 태그 이름 → 그 태그 쓰기 전(그 태그 백업에 그 리전이 있으면 그것, 없으면 그 뒤 첫 백업 또는 정본).
    리전마다 다르게 고르므로 청크 단위로 읽어 맞춘다."""
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            fn = f'r.{X//512}.{Z//512}.mca'
            f = region_at(stage, fn)
            if f not in cache: cache[f] = f.read_bytes() if f.exists() else None
            if cache[f] is None: continue
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)

def region_at(stage, fn):
    if stage == 'now': return L.AR/fn
    i = ORDER.index(stage)
    for t in ORDER[i:]:
        f = bkdir(t)/fn
        if f.exists(): return f
    return L.AR/fn

AIRS = ('air', 'cave_air', 'void_air')
PLANTS = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip',
          'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'pink_petals', 'wildflowers', 'leaf_litter', 'bush', 'firefly_bush', 'dead_bush', 'sweet_berry_bush',
          'snow', 'sunflower', 'lilac', 'rose_bush', 'peony', 'short_dry_grass', 'tall_dry_grass', 'moss_carpet', 'brown_mushroom', 'red_mushroom', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom')
FLUIDS = ('water', 'lava', 'bubble_column')
def tabs():
    n = len(io.REG.names); names = io.REG.names
    air = np.array([names[i] in AIRS for i in range(n)])
    plant = np.array([names[i] in PLANTS for i in range(n)])
    fluid = np.array([names[i] in FLUIDS or names[i] in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant') for i in range(n)])
    leaves = np.array([names[i].endswith('_leaves') for i in range(n)])
    return air, plant, fluid, leaves
