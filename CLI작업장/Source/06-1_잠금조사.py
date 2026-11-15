"""06-1 잠금 조사(읽기만): 백업/06-1 80리전을 3D로 읽어 열 단위 잠금 지도 + 05-0B 묶음의 잠금·랜드마크·시험 구역·칠한 칸을 한 창(X0–4096, Z0–5120)으로 모음.
art  : 인공 블록(건물·다리·제단·길·장식)이 Y40–300 어디든 있는 열, artY 그 최고 Y
hlog : 가로 통나무 / mush: 큰 버섯 / trunk: 세로 통나무 밑동(아래가 고체)
B_LOCK, B_LMK, B_TZ, B_EDIT, B_PKG(1=B1,2=B1b,3=B2,4=B3)
출력: Editing/06-1_잠금.npz
실행: python -I Source/06-1_잠금조사.py"""
import sys, time
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
ED = WS/'Editing'
X0, Z0, X1, Z1 = 0, 0, 4096, 5120
RS = [(rx, rz) for rx in range(8) for rz in range(10)]
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
def scan(args):
    from b31_io import REG, payload, parse, chunk_volume
    rx, rz = args
    rn = f'r.{rx}.{rz}.mca'
    p = WS/'백업/06-1'/rn
    out = {k: np.zeros((512, 512), bool) for k in ('art', 'hlog', 'mush', 'trunk')}
    artY = np.full((512, 512), -64, np.int16); loglow = np.full((512, 512), 999, np.int16)
    if not p.exists(): return rx, rz, out, artY, loglow
    raw = p.read_bytes()
    lut = {}
    def tables():
        n = len(REG.names)
        if lut.get('n') == n: return lut
        nm = REG.names; ks = REG.keys
        lut['art'] = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
        lut['hlog'] = np.array([(a.endswith('_log') or a.endswith('_wood')) and ('axis=x' in k or 'axis=z' in k) for a, k in zip(nm, ks)])
        lut['vlog'] = np.array([(a.endswith('_log') or a.endswith('_wood')) and 'axis=y' in k for a, k in zip(nm, ks)])
        lut['mush'] = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
        lut['ground'] = np.array([not (a.endswith('air') or a in ('water', 'lava') or 'leaves' in a or a.endswith('_log') or a.endswith('_wood')) for a in nm])
        lut['n'] = n
        return lut
    for i in range(1024):
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl)
        v = chunk_volume(root)[104:364]      # Y40..299
        L = tables()
        cx, cz = (i % 32)*16, (i//32)*16
        a = L['art'][v]
        out['art'][cz:cz+16, cx:cx+16] = a.any(0)
        if a.any():
            yy = 259-np.argmax(a[::-1], axis=0)
            artY[cz:cz+16, cx:cx+16] = np.where(a.any(0), yy+40, -64)
        out['hlog'][cz:cz+16, cx:cx+16] = L['hlog'][v].any(0)
        out['mush'][cz:cz+16, cx:cx+16] = L['mush'][v].any(0)
        vl = L['vlog'][v]; gr = L['ground'][v]
        out['trunk'][cz:cz+16, cx:cx+16] = (vl[1:] & gr[:-1]).any(0)
        al_ = L['vlog'][v] | L['hlog'][v]
        lo = np.where(al_.any(0), np.argmax(al_, axis=0)+40, 999)
        loglow[cz:cz+16, cx:cx+16] = lo
    return rx, rz, out, artY, loglow
def main():
    t0 = time.time()
    h, w = Z1-Z0, X1-X0
    A = {k: np.zeros((h, w), bool) for k in ('art', 'hlog', 'mush', 'trunk')}
    AY = np.full((h, w), -64, np.int16); LL = np.full((h, w), 999, np.int16)
    with Pool(8) as pool:
        for rx, rz, o, ay, ll in pool.imap_unordered(scan, RS):
            sz, sx = slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0)
            for k in A: A[k][sz, sx] = o[k]
            AY[sz, sx] = ay; LL[sz, sx] = ll
    B = {k: np.zeros((6144, 6144), bool) for k in ('B_LOCK', 'B_LMK', 'B_TZ', 'B_EDIT')}
    PKG = np.zeros((6144, 6144), np.uint8)
    for i, st in enumerate(('05-0B1', '05-0B1b', '05-0B2', '05-0B3'), 1):
        E = np.load(ED/f'{st}_경계.npz'); D = np.load(ED/f'{st}_설계.npz')
        wx0, wz0, wx1, wz1 = [int(v) for v in E['창']]
        hh, ww = D['LOCK'].shape
        print(st, '창', (wx0, wz0, wx1, wz1), D['LOCK'].shape)
        sz, sx = slice(wz0, wz0+hh), slice(wx0, wx0+ww)
        B['B_LOCK'][sz, sx] |= D['LOCK']; B['B_LMK'][sz, sx] |= D['LMK']; B['B_TZ'][sz, sx] |= E['시험구역']
        ed = D['EDIT'].astype(bool)
        B['B_EDIT'][sz, sx] |= ed; PKG[sz, sx][ed] = i
    B = {k: v[:h, :w] for k, v in B.items()}; PKG = PKG[:h, :w]
    np.savez_compressed(ED/'06-1_잠금.npz', 창=np.array([X0, Z0, X1, Z1]), artY=AY, loglow=LL, B_PKG=PKG, **A, **B)
    print('끝', f'{time.time()-t0:.0f}s', {k: int(v.sum()) for k, v in {**A, **B}.items()}, np.bincount(PKG.ravel()))
if __name__ == '__main__':
    main()
