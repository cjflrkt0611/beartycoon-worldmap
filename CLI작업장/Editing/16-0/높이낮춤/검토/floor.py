"""새 세계 맨 밑(y-64) 층: 기반암이 아닌 칸의 블록 종류와 자리(맵 안/밖), 기반암층 없는 청크."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from collections import Counter
from multiprocessing import Pool
BED = io.REG.get('bedrock')
def job(name):
    rx, rz = map(int, name.split('.')[1:3])
    c = Counter(); chs = []; airs = []
    for i, n in chunks(NEW/'dimensions/minecraft/overworld/region'/name):
        cx, cz = rx*32+i%32, rz*32+i//32
        inm = 0 <= cx*16 < 6000 and 0 <= cz*16 < 6000
        v = io.chunk_volume(n); b = v[0]
        nb = b != BED
        if nb.any():
            k = int(nb.sum()); chs.append((cx, cz, inm, k, n['Status'][1]))
            u, cc = np.unique(b[nb], return_counts=True)
            for g, q in zip(u, cc): c[(inm, io.REG.names[int(g)])] += int(q)
            # 맨 밑 공기(빈 공간) 열: y-64..-60 모두 공기류인가
            col = np.isin(v[0:5], [io.REG.get('air'), io.REG.get('cave_air')]).all(axis=0)
            if col.any(): airs.append((cx, cz, inm, int(col.sum())))
    return c, chs, airs
if __name__ == '__main__':
    names = sorted(p.name for p in (NEW/'dimensions/minecraft/overworld/region').glob('*.mca'))
    C = Counter(); CH = []; A = []
    with Pool(10) as pool:
        for c, chs, airs in pool.imap_unordered(job, names): C.update(c); CH += chs; A += airs
    print('y-64 기반암 아닌 칸 (맵안?, 블록)', C.most_common(30))
    print('기반암 빠진 청크 수', len(CH), '맵안', sum(1 for x in CH if x[2]), '상태', Counter(x[4] for x in CH))
    print('맵안 예', [x for x in CH if x[2]][:20])
    print('y-64..-60 다섯 칸 모두 공기인 열 있는 청크', len(A), '맵안', [a for a in A if a[2]][:20])
    R = Counter(); full = Counter()
    for cx, cz, inm, k, s in CH:
        R[(cx//32, cz//32)] += k
        full[(cx//32, cz//32)] += (k == 256)
    print('리전별 기반암 빠진 칸 수, 통째 빠진 청크 수', sorted(((f'r.{a}.{b}', v, full[(a,b)]) for (a,b), v in R.items()), key=lambda t:-t[1]))
    xs = [c[0] for c in CH]; zs = [c[1] for c in CH]
    print('블록 범위 x', min(xs)*16, max(xs)*16+15, 'z', min(zs)*16, max(zs)*16+15)
