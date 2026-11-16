"""07-0A 읽기만: 작업장 월드 상자 범위 열 판독.
ground(자연 지반 최상단: 돌·흙·모래·얼음 등), top(모든 블록), fluid(물·용암 최상단, 지반 위), artc(인공 블록 수), arttop, artbot,
logc(나무 줄기·잎 수), surf(지반 최상단 블록 번호), bio(지반 높이 바이옴 번호)
출력 Editing/07-0A_작업장_<이름>.npz
실행: python -I Source/07-0A_작업장판독.py 늪 1200 2400 3800 4800
"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import *

def read(tag, x0, x1, z0, z1):
    t0 = time.time(); W = x1-x0+1; H = z1-z0+1
    ground = np.full((H, W), -64, np.int16); top = ground.copy(); fluid = ground.copy(); arttop = ground.copy(); artbot = np.full((H, W), 999, np.int16)
    artc = np.zeros((H, W), np.int32); logc = np.zeros((H, W), np.int32); surf = np.zeros((H, W), np.int32); bio = np.zeros((H, W), np.int16)
    keys = []; kid = {}; bnames = []; bid = {}
    for rx in range(x0 >> 9, (x1 >> 9)+1):
        for rz in range(z0 >> 9, (z1 >> 9)+1):
            f = dim(WORLD)/f'r.{rx}.{rz}.mca'
            if not f.exists(): continue
            for i, root in chunks(f):
                cx, cz = root['xPos']*16, root['zPos']*16
                if cx+15 < x0 or cx > x1 or cz+15 < z0 or cz > z1: continue
                g = np.full((16, 16), -64, np.int16); tp = g.copy(); fl = g.copy(); at = g.copy(); ab = np.full((16, 16), 999, np.int16)
                ac = np.zeros((16, 16), np.int32); lc = ac.copy(); sf = ac.copy(); bi = np.zeros((16, 16), np.int16)
                gfound = np.zeros((16, 16), bool)
                for s in sorted(root.get('sections', []), key=lambda s: -s['Y']):
                    bs = s.get('block_states')
                    if not bs: continue
                    pal = [state_key(e) for e in bs['palette']]
                    cats = np.array([cat(k) for k in pal], np.int8)
                    if (cats == 0).all(): continue
                    gi = np.array([kid.setdefault(k, len(kid)) for k in pal], np.int32)
                    if len(keys) < len(kid): keys.extend(sorted(set(kid)-set(keys), key=kid.get))
                    ids = (np.zeros(4096, np.int32) if len(pal) == 1 else unpack(bs['data'], len(pal))).reshape(16, 16, 16)
                    c = cats[ids]; yb = s['Y']*16; ly = np.arange(16)[:, None, None]+yb
                    tp = np.maximum(tp, np.where(c != 0, ly, -64).max(0).astype(np.int16))
                    treep = np.array([short(k).endswith(('_log', '_leaves', '_wood')) and not short(k).startswith('stripped') for k in pal])
                    isa = (c == 9) & ~treep[ids]; ac += isa.sum(0)
                    if isa.any():
                        at = np.maximum(at, np.where(isa, ly, -64).max(0).astype(np.int16)); ab = np.minimum(ab, np.where(isa, ly, 999).min(0).astype(np.int16))
                    lc += (c == 3).sum(0) if False else np.isin(ids, np.nonzero([short(k).endswith(('_log', '_leaves')) for k in pal])[0]).sum(0)
                    flm = np.where(c == 2, ly, -64).max(0).astype(np.int16)
                    fl = np.where((fl == -64) & ~gfound & (flm > -64), flm, fl)
                    gm = np.where(c == 1, ly, -64).max(0).astype(np.int16)
                    new = (~gfound) & (gm > -64)
                    if new.any():
                        # 그 높이의 블록 번호
                        yy = (gm-yb).clip(0, 15); zz, xx = np.indices((16, 16))
                        sf[new] = gi[ids[yy, zz, xx]][new]; g[new] = gm[new]; gfound |= new
                        if 'biomes' in s:
                            bp = s['biomes']['palette']
                            if len(bp) == 1: bv = np.zeros(64, np.int32)
                            else:
                                bits = max(1, int(np.ceil(np.log2(len(bp))))); per = 64//bits; idx = np.arange(64)
                                bv = ((s['biomes']['data'][idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)).astype(np.int32)
                            bgl = np.array([bid.setdefault(b, len(bid)) for b in bp], np.int16)
                            if len(bnames) < len(bid): bnames.extend(sorted(set(bid)-set(bnames), key=bid.get))
                            b3 = bgl[bv].reshape(4, 4, 4)
                            bi[new] = b3[(yy//4).clip(0, 3), zz//4, xx//4][new]
                sl_src = (slice(max(z0-cz, 0), min(z1-cz, 15)+1), slice(max(x0-cx, 0), min(x1-cx, 15)+1))
                sl_dst = (slice(max(cz-z0, 0), max(cz-z0, 0)+sl_src[0].stop-sl_src[0].start), slice(max(cx-x0, 0), max(cx-x0, 0)+sl_src[1].stop-sl_src[1].start))
                for A, B in ((ground, g), (top, tp), (fluid, fl), (arttop, at), (artbot, ab), (artc, ac), (logc, lc), (surf, sf), (bio, bi)):
                    A[sl_dst] = B[sl_src]
            print(tag, f.name, f'{time.time()-t0:.0f}s', flush=True)
    np.savez_compressed(WS/f'Editing/07-0A_작업장_{tag}.npz', X0=x0, Z0=z0, ground=ground, top=top, fluid=fluid, arttop=arttop, artbot=artbot,
                        artc=artc, logc=logc, surf=surf, bio=bio, keys=np.array(keys), bnames=np.array(bnames))

if __name__ == '__main__':
    a = sys.argv; read(a[1], *map(int, a[2:6]))
