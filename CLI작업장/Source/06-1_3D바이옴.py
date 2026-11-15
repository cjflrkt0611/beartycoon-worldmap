"""06-1 3차원 바이옴 판독(읽기만). 인자: 전(백업/06-1) | 후(작업장 월드).
T12 리전(r.0.0–0.3, r.1.0–1.4, r.2.0–2.7, r.3.0–3.4) 의 4칸 칸마다 Y-64..319 바이옴 96층을 읽어 Editing/06-1_3D바이옴_<태그>.npz
(B: (Z/4, X/4, 96) uint8 이름 번호, 창 X0–2048 Z0–4096 → 512×1024 칸), 이름 json.
실행: python -I Source/06-1_3D바이옴.py 전|후"""
import sys, json, time
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; sys.path.insert(0, str(WS/'Source'))
RS = [f'r.0.{z}' for z in range(4)] + [f'r.1.{z}' for z in range(5)] + [f'r.2.{z}' for z in range(8)] + [f'r.3.{z}' for z in range(5)]
def job(args):
    rn, src = args
    from b31_io import payload, parse, chunk_biomes, BIO as BREG
    raw = (Path(src)/(rn+'.mca')).read_bytes()
    out = np.full((128, 128, 96), -1, np.int32)
    for i in range(1024):
        cxl, czl = i % 32, i//32
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl); bc = chunk_biomes(root)       # (24, 64) [섹션, (y<<4)|(z<<2)|x]
        b = bc.reshape(24, 4, 4, 4)                         # 섹션, y, z, x
        b = b.transpose(2, 3, 0, 1).reshape(4, 4, 96)       # z, x, 층
        out[czl*4:czl*4+4, cxl*4:cxl*4+4] = b
    names = list(BREG.names)
    return rn, out, names
def main():
    tag = sys.argv[1]
    src = WS/'백업/06-1' if tag == '전' else WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
    t0 = time.time()
    B = np.full((1024, 512, 96), 255, np.uint8); NI = {}
    with Pool(8) as p:
        for rn, o, names in p.imap_unordered(job, [(r, str(src)) for r in RS]):
            rx, rz = map(int, rn.split('.')[1:3])
            lut = np.array([NI.setdefault(n, len(NI)) for n in names] + [255], np.uint8)
            B[rz*128:rz*128+128, rx*128:rx*128+128] = lut[o]
    np.savez_compressed(ED/f'06-1_3D바이옴_{tag}.npz', B=B)
    (ED/f'06-1_3D바이옴_{tag}_이름.json').write_text(json.dumps(sorted(NI, key=NI.get), ensure_ascii=False), encoding='utf8')
    print('끝', tag, f'{time.time()-t0:.0f}s', len(NI))
if __name__ == '__main__':
    main()
