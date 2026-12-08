"""15-2 독립검토 4: 레아 자작 남은 것(상자 안 전수, 맵 전체 팔레트), 잎 속성, 도적 상자(읽기만)."""
import sys, json, collections, re
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L
res = {}
V, (X0, Z0) = L.read_box(1549, 4524, 1868, 4914)
B, _ = L.read_box(1549, 4524, 1868, 4914, base=WS/'백업/15-2/레아자작_전/region')
ks = io.REG.keys; nm = io.REG.names
bir = [i for i, n in enumerate(nm) if 'birch' in n]
c = collections.Counter(ks[v] for v in V[np.isin(V, bir)].ravel())
res['레아상자_자작_후'] = dict(c.most_common(20))
res['레아상자_자작_전'] = dict(collections.Counter(nm[v] for v in B[np.isin(B, bir)].ravel()).most_common(20))
d = V != B
res['레아상자_바뀐칸'] = int(d.sum())
pairs = collections.Counter((ks[a], ks[b]) for a, b in zip(B[d].ravel(), V[d].ravel()))
res['레아_전후_속성같음'] = all(a.split('[')[1:] == b.split('[')[1:] for a, b in pairs)
res['레아_전후쌍'] = {f'{a} → {b}': n for (a, b), n in pairs.most_common(12)}
lv = [i for i, n in enumerate(nm) if n == 'oak_leaves']
res['레아상자_참나무잎_속성'] = dict(collections.Counter(re.sub(r',waterlogged=\w+', '', ks[v].split('[')[1]) for v in V[np.isin(V, lv)].ravel()).most_common(20))
# 맵 전체: 모든 청크 압축 풀린 NBT 에서 'birch' 이름 검색
R = Path(L.AR); hit = collections.Counter(); where = collections.defaultdict(list)
for f in sorted(R.glob('r.*.mca')):
    raw = f.read_bytes(); rx, rz = map(int, f.name.split('.')[1:3])
    for i in range(1024):
        p = io.payload(raw, i)
        if not p or b'birch' not in p: continue
        for m in set(re.findall(rb'minecraft:([a-z_]*birch[a-z_]*)', p)):
            m = m.decode(); hit[m] += 1
            cz, cx = divmod(i, 32)
            if len(where[m]) < 3000: where[m].append((rx*512+cx*16, rz*512+cz*16))
res['맵전체_자작이름_청크수'] = dict(hit)
# 잎·원목 들어있는 청크가 레아 상자 밖인지
out = {}
for m in ('birch_leaves', 'birch_log', 'birch_wood', 'stripped_birch_log'):
    w = where.get(m, [])
    ob = [p for p in w if not (1536 <= p[0] <= 1868 and 4512 <= p[1] <= 4914)]
    out[m] = dict(전체=len(w), 상자밖=len(ob), 상자밖_표본=ob[:15])
res['자작_청크_상자밖'] = out
# 상자 밖 자작 잎 실제 칸 확인(팔레트만 남은 것과 구분)
real = collections.Counter(); realpos = []
for m in ('birch_leaves', 'birch_log'):
    for (X, Z) in out[m]['상자밖_표본'][:15]:
        v, (x0, z0) = L.read_box(X, Z, X, Z)
        ids = [i for i, n in enumerate(io.REG.names) if n == m]
        k = np.argwhere(np.isin(v, ids))
        real[m] += len(k)
        if len(k): realpos.append((m, X+int(k[0][2]), int(k[0][0])-64, Z+int(k[0][1]), len(k)))
res['상자밖_표본청크_실제칸'] = dict(real); res['상자밖_실제칸_자리'] = realpos[:30]
# 도적 상자
v, (x0, z0) = L.read_box(5510, 3436, 5527, 3452)
dz = {}
for x, z in [(5518, 3444), (5519, 3444), (5519, 3445)]:
    dz[f'{x},{z}'] = {y: ks[v[y+64, z-z0, x-x0]] for y in (67, 68, 69, 70, 71)}
res['도적_칸'] = dz
f = L.AR/'r.10.6.mca'; raw = f.read_bytes()
i = ((3444 & 511) >> 4)*32+((5518 & 511) >> 4)
name, root = io.parse(io.payload(raw, i))
be = [(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1], sorted(e.keys())) for e in root['block_entities'][1][1] if 5510 <= io.gint(e, 'x') <= 5527 and 3436 <= io.gint(e, 'z') <= 3452]
res['도적_블록엔티티'] = be
json.dump(res, open(Path(__file__).with_name('d4_레아도적.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, indent=1, default=str)[:6000])
