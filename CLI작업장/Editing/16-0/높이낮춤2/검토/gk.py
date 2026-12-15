"""독립 검토용 읽기 도우미(읽기만). 블록 이름을 섹션 팔레트에서 직접 꺼낸다."""
import os, sys, struct
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np
import b31_io as io

S = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
B = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\16-0\높이낮춤2_전\BearTycoon_W07_건축배치')
_cache = {}

def chunk(world, x, z, dim='minecraft/overworld'):
    cx, cz = x // 16, z // 16
    key = (str(world), dim, cx, cz)
    if key in _cache: return _cache[key]
    f = Path(world)/'dimensions'/dim/'region'/f'r.{cx//32}.{cz//32}.mca'
    root = None
    if f.exists():
        p = io.payload(f.read_bytes(), (cz % 32)*32 + cx % 32)
        if p: root = io.parse(p)[1]
    secs = {}
    if root:
        for s in root['sections'][1][1]:
            y = struct.unpack('>b', s['Y'][1])[0]
            if 'block_states' not in s: continue
            bs = s['block_states'][1]
            pal = [e['Name'][1] + ('[' + ','.join(f'{k}={v[1]}' for k, v in sorted(e['Properties'][1].items())) + ']' if 'Properties' in e else '') for e in bs['palette'][1][1]]
            if len(pal) == 1 or 'data' not in bs:
                idx = np.zeros(4096, np.int64)
            else:
                bits = max(4, int(np.ceil(np.log2(len(pal))))); per = 64 // bits
                w = np.frombuffer(bs['data'][1], '>u8').astype(np.uint64); i = np.arange(4096)
                idx = ((w[i // per] >> ((i % per) * bits).astype(np.uint64)) & np.uint64((1 << bits) - 1)).astype(np.int64)
            secs[y] = (pal, idx)
    _cache[key] = (root, secs)
    return _cache[key]

def block(world, x, y, z, dim='minecraft/overworld'):
    root, secs = chunk(world, x, z, dim)
    if root is None: return None
    sy = y // 16
    if sy not in secs: return 'minecraft:air'
    pal, idx = secs[sy]
    return pal[idx[((y % 16) * 16 + (z % 16)) * 16 + (x % 16)]]

PASS = ('air', 'cave_air', 'void_air', 'light', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow[layers=1', 'torch', 'wall_torch',
        'vine', 'dead_bush', 'flower', 'poppy', 'dandelion', 'rail', 'button', 'pressure_plate', 'carpet', 'sign', 'banner', 'lever',
        'tripwire', 'redstone_wire', 'sapling', 'mushroom', 'glow_lichen', 'moss_carpet', 'water', 'lantern', 'ladder', 'seagrass', 'cobweb',
        'bush', 'leaf_litter', 'firefly_bush', 'pink_petals', 'wildflowers', 'structure_void', 'snow[layers=2', 'hanging_roots', 'sculk_vein',
        'tulip', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily_of', 'sweet_berry', 'nether_sprouts', 'roots', 'candle', 'pointed_dripstone',
        'small_dripleaf', 'spore_blossom', 'cave_vines', 'kelp', 'scaffolding', 'chain', 'end_rod', 'sugar_cane', 'grass', 'dry_')
def passable(n):
    if n is None: return False
    s = n.split(':')[-1]
    return any(s.startswith(p) or p in s for p in PASS)
SOFT = ('water', 'lava')
def solid(n):
    if n is None: return False
    s = n.split(':')[-1]
    if s.startswith(('air', 'cave_air', 'void_air', 'light', 'water', 'lava')): return False
    if any(k in s for k in ('short_grass', 'tall_grass', 'fern', 'flower', 'poppy', 'dandelion', 'torch', 'vine', 'sign', 'banner', 'button',
                            'pressure_plate', 'rail', 'sapling', 'tulip', 'redstone_wire', 'tripwire', 'lever', 'glow_lichen', 'seagrass', 'kelp',
                            'dead_bush', 'bush', 'cobweb', 'mushroom[', 'structure_void')): return False
    return True

def stand(world, x, y, z, dim='minecraft/overworld'):
    """정수 발 자리 (x,y,z): 발밑·발·머리 블록과 판정."""
    xi, yi, zi = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    below = block(world, xi, yi - 1, zi, dim); feet = block(world, xi, yi, zi, dim); head = block(world, xi, yi + 1, zi, dim)
    # 발 자리에 반블록·계단·카펫 등 낮은 고체가 있으면 그 위에 선다(y 가 소수일 때)
    ok = (solid(below) or (feet and solid(feet) and y != yi)) and (passable(feet) or y != yi) and passable(head)
    return ok, below, feet, head
