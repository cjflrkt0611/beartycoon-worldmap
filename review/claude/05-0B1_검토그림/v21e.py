"""05-0B1 독립 판독: 21리전 전(백업)/후(스냅샷) 지면 블록·덮개·수관·높이"""
import os, sys, json, numpy as np
from multiprocessing import Pool
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source")
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(B, 'CLI작업장', '백업', '05-0B1'); SNAP = os.path.join(D, 'b1snap')
import importlib.util
spec = importlib.util.spec_from_file_location('v', os.path.join(D, 'v21b.py')); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
def scan(path):
    raw = open(path, 'rb').read()
    S = 512; g = np.full((S, S), -999, np.int16); top = np.zeros((S, S), np.int32); pl = np.zeros((S, S), np.int32); can = np.zeros((S, S), bool)
    for i in range(1024):
        cx, cz = i % 32, i // 32
        try: p = io.payload(raw, i)
        except Exception: continue
        if not p: continue
        try: _, r = io.parse(p)
        except Exception: continue
        vol = io.chunk_volume(r)
        idx, t, k = v.ground(vol)
        sl = (slice(cz*16, cz*16+16), slice(cx*16, cx*16+16))
        g[sl] = idx - 64; top[sl] = t
        a = np.clip(idx + 1, 0, 383)
        pa = np.take_along_axis(vol, a[None], 0)[0]; ka = np.take_along_axis(k, a[None], 0)[0]
        pl[sl] = np.where(ka == 3, pa, 0)
        yy = np.arange(384)[:, None, None]
        can[sl] = ((k == 2) & (yy > idx[None])).any(0)
    names = list(io.REG.names)
    return g, top, pl, can, names
def work(f):
    out = {}
    for tag, d in (('o', O), ('n', SNAP)):
        g, t, p, c, names = scan(os.path.join(d, f))
        out[tag] = (g, np.array(names, object)[t], np.array(names, object)[p], c)
    return f, out
if __name__ == '__main__':
    fs = [l.strip() for l in open(B + r"\CLI작업장\산출물\05-0B1_변경리전.txt", encoding='utf-8') if l.strip()]
    x0, z0 = 0, 4*512  # window r.0-3 x, r.4-9 z
    W, H = 4*512, 6*512
    G = {t: np.full((H, W), -999, np.int16) for t in 'on'}; T = {t: np.full((H, W), '', object) for t in 'on'}
    P = {t: np.full((H, W), '', object) for t in 'on'}; CN = {t: np.zeros((H, W), bool) for t in 'on'}
    with Pool(min(8, os.cpu_count())) as pool:
        for f, out in pool.imap_unordered(work, fs):
            rx, rz = map(int, f.split('.')[1:3]); sl = (slice((rz-4)*512, (rz-3)*512), slice(rx*512, (rx+1)*512))
            for t in 'on':
                g, tn, pn, c = out[t]; G[t][sl] = g; T[t][sl] = tn; P[t][sl] = pn; CN[t][sl] = c
            print(f, flush=True)
    # 이름을 정수로
    allnames = sorted(set(np.unique(T['o'])) | set(np.unique(T['n'])) | set(np.unique(P['o'])) | set(np.unique(P['n'])))
    ix = {n: i for i, n in enumerate(allnames)}
    vec = np.vectorize(ix.get, otypes=[np.int16])
    np.savez_compressed(os.path.join(D, 'b8', 'scan.npz'), go=G['o'], gn=G['n'], to=vec(T['o']), tn=vec(T['n']), po=vec(P['o']), pn=vec(P['n']), co=CN['o'], cn=CN['n'])
    json.dump(allnames, open(os.path.join(D, 'b8', 'scan_names.json'), 'w'))
