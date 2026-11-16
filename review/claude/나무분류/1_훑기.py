"""나무 디자인 월드(input/나무디자인_worldsave_20261115)를 위에서 훑는다. 읽기만 한다.
칸마다 맨 위 블록, 줄기·잎 칸 수를 모아 훑기.npz 로 남긴다."""
import os, sys, numpy as np
from multiprocessing import Pool
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source"); import b31_io as io
W = B + r"\input\나무디자인_worldsave_20261115\dimensions\minecraft\overworld\region"
OUT = os.path.dirname(os.path.abspath(__file__))
def kind(n):
    if 'leaves' in n or n.endswith('wart_block') or n in ('azalea', 'flowering_azalea', 'mangrove_roots', 'vine', 'pale_hanging_moss'): return 2
    if n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem') or n.endswith('_hyphae') or 'fence' in n or n.endswith('_wall'): return 1
    return 0
def work(f):
    rx, rz = map(int, f.split('.')[1:3]); raw = open(os.path.join(W, f), 'rb').read()
    top = np.full((512, 512), -1, np.int32); topy = np.full((512, 512), -999, np.int16)
    logc = np.zeros((512, 512), np.int16); leafc = np.zeros((512, 512), np.int16); n_ok = 0; fmt = set()
    for i in range(1024):
        p = io.payload(raw, i)
        if p is None: continue
        try:
            _, c = io.parse(p)
            if 'Level' in c: fmt.add('old'); continue
            v = io.chunk_volume(c)
        except Exception as e: fmt.add(repr(e)[:60]); continue
        n_ok += 1; cz, cx = divmod(i, 32)
        N = io.REG.names; K = np.array([kind(n) for n in N], np.int8)
        air = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
        k = K[v]; solid = ~air[v]
        sl = (slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
        logc[sl] = (k == 1).sum(0); leafc[sl] = (k == 2).sum(0)
        has = solid.any(0); ty = 383 - np.argmax(solid[::-1], 0)
        zz, xx = np.indices((16, 16))
        top[sl] = np.where(has, v[ty, zz, xx], -1); topy[sl] = np.where(has, ty - 64, -999)
    return f, rx, rz, top, topy, logc, leafc, n_ok, fmt, list(io.REG.names)
if __name__ == '__main__':
    fs = sorted(f for f in os.listdir(W) if f.endswith('.mca'))
    with Pool(6) as p: res = p.map(work, fs)
    xs = [r[1] for r in res]; zs = [r[2] for r in res]; X0, Z0 = min(xs)*512, min(zs)*512
    Wd, Hd = (max(xs)+1)*512 - X0, (max(zs)+1)*512 - Z0
    names = []; nidx = {}
    TOP = np.full((Hd, Wd), -1, np.int32); TY = np.full((Hd, Wd), -999, np.int16); LG = np.zeros((Hd, Wd), np.int16); LF = np.zeros((Hd, Wd), np.int16)
    for f, rx, rz, top, topy, logc, leafc, n_ok, fmt, N in res:
        print(f, n_ok, fmt)
        m = np.array([nidx.setdefault(n, len(nidx)) for n in N] + [-1], np.int32)
        sl = (slice(rz*512 - Z0, rz*512 - Z0 + 512), slice(rx*512 - X0, rx*512 - X0 + 512))
        TOP[sl] = m[top]; TY[sl] = topy; LG[sl] = logc; LF[sl] = leafc
    names = sorted(nidx, key=nidx.get)
    np.savez_compressed(os.path.join(OUT, '훑기.npz'), X0=X0, Z0=Z0, TOP=TOP, TY=TY, LG=LG, LF=LF, names=np.array(names))
