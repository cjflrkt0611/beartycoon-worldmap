"""20-0: 5칸 이상 허공으로 뻗은 뿌리 밑을 메울 칸 목록(읽기만). 기울어 올라가는 줄기·가지는 뺌.
무리마다 잼: 오름 = 무리 바로 옆 원목 열 가운데 밑면이 땅에서 4칸 넘게 뜬 것 / 무리 열 수 (크면 위로 올라가는 줄기·가지)
두께 = 틈 위로 이어진 원목 칸 수 평균. → QA/20-0/메울무리.json, 고칠_뻗은뿌리.json"""
import sys, json, math, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source')); Q = WS/'QA/20-0'
import numpy as np
BX = [b['상자'] for b in json.load(open(WS/'QA/18-0/뜬건물.json', encoding='utf8'))]
SOFT = {'grass_block', 'podzol', 'moss_block', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'mud'}
BAD = ('path', 'plank', 'brick', 'slab', 'stairs', 'farmland', 'carpet', 'tile', 'polished', 'smooth', 'cobble', 'glass', 'wool', 'concrete', 'fence', 'wall', 'copper', 'lantern', 'terracotta', 'chest', 'door', 'cut_', 'chiseled')
def clusters(r):
    G = {(x, z): (y, d) for x, y, z, d in r['칸']}; C = {(x, z): y for x, y, z in r['닿은']}; seen = set()
    for s in G:
        if s in seen: continue
        st = [s]; seen.add(s); cl = []
        while st:
            a = st.pop(); cl.append(a)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (a[0]+dx, a[1]+dz)
                    if q in G and q not in seen and abs(G[q][0]-G[a][0]) <= 2: seen.add(q); st.append(q)
        ad = {(x+dx, z+dz) for x, z in cl for dx in (-1, 0, 1) for dz in (-1, 0, 1) if (x+dx, z+dz) in C and abs(C[(x+dx, z+dz)]-G[(x, z)][0]) <= 4}
        if not ad or len(cl) < 6: continue
        reach = max(min(math.dist(c, a) for a in ad) for c in cl)
        mx, mz = sum(c[0] for c in cl)/len(cl), sum(c[1] for c in cl)/len(cl); an = sorted(math.atan2(a[1]-mz, a[0]-mx) for a in ad); gaps = [b-a for a, b in zip(an, an[1:])]+[an[0]+2*math.pi-an[-1]]
        if reach >= 4.95 and 2*math.pi-max(gaps) <= 1.9: yield reach, {c: G[c] for c in cl}
def one(r):
    import b94_lib as L, b31_io as io, scan151
    out = []
    for reach, cl in clusters(r):
        xs = [c[0] for c in cl]; zs = [c[1] for c in cl]; V, (ox, oz) = L.read_box(min(xs)-3, min(zs)-3, max(xs)+3, max(zs)+3); T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
        lg = (np.char.endswith(NM, '_log') | np.char.endswith(NM, '_wood'))[V]; em = T['air'][V] | T['plant'][V]
        up = set(); th = []; fix = {}; why = collections.Counter()
        for (x, z), (y, d) in cl.items():
            i, a, c = y+64, z-oz, x-ox; k = 0
            while lg[i+k, a, c]: k += 1
            th.append(k)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if (x+dx, z+dz) in cl: continue
                    col = lg[i-1:i+4, a+dz, c+dx]
                    if col.any():
                        b = i-1+int(col.argmax()); e = 0
                        while e < 8 and em[b-1-e, a+dz, c+dx]: e += 1
                        if e > 4: up.add((x+dx, z+dz))
            g = V[i-1-d, a, c]; nm = NM[g]
            if T['art'][g] or any(q in nm for q in BAD): why['밑이 인공'] += 1; continue
            if any(p-2 <= x <= u+2 and q-2 <= y <= v+2 and s-2 <= z <= w+2 for p, q, s, u, v, w in BX): why['건물'] += 1; continue
            for k in range(1, d+1): fix[(x, y-k, z)] = (io.REG.keys[V[i-k, a, c]], 'minecraft:rooted_dirt' if nm in SOFT else io.REG.keys[g])
        out.append(dict(나무=[r['x'], r['z']], 종=r['종'], x=round(np.mean(xs)), z=round(np.mean(zs)), y=min(v[0] for v in cl.values()), 열=len(cl), 길이=round(reach, 1), 오름=round(len(up)/len(cl), 2), 두께=round(float(np.mean(th)), 1), 건너뜀=dict(why), 칸=[[*k, *v] for k, v in fix.items()]))
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    R = [r for r in json.load(open(Q/'나무뿌리틈.json', encoding='utf8')) if not r['건물'] and r['틈열'] >= 6]
    R = [r for r in R if any(True for _ in clusters(r))]
    with Pool(6) as p: M = [m for o in p.imap_unordered(one, R, 8) for m in o]
    M.sort(key=lambda m: (m['오름'], m['x'])); json.dump(M, open(Q/'메울무리.json', 'w', encoding='utf8'), ensure_ascii=False)
    print('나무', len(R), '무리', len(M), '칸', sum(len(m['칸']) for m in M), '건너뜀', sum((collections.Counter(m['건너뜀']) for m in M), collections.Counter()))
    print('오름', np.percentile([m['오름'] for m in M], range(0, 101, 10)).round(2)); print('두께', np.percentile([m['두께'] for m in M], range(0, 101, 10)).round(1))
    print('후', collections.Counter(c[4] for m in M for c in m['칸']).most_common(12)); print('전', collections.Counter(c[3].split('[')[0] for m in M for c in m['칸']).most_common(12))
    nn = [i*(len(M)-1)//11 for i in range(12)]; print(' '.join('%d,%d' % tuple(M[i]['나무']) for i in nn)); print([(M[i]['오름'], M[i]['두께']) for i in nn])
