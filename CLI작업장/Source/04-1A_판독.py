"""04-1A 바람 고원 판독 (읽기 전용, 월드 쓰기 없음).
작업장 월드(03-2B2 직후)와 바람 원본 B3 월드를 같은 판독기(03-2A_판독.scan_region)로 읽고,
진입로 구조를 찾기 위한 3D 정보(사다리·인공 블록·지하 공기)를 열 단위로 모은다.

좌표: W07 월드 = B3 로컬 + (4104, 1054)  (통합월드_W07/Source/02_oldwind.py, 아래에서 높이 대조로 재확인)
범위: 월드 X 4104–5896, Z 1054–2846 (B3 캔버스 1792²)
출력:
  Editing/04-1A_판독.npz  : ws_g, ws_top, ws_gid, ws_fl, b3_g, b3_gid, b3_fl (1792×1792, [z,x] 로컬) +
                            lad_n, lad_lo, lad_hi, art_n, art_hi, cave_n, cave_lo, cave_hi (작업장) + b3_* 같은 것
  Editing/04-1A_판독_이름.json : 블록 이름 목록(작업장/B3)
  Editing/04-1A_인공블록.npy : 작업장 인공 블록 좌표 (x,y,z,종류) 월드 좌표
실행: python -I Source/04-1A_판독.py
"""
import sys, json, time, importlib.util
from pathlib import Path
import numpy as np
from multiprocessing import Pool

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; ROOT = WS.parent
REG_WS = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
REG_B3 = ROOT/'바람마을/BearTycoon_B3_Wind/Minecraft/BearTycoon_B3_Wind/dimensions/minecraft/overworld/region'
OX, OZ = 4104, 1054
N = 1792
ART = {  # 진입로·다리 인공 블록 종류
    'ladder': 1, 'spruce_planks': 2, 'spruce_slab': 2, 'spruce_stairs': 2, 'spruce_fence': 3, 'oak_fence': 3, 'dark_oak_fence': 3,
    'stone_bricks': 4, 'stone_brick_stairs': 4, 'stone_brick_slab': 4, 'mossy_stone_bricks': 4, 'cracked_stone_bricks': 4, 'chiseled_stone_bricks': 4,
    'cobblestone_wall': 5, 'stone_brick_wall': 5, 'lantern': 6, 'torch': 6, 'wall_torch': 6, 'dirt_path': 7,
    'smooth_stone': 8, 'smooth_stone_slab': 8, 'polished_andesite': 8, 'polished_andesite_slab': 8, 'andesite_slab': 8,
    'dark_oak_planks': 2, 'dark_oak_slab': 2, 'oak_planks': 2, 'oak_slab': 2, 'iron_bars': 5, 'vine': 9, 'scaffolding': 1,
}
_pan = None
def pan():
    global _pan
    if _pan is None:
        spec = importlib.util.spec_from_file_location('pan', WS/'Source/03-2A_판독.py'); _pan = importlib.util.module_from_spec(spec); spec.loader.exec_module(_pan)
    return _pan

def scan3d(args):
    """열마다 사다리·인공 블록·지하 공기(Y64 이상, 그 열 최상단 고체 아래)."""
    which, rx, rz = args
    P = pan()
    path = (REG_WS if which == 'ws' else REG_B3)/f'r.{rx}.{rz}.mca'
    S = 512
    out = {k: np.zeros((S, S), np.int16) for k in ('lad_n', 'art_n', 'cave_n')}
    out.update({k: np.full((S, S), -64, np.int16) for k in ('lad_lo', 'lad_hi', 'art_hi', 'cave_lo', 'cave_hi', 'solid_hi')})
    pts = []
    if not path.exists(): return which, rx, rz, None, None
    raw = path.read_bytes()
    for root in P.chunks(raw):
        cx, cz = root['xPos'], root['zPos']
        lx0, lz0 = (cx-rx*32)*16, (cz-rz*32)*16
        if not (0 <= lx0 < S and 0 <= lz0 < S): continue
        vol = np.zeros((384, 16, 16), np.int8)  # 0 공기, 1 고체, 2 유체, 3 식물/소품, 10+ 인공
        for s in root['sections']:
            bs = s.get('block_states')
            if not bs: continue
            n = s['Y']+4
            if not 0 <= n < 24: continue
            pal = [p['Name'].split(':')[-1] for p in bs['palette']]
            code = []
            for nm in pal:
                if nm in ART: code.append(10+ART[nm])
                else:
                    k = P.kind_of(nm); code.append({0: 0, 1: 3, 2: 2, 3: 1}[k])
            code = np.array(code, np.int8)
            if len(pal) == 1: ids = np.zeros(4096, np.int32)
            else: ids = P.unpack(bs['data'], len(pal), 4096, 4)
            vol[n*16:n*16+16] = code[ids].reshape(16, 16, 16)
        ys = np.arange(384)[:, None, None]-64
        solid = (vol == 1) | (vol >= 10) & (vol != 11) & (vol != 16) & (vol != 19)
        shi = np.where(solid.any(0), 383-np.argmax(solid[::-1], 0)-64, -64)
        lad = vol == 11
        art = vol >= 10
        sl = np.s_[lz0:lz0+16, lx0:lx0+16]
        out['lad_n'][sl] = lad.sum(0).T if False else lad.sum(0)
        out['lad_lo'][sl] = np.where(lad.any(0), np.argmax(lad, 0)-64, -64)
        out['lad_hi'][sl] = np.where(lad.any(0), 383-np.argmax(lad[::-1], 0)-64, -64)
        out['art_n'][sl] = art.sum(0)
        out['art_hi'][sl] = np.where(art.any(0), 383-np.argmax(art[::-1], 0)-64, -64)
        cave = (vol == 0) & (ys >= 64) & (ys < shi[None]-0)
        out['cave_n'][sl] = cave.sum(0)
        out['cave_lo'][sl] = np.where(cave.any(0), np.argmax(cave, 0)-64, -64)
        out['cave_hi'][sl] = np.where(cave.any(0), 383-np.argmax(cave[::-1], 0)-64, -64)
        out['solid_hi'][sl] = shi
        if which == 'ws':
            yy, zz, xx = np.nonzero(art & (vol != 17) & (vol != 19))   # 흙길·덩굴 제외
            for y, z, x in zip(yy, zz, xx):
                pts.append((cx*16+x, y-64, cz*16+z, int(vol[y, z, x])-10))
    return which, rx, rz, out, np.array(pts, np.int16).reshape(-1, 4)

def scan2d(args):
    which, rx, rz = args
    P = pan()
    P.REGION = REG_WS if which == 'ws' else REG_B3
    r = P.scan_region((rx, rz))
    return which, r

def main():
    t0 = time.time()
    # 월드 범위 → 리전
    jobs_ws = [('ws', rx, rz) for rx in range(OX//512, (OX+N-1)//512+1) for rz in range(OZ//512, (OZ+N-1)//512+1)]
    jobs_b3 = [('b3', rx, rz) for rx in range(4) for rz in range(4)]
    big = {w: {k: None for k in ()} for w in ('ws', 'b3')}
    def canvas(fill, dt): return np.full((3072, 3072), fill, dt)
    A = {}
    names = {'ws': {'air': 0}, 'b3': {'air': 0}}
    pts_all = []
    with Pool(8) as pool:
        for which, res in pool.imap_unordered(scan2d, jobs_ws+jobs_b3):
            rx, rz, data = res
            if data is None: continue
            g, gid, cov, fl, flv, top, tid, bio, ln, lb = data
            lut = np.array([names[which].setdefault(n, len(names[which])) for n in ln], np.uint16)
            for k, v, f in (('g', g, -64), ('top', top, -64), ('gid', lut[gid], 0), ('fl', fl, -64), ('cov', lut[cov], 0)):
                key = which+'_'+k
                if key not in A: A[key] = canvas(f, v.dtype if k not in ('gid', 'cov') else np.uint16)
                r0x, r0z = R0[which]
                A[key][(rz-r0z)*512:(rz-r0z)*512+512, (rx-r0x)*512:(rx-r0x)*512+512] = v
        print('2D 끝', f'{time.time()-t0:.0f}s', flush=True)
        for which, rx, rz, out, pts in pool.imap_unordered(scan3d, jobs_ws+jobs_b3):
            if out is None: continue
            for k, v in out.items():
                key = which+'_'+k
                if key not in A: A[key] = canvas(-64 if k.endswith(('lo', 'hi')) else 0, np.int16)
                r0x, r0z = R0[which]
                A[key][(rz-r0z)*512:(rz-r0z)*512+512, (rx-r0x)*512:(rx-r0x)*512+512] = v
            if which == 'ws' and len(pts): pts_all.append(pts)
        print('3D 끝', f'{time.time()-t0:.0f}s', flush=True)
    res = {}
    for k, v in A.items():
        if k.startswith('ws_'): res[k] = v[OZ-(OZ//512)*512:OZ-(OZ//512)*512+N, OX-(OX//512)*512:OX-(OX//512)*512+N]
        else: res[k] = v[:N, :N]
    np.savez_compressed(ED/'04-1A_판독.npz', **res)
    (ED/'04-1A_판독_이름.json').write_text(json.dumps({w: sorted(names[w], key=names[w].get) for w in names}, ensure_ascii=False), encoding='utf8')
    P = np.concatenate(pts_all) if pts_all else np.zeros((0, 4), np.int16)
    np.save(ED/'04-1A_인공블록.npy', P)
    print('끝', f'{time.time()-t0:.0f}s', len(P))

if __name__ == '__main__':
    main()
