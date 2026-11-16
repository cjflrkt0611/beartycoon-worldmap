"""06-9 공용: 리전들의 3D 바이옴(4칸 칸)과 WORLD_SURFACE 높이를 읽는다(읽기만).
read3d(regs, src) → B (nz4, nx4, 96) uint8 이름 번호(255 = 없음), names, HS (nz, nx) int16 블록 단위 WORLD_SURFACE 맨 위 고체 y, (x0, z0)
"""
import sys, json
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; sys.path.insert(0, str(WS/'Source'))
LY = np.arange(96)*4-64

def _unpack_hm(b, bits=9):
    per = 64//bits
    w = np.frombuffer(b, '>u8').astype(np.uint64)
    idx = np.arange(256)
    return ((w[idx//per] >> ((idx % per)*bits).astype(np.uint64)) & np.uint64((1 << bits)-1)).astype(np.int32).reshape(16, 16)

def _job(args):
    rn, src = args
    from b31_io import payload, parse, chunk_biomes, BIO as BREG
    raw = (Path(src)/(rn+'.mca')).read_bytes()
    out = np.full((128, 128, 96), -1, np.int32)
    hs = np.full((512, 512), -999, np.int16)
    for i in range(1024):
        cxl, czl = i % 32, i//32
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl)
        b = chunk_biomes(root).reshape(24, 4, 4, 4).transpose(2, 3, 0, 1).reshape(4, 4, 96)
        out[czl*4:czl*4+4, cxl*4:cxl*4+4] = b
        hm = root.get('Heightmaps', (0, {}))[1]
        if 'WORLD_SURFACE' in hm:
            hs[czl*16:czl*16+16, cxl*16:cxl*16+16] = _unpack_hm(hm['WORLD_SURFACE'][1])-65
    return rn, out, list(BREG.names), hs

def read3d(regs, src, procs=8):
    xs = [int(r.split('.')[1]) for r in regs]; zs = [int(r.split('.')[2]) for r in regs]
    rx0, rz0 = min(xs), min(zs); nx = max(xs)-rx0+1; nz = max(zs)-rz0+1
    B = np.full((nz*128, nx*128, 96), 255, np.uint8); HS = np.full((nz*512, nx*512), -999, np.int16); NI = {}
    with Pool(procs) as p:
        for rn, o, names, hs in p.imap_unordered(_job, [(r, str(src)) for r in regs]):
            rx, rz = map(int, rn.split('.')[1:3]); rx -= rx0; rz -= rz0
            lut = np.array([NI.setdefault(n, len(NI)) for n in names]+[255], np.uint8)
            B[rz*128:rz*128+128, rx*128:rx*128+128] = lut[o]
            HS[rz*512:rz*512+512, rx*512:rx*512+512] = hs
    return B, sorted(NI, key=NI.get), HS, (rx0*512, rz0*512)

def snow_cells(src, cells4):
    """cells4: [(x4, z4)] 4칸 칸 목록 → {(x4,z4): 눈 바닥 여부}. 칸 16열 중 맨 위(공기 아님)가 snow/snow_block/powder_snow 인 열이 하나라도 있으면 True."""
    from b31_io import payload, parse, chunk_volume, REG
    bych = {}
    for (x4, z4) in cells4: bych.setdefault((x4//4, z4//4), []).append((x4, z4))
    raws = {}; out = {}
    snow_ids = None
    for (cx, cz), lst in bych.items():
        rn = f'r.{cx//32}.{cz//32}.mca'
        if rn not in raws: raws[rn] = (Path(src)/rn).read_bytes()
        pl = payload(raws[rn], 32*(cz % 32)+cx % 32)
        if pl is None:
            for c in lst: out[c] = False
            continue
        _, root = parse(pl); v = chunk_volume(root)
        nm = np.array(REG.names)
        air = np.isin(nm, ['air', 'cave_air', 'void_air'])
        sn = np.isin(nm, ['snow', 'snow_block', 'powder_snow'])
        na = ~air[v]
        top = 383-np.argmax(na[::-1], axis=0)
        tb = np.take_along_axis(v, top[None], 0)[0]
        s = sn[tb] & na.any(0)
        for (x4, z4) in lst:
            out[(x4, z4)] = bool(s[(z4 % 4)*4:(z4 % 4)*4+4, (x4 % 4)*4:(x4 % 4)*4+4].any())
    return out

def st(n): return n.split(':', 1)[1] if ':' in n else n

def tables(names):
    BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
    temp = np.full(256, 9.0); prec = np.ones(256, bool)
    for i, n in enumerate(names):
        b = BINFO.get(st(n))
        if b is not None: temp[i] = b['기온']; prec[i] = bool(b['강수'])
    return temp, prec

def snowing(B, names, margin=8):
    temp, prec = tables(names)
    ytop = (LY+3+margin)[None, None, :]
    t = temp[B]-np.maximum(ytop-80, 0)*0.05/40
    return (t < 0.15) & prec[B] & (B != 255)
