"""06-9 ④ 화산 악지 비 통일(설계, 바이옴만). 백업/06-9 의 r.0.0–r.3.3 3D 바이옴을 읽어,
화산 범위 [256,227,1940,2010] 안의 비 안 오는 바이옴(강수 없음: badlands·desert·savanna 등) 칸(모든 층)을
둘레의 따뜻하고 비 오는 땅 바이옴(비틀린 최근접, 지면 층 기준)으로 바꾼다. 추운 바이옴(기온 ≤0.3, windswept 등)은 출처에서 뺀다.
출력: Editing/06-9_화산비.npz (NB (512,512,96) uint8, 255 = 그대로, x0,z0), Editing/06-9_화산비_이름.json, QA/06-9_화산비.json
실행: python -I Source/06-9_설계_화산비.py [후]"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
from b69 import read3d, tables, snowing, st, LY
RS = [f'r.{x}.{z}' for x in range(4) for z in range(4)]
VX0, VZ0, VX1, VZ1 = 256, 227, 1940, 2010
NOSRC = ('river', 'ocean', 'beach', 'shore', 'swamp', 'cave', 'deep_dark')

def analyse(B, names, HS):
    temp, prec = tables(names)
    h4 = HS.reshape(512, 4, 512, 4).max((1, 3)).astype(np.int32)
    lg = np.clip((h4+64)//4, 0, 95)
    zz, xx = np.mgrid[0:512, 0:512]
    inV = (xx*4+2 >= VX0) & (xx*4+2 < VX1) & (zz*4+2 >= VZ0) & (zz*4+2 < VZ1)
    dry = ~prec[B] & (B != 255)
    above = LY[None, None, :] >= (h4[..., None]-3)        # 지면 층과 그 위
    dry_above = (dry & above & inV[..., None])
    sn = snowing(B, names, margin=0) & (LY[None, None, :] > h4[..., None]) & (LY[None, None, :] <= 200) & inV[..., None]
    return dict(h4=h4, lg=lg, inV=inV, dry=dry, dry_above=dry_above, snow=sn)

def main():
    t0 = time.time()
    after = len(sys.argv) > 1 and sys.argv[1] == '후'
    src = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region' if after else WS/'백업/06-9'
    B, names, HS, (x0, z0) = read3d(RS, src)
    assert (x0, z0) == (0, 0)
    A = analyse(B, names, HS)
    zz_, xx_ = np.nonzero(A['snow'].any(2))
    from b69 import snow_cells
    SC = snow_cells(src, list(zip(xx_.tolist(), zz_.tolist())))
    scell = np.zeros((512, 512), bool)
    for (x4, z4), v in SC.items(): scell[z4, x4] = v
    A['snow_nofloor'] = A['snow'] & ~scell[..., None]
    def cnt(a):
        u, c = np.unique(B[a], return_counts=True); return {st(names[k]): int(v) for k, v in zip(u, c)}
    res = dict(비안옴_지면위_층칸=int(A['dry_above'].sum()), 비안옴_지면위_기둥=int(A['dry_above'].any(2).sum()),
               비안옴_모든층_층칸=int((A['dry'] & A['inV'][..., None]).sum()), 비안옴_바이옴별=cnt(A['dry_above']),
               지면위_Y200아래_눈오는층칸_전체=int(A['snow'].sum()), 지면위_Y200아래_눈오는층칸_눈바닥없는칸=int(A['snow_nofloor'].sum()),
               눈바닥없는칸_눈오는기둥=[[int(x*4), int(z*4)] for z, x in zip(*np.nonzero(A['snow_nofloor'].any(2)))][:20],
               눈오는층_바이옴={**cnt(A['snow'])})
    if after:
        (QA/'06-9_화산비_후.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8'); print(res); return
    temp, prec = tables(names)
    bad_src = np.array([any(k in st(n) for k in NOSRC) for n in names]+[True]*(256-len(names)))
    bg = np.take_along_axis(B, A['lg'][..., None], 2)[..., 0]
    warm = (bg != 255) & prec[bg] & (temp[bg] > 0.3) & ~bad_src[bg]
    _, (iz, ix) = nd.distance_transform_edt(~warm, return_indices=True)
    rng = np.random.default_rng(69041)
    wz = nd.gaussian_filter(rng.standard_normal(warm.shape), 5); wz *= 6/(wz.std()+1e-9)
    wx = nd.gaussian_filter(rng.standard_normal(warm.shape), 5); wx *= 6/(wx.std()+1e-9)
    zz, xx = np.mgrid[0:512, 0:512]
    z2 = np.clip(np.round(zz+wz), 0, 511).astype(int); x2 = np.clip(np.round(xx+wx), 0, 511).astype(int)
    srcb = bg[iz[z2, x2], ix[z2, x2]]
    okb = (srcb != 255) & prec[np.minimum(srcb, 255)] & (temp[srcb] > 0.3) & ~bad_src[srcb]
    srcb = np.where(okb, srcb, bg[iz, ix])
    FIX = A['dry'] & A['inV'][..., None]
    SNOWFIX = A['snow_nofloor']                       # 원래 있던 눈 바닥 없는 높이 눈(지면 위–Y200) 층도 같은 출처로
    res['높이눈고침_층칸'] = int(SNOWFIX.sum()); res['높이눈고침_기둥'] = int(SNOWFIX.any(2).sum())
    FIX = FIX | SNOWFIX
    NB = np.full(B.shape, 255, np.uint8)
    NB[FIX] = np.broadcast_to(srcb[..., None], B.shape)[FIX]
    assert prec[NB[FIX]].all() and (temp[NB[FIX]] > 0.3).all()
    B2 = np.where(NB != 255, NB, B)
    A2 = analyse(B2, names, HS)
    u, c = np.unique(NB[FIX], return_counts=True)
    res.update(바꾼층칸=int(FIX.sum()), 바꾼기둥=int(FIX.any(2).sum()), 새바이옴={st(names[k]): int(v) for k, v in zip(u, c)},
               설계후_비안옴_지면위_층칸=int(A2['dry_above'].sum()), 설계후_눈오는층칸_전체=int(A2['snow'].sum()),
               설계후_눈오는층칸_눈바닥없는칸=int((A2['snow'] & ~scell[..., None]).sum()),
               바꾼칸중_눈오는층=int((A2['snow'] & FIX).sum()))
    rz, rx = np.nonzero(FIX.any(2))
    res['범위'] = [int(rx.min()*4), int(rz.min()*4), int(rx.max()*4+3), int(rz.max()*4+3)] if len(rx) else None
    lab, n = nd.label(FIX.any(2)); res['덩어리'] = int(n)
    res['리전별기둥'] = {f'r.{x}.{z}': int(FIX.any(2)[z*128:z*128+128, x*128:x*128+128].sum()) for x in range(4) for z in range(4) if FIX.any(2)[z*128:z*128+128, x*128:x*128+128].any()}
    np.savez_compressed(ED/'06-9_화산비.npz', NB=NB, x0=0, z0=0)
    (ED/'06-9_화산비_이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
    (QA/'06-9_화산비.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(res, ensure_ascii=False), f'{time.time()-t0:.0f}s')
if __name__ == '__main__':
    main()
