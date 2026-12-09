"""황혼 가문비 목록을 얹은 뒤 새로 뜨는 잎을 공기로 더함(되풀이, 세계 쓰기 0). 남은 가문비(범위 안)도 잼. python -I -X utf8 n3b_뜬잎걷기.py"""
import sys, os, json, collections, importlib.util, shutil
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
sp2 = importlib.util.spec_from_file_location('n3', os.path.join(H, 'n3_황혼가문비.py'))
io, L = S3.io, S3.L
src = os.path.join(H, 'plan_황혼가문비.json'); bak = os.path.join(H, 'plan_황혼가문비_뜬잎전.json')
if not os.path.exists(bak): shutil.copy2(src, bak)
plan = json.load(open(bak, encoding='utf8'))['칸']
import numpy as np
d = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); bn = [str(s).split(':')[-1] for s in d['bnames']]; gb = d['gbio']
TWB = {'maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed'}; twid = np.array([n in TWB for n in bn])
M = np.load(os.path.join(TD, '마스크_황혼.npz')); MO = M['origin']; BAS = M['BASIN']
INST = json.load(open(os.path.join(H, '설치상자_지금.json'), encoding='utf8'))
byw = collections.defaultdict(list)
for c in plan: byw[(c['x'] // 256, c['z'] // 256)].append(c)
add = []; left = collections.Counter(); leftex = []
for (wx, wz) in sorted(byw):
    MG = 24
    V0, (OX, OZ) = L.read_box(wx * 256 - MG, wz * 256 - MG, wx * 256 + 255 + MG, wz * 256 + 255 + MG)
    HY, HZ, HX = V0.shape; V1 = V0.copy()
    for c in plan:
        if OX <= c['x'] < OX + HX and OZ <= c['z'] < OZ + HZ: V1[c['y'] + 64, c['z'] - OZ, c['x'] - OX] = S3.pkey(c['후'])
    core = np.zeros((HZ, HX), bool); core[MG:MG + 256, MG:MG + 256] = True
    # 지운 칸 바로 위의 눈 층·풀·꽃(받침 잃음)도 걷음(검토 C2)
    K = S3.luts(); N = io.REG.names
    for c in plan:
        if c['후'] != 'minecraft:air' or not (wx * 256 <= c['x'] < wx * 256 + 256 and wz * 256 <= c['z'] < wz * 256 + 256): continue
        y, z, x = c['y'] + 64, c['z'] - OZ, c['x'] - OX
        for up in (1, 2):
            v = V1[y + up, z, x]
            if (K['SOFT'][v] or N[v] == 'snow') and K['A'][V1[y + up - 1, z, x]]:
                add.append(dict(x=c['x'], y=c['y'] + up, z=c['z'], 전=io.REG.keys[v], 후='minecraft:air', 왜='지운 가문비 위 받침 잃은 눈·풀 걷음')); V1[y + up, z, x] = io.AIR
            else: break
    for rnd in range(5):
        K = S3.luts(); f0 = S3.floating_leaves(V0, K); f1 = S3.floating_leaves(V1, K); nf = f1 & ~f0 & core[None]
        if not nf.any(): break
        for y, z, x in np.argwhere(nf):
            add.append(dict(x=int(x + OX), y=int(y - 64), z=int(z + OZ), 전=io.REG.keys[V1[y, z, x]], 후='minecraft:air', 왜='가문비 지운 뒤 뜬 잎 걷음'))
            V1[y, z, x] = io.AIR
    # 범위 안 남은 가문비
    N = io.REG.names; spm = np.array([n in ('spruce_leaves', 'spruce_log', 'spruce_wood') for n in N])
    for y, z, x in np.argwhere(spm[V1] & core[None]):
        X, Z = int(x + OX), int(z + OZ)
        i, j = Z - MO[1], X - MO[0]
        ina = twid[gb[Z // 4, X // 4]] or (0 <= i < BAS.shape[0] and 0 <= j < BAS.shape[1] and BAS[i, j])
        if not ina: left['범위밖(눈 바이옴 등)'] += 1; continue
        if any(b['box'][0] - 2 <= X <= b['box'][2] + 2 and b['box'][1] - 2 <= Z <= b['box'][3] + 2 for b in INST): left['설치상자 둘레'] += 1; continue
        left['범위안 ' + N[V1[y, z, x]]] += 1
        if len(leftex) < 10: leftex.append((X, int(y - 64), Z, N[V1[y, z, x]]))
    print(wx, wz, '더함', len(add), dict(left), flush=True)
json.dump({'칸': plan + add}, open(src, 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(dict(뜬잎더함=len(add), 목록칸=len(plan) + len(add), 남은가문비=dict(left), 예=leftex), ensure_ascii=False))
