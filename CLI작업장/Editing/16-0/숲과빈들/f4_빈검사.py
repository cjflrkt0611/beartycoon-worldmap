"""빈3·빈4 칸 목록을 지금 정본 위에 얹어 자기 검사(읽기만). → <구역>/얹은뒤검사.json
전 대조, 물 샘(새 물 칸 옆·밑이 물·단단한 블록), 못 하늘 트임, 뜬 땅 블록, 새 뜬 잎·줄기 없는 잎, 옆으로 드러난 흙(B31), 덮개(바뀐 땅 열의 풀·꽃 비율), 맨 흙 윗면."""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
spec = importlib.util.spec_from_file_location('s3', C.WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
REGN = sys.argv[1]
def pstate(s):
    if '[' in s:
        nm, pr = s[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
    return io.REG.get(s)
cells = json.load(open(HERE/f'{REGN}_칸.json', encoding='utf8'))['칸']
ks = sorted({c['전'] for c in cells} | {c['후'] for c in cells}); kid = {k: pstate(k) for k in ks}
X = np.array([c['x'] for c in cells]); Y = np.array([c['y'] for c in cells]); Z = np.array([c['z'] for c in cells])
A0 = np.array([kid[c['전']] for c in cells]); A1 = np.array([kid[c['후']] for c in cells])
N = io.REG.names
WATN = {'water'}; AIRN = {'air', 'cave_air'}
SOFTN = s3.SOFTN | {'sugar_cane', 'lily_pad'}
DIRTS = {'dirt', 'coarse_dirt', 'rooted_dirt'}
NATN = set(s3.NAT) | {'mud', 'clay', 'mossy_cobblestone', 'cobblestone'}
st = collections.Counter(); T = 128; M = 4
grp = collections.defaultdict(list)
for i in range(len(X)): grp[(int(X[i])//T*T, int(Z[i])//T*T)].append(i)
cover0 = cover1 = land0 = land1 = 0; baredirt0 = baredirt1 = 0
for (wx, wz), idx in sorted(grp.items()):
    V0, (X0, Z0) = L.read_box(wx-M, wz-M, wx+T+M-1, wz+T+M-1); HY, HZ, HX = V0.shape
    V1 = V0.copy(); idx = np.array(idx)
    lx, lz, ly = X[idx]-X0, Z[idx]-Z0, Y[idx]+64
    st['전대조_다름'] += int((V0[ly, lz, lx] != A0[idx]).sum())
    # 이웃 창 칸도 얹기(경계 검사용)
    for (ax, az) in ((wx-T, wz), (wx+T, wz), (wx, wz-T), (wx, wz+T)):
        j = np.array(grp.get((ax, az), []), int)
        if len(j):
            jx, jz, jy = X[j]-X0, Z[j]-Z0, Y[j]+64; ok = (jx >= 0) & (jx < HX) & (jz >= 0) & (jz < HZ); V1[jy[ok], jz[ok], jx[ok]] = A1[j][ok]
    V1[ly, lz, lx] = A1[idx]
    K = s3.luts()
    isw = np.array([n in WATN for n in N])[V1]
    solid = ~np.array([n in AIRN or n in SOFTN or n in WATN for n in N])
    # 물 샘: 새 물 칸
    nw = np.array([N[a] == 'water' for a in A1[idx]]) & np.array([N[a] != 'water' for a in A0[idx]])
    for x_, y_, z_ in zip(lx[nw], ly[nw], lz[nw]):
        if not (1 <= x_ < HX-1 and 1 <= z_ < HZ-1): continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v = V1[y_, z_+a, x_+b]
            if not (isw[y_, z_+a, x_+b] or solid[v] or N[v] == 'lily_pad'): st['물샘_옆'] += 1
        v = V1[y_-1, z_, x_]
        if not (isw[y_-1, z_, x_] or solid[v]): st['물샘_밑'] += 1
        st['새물칸'] += 1
        if not isw[y_+1, z_, x_]:          # 물 맨 위 칸: 위로 하늘 트임
            above = V1[y_+1:, z_, x_]
            if any(not (N[v] in AIRN or N[v] in ('lily_pad',)) for v in above): st['못_하늘가림'] += 1
            st['못윗면칸'] += 1
    # 뜬 땅: 새로 놓은 단단한 땅 블록 밑이 공기·풀
    nsol = np.array([N[a] in NATN for a in A1[idx]])
    for x_, y_, z_ in zip(lx[nsol], ly[nsol], lz[nsol]):
        v = V1[y_-1, z_, x_]
        if N[v] in AIRN or N[v] in SOFTN: st['뜬땅블록'] += 1
    core = np.zeros(V1.shape[1:], bool); core[M:M+T, M:M+T] = True
    chg = np.zeros(V1.shape, bool); chg[ly, lz, lx] = True; chc = chg.any(0) & core
    f0, f1 = s3.floating_leaves(V0, K), s3.floating_leaves(V1, K)
    o0, o1 = s3.orphan_leaves(V0, K), s3.orphan_leaves(V1, K)
    st['새뜬잎'] += int((f1 & ~f0 & core[None]).sum()); st['새줄기없는잎'] += int((o1 & ~o0 & core[None]).sum())
    # 덮개·맨 흙(바뀐 열, 물 아닌 땅)
    for VV, which in ((V0, 0), (V1, 1)):
        G_ = K['G'][VV]; top = HY-1-np.argmax(G_[::-1], 0)
        tb = np.take_along_axis(VV, top[None], 0)[0]; ab = np.take_along_axis(VV, np.clip(top+1, 0, HY-1)[None], 0)[0]
        land = chc & np.array([n == 'grass_block' for n in N])[tb]
        cov = land & np.array([n in SOFTN and n not in AIRN for n in N])[ab]
        bare = chc & np.array([n in DIRTS for n in N])[tb]
        if which == 0: land0 += int(land.sum()); cover0 += int(cov.sum()); baredirt0 += int(bare.sum())
        else: land1 += int(land.sum()); cover1 += int(cov.sum()); baredirt1 += int(bare.sum())
    # 옆으로 드러난 흙(B31): 바뀐 열에서 흙 칸의 옆이 공기
    dirt = np.array([n in DIRTS for n in N])[V1]; air = np.array([n in AIRN for n in N])[V1]
    side = np.zeros(V1.shape, bool)
    side[:, 1:, :] |= air[:, :-1, :]; side[:, :-1, :] |= air[:, 1:, :]; side[:, :, 1:] |= air[:, :, :-1]; side[:, :, :-1] |= air[:, :, 1:]
    st['옆드러난흙_후'] += int((dirt & side & chc[None]).sum())
    dirt0 = np.array([n in DIRTS for n in N])[V0]; air0 = np.array([n in AIRN for n in N])[V0]; side0 = np.zeros(V0.shape, bool)
    side0[:, 1:, :] |= air0[:, :-1, :]; side0[:, :-1, :] |= air0[:, 1:, :]; side0[:, :, 1:] |= air0[:, :, :-1]; side0[:, :, :-1] |= air0[:, :, 1:]
    st['옆드러난흙_전'] += int((dirt0 & side0 & chc[None]).sum())
    print('창', wx, wz, dict(st), flush=True)
res = dict(st); res['칸'] = len(cells); res['리전'] = sorted({f'r.{a}.{b}.mca' for a, b in zip(X >> 9, Z >> 9)})
res['덮개_바뀐잔디열'] = dict(전=round(cover0/max(land0, 1), 3), 후=round(cover1/max(land1, 1), 3), 잔디열_전=land0, 잔디열_후=land1)
res['맨흙윗면_바뀐열'] = dict(전=baredirt0, 후=baredirt1)
res['후블록'] = collections.Counter(N[a] for a in A1).most_common(14)
json.dump(res, open(HERE/REGN/'얹은뒤검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
