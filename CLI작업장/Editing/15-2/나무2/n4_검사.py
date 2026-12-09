"""나무2 목록 셋을 정본 위에 얹어 검사(세계 쓰기 0). python -I -X utf8 n4_검사.py
순서: 엘프가는나무빼기 → 고목(plan_고목_*.json 합침) / 황혼가문비 따로. 창 256칸 + 여유 24칸.
잼: '전' 불일치, 새로 뜬 잎(어떤 단단한 블록에도 안 닿는 잎 덩어리), 새 줄기 없는 잎(참고), 두 칸 식물 반쪽, 남은 가문비(황혼 범위), 새 자작, 물 칸 줄기."""
import sys, os, json, glob, collections, importlib.util
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); TD = os.path.join(H, '..', '나무')
sp = importlib.util.spec_from_file_location('s3', os.path.join(TD, 's3_배정.py')); S3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(S3)
io, L = S3.io, S3.L
def load(fs):
    c = []
    for f in fs: c += json.load(open(f, encoding='utf8'))['칸']
    return c
SETS = {'엘프': [load([os.path.join(H, 'plan_엘프가는나무빼기.json')]), load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))))],
        '황혼': [load([os.path.join(H, 'plan_황혼가문비.json')])]}
res = {}
for nm, lists in SETS.items():
    allc = [c for l in lists for c in l]
    byw = collections.defaultdict(list)
    for li, l in enumerate(lists):
        for c in l: byw[(c['x'] // 256, c['z'] // 256)].append((li, c))
    r = collections.Counter(); ex = collections.defaultdict(list)
    for (wx, wz), cs in sorted(byw.items()):
        MG = 24
        V0, (OX, OZ) = L.read_box(wx * 256 - MG, wz * 256 - MG, wx * 256 + 255 + MG, wz * 256 + 255 + MG)
        HY, HZ, HX = V0.shape
        # 이웃 창 칸도 여유 안이면 얹음(가장자리 판정용)
        near = [(li, c) for li, l in enumerate(lists) for c in l if OX <= c['x'] < OX + HX and OZ <= c['z'] < OZ + HZ]
        V1 = V0.copy()
        for li in range(len(lists)):
            for lj, c in near:
                if lj != li: continue
                y, z, x = c['y'] + 64, c['z'] - OZ, c['x'] - OX
                inw = wx * 256 <= c['x'] < wx * 256 + 256 and wz * 256 <= c['z'] < wz * 256 + 256
                if inw and io.REG.keys[V1[y, z, x]] != c['전']:
                    r['전_불일치'] += 1
                    if len(ex['전_불일치']) < 5: ex['전_불일치'].append((c['x'], c['y'], c['z'], io.REG.keys[V1[y, z, x]], c['전']))
                V1[y, z, x] = S3.pkey(c['후'])
        K = S3.luts()
        core = np.zeros((HZ, HX), bool); core[MG:MG + 256, MG:MG + 256] = True
        f0 = S3.floating_leaves(V0, K); f1 = S3.floating_leaves(V1, K)
        nf = (f1 & ~f0) & core[None]; r['새로_뜬잎'] += int(nf.sum())
        for y, z, x in np.argwhere(nf)[:3]: ex['새로_뜬잎'].append((int(x + OX), int(y - 64), int(z + OZ)))
        o0 = S3.orphan_leaves(V0, K); o1 = S3.orphan_leaves(V1, K); r['새_줄기없는잎(참고)'] += int(((o1 & ~o0) & core[None]).sum())
        D1 = K['DBL'][V1]
        if D1.any():
            up = np.zeros_like(D1); up[:-1] = D1[1:]; dn = np.zeros_like(D1); dn[1:] = D1[:-1]
            half = D1 & ~up & ~dn & core[None]
            D0 = K['DBL'][V0]; up0 = np.zeros_like(D0); up0[:-1] = D0[1:]; dn0 = np.zeros_like(D0); dn0[1:] = D0[:-1]
            half0 = D0 & ~up0 & ~dn0 & core[None]
            r['새_두칸식물반쪽'] += int((half & ~half0).sum())
        N = io.REG.names
        BIR = K['BIR']; r['새_자작'] += int((BIR[V1] & ~BIR[V0] & core[None]).sum())
        LOGM = K['LOG'][V1]; r['물칸_줄기'] += int((LOGM & K['WAT'][V1] & ~(K['LOG'][V0] & K['WAT'][V0]) & core[None]).sum())
        if nm == '황혼':
            spm = np.array([n in ('spruce_leaves', 'spruce_log', 'spruce_wood') for n in N])
            r['가문비_남음_창안(범위밖 포함)'] += int((spm[V1] & core[None]).sum()); r['가문비_전_창안'] += int((spm[V0] & core[None]).sum())
        if nm == '엘프':
            lit = np.array([n in ('glowstone',) for n in N]); r['발광석_새칸'] += int((lit[V1] & ~lit[V0] & core[None]).sum())
        print(nm, wx, wz, dict(r), flush=True)
    res[nm] = dict(셈=dict(r), 예=dict(ex), 칸=len(allc))
json.dump(res, open(os.path.join(H, '검사_나무2.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str))
