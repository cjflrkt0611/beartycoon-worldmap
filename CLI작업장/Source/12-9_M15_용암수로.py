"""12-9 M15 용암 수로(사용자 피드백 11/28): 가로막는 다리는 없이, 섬 2개 + 둑에서 내민 곶 5개. 12-9 작업본 r.2.2 의 M15 상자 안에만 쓴다.
원래 용암 = 기준 백업 20261128_0100. 사용: 12-9_M15_용암수로.py [design|apply|verify]"""
import sys, importlib.util, json, collections, shutil, time
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
io = C.io
BASE = C.ROOT.parent / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261128_0100/dimensions/minecraft/overworld/region'
DST = C.ROOT / '월드/정본작업본_12-9/region'; OLD121 = C.ROOT / '월드/정본작업본_12-1/region'
ED = C.ROOT / 'Editing/12-9'; PV = C.ROOT / 'Preview/12-9'
mode = sys.argv[1] if len(sys.argv) > 1 else 'design'
X0, Z0, X1, Z1, Y0, Y1 = 1100, 1050, 1290, 1140, 170, 262
MBOX = (1080, 1321, 1050, 1141)
CH = (1125, 1236, 1080, 1113)
ISLES = [(1172, 1090, 3.2, 21), (1201, 1103, 2.6, 22)]                 # 12-1 과 같은 섬 2개
# 보정 1차: 번갈음을 깨고(북·남·남·북·북), 하나는 짧게(7칸), 하나는 흐름 쪽으로 눕힘
CAPES = [(1150, 'N', 12, 5.5, 31, 0.1), (1164, 'S', 14, 5.0, 32, -0.1), (1183, 'S', 7, 4.5, 36, 0.15), (1199, 'N', 13, 4.5, 33, 0.75), (1224, 'N', 10, 4.0, 35, 0.0)]   # (가운데 x, 둑, 내민 길이, 반폭, 씨앗, 눕힘)
REG = 'r.2.2.mca'


def box(regdir):
    C.SRC = regdir
    return C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True)


def lava_top(V):
    names, kind = C.tables()
    lava = names[V] == 'lava'; ny = V.shape[0]
    lt = ny - 1 - np.argmax(lava[::-1], axis=0); lt[~lava.any(0)] = -1
    return lava, lt


def design(V):
    lava, lt = lava_top(V); H, W = lt.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1].astype(np.float32)
    inch = (xx >= CH[0]) & (xx < CH[1]) & (zz >= CH[2]) & (zz < CH[3]) & (lt >= 0)
    m = np.zeros((H, W), bool)
    for xc, zc, r, seed in ISLES:
        n1 = C.noise((H, W), 5, seed, 2)
        m |= (np.hypot((xx - xc) / (r * 1.5), (zz - zc) / r) * (1 + 0.35 * n1)) < 1
    isl = m & inch
    cape = np.zeros((H, W), bool)
    for xc, side, L, w, seed, lean in CAPES:
        n1 = C.noise((H, W), 4, seed, 2); n1 /= n1.std()
        dbank = (zz - 1081.5) if side == 'N' else (1109.5 - zz)                           # 둑에서의 거리
        u = (xx - xc - lean * dbank) / w                                                 # 눕힘: 내밀수록 하류(동쪽)로
        prof = L * np.clip(1 - u * u, 0, 1) ** 0.6 + 1.2 * n1
        cape |= (dbank < prof) & (np.abs(u) < 1.05)
    cape &= inch
    rock = isl | cape
    # 물길 폭의 절반 이상은 항상 용암: x 줄마다 용암 비율이 0.5 아래면 둑에서 먼 곶 칸부터 뺀다
    for xi in range(W):
        col_l = inch[:, xi]
        if not col_l.any(): continue
        while rock[:, xi].sum() > 0.45 * col_l.sum():
            zc_ = np.nonzero(cape[:, xi])[0]
            if not len(zc_): break
            mid = np.abs(zc_ + Z0 - 1095.5); k = zc_[np.argmin(mid)]
            cape[k, xi] = False; rock[k, xi] = False
    # 1–2칸 가시 정리
    rock = nd.binary_opening(rock, structure=np.ones((2, 2), bool)) | isl
    lab, n = nd.label(rock)
    for i in range(1, n + 1):
        if (lab == i).sum() < 6: rock[lab == i] = False
    # 높이: 둘레(8방) 용암면 가운데 가장 높은 것 + 1, 덩어리 노이즈로 +0/+1
    ltm = lt.copy()
    for dz_ in (-1, 0, 1):
        for dx_ in (-1, 0, 1): ltm = np.maximum(ltm, np.roll(np.roll(lt, dz_, 0), dx_, 1))
    hb = (C.noise((H, W), 6, 31, 2) > 0.15).astype(int)
    top = ltm + 1 + hb
    mat = C.noise((H, W), 7, 41, 2)
    return rock, top, mat, lava, lt, inch, isl


def metrics(V, V0):
    """V = 검사할 판, V0 = 원래(기준). 반환 dict"""
    names, kind = C.tables()
    lava0, lt0 = lava_top(V0); lava, lt = lava_top(V)
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    inch = (xx >= CH[0]) & (xx < CH[1]) & (zz >= CH[2]) & (zz < CH[3])
    l0 = (lt0 >= 0); l1 = (lt >= 0)
    lab0, n0 = nd.label(l0); lab1, n1 = nd.label(l1)
    # 수로 양 끝(분화구 쪽 x≤1135, 못 쪽 x≥1238)이 한 덩어리로 이어지는가
    a = set(np.unique(lab1[:, :1136 - X0][l1[:, :1136 - X0]]).tolist()); b = set(np.unique(lab1[:, 1238 - X0:][l1[:, 1238 - X0:]]).tolist())
    # 3차원으로도: 용암 칸(6방) 덩어리
    l3_0 = nd.label(lava0)[1]; l3_1 = nd.label(lava)[1]
    frac = []
    for x in range(1140, 1231):
        c0 = (l0 & inch)[:, x - X0].sum(); c1 = (l1 & inch)[:, x - X0].sum()
        if c0: frac.append((c1 / c0, x))
    best = 0
    for z in range(CH[2], CH[3]):
        row = (l1 & inch)[z - Z0]; cur = 0
        for v in row[CH[0] - X0:CH[1] - X0]:
            cur = cur + 1 if v else 0; best = max(best, cur)
    rock = l0 & ~l1 & inch
    labr, nr = nd.label(rock, structure=np.ones((3, 3)))
    span = 0; sizes = []
    for i in range(1, nr + 1):
        zs = np.nonzero(labr == i)[0] + Z0
        sizes.append((int((labr == i).sum()), int(zs.min()), int(zs.max())))
        if zs.min() <= 1083 and zs.max() >= 1108: span += 1
    return dict(용암열_2D덩어리_전후=[int(n0), int(n1)], 수로양끝_한덩어리=bool(a & b), 용암칸_3D덩어리_전후=[int(l3_0), int(l3_1)], 수로폭_용암비율_최소=[round(float(min(frac)[0]), 2), int(min(frac)[1])],
                곧은용암_최장=int(best), 암반덩어리=nr, 암반_크기_z범위=sizes, 양둑잇는암반=span, 암반열=int(rock.sum()))


def leaks(Vv):
    names, kind = C.tables()
    lv = names[Vv] == 'lava'; air = kind[Vv] == 0
    c = np.zeros_like(lv)
    c[:, 1:, :] |= lv[:, 1:, :] & air[:, :-1, :]; c[:, :-1, :] |= lv[:, :-1, :] & air[:, 1:, :]
    c[:, :, 1:] |= lv[:, :, 1:] & air[:, :, :-1]; c[:, :, :-1] |= lv[:, :, :-1] & air[:, :, 1:]
    c[1:] |= lv[1:] & air[:-1]
    return c


S = box(BASE)                                     # 원래
C.SRC = BASE; C.DST = DST
C.ensure_region = lambda rx, rz: (DST / f'r.{rx}.{rz}.mca') if (DST / f'r.{rx}.{rz}.mca').exists() else None
if mode in ('design', 'apply'):
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1)
    names, kind = C.tables()
    print('작업본(12-9)의 M15 둘레가 기준과 같은 칸', int((B.V == S.V).sum()), '/', B.V.size)
    if mode == 'apply': assert (B.V == S.V).all(), '작업본의 이 상자가 기준과 다름(이미 적용됐는지 확인)'
    B.V[:] = S.V; B.V0[:] = S.V if mode == 'design' else B.V0
    rock, top, mat, lava, lt, inch, isl = design(S.V)
    BAS = C.R.get('basalt', axis='y'); SB = C.R.get('smooth_basalt'); BK = C.R.get('blackstone')
    V = B.V; nl = na = 0
    for z, x in zip(*np.nonzero(rock)):
        blk = BK if mat[z, x] < -0.35 else (SB if mat[z, x] > 0.30 else BAS)
        col = V[:, z, x]; li = np.nonzero(lava[:, z, x])[0]
        col[li] = blk; nl += len(li)
        for y in range(lt[z, x] + 1, top[z, x] + 1):
            if col[y] == C.AIR: col[y] = blk; na += 1
    print('암반 열', int(rock.sum()), '(섬', int(isl.sum()), ') 용암→암반', nl, '위에 얹은 칸', na)
    mt = metrics(V, S.V); print(mt)
    l0, l1 = leaks(S.V), leaks(V); newleak = int((l1 & ~l0).sum()); print('용암이 공기와 맞닿은 칸 전', int(l0.sum()), '후', int(l1.sum()), '새로', newleak)
    ok = mt['수로양끝_한덩어리'] and mt['양둑잇는암반'] == 0 and mt['수로폭_용암비율_최소'][0] >= 0.55 and newleak == 0
    if not ok: print('기준 못 맞춤 → 쓰지 않음'); sys.exit(1)
    if mode == 'design':
        from PIL import Image
        Image.fromarray(np.concatenate([C.top_image(S.V[:, 15:75, 15:150], Y0, 5), C.top_image(V[:, 15:75, 15:150], Y0, 5)], 0)).save(ED / 'M15_설계.png')
    else:
        pre = ED / 'r.2.2_M15전.mca'
        shutil.copy2(DST / REG, pre)
        with open(C.QA / '12-9_시작해시.txt', 'a', encoding='utf8') as f: f.write(REG + chr(9) + C.sha(DST / REG) + chr(9) + 'M15 적용 전(M10 적용 상태)' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10))
        C.ED = ED
        B.save('M15')
elif mode == 'verify':
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1)
    names, kind = C.tables()
    out = {}
    d = S.V != B.V; ys, zs, xs = np.nonzero(d)
    print('상자 안 전후 다른 칸', int(d.sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, 'y', ys.min() + Y0, ys.max() + Y0)
    pr = collections.Counter(zip(names[S.V[d]].tolist(), names[B.V[d]].tolist())); print(' 전→후', pr.most_common())
    keys = np.array(io.REG.keys)
    lv_same = (keys[S.V] == keys[B.V])[(names[B.V] == 'lava')].all(); print('남은 용암 칸의 level 이 원래와 같음', bool(lv_same))
    mt = metrics(B.V, S.V); print(mt)
    l0, l1 = leaks(S.V), leaks(B.V); print('용암이 공기와 맞닿은 칸 전', int(l0.sum()), '후', int(l1.sum()), '새로', int((l1 & ~l0).sum()))
    FL_ = [i for i, n in enumerate(names) if any(k in n for k in ('planks', '_log', '_wood', 'leaves', 'wool', 'hay', 'fence', 'bookshelf', 'carpet')) or C.kind_of(n) == 2]
    print('바뀐 칸 5칸 안 불 붙는 블록', int((np.isin(B.V, FL_) & nd.binary_dilation(d, iterations=5)).sum()))
    newsolid = d & (kind[B.V] >= 4); bel = np.zeros_like(d); bel[1:] = kind[B.V][:-1] < 4
    print('새 고체 칸 중 밑이 빈 것', int((newsolid & bel).sum()))
    lava0, lt0 = lava_top(S.V); B.analyze()
    hh = collections.Counter(int(B.g[z, x] - (lt0[z, x] + Y0)) for z, x in zip(*np.nonzero(d.any(0)))); print('암반 윗면 − 원래 용암면', sorted(hh.items()))
    # 둘레 용암면보다 낮은 암반(덮일 수 있는 자리)
    lava1, lt1 = lava_top(B.V); ltm = lt1.copy()
    for dz_ in (-1, 0, 1):
        for dx_ in (-1, 0, 1): ltm = np.maximum(ltm, np.roll(np.roll(lt1, dz_, 0), dx_, 1))
    rk = d.any(0); print('옆(8방) 용암면보다 높지 않은 암반 열', int((rk & (B.gi <= ltm)).sum()))
    # M15 적용 전 작업본과 리전 전체 비교: 상자 밖 변경 0
    raw0 = (ED / 'r.2.2_M15전.mca').read_bytes(); raw1 = (DST / REG).read_bytes(); st = collections.Counter()
    for i in range(1024):
        p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
        st['청크0'] += p0 is not None; st['청크1'] += p1 is not None
        if p0 is None or p0 == p1: continue
        _, r0 = io.parse(p0); _, r1 = io.parse(p1); v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1); dd = v0 != v1
        st['바뀐 청크'] += 1; yy, zz_, xx_ = np.nonzero(dd); wx, wz = xx_ + (2 * 32 + (i & 31)) * 16, zz_ + (2 * 32 + (i >> 5)) * 16
        st['바뀐 칸'] += len(yy); st['M15 상자 밖 변경'] += int(((wx < MBOX[0]) | (wx >= MBOX[1]) | (wz < MBOX[2]) | (wz >= MBOX[3])).sum())
        st['수로 용암 열 밖 변경'] += int(((wx < CH[0]) | (wx >= CH[1]) | (wz < CH[2]) | (wz >= CH[3])).sum())
        st['바이옴 다른 청크'] += int(not np.array_equal(io.chunk_biomes(r0), io.chunk_biomes(r1)))
    print('M15 적용 전 작업본(M10 상태)과 비교', dict(st))
    # 12-9 r.2.2 의 바뀐칸(기준 대비) 다시 만들기
    rawb = (BASE / REG).read_bytes(); X, Y, Z, A_, B_ = [], [], [], [], []
    for i in range(1024):
        p0, p1 = io.payload(rawb, i), io.payload(raw1, i)
        if p0 is None or p0 == p1: continue
        _, r0 = io.parse(p0); _, r1 = io.parse(p1); v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1); dd = v0 != v1
        if not dd.any(): continue
        yy, zz_, xx_ = np.nonzero(dd); X.append(xx_ + (2 * 32 + (i & 31)) * 16); Y.append(yy - 64); Z.append(zz_ + (2 * 32 + (i >> 5)) * 16); A_.append(v0[dd]); B_.append(v1[dd])
    keys = np.array(io.REG.keys)
    np.savez_compressed(ED / '바뀐칸_r.2.2.npz', x=np.concatenate(X).astype(np.int32), y=np.concatenate(Y).astype(np.int16), z=np.concatenate(Z).astype(np.int32), 전=keys[np.concatenate(A_)].astype(str), 후=keys[np.concatenate(B_)].astype(str))
    print('바뀐칸_r.2.2.npz 다시 씀(기준 대비 M10+M15)', int(sum(len(a) for a in X)), '칸')
    lines = (C.QA / '12-9_저장해시.txt').read_text(encoding='utf8').splitlines()
    lines = [l for l in lines if not l.startswith(REG)] + [REG + chr(9) + C.sha(DST / REG) + chr(9) + '바뀜(M10+M15)' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((DST / REG).stat().st_mtime))]
    (C.QA / '12-9_저장해시.txt').write_text(chr(10).join(sorted(lines)) + chr(10), encoding='utf8')
    # 그림
    O = box(OLD121)                                # 12-1 다리 판
    names, kind = C.tables()
    mo = metrics(O.V, S.V); print('12-1 다리 판', mo)
    rows = [[(C.top_image(S.V[:, 15:75, 15:150], Y0, 5), '원래 (위에서 x1115–1250 z1065–1125)')], [(C.top_image(O.V[:, 15:75, 15:150], Y0, 5), '12-1 판: 다리 3 + 섬 2')], [(C.top_image(B.V[:, 15:75, 15:150], Y0, 5), '새 판: 섬 2 + 곶 5 (가로막는 다리 없음)')]]
    for eye, look in [((1190.5, 227.62, 1074.5), (1205, 212, 1098)), ((1140, 252, 1072), (1215, 205, 1100)), ((1240, 200, 1118), (1195, 220, 1094))]:
        ims = [C.eye_image(b.V, X0, Y0, Z0, eye, look, maxd=150, size=(380, 230)) for b in (S, O, B)]
        rows.append([(ims[0], f'원래 {eye}'), (ims[1], '12-1 다리 판'), (ims[2], '새 판(같은 시점)')])
    C.compose(rows, PV / 'M15_전후.png', '12-9 M15 화산 동쪽 용암 수로 — 사용자 피드백 반영')
    out = dict(새판=mt, 다리판=mo, 비교=dict(st), 전후=[(a, b, c) for (a, b), c in pr.most_common()])
    json.dump(out, open(ED / 'M15_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
