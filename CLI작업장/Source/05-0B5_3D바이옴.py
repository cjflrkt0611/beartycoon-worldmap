"""05-0B5 3차원 바이옴 판독(읽기만): 42리전 각 4칸 칸의 지면(칸 안 최저 지면)부터 Y319까지 바이옴 중 기온 0.3 이하(높이 따라 눈 오는 바이옴)가 있는지.
인자: 전(백업/05-0B5) | 후(작업장 월드). 출력: Editing/05-0B5_3D바이옴_<전|후>.npz (cold, multi, top: 1500×1500 4칸 칸, 42리전 밖은 0), json 이름표.
실행: python -I Source/05-0B5_3D바이옴.py 전|후"""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
RS = [f'r.8.{z}' for z in range(5, 9)] + [f'r.9.{z}' for z in range(5, 9)] + [f'r.10.{z}' for z in range(5, 9)] + [f'r.11.{z}' for z in range(5, 9)] \
     + [f'r.5.{z}' for z in range(8, 11)] + [f'r.6.{z}' for z in range(8, 11)] + [f'r.7.{z}' for z in range(7, 11)] + ['r.3.10'] + [f'r.4.{z}' for z in range(8, 11)] \
     + ['r.3.7', 'r.3.8', 'r.3.9', 'r.4.7', 'r.6.6', 'r.6.7', 'r.7.5', 'r.7.6', 'r.8.4', 'r.9.4', 'r.10.4', 'r.11.4']
BINFO = json.loads((ED/'05-0A_바이옴정보.json').read_text(encoding='utf8'))
def strip(n): return n.split(':', 1)[1] if ':' in n else n
def cold_name(n):
    b = BINFO.get(strip(n))
    return b is not None and b['기온'] <= 0.3 and bool(b['강수'])
def job(args):
    rn, src, gmin = args
    from b31_io import payload, parse, chunk_biomes, BIO as BREG
    rx, rz = map(int, rn.split('.')[1:3]); raw = (src/(rn+'.mca')).read_bytes()
    cold = np.zeros((128, 128), bool); multi = np.zeros((128, 128), bool); top = np.full((128, 128), -1, np.int16)
    sets = {}
    for i in range(1024):
        cxl, czl = i % 32, i//32
        pl = payload(raw, i)
        if pl is None: continue
        _, root = parse(pl); bc = chunk_biomes(root)
        for bz in range(4):
            for bx in range(4):
                ci, cj = czl*4+bz, cxl*4+bx
                c0 = max(0, (int(gmin[ci, cj])+64)//4)
                ids = np.array([bc[c//4, (c % 4)*16+bz*4+bx] for c in range(c0, 96)])
                ids = ids[ids >= 0]
                if not len(ids): continue
                sets[(ci, cj)] = np.unique(ids); top[ci, cj] = ids[0]
    names = list(BREG.names)
    COLD = np.array([cold_name(n) for n in names])
    for (ci, cj), u in sets.items():
        cold[ci, cj] = bool(COLD[u].any()); multi[ci, cj] = len(u) > 1
    tn = np.array(names + ['?'], dtype=object)[np.where(top >= 0, top, len(names))]
    return rn, cold, multi, tn
def main():
    tag = sys.argv[1]; assert tag in ('전', '후')
    src = WS/'백업/05-0B5' if tag == '전' else WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
    S = np.load(ED/('05-0B5_전판독.npz' if tag == '전' else '05-0B5_적용후판독.npz'))
    g = np.pad(S['g'], ((0, 144), (0, 144)), mode='edge')
    t0 = time.time()
    C = np.zeros((1536, 1536), bool); M = C.copy(); T = np.full((1536, 1536), -1, np.int16); names = ['?']; NI = {'?': 0}
    jobs = []
    for rn in RS:
        rx, rz = map(int, rn.split('.')[1:3])
        gm = g[rz*512:rz*512+512, rx*512:rx*512+512].reshape(128, 4, 128, 4).min((1, 3))
        jobs.append((rn, src, gm))
    with Pool(8) as p:
        for rn, cold, multi, tn in p.imap_unordered(job, jobs):
            rx, rz = map(int, rn.split('.')[1:3]); s = (slice(rz*128, rz*128+128), slice(rx*128, rx*128+128))
            for n in np.unique(tn):
                if n not in NI: NI[n] = len(names); names.append(n)
            C[s] = cold; M[s] = multi; T[s] = np.vectorize(NI.get)(tn).astype(np.int16)
    np.savez_compressed(ED/f'05-0B5_3D바이옴_{tag}.npz', cold=C[:1500, :1500], multi=M[:1500, :1500], top=T[:1500, :1500])
    (ED/f'05-0B5_3D바이옴_{tag}_이름.json').write_text(json.dumps(names, ensure_ascii=False), encoding='utf8')
    print('끝', tag, f'{time.time()-t0:.0f}s', '추운칸', int(C.sum()), '여러바이옴칸', int(M.sum()))
if __name__ == '__main__':
    main()
