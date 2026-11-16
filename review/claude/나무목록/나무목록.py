"""작업장 월드의 나무 목록(밑동 자리·종류·높이·수관 반지름·바이옴)을 CSV로 남긴다. 읽기만 한다.
쓰는 법: python -I 나무목록.py [월드 region 폴더] → 같은 폴더에 나무목록.csv, 나무목록_요약.json"""
import os, sys, csv, json, collections, numpy as np
from multiprocessing import Pool
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source"); import b31_io as io
W = sys.argv[1] if len(sys.argv) > 1 else B + r"\CLI작업장\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region"
OUT = os.path.dirname(os.path.abspath(__file__))
GROUND = ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'mud', 'muddy_mangrove_roots', 'sand', 'red_sand', 'mycelium', 'snow_block', 'pale_moss_block', 'dirt_path', 'farmland', 'gravel', 'clay', 'terracotta')
def work(f):
    rx, rz = map(int, f.split('.')[1:3]); raw = open(os.path.join(W, f), 'rb').read(); rows = []
    LEAF = np.zeros((384, 512, 512), bool); cand = []
    for cz in range(32):
        for cx in range(32):
            try:
                _, c = io.parse(io.payload(raw, cz * 32 + cx)); v = io.chunk_volume(c); bio = io.chunk_biomes(c)
            except Exception: continue
            N = io.REG.names
            lid = [j for j, n in enumerate(N) if 'leaves' in n or n.endswith('wart_block')]
            LEAF[:, cz*16:cz*16+16, cx*16:cx*16+16] = np.isin(v, lid)
            logs = [j for j, n in enumerate(N) if n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem')]
            L = np.isin(v, logs)
            if not L.any(): continue
            G = np.isin(v, [j for j, n in enumerate(N) if n in GROUND])
            ys, zs, xs = np.nonzero(L[1:] & G[:-1])
            for y, z, x in zip(ys + 1, zs, xs):
                h = 0
                while y + h < 384 and L[y + h, z, x]: h += 1
                yq = y // 4
                cand.append((cx*16+int(x), int(y), cz*16+int(z), N[v[y, z, x]], h, io.BIO.names[bio[yq // 4, (yq % 4) * 16 + (z // 4) * 4 + x // 4]]))
    for x, y, z, n, h, b in cand:
        z0, z1, x0, x1 = max(0, z-6), min(512, z+7), max(0, x-6), min(512, x+7)
        sub = LEAF[y:min(384, y+h+14), z0:z1, x0:x1]
        lv = int(sub.sum()); top = y + h; rad = 0
        if lv:
            top = max(top, y + int(np.nonzero(sub.any((1, 2)))[0].max()))
            zz, xx = np.nonzero(sub.any(0)); rad = int(round(float(np.hypot(zz + z0 - z, xx + x0 - x).max())))
        rows.append((rx*512+x, y-64, rz*512+z, n, h, top-64, rad, lv, b))
    return rows
if __name__ == '__main__':
    fs = sorted(f for f in os.listdir(W) if f.endswith('.mca'))
    with Pool(6) as p: res = [r for rr in p.map(work, fs) for r in rr]
    # 2x2 굵은 줄기(짙은 참나무·큰 가문비 등)는 밑동 4칸이 각각 잡히므로 2칸 안 같은 종류를 한 그루로 묶는다
    res.sort(); seen = set(); trees = []
    idx = collections.defaultdict(list)
    for r in res: idx[(r[0] // 4, r[2] // 4)].append(r)
    for r in res:
        if (r[0], r[1], r[2]) in seen: continue
        grp = [q for gx in (-1, 0, 1) for gz in (-1, 0, 1) for q in idx[(r[0] // 4 + gx, r[2] // 4 + gz)]
               if q[3] == r[3] and abs(q[0] - r[0]) <= 1 and abs(q[2] - r[2]) <= 1 and abs(q[1] - r[1]) <= 2 and (q[0], q[1], q[2]) not in seen]
        for q in grp: seen.add((q[0], q[1], q[2]))
        trees.append(r + (len(grp),))
    with open(os.path.join(OUT, '나무목록.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh); w.writerow(['x', 'y', 'z', '줄기', '줄기높이', '꼭대기Y', '수관반지름', '잎칸', '바이옴', '밑동칸수'])
        w.writerows(trees)
    sp = collections.Counter(t[3] for t in trees); bi = collections.Counter(t[8] for t in trees)
    S = dict(나무수=len(trees), 종류=dict(sp.most_common()), 바이옴=dict(bi.most_common(30)),
             굵은줄기=sum(1 for t in trees if t[9] >= 4), 엘프고목_24안=[t for t in trees if (t[0] - 1125) ** 2 + (t[2] - 2745) ** 2 <= 24 * 24])
    json.dump(S, open(os.path.join(OUT, '나무목록_요약.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(trees), sp.most_common(8))
