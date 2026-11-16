"""06-9 ⑤ 쌍둥이산 높이 눈(설계, 바이옴만). r.3.7 의 3D 바이옴(백업/06-9)에서
눈 바닥이 없는 4칸 칸의 Y≥100 층 중 실제로 눈이 오는 높이(노이즈 여유 +8)의 추운 바이옴(windswept_hills 등)을
둘레 따뜻한 땅 바이옴(지면 층 기준 비틀린 최근접: stony_peaks·meadow 등)으로 바꾼다.
지면 높이: 쌍둥이 상자 안은 06-9 설계 후 높이(Editing/06-9_편집_쌍둥이.npz H1), 밖은 WORLD_SURFACE.
출력: Editing/06-9_쌍둥이눈.npz (NB (128,128,96), x0,z0), Editing/06-9_쌍둥이눈_이름.json, QA/06-9_쌍둥이눈.json
실행: python -I Source/06-9_설계_쌍둥이눈.py [후]"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
from b69 import read3d, tables, snowing, st, LY, snow_cells
RS = ['r.3.7']
NOSRC = ('river', 'ocean', 'beach', 'shore', 'swamp', 'cave', 'deep_dark')
def main():
    t0 = time.time()
    after = len(sys.argv) > 1 and sys.argv[1] == '후'
    src = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region' if after else WS/'백업/06-9'
    B, names, HS, (x0, z0) = read3d(RS, src, procs=1)
    HS = HS.astype(np.int32)
    if not after:
        Z = np.load(ED/'06-9_편집_쌍둥이.npz', allow_pickle=True); bx = Z['box']; H1 = Z['H1'].astype(np.int32)
        HS[bx[1]-z0:bx[3]-z0, bx[0]-x0:bx[2]-x0] = np.maximum(HS[bx[1]-z0:bx[3]-z0, bx[0]-x0:bx[2]-x0]*0+H1, H1)
    h4 = HS.reshape(128, 4, 128, 4).max((1, 3))
    temp, prec = tables(names)
    Sm = snowing(B, names, margin=8)
    cand = (Sm & (LY[None, None, :] >= 100)).any(2)
    zz, xx = np.nonzero(cand)
    SC = snow_cells(src, [(int(x+x0//4), int(z+z0//4)) for z, x in zip(zz, xx)])
    scell = np.zeros((128, 128), bool)
    for (a, c), v in SC.items(): scell[c-z0//4, a-x0//4] = v
    above = LY[None, None, :] > h4[..., None]
    S0 = snowing(B, names, margin=0)
    hit0 = (S0 & above & ~scell[..., None])
    u, c = np.unique(B[hit0], return_counts=True)
    res = dict(눈바닥없는칸_지면위_눈오는층칸=int(hit0.sum()), 기둥=int(hit0.any(2).sum()), 바이옴={st(names[k]): int(v) for k, v in zip(u, c)},
               Y110위_windswept층칸=int((hit0 & (LY[None, None, :] >= 110) & (np.array([st(n) for n in names]+['']*(256-len(names)))[B] == 'windswept_hills')).sum()),
               눈바닥칸=int(scell.sum()))
    if after:
        (QA/'06-9_쌍둥이눈_후.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8'); print(res); return
    FIX = Sm & (LY[None, None, :] >= 100) & (LY[None, None, :] >= h4[..., None]-4) & ~scell[..., None]     # 지면 층과 그 위만(땅속 층은 그대로)
    lg = np.clip((h4+64)//4, 0, 95)
    bg = np.take_along_axis(B, lg[..., None], 2)[..., 0]
    bad_src = np.array([any(k in st(n) for k in NOSRC) for n in names]+[True]*(256-len(names)))
    warm = (bg != 255) & prec[bg] & (temp[bg] > 0.3) & ~bad_src[bg]
    _, (iz, ix) = nd.distance_transform_edt(~warm, return_indices=True)
    rng = np.random.default_rng(69051)
    wz = nd.gaussian_filter(rng.standard_normal(warm.shape), 4); wz *= 4/(wz.std()+1e-9)
    wx = nd.gaussian_filter(rng.standard_normal(warm.shape), 4); wx *= 4/(wx.std()+1e-9)
    gz, gx = np.mgrid[0:128, 0:128]
    z2 = np.clip(np.round(gz+wz), 0, 127).astype(int); x2 = np.clip(np.round(gx+wx), 0, 127).astype(int)
    srcb = bg[iz[z2, x2], ix[z2, x2]]
    okb = prec[srcb] & (temp[srcb] > 0.3) & ~bad_src[srcb]
    srcb = np.where(okb, srcb, bg[iz, ix])
    NB = np.full(B.shape, 255, np.uint8)
    NB[FIX] = np.broadcast_to(srcb[..., None], B.shape)[FIX]
    B2 = np.where(NB != 255, NB, B)
    hit1 = snowing(B2, names, margin=0) & above & ~scell[..., None]
    u, c = np.unique(B[FIX], return_counts=True); u2, c2 = np.unique(NB[FIX], return_counts=True)
    res.update(바꾼층칸=int(FIX.sum()), 바꾼기둥=int(FIX.any(2).sum()), 바꾼바이옴_전={st(names[k]): int(v) for k, v in zip(u, c)},
               바꾼바이옴_후={st(names[k]): int(v) for k, v in zip(u2, c2)}, 설계후_눈바닥없는칸_지면위_눈오는층칸=int(hit1.sum()))
    np.savez_compressed(ED/'06-9_쌍둥이눈.npz', NB=NB, x0=x0, z0=z0)
    (ED/'06-9_쌍둥이눈_이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
    (QA/'06-9_쌍둥이눈.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(res, ensure_ascii=False), f'{time.time()-t0:.0f}s')
if __name__ == '__main__':
    main()
