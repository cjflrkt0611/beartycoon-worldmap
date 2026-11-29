"""12-13 1단계: 리전마다 열 지도(지면 높이·지표 블록·유체·빈칸·뜬 블록 수 등)를 떠서 Editing\\12-13\\지도_<세계>\\r.X.Z.npz 로 저장(읽기만, 이어하기 가능).
쓰기: python -I -X utf8 12-13_1_지도.py canon|orig"""
import sys, importlib.util, pathlib, time, os
spec = importlib.util.spec_from_file_location('c13', str(pathlib.Path(__file__).with_name('12-13_공통.py'))); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
import numpy as np
io = C.io; which = sys.argv[1]; D = C.REGDIR if which == 'canon' else C.ORIGDIR; OUT = C.ED/('지도_'+which); OUT.mkdir(exist_ok=True)
files = sorted(p.name for p in D.glob('r.*.mca'))
for fn in files:
    _, rx, rz, _ = fn.split('.'); rx = int(rx); rz = int(rz)
    if not (0 <= rx <= 11 and 0 <= rz <= 11): continue
    o = OUT/(fn[:-4]+'.npz')
    if o.exists(): continue
    t = time.time(); raw = (D/fn).read_bytes(); M = None; BM = np.full((128, 128), -1, np.int16); n = 0; err = 0
    for i in range(1024):
        try:
            pl = io.payload(raw, i)
            if pl is None: continue
            root = io.parse(pl)[1]; v = io.chunk_volume(root)
        except Exception as e:
            err += 1; continue
        n += 1; cx = io.gint(root, 'xPos'); cz = io.gint(root, 'zPos'); lx, lz = (cx & 31)*16, (cz & 31)*16; m = C.colmaps(v)
        if M is None: M = {k: np.zeros((512, 512), a.dtype) for k, a in m.items()}
        for k, a in m.items(): M[k][lz:lz+16, lx:lx+16] = a
        bio = io.chunk_biomes(root); h4 = m['hg'][1::4, 1::4].astype(int); b3 = bio.reshape(24, 4, 4, 4); zz, xx = np.mgrid[0:4, 0:4]; BM[lz//4:lz//4+4, lx//4:lx//4+4] = b3[h4//16, (h4 % 16)//4, zz, xx]
    if M is None: M = {}
    np.savez_compressed(o, names=np.array(list(C.GN)), bionames=np.array(io.BIO.names), bio=BM, chunks=n, err=err, mtime=os.path.getmtime(D/fn), **M)
    print(fn, '청크', n, '오류', err, '%.0f초' % (time.time()-t), flush=True)
print('끝', which)
