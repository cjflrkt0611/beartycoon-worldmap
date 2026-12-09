"""황혼의 숲 가문비 지우기 목록(세계 쓰기 0). python -I -X utf8 n3_황혼가문비.py
대상: 단풍 바이옴 6종 또는 운석호 분지(BASIN) 안의 가문비 잎·원목·나무(spruce_leaves/spruce_log/spruce_wood). 눈 바이옴(툰드라 쪽)은 그대로.
- 12/08 바꿔 심은 도감 나무 속 가문비 칸(심은 '후'와 지금이 같음) → 둘레에서 가장 많은 참·짙은참 잎/원목으로 바꿈(나무 모양 유지).
- 그 밖의 가문비 나무(잎이 있는 덩어리) → 공기로(통째로 지움). 줄기 바로 밑 흙이 드러나면 잔디로.
- 잎 없는 가문비 원목 토막(쓰러진 통나무·장식일 수 있음), 껍질 벗긴 원목·판자는 그대로. 설치 상자 둘레 2칸 안도 그대로.
→ plan_황혼가문비.json"""
import sys, os, json, glob, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
io, L = S3.io, S3.L
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
X0, Z0, X1, Z1 = 1950, 780, 3620, 2060
d = np.load(os.path.join(WS, 'Editing', '15-1', '모자이크_후.npz')); bn = [str(s).split(':')[-1] for s in d['bnames']]; gb = d['gbio']
TWB = {'maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed'}
twid = np.array([n in TWB for n in bn])
M = np.load(os.path.join(TD, '마스크_황혼.npz')); MO = M['origin']; BAS = M['BASIN']
INST = json.load(open(os.path.join(H, '설치상자_지금.json'), encoding='utf8'))
# 심은 칸 중 가문비 '후'
planted = {}
for f in sorted(glob.glob(os.path.join(TD, 'plan_황혼_[0-9]*.json'))):
    for c in json.load(open(f, encoding='utf-8'))['칸']:
        if 'spruce' in c['후']: planted[(c['x'], c['y'], c['z'])] = c['후']
print('심은 칸 중 가문비(계획 기록)', len(planted), flush=True)
# 계획에 안 적힌 심은 칸(설계 블록 = 원래 블록이라 빠진 칸)도 설계를 다시 놓아 찾는다(검토 C1)
S3.load_lib(); n_add = 0; DESIGN = {}
CL = np.array([(r['x'], r['z']) for r in json.load(open(os.path.join(H, '가문비_황혼.json'), encoding='utf8'))['덩어리']])
for p_ in json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))['황혼']:
    d_ = S3.LIB.get(p_['t'])
    if d_ is None: continue
    if np.min(np.abs(CL[:, 0] - p_['x']) + np.abs(CL[:, 1] - p_['z'])) > 60: continue
    vx, vz, vb = S3.variant(p_['t'], p_['rot'] // 90)
    for a, b_, c_, bb in zip(vx + p_['x'], d_['y'] + p_['y'], vz + p_['z'], vb):
        kk = io.REG.keys[int(bb)]; key_ = (int(a), int(b_), int(c_))
        DESIGN[key_] = kk
        if 'spruce' in kk and key_ not in planted: planted[key_] = kk; n_add += 1
print('설계로 더 찾은 심은 가문비 칸', n_add, flush=True)
def area_ok(x, z):
    if not (0 <= z // 4 < gb.shape[0]): return False
    if twid[gb[z // 4, x // 4]]: return True
    i, j = z - MO[1], x - MO[0]
    return bool(0 <= i < BAS.shape[0] and 0 <= j < BAS.shape[1] and BAS[i, j])
def inbox(x, z):
    return any(b['box'][0] - 2 <= x <= b['box'][2] + 2 and b['box'][1] - 2 <= z <= b['box'][3] + 2 for b in INST)
out = []; cnt = collections.Counter(); trees = []
MG = 24
for zz in range(Z0, Z1, 256):
    for xx in range(X0, X1, 256):
        V, (OX, OZ) = L.read_box(xx - MG, zz - MG, min(xx + 255, X1) + MG, min(zz + 255, Z1) + MG)
        N = io.REG.names
        SPL = np.array([n == 'spruce_leaves' for n in N]); SPW = np.array([n in ('spruce_log', 'spruce_wood') for n in N])
        OL = np.array([n.endswith('_leaves') and n != 'spruce_leaves' for n in N]); OW = np.array([n.endswith(('_log', '_wood')) and 'spruce' not in n and 'stripped' not in n for n in N])
        S = SPL[V] | SPW[V]
        if not S.any(): continue
        lab, k = nd.label(S, structure=np.ones((3, 3, 3)))
        for i, sl in enumerate(nd.find_objects(lab), 1):
            m = lab[sl] == i; ys, zs_, xs_ = np.nonzero(m); ys = ys + sl[0].start; zs_ = zs_ + sl[1].start; xs_ = xs_ + sl[2].start
            cx, cz = int(xs_.mean()) + OX, int(zs_.mean()) + OZ
            if not (xx <= cx < xx + 256 and zz <= cz < zz + 256): continue
            if not area_ok(cx, cz): cnt['범위 밖(눈 바이옴 등) 덩어리'] += 1; continue
            if inbox(cx, cz): cnt['설치 상자 둘레 덩어리'] += 1; continue
            b = V[ys, zs_, xs_]; nlf = int(SPL[b].sum()); nw = int(SPW[b].sum())
            pl = np.array([(int(x + OX), int(y - 64), int(z + OZ)) in planted and planted[(int(x + OX), int(y - 64), int(z + OZ))].split('[')[0] == io.REG.keys[bb].split('[')[0]
                           for x, y, z, bb in zip(xs_, ys, zs_, b)])
            if nlf == 0 and not pl.any():
                # 선 줄기(높이 4↑, 바닥 넓이 4칸↓)는 잎 없는 가문비 나무로 보고 지움(검토 C3, 권장안), 누운 통나무는 그대로
                foot = len({(a, c) for a, c in zip(xs_, zs_)})
                if (ys.max() - ys.min() + 1) >= 4 and foot <= 4: cnt['선 가문비 줄기(잎 없음) 지움'] += 1
                else: cnt['누운 가문비 통나무(그대로)'] += 1; continue
            natural = ~pl
            # 자연 가문비 줄기가 심은 나무 설계 원목에 26방향으로 닿으면, 그 줄기가 심은 나무를 받치고 있다(재검토 t029) → 지우지 않고 참나무 원목으로
            prop_log = False
            for x, y, z, bb, p in zip(xs_, ys, zs_, b, pl):
                if p or not SPW[bb]: continue
                X, Y, Z = int(x + OX), int(y - 64), int(z + OZ)
                if any(DESIGN.get((X + i, Y + j, Z + k), '').split('[')[0].endswith(('_log', '_wood'))
                       for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)):
                    prop_log = True; break
            if natural.any() and nw and nlf: trees.append(dict(x=cx, z=cz, 칸=int(natural.sum()), y=int(ys.min() - 64)))
            for x, y, z, bb, p in zip(xs_, ys, zs_, b, pl):
                X, Y, Z = int(x + OX), int(y - 64), int(z + OZ); cur = io.REG.keys[bb]
                if p:
                    lo = (slice(max(y - 3, 0), y + 4), slice(max(z - 3, 0), z + 4), slice(max(x - 3, 0), x + 4)); nbv = V[lo].ravel()
                    pr = dict(io.REG.props[bb])
                    if SPL[bb]:
                        c2 = collections.Counter(N[v] for v in nbv if OL[v]); nn = c2.most_common(1)[0][0] if c2 else 'oak_leaves'
                        new = io.REG.keys[io.REG.get('minecraft:' + nn, **pr)]; cnt['심은 나무 속 가문비 잎→' + nn] += 1
                    else:
                        c2 = collections.Counter(N[v] for v in nbv if OW[v]); nn = c2.most_common(1)[0][0] if c2 else 'oak_wood'
                        nn = nn.replace('_log', '_wood') if N[bb] == 'spruce_wood' else nn.replace('_wood', '_log')
                        new = io.REG.keys[io.REG.get('minecraft:' + nn, **pr)]; cnt['심은 나무 속 가문비 원목→' + nn] += 1
                    out.append(dict(x=X, y=Y, z=Z, 전=cur, 후=new, 왜='황혼 가문비 → 심은 나무 잎·원목 맞춤'))
                elif prop_log and SPW[bb]:
                    out.append(dict(x=X, y=Y, z=Z, 전=cur, 후=cur.replace('minecraft:spruce_', 'minecraft:oak_'), 왜='심은 나무를 받치는 가문비 줄기 → 참나무 원목'))
                    cnt['심은 나무 받침 가문비 줄기→참나무'] += 1
                elif (X, Y, Z) in DESIGN and not S3.luts()['A'][S3.pkey(DESIGN[(X, Y, Z)])]:
                    # 자연 가문비가 차지했던 자리가 심은 나무 설계 칸이면 그 설계 블록으로(설계가 가문비면 참나무로 바꿔), 구멍 방지(검토 C1)
                    dk = DESIGN[(X, Y, Z)].replace('minecraft:spruce_', 'minecraft:oak_')
                    if SPL[bb] and dk.split('[')[0].endswith(('_log', '_wood')): dk = cur.replace('minecraft:spruce_leaves', 'minecraft:oak_leaves')  # 잎 자리에 원목을 새로 놓으면 줄기와 안 이어져 뜰 수 있다(재검토 t029) → 잎으로
                    out.append(dict(x=X, y=Y, z=Z, 전=cur, 후=dk, 왜='황혼 가문비 자리 → 심은 나무 설계 칸')); cnt['가문비 자리→심은 나무 설계 칸'] += 1
                else:
                    out.append(dict(x=X, y=Y, z=Z, 전=cur, 후='minecraft:air', 왜='황혼 가문비 나무 지움'))
                    cnt['가문비 지움(잎)' if SPL[bb] else '가문비 지움(원목)'] += 1
                    below = V[y - 1, z, x]
                    if SPW[bb] and N[below] in ('dirt', 'coarse_dirt', 'rooted_dirt') and not (SPW[V[y - 1, z, x]]):
                        out.append(dict(x=X, y=Y - 1, z=Z, 전=io.REG.keys[below], 후='minecraft:grass_block[snowy=false]', 왜='가문비 줄기 밑 흙 → 잔디'))
                        cnt['줄기 밑 흙→잔디'] += 1
        print('창', xx, zz, '칸', len(out), flush=True)
seen = {}
for c in out: seen[(c['x'], c['y'], c['z'])] = c
out = list(seen.values())
json.dump({'칸': out}, open(os.path.join(H, 'plan_황혼가문비.json'), 'w', encoding='utf8'), ensure_ascii=False)
json.dump(trees, open(os.path.join(H, '지우는가문비나무.json'), 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(dict(목록칸=len(out), 지우는나무덩어리=len(trees), 셈=cnt), ensure_ascii=False))
