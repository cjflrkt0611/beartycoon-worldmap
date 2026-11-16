"""06-4 남쪽 비탈 높이 눈(읽기만 → 설계): 화산 창 r.0–3 × r.0–4 의 4칸 칸 3D 바이옴을 백업/06-4 에서 읽고,
눈 바닥 없는 칸에서 Y≥116 층 중 '실제로 눈이 오는 높이'의 추운 바이옴을 둘레 따뜻한 바이옴으로 바꾼다(바이옴만, 블록 0).
눈이 오는 높이: 기온(y) = 기본 기온 − (y − 80)·0.05/40 < 0.15 (바닐라 높이 기온 식, 온도 노이즈 ±8칸을 생각해 층 윗끝 +8로 잼). 강수 없는 바이옴 제외.
따뜻한 출처: 06-1 T12 와 같은 방식(칸의 지면 층 바이옴이 따뜻하면 그것, 아니면 비틀린 최근접 따뜻한 칸의 지면 층 바이옴).
출력: Editing/06-4_높이눈.npz (NB: (640,512,96) uint8 이름 번호, 255 = 그대로), Editing/06-4_높이눈_이름.json, QA/06-4_높이눈.json
실행: python -I Source/06-4_높이눈.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
RS = [f'r.{x}.{z}' for x in range(4) for z in range(5)]
def job(args):
    rn, src = args
    from b31_io import payload, parse, chunk_biomes, BIO as BREG
    raw = (Path(src)/(rn+'.mca')).read_bytes()
    out = np.full((128, 128, 96), -1, np.int32)
    for i in range(1024):
        cxl, czl = i % 32, i//32
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl); b = chunk_biomes(root).reshape(24, 4, 4, 4).transpose(2, 3, 0, 1).reshape(4, 4, 96)
        out[czl*4:czl*4+4, cxl*4:cxl*4+4] = b
    return rn, out, list(BREG.names)
def read3d(src):
    B = np.full((640, 512, 96), 255, np.uint8); NI = {}
    with Pool(8) as p:
        for rn, o, names in p.imap_unordered(job, [(r, str(src)) for r in RS]):
            rx, rz = map(int, rn.split('.')[1:3])
            lut = np.array([NI.setdefault(n, len(NI)) for n in names]+[255], np.uint8)
            B[rz*128:rz*128+128, rx*128:rx*128+128] = lut[o]
    return B, sorted(NI, key=NI.get)
def st(n): return n.split(':', 1)[1] if ':' in n else n
def snow_tables(names):
    BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
    temp = np.full(256, 9.0); prec = np.zeros(256, bool)
    for i, n in enumerate(names):
        b = BINFO.get(st(n))
        if b is not None: temp[i] = b['기온']; prec[i] = bool(b['강수'])
    return temp, prec
LY = np.arange(96)*4-64
def snowing(B, names, margin=8):
    temp, prec = snow_tables(names)
    ytop = (LY+3+margin)[None, None, :]
    t = temp[B]-np.maximum(ytop-80, 0)*0.05/40
    return (t < 0.15) & prec[B] & (B != 255)
def surface(tag):
    A = np.load(ED/f'06-4_{tag}판독.npz'); NM = json.loads((ED/f'06-4_{tag}이름.json').read_text(encoding='utf8'))
    gn = np.array(NM['블록'])[A['gid']]; cv = np.array(NM['블록'])[A['cov']]
    g = A['g'].astype(np.int32)
    snow = np.isin(gn, ['snow_block', 'powder_snow']) | (cv == 'snow')
    return g.reshape(640, 4, 512, 4), snow.reshape(640, 4, 512, 4).any((1, 3))
def count(B, names, g4, scell):
    gmax = g4.max((1, 3))
    S_ = snowing(B, names, margin=0)
    above = LY[None, None, :] > gmax[..., None]           # 지면보다 위 층(날 때 눈)
    hit = (S_ & above).any(2) & ~scell
    return hit, S_
def main():
    t0 = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == '후':
        B, names = read3d(WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region')
        g4, sc = surface('후'); hit, _ = count(B, names, g4, sc)
        zz, xx = np.nonzero(hit)
        out = dict(높이눈칸_후=int(hit.sum()), 자리예=[[int(x*4), int(z*4)] for x, z in list(zip(xx, zz))[:20]])
        (QA/'06-4_높이눈_후.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8'); print(out); return
    B, names = read3d(WS/'백업/06-4')
    g4, scell = surface('전')
    hit0, S_ = count(B, names, g4, scell)
    Sm = snowing(B, names, margin=8)
    FIX = Sm & (LY[None, None, :] >= 116) & ~scell[..., None]
    REGOK = np.zeros((640, 512), bool)               # 지시 범위 r.2.3·3.3·3.4 만(03-1 설산 리전은 손대지 않음)
    for rx, rz in ((2, 3), (3, 3), (3, 4)): REGOK[rz*128:rz*128+128, rx*128:rx*128+128] = True
    FIX &= REGOK[..., None]
    temp, prec = snow_tables(names)
    cold = (temp <= 0.3) & prec
    gmax = g4.max((1, 3)); lg = np.clip((gmax+64)//4, 0, 95)
    bg = np.take_along_axis(B, lg[..., None], 2)[..., 0]
    warm = (bg != 255) & ~cold[bg]
    _, (iz, ix) = nd.distance_transform_edt(~warm, return_indices=True)
    rng = np.random.default_rng(64041)
    wz = nd.gaussian_filter(rng.standard_normal(warm.shape), 5); wz *= 5/(wz.std()+1e-9)
    wx = nd.gaussian_filter(rng.standard_normal(warm.shape), 5); wx *= 5/(wx.std()+1e-9)
    zz, xx = np.mgrid[0:640, 0:512]
    z2 = np.clip(np.round(zz+wz), 0, 639).astype(int); x2 = np.clip(np.round(xx+wx), 0, 511).astype(int)
    src = bg[iz[z2, x2], ix[z2, x2]]
    src = np.where(cold[src] | (src == 255), bg[iz, ix], src)
    NB = np.full(B.shape, 255, np.uint8)
    NB[FIX] = np.broadcast_to(src[..., None], B.shape)[FIX]
    assert not cold[NB[FIX]].any()
    nbf = np.where(NB != 255, NB, B)
    hit1, _ = count(nbf, names, g4, scell)
    per = {}
    for rn in RS:
        rx, rz = map(int, rn.split('.')[1:3]); s = (slice(rz*128, rz*128+128), slice(rx*128, rx*128+128))
        if hit0[s].any() or FIX[s].any():
            ub = dict(zip(*np.unique(B[s][FIX[s]], return_counts=True))); un = dict(zip(*np.unique(NB[s][FIX[s]], return_counts=True)))
            hz, hx = np.nonzero(hit0[s])
            per[rn] = dict(높이눈칸_전=int(hit0[s].sum()), 높이눈칸_후=int(hit1[s].sum()), 바뀐층칸=int(FIX[s].sum()),
                           지면Y_범위=[int(gmax[s][hit0[s]].min()), int(gmax[s][hit0[s]].max())] if hit0[s].any() else None,
                           범위=[int(rx*512+hx.min()*4), int(rz*512+hz.min()*4), int(rx*512+hx.max()*4+3), int(rz*512+hz.max()*4+3)] if len(hx) else None,
                           바뀐바이옴_전={names[k]: int(v) for k, v in ub.items()}, 바뀐바이옴_후={names[k]: int(v) for k, v in un.items()})
    out = dict(설명='높이눈칸 = 눈 바닥 없는 4칸 칸 중 지면보다 위 층에 기온(y)<0.15(노이즈 여유 없이) 강수 바이옴이 있는 칸. 바꾼 층 = Y≥116 이고 노이즈 여유 +8로 잰 기온<0.15 인 층',
               합계=dict(높이눈칸_전=int(hit0.sum()), 높이눈칸_후=int(hit1.sum()), 바뀐층칸=int(FIX.sum()), 바뀐4칸기둥=int(FIX.any(2).sum())), 리전=per)
    np.savez_compressed(ED/'06-4_높이눈.npz', NB=NB)
    (ED/'06-4_높이눈_이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
    (QA/'06-4_높이눈.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    print(json.dumps(out, ensure_ascii=False)[:3000], f'{time.time()-t0:.0f}s')
if __name__ == '__main__':
    main()
