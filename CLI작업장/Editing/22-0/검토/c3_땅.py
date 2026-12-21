"""22-0 산장 독립검토 3: 방 안 지형, 새 절벽·직선, 점별 확인 (읽기만)"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
X0, Z0, X1, Z1 = 3680, 300, 3839, 447
V, o = L.read_box(X0, Z0, X1, Z1); B, _ = L.read_box(X0, Z0, X1, Z1, base=WS/'백업/15-1/22-0_설산산장_전/region')
T = S.tables(); K = io.REG.keys; N = io.REG.names
exp = {tuple(map(int, k.split(','))): v for k, v in json.load(open(H/'_exp.json', encoding='utf8')).items()}
CH = np.zeros(V.shape, bool)
for (x, y, z) in exp: CH[y+64, z-o[1], x-o[0]] = True
out = {}
g = lambda x, y, z, A=V: K[A[y+64, z-o[1], x-o[0]]]
# 점 확인
out['점'] = {f'{x},{y},{z}': [g(x, y, z) for y in range(y-1, y+3)] for x, y, z in [(3764, 161, 392), (3792, 140, 345), (3793, 140, 345), (3787, 138, 354), (3781, 138, 348), (3792, 138, 350)]}
out['훈제막·오두막_밑공기'] = []
air = T['air']; art = T['art']; tree = T['tree']; plant = T['plant']
for y, z, x in np.argwhere(CH):
    X, Y, Z = int(x+o[0]), int(y-64), int(z+o[1]); i = V[y, z, x]
    if not air[i] and not art[i] and not tree[i] and not T['fluid'][i] and N[i] != 'snow' and air[V[y-1, z, x]] and not (X > 3775 and Z < 370):
        out['훈제막·오두막_밑공기'].append((X, Y, Z, N[i], N[V[y-2, z, x]]))
# 방 안 지형: 지붕(인공) 아래, 바닥(인공) 위의 자연 고체
nat = ~(air | art | tree | plant | T['fluid'])
inside = collections.defaultdict(list)
for nm_, (cx, cz, fy, r) in {'오두막': (3744, 400, 159, 9), '헛간': (3770, 392, 157, 7), '훈제막': (3719, 404, 157, 8)}.items():
    for x in range(cx-r, cx+r+1):
        for z in range(cz-r, cz+r+1):
            col = V[:, z-o[1], x-o[0]]
            ys = [y-64 for y in range(fy+64, fy+64+14) if art[col[y]]]
            if not ys or not art[col[fy+64]]: continue
            top = max(ys)
            if top < fy+3: continue
            for y in range(fy+1, top):
                if nat[col[y+64]]: inside[nm_].append((x, y, z, N[col[y+64]]))
out['방안_자연블록'] = {k: v[:40] for k, v in inside.items()}
# 땅 높이(인공·나무·풀 빼고 맨 위 고체) 전후
def surf(A):
    m = ~(T['air'] | T['art'] | T['tree'] | T['plant'] | T['fluid'])[A]
    m[:120+64] = False
    return np.where(m.any(0), 383 - np.argmax(m[::-1], axis=0), -1) - 64
hb, ha = surf(B), surf(V)
chc = CH.any(0)
artcol = art[V][150+64:200+64].any(0)
dh = (ha != hb)
out['땅높이_바뀐기둥'] = int(dh.sum())
# 새로 생긴 4칸 이상 단차
edges = []
for ax in (0, 1):
    da = np.abs(np.diff(ha, axis=ax)); db = np.abs(np.diff(hb, axis=ax))
    c = np.diff(chc.astype(int), axis=ax) != 0
    cc = (chc[:-1, :] | chc[1:, :]) if ax == 0 else (chc[:, :-1] | chc[:, 1:])
    ac = (artcol[:-1, :] | artcol[1:, :]) if ax == 0 else (artcol[:, :-1] | artcol[:, 1:])
    new = (da >= 4) & (db < 4) & cc & ~ac
    for z, x in np.argwhere(new): edges.append((ax, int(x+o[0]), int(z+o[1]), int(da[z, x]), int(db[z, x])))
out['새단차4이상'] = len(edges)
# 곧게 이어진 단차(같은 축, 옆으로 4칸 이상)
es = {(a, x, z) for a, x, z, _, _ in edges}
runs = []
for a, x, z, d1, d0 in edges:
    if a == 0:  # z방향 경계 → x로 이어짐
        if (a, x-1, z) in es: continue
        n = 1
        while (a, x+n, z) in es: n += 1
    else:
        if (a, x, z-1) in es: continue
        n = 1
        while (a, x, z+n) in es: n += 1
    if n >= 3: runs.append((a, x, z, n))
out['곧은단차줄'] = runs; out['새단차_예'] = edges[:40]
# 높이 차 크기 분포(바뀐 기둥)
out['높이변화분포'] = dict(collections.Counter(int(np.clip(v, -10, 10)) for v in (ha-hb)[dh]))
# 수직 벽: 바뀐 기둥 중 이웃보다 4칸 이상 높고 2칸 이상 곧게
json.dump(out, open(H/'c3_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(out, ensure_ascii=False, default=str)[:8000])
np.save(H/'_ha.npy', ha); np.save(H/'_hb.npy', hb)
