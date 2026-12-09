"""독립 검토 1: 나무2 목록 셋(A 엘프 가는 나무 빼기, B 고목 둘레 심기, C 황혼 가문비)을 정본 위에 얹어 잰다. 세계 쓰기 0.
순서 A → B → C. 창 256칸 + 여유 32칸. 결과 → r1_결과.json
잼: '전' 대조(A=정본, B=정본+A, C=정본+A+B), 목록끼리 겹침, 새로 뜬 잎·뜬 나무 덩어리·뜬 원목, 두 칸 식물 반쪽, 자작, 물 칸 줄기·잎,
    길 위 땅+6칸 안 잎·줄기, 설치 상자 안·둘레 3칸 새 칸, 받침 잃은 블록(눈·꽃 등), 12/08 심은 나무 구멍,
    A 빼는 나무 남은 칸, C 범위 안 남은 가문비.
python -I -X utf8 r1_전대조_새문제.py"""
import sys, os, json, re, collections, importlib.util, time
import numpy as np, scipy.ndimage as nd
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'; TD = os.path.join(H, '..', '나무'); OUT = os.path.join(H, '검토')
sp = importlib.util.spec_from_file_location('s3b', os.path.join(H, 's3b_고목.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
io, L = S.io, S.L
t0 = time.time()
def P(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)

def load(fs, tag):
    xs, ys, zs, be, af, why = [], [], [], [], [], []
    for f in fs:
        for c in json.load(open(f, encoding='utf8'))['칸']:
            xs.append(c['x']); ys.append(c['y']); zs.append(c['z']); be.append(c['전']); af.append(c['후']); why.append(c['왜'])
    P(tag, len(xs))
    return dict(x=np.array(xs, np.int64), y=np.array(ys, np.int64), z=np.array(zs, np.int64), be=be, af=af, why=why)
import glob
A = load([os.path.join(H, 'plan_엘프가는나무빼기.json')], 'A')
B = load(sorted(glob.glob(os.path.join(H, 'plan_고목_[0-9]*.json'))), 'B')
C = load([os.path.join(H, 'plan_황혼가문비.json')], 'C')
LS = [('A', A), ('B', B), ('C', C)]
# 문자열 → 번호
for nm, D in LS:
    D['bi'] = np.array([S.pkey(s) for s in D['be']], np.int64); D['ai'] = np.array([S.pkey(s) for s in D['af']], np.int64)
    D['code'] = S.enc(D['x'], D['y'], D['z'])
res = collections.OrderedDict()
# 목록 안 같은 칸 두 번, 목록끼리 겹침
for nm, D in LS:
    u, cnt = np.unique(D['code'], return_counts=True); res[f'{nm}_같은칸두번'] = int((cnt > 1).sum())
AB = np.intersect1d(A['code'], B['code']); AC = np.intersect1d(A['code'], C['code']); BC = np.intersect1d(B['code'], C['code'])
res['겹침_A∩B'] = len(AB); res['겹침_A∩C'] = len(AC); res['겹침_B∩C'] = len(BC)
# A∩B 칸: B 전 == A 후 인지
if len(AB):
    ia = {int(c): i for i, c in enumerate(A['code'])}
    bad = sum(1 for i, c in enumerate(B['code']) if int(c) in ia and B['be'][i] != A['af'][ia[int(c)]])
    res['A∩B_B전≠A후'] = bad
# 이름·속성 바뀜 꼴(C 잎·원목 바꾸기: 속성 그대로인지)
pc = collections.Counter(); pex = []
for i in range(len(C['x'])):
    b, a = C['bi'][i], C['ai'][i]
    if io.REG.names[a] in ('air', 'grass_block'): continue
    if io.REG.props[b] != io.REG.props[a]:
        pc['속성다름'] += 1
        if len(pex) < 5: pex.append((C['be'][i], C['af'][i]))
    else: pc['속성같음'] += 1
res['C_바꾼칸_속성'] = dict(pc); res['C_바꾼칸_속성다름_예'] = pex

# 12/08 심은 나무(설계 칸 = 구멍 검사용)
S.load_lib()
PL = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8'))
BAN = S.BANT
RM = [p for p in PL['엘프'] if p['t'] in BAN]
KEEP = [p for p in PL['엘프'] if p['t'] not in BAN] + PL['황혼']
P('빼는', len(RM), '남기는+황혼', len(KEEP))
def design(p):
    d = S.LIB[p['t']]; vx, vz, vb = S.variant(p['t'], p['rot'] // 90)
    return vx + p['x'], d['y'] + p['y'], vz + p['z'], np.asarray(vb, np.int64)
# 황혼 범위
d_ = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); bn = [str(s).split(':')[-1] for s in d_['bnames']]; gb = d_['gbio']
TWB = {'maple', 'amber', 'copper', 'russet', 'olive', 'old_lakebed'}; twid = np.array([n in TWB for n in bn])
M = np.load(os.path.join(TD, '마스크_황혼.npz')); MO = M['origin']; BAS = M['BASIN']
INST = S.INST

# 창 목록
allx = np.concatenate([D['x'] for _, D in LS]); allz = np.concatenate([D['z'] for _, D in LS])
wins = sorted(set(zip((allx // 256).tolist(), (allz // 256).tolist())))
P('창', len(wins))
MG = 32
R = collections.Counter(); EX = collections.defaultdict(list)
def ex(k, v, n=8):
    if len(EX[k]) < n: EX[k].append(v)
SPN = ('spruce_leaves', 'spruce_log', 'spruce_wood')
rm_rem = []   # (t,x,z, 설계원목잎칸, 정본에 있던 칸, 뺀 뒤 남은 칸)
for (wx, wz) in wins:
    V0, (OX, OZ) = L.read_box(wx * 256 - MG, wz * 256 - MG, wx * 256 + 255 + MG, wz * 256 + 255 + MG)
    HY, HZ, HX = V0.shape
    core = np.zeros((HZ, HX), bool); core[wz * 256 - OZ:wz * 256 - OZ + 256, wx * 256 - OX:wx * 256 - OX + 256] = True
    V = V0.copy(); LB = np.zeros(V.shape, np.int8)
    for li, (nm, D) in enumerate(LS, 1):
        lx, lz, ly = D['x'] - OX, D['z'] - OZ, D['y'] + 64
        ok = (lx >= 0) & (lx < HX) & (lz >= 0) & (lz < HZ)
        idx = np.nonzero(ok)[0]
        if not len(idx): continue
        cur = V[ly[idx], lz[idx], lx[idx]]
        inc = core[lz[idx], lx[idx]]
        mm = (cur != D['bi'][idx]) & inc
        R[f'{nm}_전대조칸'] += int(inc.sum()); R[f'{nm}_전불일치'] += int(mm.sum())
        for j in idx[mm][:3]: ex(f'{nm}_전불일치', (int(D['x'][j]), int(D['y'][j]), int(D['z'][j]), io.REG.keys[int(V[ly[j], lz[j], lx[j]])], D['be'][j]))
        V[ly[idx], lz[idx], lx[idx]] = D['ai'][idx]
        LB[ly[idx], lz[idx], lx[idx]] = li
    V1 = V
    K = S.luts(); N = io.REG.names
    ch = (V0 != V1); chc = ch & core[None]
    R['바뀐칸_창안'] += int(chc.sum())
    # 뜬 잎
    f0 = S.floating_leaves(V0, K); f1 = S.floating_leaves(V1, K); nf = f1 & ~f0 & core[None]
    for li, (nm, _) in enumerate(LS, 1): pass
    if nf.any():
        R['새로_뜬잎'] += int(nf.sum())
        for y, z, x in np.argwhere(nf)[:4]: ex('새로_뜬잎', (int(x + OX), int(y - 64), int(z + OZ)))
    # 뜬 나무 덩어리(원목+잎이 땅·단단한 블록에 안 닿음), 뜬 원목(원목끼리만 이어 땅·단단한 블록에 안 닿음; 잎으로만 매달림)
    G = lambda VV: K['G'][VV]
    def float_logs(VV):
        LG = K['LOG'][VV]
        lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
        if n == 0: return np.zeros(VV.shape, bool)
        touch = nd.binary_dilation(G(VV), structure=np.ones((3, 3, 3)))
        hk = np.zeros(n + 1, bool); hk[np.unique(lab[touch & LG])] = True; hk[0] = True
        return LG & ~hk[lab]
    def float_trees(VV):
        TL = K['LOG'][VV] | K['LF'][VV]
        lab, n = nd.label(TL, structure=np.ones((3, 3, 3)))
        if n == 0: return np.zeros(VV.shape, bool)
        touch = nd.binary_dilation(G(VV), structure=np.ones((3, 3, 3)))
        hk = np.zeros(n + 1, bool); hk[np.unique(lab[touch & TL])] = True; hk[0] = True
        return TL & ~hk[lab]
    fl0 = float_logs(V0); fl1 = float_logs(V1); nfl = fl1 & ~fl0 & core[None]
    if nfl.any():
        R['새로_뜬원목'] += int(nfl.sum())
        lab, n = nd.label(nfl, structure=np.ones((3, 3, 3))); R['새로_뜬원목_덩어리'] += n
        for s in nd.find_objects(lab)[:4]: ex('새로_뜬원목', (int(s[2].start + OX), int(s[0].start - 64), int(s[1].start + OZ)))
    ft0 = float_trees(V0); ft1 = float_trees(V1); nft = ft1 & ~ft0 & core[None]
    if nft.any():
        R['새로_뜬나무덩어리칸'] += int(nft.sum())
        for y, z, x in np.argwhere(nft)[:3]: ex('새로_뜬나무덩어리', (int(x + OX), int(y - 64), int(z + OZ)))
    # 두 칸 식물 반쪽
    def half(VV):
        D1 = K['DBL'][VV]; up = np.zeros_like(D1); up[:-1] = D1[1:]; dn = np.zeros_like(D1); dn[1:] = D1[:-1]
        return D1 & ~up & ~dn
    nh = half(V1) & ~half(V0) & core[None]
    R['새_두칸식물반쪽'] += int(nh.sum())
    for y, z, x in np.argwhere(nh)[:3]: ex('새_두칸식물반쪽', (int(x + OX), int(y - 64), int(z + OZ)))
    # 자작
    R['새_자작'] += int((K['BIR'][V1] & ch & core[None]).sum())
    # 물 칸 줄기·잎
    wl = ch & K['LOG'][V1] & (K['WAT'][V0] | K['WAT'][V1]) & core[None]; R['물칸_줄기'] += int(wl.sum())
    wf = ch & K['LF'][V1] & K['WAT'][V0] & core[None]; R['물칸_잎(물→잎)'] += int(wf.sum())
    for y, z, x in np.argwhere(wl)[:3]: ex('물칸_줄기', (int(x + OX), int(y - 64), int(z + OZ)))
    # 길 위 땅+6칸 안 새 잎·줄기
    Hg1 = S.ground(V1, K); Hg0 = S.ground(V0, K)
    ROAD = S.road_box(OX, OZ, HZ, HX)
    pathid = [i for i, n in enumerate(N) if n == 'dirt_path']
    ROAD |= np.isin(np.take_along_axis(V0, Hg0[None], 0)[0], pathid)
    yy = np.arange(HY)[:, None, None]
    newTL = ch & (K['LOG'][V1] | K['LF'][V1])
    rd = newTL & ROAD[None] & (yy < Hg1[None] + 7) & core[None]
    for li, (nm, _) in enumerate(LS, 1):
        v = int((rd & (LB == li)).sum())
        if v: R[f'{nm}_길위_땅6칸안_새잎줄기'] += v
    for y, z, x in np.argwhere(rd)[:3]: ex('길위_새잎줄기', (int(x + OX), int(y - 64), int(z + OZ)))
    # 설치 상자 안(3차원)·둘레 3칸(2차원) 새 칸
    B3, B2, _ = S.inst_box(V0, OX, OZ)
    Bd3 = nd.binary_dilation(B2, iterations=3) if B2.any() else B2
    Bd3s = nd.binary_dilation(B2, structure=np.ones((3, 3)), iterations=3) if B2.any() else B2
    for li, (nm, _) in enumerate(LS, 1):
        m = ch & (LB == li) & core[None]
        a = int((m & B3).sum()); b = int((m & Bd3[None]).sum()); c = int((m & Bd3s[None]).sum())
        if a: R[f'{nm}_상자안_바뀜'] += a
        if b: R[f'{nm}_상자둘레3칸(맨해튼)_바뀜'] += b
        if c: R[f'{nm}_상자둘레3칸(사각)_바뀜'] += c
        if c:
            for y, z, x in np.argwhere(m & Bd3s[None])[:2]: ex(f'{nm}_상자둘레3칸', (int(x + OX), int(y - 64), int(z + OZ), N[V0[y, z, x]], N[V1[y, z, x]]))
    # 받침 잃은 블록(밑이 새로 공기가 된 눈·풀·꽃·카펫 등)
    NEED = K['SOFT'] & ~np.array([n in ('glow_lichen', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'vine') for n in N])
    below_air1 = np.zeros(V1.shape, bool); below_air1[1:] = K['A'][V1[:-1]]
    below_air0 = np.zeros(V1.shape, bool); below_air0[1:] = K['A'][V0[:-1]]
    ul = NEED[V1] & below_air1 & ~below_air0 & core[None]
    R['새_받침잃은블록'] += int(ul.sum())
    for y, z, x in np.argwhere(ul)[:4]: ex('새_받침잃은블록', (int(x + OX), int(y - 64), int(z + OZ), N[V1[y, z, x]]))
    # 덩굴: 붙은 면이 사라짐(새로 공기 옆만 남은 덩굴)
    VI = np.array([n == 'vine' for n in N])
    if VI[V1].any():
        sol1 = ~(K['A'][V1]); sol0 = ~(K['A'][V0])
        def att(s):
            a = np.zeros(s.shape, bool)
            for ax in (1, 2):
                for sh in (1, -1): a |= np.roll(s, sh, axis=ax)
            a[:-1] |= s[1:]
            return a
        uv = VI[V1] & ~att(sol1 & ~VI[V1]) & att(sol0 & ~VI[V0]) & core[None]
        R['새_붙을곳잃은덩굴'] += int(uv.sum())
    # 12/08 심은 나무 구멍(전에 설계대로였는데 뒤에 원목·잎이 아님) / 빼는 나무 남은 칸
    def incore(p): return wx * 256 <= p['x'] < wx * 256 + 256 and wz * 256 <= p['z'] < wz * 256 + 256
    keepset = set()
    for p in KEEP:
        if not (OX - 40 <= p['x'] < OX + HX + 40 and OZ - 40 <= p['z'] < OZ + HZ + 40): continue
        X, Y, Z, b = design(p)
        okk = (X >= OX) & (X < OX + HX) & (Z >= OZ) & (Z < OZ + HZ) & (Y >= -64) & (Y < 320)
        X, Y, Z, b = X[okk], Y[okk], Z[okk], b[okk]
        tl = K['LOG'][b] | K['LF'][b]
        for a_, b_, c_ in zip(X[tl], Y[tl], Z[tl]): keepset.add((int(a_), int(b_), int(c_)))
        if not incore(p): continue
        v0 = V0[Y + 64, Z - OZ, X - OX]; v1 = V1[Y + 64, Z - OZ, X - OX]
        hole = tl & (v0 == b) & ~(K['LOG'][v1] | K['LF'][v1])
        if hole.any():
            R['심은나무_새구멍칸'] += int(hole.sum()); R['심은나무_구멍난그루'] += 1
            ex('심은나무_새구멍', (p['t'], p['x'], p['z'], int(hole.sum()), int(tl.sum())), 12)
    for p in RM:
        if not incore(p): continue
        X, Y, Z, b = design(p)
        okk = (X >= OX) & (X < OX + HX) & (Z >= OZ) & (Z < OZ + HZ)
        X, Y, Z, b = X[okk], Y[okk], Z[okk], b[okk]
        tl = K['LOG'][b] | K['LF'][b]
        nk = np.array([(int(a_), int(b_), int(c_)) not in keepset for a_, b_, c_ in zip(X, Y, Z)], bool)
        v0 = V0[Y + 64, Z - OZ, X - OX]; v1 = V1[Y + 64, Z - OZ, X - OX]
        rm_rem.append((p['t'], p['x'], p['z'], int(tl.sum()), int((tl & (v0 == b)).sum()), int((tl & nk & (v1 == b)).sum()), int((tl & ~nk).sum())))
    # C: 범위 안 남은 가문비
    SPm = np.array([n in SPN for n in N]); SPL = np.array([n == 'spruce_leaves' for n in N])
    sp1 = SPm[V1] & core[None]
    if sp1.any() and wx * 256 >= 1700:
        lab, n = nd.label(SPm[V1], structure=np.ones((3, 3, 3)))
        for i, sl in enumerate(nd.find_objects(lab), 1):
            m = lab[sl] == i; ys_, zs_, xs_ = np.nonzero(m); ys_ += sl[0].start; zs_ += sl[1].start; xs_ += sl[2].start
            cx, cz = int(xs_.mean()) + OX, int(zs_.mean()) + OZ
            if not (wx * 256 <= cx < wx * 256 + 256 and wz * 256 <= cz < wz * 256 + 256): continue
            ina = bool(twid[gb[cz // 4, cx // 4]]) if 0 <= cz // 4 < gb.shape[0] else False
            i_, j_ = cz - MO[1], cx - MO[0]
            inb = bool(0 <= i_ < BAS.shape[0] and 0 <= j_ < BAS.shape[1] and BAS[i_, j_])
            nlf = int(SPL[V1[ys_, zs_, xs_]].sum()); nn = len(ys_)
            if not (ina or inb):
                R['C_남은가문비_범위밖_칸'] += nn; continue
            inbox = any(b['box'][0] - 2 <= cx <= b['box'][2] + 2 and b['box'][1] - 2 <= cz <= b['box'][3] + 2 for b in INST)
            # 덩어리 칸 일부라도 상자+3 안?
            cat = '상자둘레' if inbox else ('잎없는원목토막' if nlf == 0 else '잎있는나무')
            R[f'C_남은가문비_범위안_{cat}_칸'] += nn; R[f'C_남은가문비_범위안_{cat}_덩어리'] += 1
            ex(f'C_남은가문비_범위안_{cat}', (cx, int(ys_.min() - 64), cz, nn, nlf, '분지' if inb else '단풍'), 30)
        # 칸 단위(덩어리 중심이 아닌) 범위 안 가문비 칸
    if wx * 256 >= 1700:
        ys_, zs_, xs_ = np.nonzero(sp1)
        X_, Z_ = xs_ + OX, zs_ + OZ
        ina = twid[gb[Z_ // 4, X_ // 4]]
        i_, j_ = Z_ - MO[1], X_ - MO[0]; okb = (i_ >= 0) & (i_ < BAS.shape[0]) & (j_ >= 0) & (j_ < BAS.shape[1])
        inb = np.zeros(len(X_), bool); inb[okb] = BAS[i_[okb], j_[okb]] > 0
        R['C_범위안_가문비칸_후(칸단위)'] += int((ina | inb).sum())
        sp0 = SPm[V0] & core[None]; ys0, zs0, xs0 = np.nonzero(sp0); X0_, Z0_ = xs0 + OX, zs0 + OZ
        ina0 = twid[gb[Z0_ // 4, X0_ // 4]]; i0, j0 = Z0_ - MO[1], X0_ - MO[0]; okb0 = (i0 >= 0) & (i0 < BAS.shape[0]) & (j0 >= 0) & (j0 < BAS.shape[1])
        inb0 = np.zeros(len(X0_), bool); inb0[okb0] = BAS[i0[okb0], j0[okb0]] > 0
        R['C_범위안_가문비칸_전(칸단위)'] += int((ina0 | inb0).sum())
    P('창', wx, wz, {k: v for k, v in R.items() if '불일치' in k or '새' in k or '뜬' in k})
res['셈'] = dict(R); res['예'] = dict(EX)
rr = np.array([r[3:] for r in rm_rem]) if rm_rem else np.zeros((0, 4))
res['A_빼는나무'] = dict(그루=len(rm_rem), 설계원목잎칸=int(rr[:, 0].sum()), 정본에있던칸=int(rr[:, 1].sum()), 뺀뒤남은칸=int(rr[:, 2].sum()), 이웃설계와겹친칸=int(rr[:, 3].sum()),
                     남은칸_5퍼넘는그루=int(((rr[:, 2] > 0.05 * np.maximum(rr[:, 1], 1)) & (rr[:, 1] > 0)).sum()),
                     남은칸_1칸이상그루=int((rr[:, 2] > 0).sum()), 정본에_거의없던그루=int((rr[:, 1] < 0.5 * rr[:, 0]).sum()))
res['A_남은칸많은그루'] = sorted([list(r) for r in rm_rem if r[5] > 0], key=lambda r: -r[5])[:20]
json.dump(res, open(os.path.join(OUT, 'r1_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res, ensure_ascii=False, default=str)[:6000])
