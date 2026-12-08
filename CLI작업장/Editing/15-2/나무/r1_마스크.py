"""15-2 나무 배정: 지역 범위 마스크(읽기만). 15-1 모자이크(바이옴 4칸·땅 높이)로 정한다.
 - 황혼: beartycoon 단풍 바이옴 6종 ∩ 상자 x2030–3539 z850–1989, 단 분화구 안쪽 바닥(가운데 들)은 뺌.
 - 엘프: 숲·짙은 숲·꽃 숲 바이옴 ∩ 굽은 둘레(북 z≈2000, 동 x≈1660, 남 z≈3500, 쌍둥이산 x1318↑ z3410↑ 뺌), 거목 원(1040,2880 r200) 뺌.
   둘레는 노이즈로 굽히고, 안쪽 40칸에 걸쳐 밀도를 0→1로 올림(바이옴 4칸 계단·곧은 선이 나무 줄로 보이지 않게).
출력: 마스크_<지역>.npz (origin x0,z0 · M uint8 0–255 = 밀도 배율(황혼은 0/255)) + 범위그림_<지역>.png"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
HERE = Path(__file__).resolve().parent
d = np.load(WS/'Editing/15-1/모자이크_후.npz')
bn = [str(s) for s in d['bnames']]; g4 = d['gbio']; HG = d['hg']; HF = d['hf']
def bio(x0, z0, x1, z1):
    a = g4[z0//4:(z1+3)//4, x0//4:(x1+3)//4]
    return np.repeat(np.repeat(a, 4, 0), 4, 1)[z0 % 4:z0 % 4+(z1-z0), x0 % 4:x0 % 4+(x1-x0)]
def noise(shape, scale, seed):
    r = np.random.RandomState(seed); n = r.randn(shape[0]//scale+3, shape[1]//scale+3)
    n = nd.zoom(n, scale, order=3)[:shape[0], :shape[1]]
    return n/np.abs(n).max()

def twilight():
    x0, z0, x1, z1 = 2030, 850, 3540, 1990
    B = bio(x0, z0, x1, z1)
    tw = np.isin(B, [bn.index(n) for n in bn if n.startswith('beartycoon:')])
    # 분화구 바닥: 중심에서 사방으로 능선(가장 높은 곳)을 찾아 그 안쪽
    H = nd.gaussian_filter(HG[z0:z1, x0:x1].astype(np.float32), 6)
    cx, cz = 2800-x0, 1440-z0
    ang = np.linspace(-np.pi, np.pi, 360, endpoint=False); crest = np.zeros(360)
    for i, a in enumerate(ang):
        rr = np.arange(150, 650); xs = (cx+rr*np.cos(a)).astype(int); zs = (cz+rr*np.sin(a)).astype(int)
        ok = (xs >= 0) & (xs < H.shape[1]) & (zs >= 0) & (zs < H.shape[0])
        hv = np.where(ok, H[zs.clip(0, H.shape[0]-1), xs.clip(0, H.shape[1]-1)], -1)
        crest[i] = rr[np.argmax(hv)]
    cr = nd.median_filter(crest, 15, mode='wrap'); cr = nd.uniform_filter1d(cr, 9, mode='wrap')
    zz, xx = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    A = np.arctan2(zz-cz, xx-cx); R = np.hypot(zz-cz, xx-cx)
    ci = ((A+np.pi)/(2*np.pi)*360).astype(int) % 360
    inside = R < cr[ci]-12
    # 바닥 = 능선 안쪽이면서 평평한 낮은 땅(Y≤102). 호수 덩어리와 이어진 것만, 구멍 메우고 굽게
    ell = ((xx-cx)/400.)**2+((zz-cz)/320.)**2 < 1   # 능선 고리(동서 x2400–3200, 남북 z1120–1760). 남쪽 길 골짜기로 새지 않게
    low = inside & ell & (H <= 102)
    lab, n = nd.label(low); keep = lab == lab[cz, cx]
    keep = nd.binary_fill_holes(keep)
    basin = nd.gaussian_filter(keep.astype(np.float32), 8) > 0.5
    M = tw & ~basin
    print('황혼 능선 반지름(도마다 0,90,180,270)', [int(cr[k]) for k in (180, 270, 0, 90)], '바닥 칸', int((tw & basin).sum()), '범위 칸', int(M.sum()))
    np.savez_compressed(HERE/'마스크_황혼.npz', origin=np.array([x0, z0]), M=(M*255).astype(np.uint8), BASIN=basin, TW=tw,
                        crest=cr, center=np.array([2800, 1440]))
    return x0, z0, M, basin, tw

def elf():
    x0, z0, x1, z1 = 150, 1900, 1800, 3620
    B = bio(x0, z0, x1, z1)
    fo = np.isin(B, [bn.index(n) for n in ('minecraft:dark_forest', 'minecraft:forest', 'minecraft:flower_forest')])
    zz, xx = np.mgrid[z0:z1, x0:x1]
    n1 = noise(fo.shape, 96, 11)*60; n2 = noise(fo.shape, 128, 12)*90; n3 = noise(fo.shape, 96, 13)*60; n4 = noise(fo.shape, 48, 14)*30
    box = (zz >= 2010+n1) & (xx < 1620+n2) & (zz < 3490+n3) & ~((xx >= 1318+n4) & (zz >= 3410+n4))
    giant = np.hypot(xx-1040, zz-2880) < 200
    S = fo & box & ~giant
    # 바이옴 4칸 계단을 굽게: 흐리게 한 뒤 다시 자름
    Sf = nd.gaussian_filter(S.astype(np.float32), 6) > 0.5
    Sf &= ~giant
    dist = nd.distance_transform_edt(Sf)
    fade = np.clip(dist/70+noise(fo.shape, 48, 15)*0.3, 0, 1)*Sf
    print('엘프 범위 칸', int(Sf.sum()), '밀도 배율 평균', round(float(fade[Sf].mean()), 3))
    np.savez_compressed(HERE/'마스크_엘프.npz', origin=np.array([x0, z0]), M=(fade*255).astype(np.uint8), GIANT=giant)
    return x0, z0, fade, giant

def pic(nm, x0, z0, M, extra):
    h, w = M.shape
    hg = HG[z0:z0+h, x0:x0+w].astype(np.float32); hf = HF[z0:z0+h, x0:x0+w]
    dx = np.gradient(hg, axis=1); dz = np.gradient(hg, axis=0); sh = np.clip(0.8+(-dx-dz)*0.06, 0.4, 1.2)
    t = np.clip((hg-60)/160, 0, 1)
    col = np.stack([0.45+0.4*t, 0.5+0.35*t, 0.4+0.4*t], -1)*255*sh[..., None]
    m = M.astype(np.float32)/255 if M.dtype != bool else M.astype(np.float32)
    col = col*(1-0.35*m[..., None])+np.array([20, 170, 30])*0.35*m[..., None]
    col[(m == 0)] *= 0.75
    for k, (mask, c) in extra.items(): col[mask] = col[mask]*0.5+np.array(c)*0.5
    ed = (m > 0) & ~nd.binary_erosion(m > 0, iterations=2); col[ed] = (230, 0, 0)
    col[hf > hg] = (60, 90, 210)
    R = np.load(WS/'Editing/15-2/조사/road_all.npy')[z0:z0+h, x0:x0+w]; col[R] = (255, 220, 0)
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)); D = ImageDraw.Draw(im)
    for b in json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8')):
        a, c, e, f = b['box'][:4]
        if e < x0 or a > x0+w or f < z0 or c > z0+h: continue
        D.rectangle([a-x0, c-z0, e-x0, f-z0], outline=(220, 0, 0))
    for gx in range((x0//128+1)*128, x0+w, 128): D.line([gx-x0, 0, gx-x0, h], fill=(0, 0, 0))
    for gz in range((z0//128+1)*128, z0+h, 128): D.line([0, gz-z0, w, gz-z0], fill=(0, 0, 0))
    for gx in range((x0//128+1)*128, x0+w, 256): D.text((gx-x0+2, 2), str(gx), fill=(0, 0, 0))
    for gz in range((z0//128+1)*128, z0+h, 256): D.text((2, gz-z0+2), str(gz), fill=(0, 0, 0))
    im.save(HERE/f'범위그림_{nm}.png'); print(HERE/f'범위그림_{nm}.png', im.size)

if __name__ == '__main__':
    x0, z0, M, basin, tw = twilight()
    pic('황혼', x0, z0, M, {'b': (tw & basin, (200, 120, 0))})
    x0, z0, F, giant = elf()
    pic('엘프', x0, z0, F, {'g': (giant, (200, 0, 200))})
