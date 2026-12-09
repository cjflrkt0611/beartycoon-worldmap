"""독립 검토 15: C 뒤 (1) 받침 잃은 눈 층 12칸의 밑, (2) 범위 안 남은 가문비 칸 전수(잎/원목, 서 있는 줄기인지 누운 통나무인지, 덩어리 중심이 범위 밖인지),
(3) 상자 둘레 남은 가문비가 어느 상자인지. 세계 쓰기 0.  python -I -X utf8 r15_황혼남은것.py"""
import os, json, collections, importlib.util
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; OUT = os.path.join(H, '검토'); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
C = json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']
cx = np.array([c['x'] for c in C]); cy = np.array([c['y'] for c in C]); cz = np.array([c['z'] for c in C]); ca = np.array([S.pkey(c['후']) for c in C])
d_ = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); bn = [str(s).split(':')[-1] for s in d_['bnames']]; gb = d_['gbio']
TWB = {'maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed'}; twid = np.array([n in TWB for n in bn])
M = np.load(os.path.join(TD, '마스크_황혼.npz')); MO = M['origin']; BAS = M['BASIN']
def inr(X, Z):
    X = np.asarray(X); Z = np.asarray(Z); a = twid[gb[Z // 4, X // 4]]
    i, j = Z - MO[1], X - MO[0]; ok = (i >= 0) & (i < BAS.shape[0]) & (j >= 0) & (j < BAS.shape[1])
    b = np.zeros(len(X), bool); b[ok] = BAS[i[ok], j[ok]] > 0
    return a | b
res = collections.OrderedDict(); snow = []; left = []
for zz in range(768, 2080, 256):
    for xx in range(1920, 3640, 256):
        V0, (OX, OZ) = L.read_box(xx, zz, xx + 255, zz + 255); V1 = V0.copy()
        ok = (cx >= OX) & (cx < OX + V0.shape[2]) & (cz >= OZ) & (cz < OZ + V0.shape[1])
        V1[cy[ok] + 64, cz[ok] - OZ, cx[ok] - OX] = ca[ok]
        K = S.luts(); N = io.REG.names
        SN = np.array([n == 'snow' for n in N])
        bel = np.zeros(V1.shape, bool); bel[1:] = K['A'][V1[:-1]]
        bel0 = np.zeros(V1.shape, bool); bel0[1:] = K['A'][V0[:-1]]
        for y, z, x in np.argwhere(SN[V1] & bel & ~bel0):
            snow.append(dict(자리=(int(x + OX), int(y - 64), int(z + OZ)), 밑_전=N[V0[y - 1, z, x]]))
        SP = np.array([n in ('spruce_leaves', 'spruce_log', 'spruce_wood') for n in N])
        ys, zs, xs = np.nonzero(SP[V1])
        if not len(ys): continue
        r = inr(xs + OX, zs + OZ)
        lab, n = nd.label(SP[V1], structure=np.ones((3, 3, 3)))
        for y, z, x in zip(ys[r], zs[r], xs[r]):
            b = V1[y, z, x]
            left.append(dict(자리=(int(x + OX), int(y - 64), int(z + OZ)), 블록=N[b], axis=io.REG.props[b].get('axis'), 덩어리=int(lab[y, z, x]) + 100000 * (xx // 256) + 10000000 * (zz // 256)))
        print(xx, zz, len(snow), len(left), flush=True)
res['받침잃은눈'] = len(snow); res['받침잃은눈_밑전'] = dict(collections.Counter(s['밑_전'] for s in snow)); res['눈자리'] = [s['자리'] for s in snow]
res['범위안남은가문비칸'] = len(left)
res['종류'] = dict(collections.Counter(l['블록'] for l in left)); res['원목axis'] = dict(collections.Counter(str(l['axis']) for l in left if l['블록'] != 'spruce_leaves'))
g = collections.defaultdict(list)
for l in left: g[l['덩어리']].append(l)
summ = []
for k, ls in g.items():
    xs = [l['자리'][0] for l in ls]; zs = [l['자리'][2] for l in ls]; ys = [l['자리'][1] for l in ls]
    summ.append(dict(자리=(min(xs), min(ys), min(zs)), 칸=len(ls), 잎=sum(l['블록'] == 'spruce_leaves' for l in ls), 높이=max(ys) - min(ys) + 1,
                     axis=dict(collections.Counter(str(l['axis']) for l in ls if l['블록'] != 'spruce_leaves'))))
summ.sort(key=lambda d: -d['칸'])
res['덩어리수'] = len(summ); res['잎있는덩어리'] = [s for s in summ if s['잎']][:15]; res['잎없는덩어리_예'] = [s for s in summ if not s['잎']][:12]
res['서있는줄기(세로 3칸↑, 잎 없음)'] = sum(1 for s in summ if not s['잎'] and s['높이'] >= 3)
INST = S.INST
res['상자3575근처'] = [b['label'] + str(b['box']) for b in INST if b['box'][0] - 5 <= 3575 <= b['box'][2] + 5 and b['box'][1] - 5 <= 1645 <= b['box'][3] + 5]
json.dump(res, open(os.path.join(OUT, 'r15_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:6000])
