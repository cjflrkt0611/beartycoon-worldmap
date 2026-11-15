"""03-3E 잠금 조사(읽기만): 판독 창 24리전(백업/03-3E 우선, 없으면 작업장)을 3D로 읽어 열 단위 잠금 지도.
art  : 인공 블록(건물·다리·제단·길·장식)이 Y40–300 어디든 있는 열
hlog : 가로 통나무(axis=x|z, 쓰러진 통나무·통나무 다리)
mush : 큰 버섯 블록
trunk: 나무 줄기 밑동(세로 통나무, 아래가 통나무 아닌 고체)
출력: Editing/03-3E_잠금.npz
실행: python -I Source/03-3E_잠금조사.py"""
import sys, time
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
X0, Z0, X1, Z1 = 512, 2048, 2560, 5120
RS = [(rx, rz) for rx in range(1, 5) for rz in range(4, 10)]
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
def scan(args):
    from b31_io import REG, payload, parse, chunk_volume
    rx, rz = args
    rn = f'r.{rx}.{rz}.mca'
    p = WS/'백업/03-3E'/rn
    if not p.exists(): p = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'/rn
    out = {k: np.zeros((512, 512), bool) for k in ('art', 'hlog', 'mush', 'trunk')}
    artY = np.full((512, 512), -64, np.int16)
    if not p.exists(): return rx, rz, out, artY
    raw = p.read_bytes()
    lut = {}
    def tables():
        n = len(REG.names)
        if lut.get('n') == n: return lut
        nm = REG.names; ks = REG.keys
        lut['art'] = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
        lut['hlog'] = np.array([(a.endswith('_log') or a.endswith('_wood')) and ('axis=x' in k or 'axis=z' in k) for a, k in zip(nm, ks)])
        lut['vlog'] = np.array([(a.endswith('_log') or a.endswith('_wood')) and 'axis=y' in k for a, k in zip(nm, ks)])
        lut['log'] = np.array([(a.endswith('_log') or a.endswith('_wood')) for a in nm])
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
        base = vl[1:] & gr[:-1]
        out['trunk'][cz:cz+16, cx:cx+16] = base.any(0)
    return rx, rz, out, artY
def main():
    t0 = time.time()
    h, w = Z1-Z0, X1-X0
    A = {k: np.zeros((h, w), bool) for k in ('art', 'hlog', 'mush', 'trunk')}
    AY = np.full((h, w), -64, np.int16)
    with Pool(8) as pool:
        for rx, rz, o, ay in pool.imap_unordered(scan, RS):
            sz, sx = slice(rz*512-Z0, rz*512+512-Z0), slice(rx*512-X0, rx*512+512-X0)
            for k in A: A[k][sz, sx] = o[k]
            AY[sz, sx] = ay
    np.savez_compressed(WS/'Editing/03-3E_잠금.npz', 창=np.array([X0, Z0, X1, Z1]), artY=AY, **A)
    print('끝', f'{time.time()-t0:.0f}s', {k: int(v.sum()) for k, v in A.items()})
if __name__ == '__main__':
    main()
