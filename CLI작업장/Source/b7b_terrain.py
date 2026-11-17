"""07-0B 공용 지형 도구: 지면 높이, 둘레 산록(올림/깎음 포락선), 지면 재질·식생 칠하기, 나무 덩어리 옮기기, 물 검사.
Box(V[y,z,x]) 위에서 메모리로만 고친다."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR
from b41_lib import noise2
from b7b import cats

def S(n, **p): return REG.get(n, **p)

FLAM_SUB = ('planks', '_log', '_wood', 'leaves', 'wool', 'carpet', 'bookshelf', 'lectern', 'tnt', 'vine', 'short_grass', 'tall_grass', 'fern', 'hay_block',
            'target', 'dried_kelp_block', 'bamboo', 'scaffolding', 'coal_block', 'beehive', 'bee_nest', 'composter', 'azalea', 'dead_bush', 'sweet_berry',
            'spore_blossom', 'glow_lichen', 'hanging_roots', 'dripleaf', 'pink_petals', 'leaf_litter', 'pale_moss', 'cave_vines', 'wildflowers', 'bush')
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo')
FLOWERS = ('dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac',
           'rose_bush', 'peony', 'torchflower', 'pitcher')
def flammable(n):
    if any(s in n for s in FLAM_SUB) or any(f in n for f in FLOWERS): return True
    if any(n.startswith(w+'_') for w in WOODS) and any(n.endswith(s) for s in ('_slab', '_stairs', '_fence', '_fence_gate')): return True
    return False

def tables():
    c = cats(); nm = REG.names; ks = REG.keys
    ground = c == 1
    log = np.array([(n.endswith('_log') or n.endswith('_wood') or n in ('mangrove_roots', 'muddy_mangrove_roots')) and not n.startswith('stripped') for n in nm])
    # 맵 나무 잎은 놓은 잎(persistent=true)으로 저장된 것이 많다 → 잎은 모두 나무로 본다(맵 쪽 판정만, 세이브 칸은 놓을 칸으로 따로 보호)
    leaf = np.array([n.endswith('_leaves') for n in nm])
    plant = (c == 3) & ~log & ~leaf
    air = c == 0
    water = np.array([n in ('water', 'bubble_column') for n in nm])
    lava = np.array([n == 'lava' for n in nm])
    art = (c == 9) & ~leaf
    flam = np.array([flammable(n) for n in nm])
    wlog = np.array(['waterlogged=true' in k for k in ks])
    return dict(c=c, ground=ground, log=log, leaf=leaf, plant=plant, air=air, water=water, lava=lava, art=art, flam=flam, wlog=wlog)

def ground_top(V, T, y0):
    """열마다 가장 높은 자연 지반(분류 1) 칸의 Y. 없으면 y0-1"""
    g = T['ground'][V]
    has = g.any(0)
    top = V.shape[0]-1-np.argmax(g[::-1], 0)
    return np.where(has, top+y0, y0-1).astype(np.int32)

def nz(shape, X0, Z0, scale, seed):
    X = np.arange(X0, X0+shape[1]); Z = np.arange(Z0, Z0+shape[0])
    return noise2(X, Z, scale, seed)

def slope_cost(shape, X0, Z0, lo, hi, seed, scales=(16, 48)):
    """칸마다 1칸 이동 높이 변화(lo..hi), 16·48칸 노이즈로 굽힘"""
    n = 0.6*nz(shape, X0, Z0, scales[0], seed)+0.4*nz(shape, X0, Z0, scales[1], seed+7)
    t = np.clip(0.5+0.5*n/0.7, 0, 1)
    return (lo+(hi-lo)*t).astype(np.float32)

def _shift(H, dz, dx, fill):
    r = np.full_like(H, fill)
    r[max(dz, 0):H.shape[0]+min(dz, 0), max(dx, 0):H.shape[1]+min(dx, 0)] = H[max(-dz, 0):H.shape[0]+min(-dz, 0), max(-dx, 0):H.shape[1]+min(-dx, 0)]
    return r

def envelope_up(src, cost, iters=80, allow=None):
    """올림 포락선: H = max(H, 이웃 H - cost*거리). src: 시작 높이(-1e9 = 없음)"""
    H = src.astype(np.float32).copy()
    for _ in range(iters):
        m = H.copy()
        for dz, dx, w in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            m = np.maximum(m, _shift(H, dz, dx, -1e9)-cost*w)
        if allow is not None: m = np.where(allow, m, H)
        if (m == H).all(): break
        H = m
    return H

def envelope_down(src, cost, iters=80, allow=None):
    return -envelope_up(-src, cost, iters, allow)

def slope_map(H):
    s = np.zeros(H.shape, np.float32)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s = np.maximum(s, np.abs(H-_shift(H, dz, dx, 0).astype(np.float32)) * (_shift(np.ones_like(H), dz, dx, 0) > 0))
    return s

def tree_components(V0, T, y0):
    """나무(줄기+자연 잎) 3D 덩어리. 반환 lab, n"""
    m = T['log'][V0] | T['leaf'][V0]
    lab, n = ndi.label(m, structure=np.ones((3, 3, 3)))
    return lab, n

def water_checks(V, T, changed, y0):
    """물 아래 공기(물 칸 바로 아래가 공기), 흐를 수 있는 칸(물·용암 옆·아래가 공기/풀)인데 바뀐 칸이 끼어 있는 수"""
    w = T['water'][V] | T['wlog'][V]
    fl = T['water'][V] | T['lava'][V]
    a = T['air'][V] | T['plant'][V]
    below_air = int((w[1:] & T['air'][V][:-1]).sum())
    sp = 0; spl = []
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1), (0, -1)):
        nb = np.roll(a, sh, ax); ch = np.roll(changed, sh, ax)
        idx = [slice(None)]*3; idx[ax] = 0 if sh == 1 else -1
        nb[tuple(idx)] = False
        hit = fl & nb & (changed | ch)
        sp += int(hit.sum())
        if hit.any():
            yy, zz, xx = np.nonzero(hit); spl += list(zip(xx[:20].tolist(), (yy[:20]+y0).tolist(), zz[:20].tolist()))
    return below_air, sp, spl
