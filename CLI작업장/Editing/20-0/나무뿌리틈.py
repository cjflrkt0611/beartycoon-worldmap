"""20-0: 맵 전체 나무(원목 덩이)마다 뿌리·밑동 밑 1–4칸 틈을 센다(읽기만). → QA/20-0/나무뿌리틈.json"""
import sys, json, time, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
M = 48; BX = [b['상자'] for b in json.load(open(WS/'QA/18-0/뜬건물.json', encoding='utf8'))]
def work(t):
    import scan151, b31_io as io, b94_lib as L
    tx, tz = t; x0, z0, w = tx-M, tz-M, 256+2*M; V, _, _ = scan151.load(str(L.AR), x0, z0, w); V = V[:300]; T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
    log = (np.char.endswith(NM, '_log') | np.char.endswith(NM, '_wood'))[V]; leaf = T['leaf'][V]
    lab, n = ndi.label(log, np.ones((3, 3, 3)), output=np.int32); sz = np.bincount(lab.ravel(), minlength=n+1); ob = ndi.find_objects(lab); out = []; emp = T['air'][V] | T['plant'][V]; gr = T['ground'][V]
    for c, sl in enumerate(ob, 1):
        if sz[c] < 20: continue
        s2 = tuple(slice(max(0, a.start-5), a.stop+1) if i == 0 else slice(max(0, a.start-1), a.stop+1) for i, a in enumerate(sl)); m = lab[s2] == c; e, g, v = emp[s2], gr[s2], V[s2]; h, dz, dx = m.shape
        ys, zs, xs = np.nonzero(m); cx, cz = int(xs.mean()+s2[2].start+x0), int(zs.mean()+s2[1].start+z0)
        if not (tx <= cx < tx+256 and tz <= cz < tz+256): continue
        lv = int((ndi.binary_dilation(m) & leaf[s2]).sum())
        if lv < 10: continue
        low = m.argmax(0); has = m.any(0); gap = []; tc = []; touch = 0; sid = collections.Counter()
        for z, x in zip(*np.nonzero(has)):
            y = low[z, x]; d = 0
            while d < 5 and y-1-d >= 0 and e[y-1-d, z, x]: d += 1
            if y-1-d < 0 or d > 4: continue
            if d == 0: touch += bool(g[y-1, z, x]); g[y-1, z, x] and tc.append((int(x+s2[2].start+x0), int(y+s2[0].start-64), int(z+s2[1].start+z0))); continue
            if g[y-1-d, z, x]: gap.append((int(x+s2[2].start+x0), int(y+s2[0].start-64), int(z+s2[1].start+z0), d)); sid[NM[v[y-1-d, z, x]]] += 1
        if not gap: continue
        inb = any(a-3 <= cx <= q+3 and f-3 <= cz <= k+3 for a, b, f, q, e2, k in BX)
        out.append(dict(x=cx, z=cz, 원목=int(sz[c]), 닿음=touch, 틈열=len(gap), 잎=lv, 종=NM[v[m]][0].replace('stripped_', ''), 건물=inb, 밑=dict(sid.most_common(3)), 칸=gap, 닿은=tc))
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    t0 = time.time(); R = []
    with Pool(6) as p:
        for i, o in enumerate(p.imap_unordered(work, [(x, z) for x in range(0, 6000, 256) for z in range(0, 6000, 256)]), 1): R += o; i % 96 == 0 and print(i, f'{time.time()-t0:.0f}초', len(R), flush=True)
    (WS/'QA/20-0').mkdir(exist_ok=True); json.dump(R, open(WS/'QA/20-0/나무뿌리틈.json', 'w', encoding='utf8'), ensure_ascii=False)
    for nm, f in () if '--조용' in sys.argv else (('건물 밖', lambda r: not r['건물']), ('건물 상자 안', lambda r: r['건물'])):
        for a, b in ((20, 80), (80, 300), (300, 1000), (1000, 10**9)): q = [r for r in R if f(r) and a <= r['원목'] < b]; print(nm, f'원목 {a}~{b}', '나무', len(q), '틈 열', sum(r['틈열'] for r in q), '안 닿음', sum(r['닿음'] == 0 for r in q))
    for r in sorted(R, key=lambda r: -r['틈열'])[:0]: print({k: v for k, v in r.items() if k != '칸'})
