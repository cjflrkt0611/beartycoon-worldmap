"""12-15 2단계: 무엇을 고칠지 정하고(decide) 작업본에 쓴다(apply, 리전 단위·이어하기 가능).
사용: 12-15_2_고치기.py decide | apply"""
import sys, importlib.util, pathlib, json, collections, time, shutil, hashlib
sp = importlib.util.spec_from_file_location('k15', str(pathlib.Path(__file__).with_name('12-15_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
C, F, io, P = K.C, K.F, K.io, K.P
ED = K.ED; W = K.W; N = K.N
mode = sys.argv[1]
PASS = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
SFX = '' if PASS == 1 else str(PASS)
SRC = '전' if PASS == 1 else '후'
BIT = dict(A=1, B=2, C=4, FLOAT=8, FALL=16, COV=32, GAP=64)
BAN = ('coarse_dirt', 'andesite')
S8 = np.ones((3, 3), bool)


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def noise(shape, scale, seed):
    rng = np.random.default_rng(seed)
    g = rng.standard_normal((int(shape[0] / scale) + 3, int(shape[1] / scale) + 3)).astype(np.float32)
    z = ndi.zoom(g, scale, order=3)[:shape[0], :shape[1]]
    return z / max(1e-6, z.std())


def zone_lobby():
    k = list(F.SEEDS); zz, xx = np.mgrid[0:W:8, 0:W:8]
    d = np.stack([np.hypot(xx - F.SEEDS[n][0], zz - F.SEEDS[n][1]) for n in k]); a = np.argmin(d, 0) == k.index('로비')
    return np.repeat(np.repeat(a, 8, 0), 8, 1)


def locks(M, f):
    lock = ~f['valid']
    lock |= ndi.binary_dilation(M['art'], iterations=2)
    for (x0, x1, z0, z1) in C.boxes(): lock[max(0, z0 - 16):z1 + 17, max(0, x0 - 16):x1 + 17] = True
    for (x0, x1, z0, z1) in K.EXCL_CHUNKS: lock[z0:z1 + 1, x0:x1 + 1] = True
    for (x0, x1, z0, z1, _) in K.LANDMARK: lock[z0:z1 + 1, x0:x1 + 1] = True
    lock |= M['tree']
    fl = ndi.binary_dilation(M['fln'] | f['fluidcol'], S8)
    return lock, fl


if mode == 'decide':
    M = K.mosaic(SRC); f = K.find(M, SRC, cache=(PASS == 1)); nm = M['names']; idx = {str(n): i for i, n in enumerate(nm)}
    H = f['H']; Hs = f['Hs']; valid = f['valid']
    lock, fl = locks(M, f); cave = M['cav'] >= 4
    P('잠금 열', int(lock.sum()), '유체 둘레 열', int(fl.sum()))
    Hnew = H.copy(); bits = np.zeros((W, W), np.uint8); ctop = np.full((W, W), -1, np.int16)
    st = collections.Counter(); zone = collections.defaultdict(collections.Counter)
    iceid = [idx[n] for n in ('ice', 'packed_ice', 'blue_ice') if n in idx]
    # ---------- A
    labA, _ = ndi.label(f['RA'] >= 1, S8)
    selA = [r for r in f['rowsA'] if r[4] == '' and r[3] <= 3 and (r[5] == '평탄 속' or r[3] >= 2)]
    st['A 대상(표시 없음, 깊이≤3, 평탄 속 또는 깊이 2–3)'] = len(selA)
    lut = np.zeros(labA.max() + 1, bool); lut[[labA[z, x] for x, z, *_ in selA]] = True; mA = lut[labA]
    badlab = np.unique(labA[mA & (lock | fl | cave | (f['clo'] > 240))]); lutbad = np.zeros(labA.max() + 1, bool); lutbad[badlab] = True
    okA = mA & ~lutbad[labA]
    Hnew[okA] = f['clo'][okA]; bits[okA] |= BIT['A']
    doneA = 0
    for x, z, ar, dp, flag, ctx, zn in selA:
        if okA[z, x]: doneA += 1; zone['A'][zn] += 1
    st['A 고칠 곳'] = doneA; st['A 잠금·유체 옆·동굴 위·Y240 넘어 뺀 곳'] = len(selA) - doneA; st['A 칸'] = int(okA.sum())
    # ---------- B
    labB, _ = ndi.label(f['RB'] >= 1, S8)
    selB = [r for r in f['rowsB'] if r[4] == '' and r[3] <= 3 and (r[5] == '평탄 속' or r[3] >= 2)]
    st['B 대상(표시 없음, 높이≤3, 평탄 속 또는 높이 2–3)'] = len(selB)
    lut = np.zeros(labB.max() + 1, bool); lut[[labB[z, x] for x, z, *_ in selB]] = True; mB = lut[labB]
    badlab = np.unique(labB[mB & (lock | fl | np.isin(M['top'], iceid))]); lutbad = np.zeros(labB.max() + 1, bool); lutbad[badlab] = True
    okB = mB & ~lutbad[labB]
    Hnew[okB] = f['opn'][okB]; bits[okB] |= BIT['B']
    doneB = 0
    for x, z, ar, dp, flag, ctx, zn in selB:
        if okB[z, x]: doneB += 1; zone['B'][zn] += 1
    st['B 고칠 곳'] = doneB; st['B 잠금·유체 옆·얼음이라 뺀 곳'] = len(selB) - doneB; st['B 칸'] = int(okB.sum())
    # 뜬 블록(B 표시 '뜬 블록')
    selF = [r for r in f['rowsB'] if r[4] == '뜬 블록']
    lut = np.zeros(labB.max() + 1, bool); lut[[labB[z, x] for x, z, *_ in selF]] = True; mF = lut[labB] & (M['gap'] > 0)
    okF = mF & ~lock & ~fl & ~np.isin(M['top'], iceid)
    bits[okF] |= BIT['FLOAT']; st['B 뜬 블록 대상'] = len(selF); st['B 뜬 블록 고칠 열'] = int(okF.sum())
    for x, z, *_r in selF:
        if okF[z, x]: zone['뜬 블록'][_r[-1]] += 1
    # ---------- C
    selC = [r for r in f['rowsC'] if r[4] >= 70]
    st['C 대상(점수 70↑)'] = len(selC)
    clab = f['clab']; lutc = np.zeros(clab.max() + 1, bool); lutc[[r[5] for r in selC]] = True; mC = lutc[clab]
    grp, ng = ndi.label(ndi.binary_dilation(mC, iterations=4), S8)
    Hbase = Hnew.astype(np.float32)          # A·B 고친 뒤 높이에서 시작
    doneC = 0; skipC = 0; cells = 0; flatleft = 0; grpn = 0; crec = []
    for gi, sl in enumerate(ndi.find_objects(grp)):
        z0, z1, x0, x1 = max(0, sl[0].start - 6), min(W, sl[0].stop + 6), max(0, sl[1].start - 6), min(W, sl[1].stop + 6)
        bm = mC[z0:z1, x0:x1] & (grp[z0:z1, x0:x1] == gi + 1)
        om = ndi.binary_dilation(bm, iterations=2)                     # 메울 구역(그릇 + 둘레 2칸)
        lk = (lock | fl | cave)[z0:z1, x0:x1]
        nb = len(np.unique(clab[z0:z1, x0:x1][bm]))
        if lk[om].mean() > 0.10: skipC += nb; continue
        hh = Hbase[z0:z1, x0:x1].copy()
        # 둘레 고리에서 안쪽으로 조화 보간(막 풀기): 구역 안은 바깥 고리 높이의 흐름을 따른다
        S = hh.copy(); S[om] = hh[ndi.binary_dilation(om, iterations=2) & ~om].mean()
        for _ in range(600):
            avg = (np.roll(S, 1, 0) + np.roll(S, -1, 0) + np.roll(S, 1, 1) + np.roll(S, -1, 1)) / 4
            S[om] = avg[om]
        ring = ndi.binary_dilation(om, iterations=8) & ~om
        rough = float(np.abs(hh - ndi.uniform_filter(hh, 3))[ring].mean()) if ring.any() else 0.2
        nz = noise(hh.shape, 5, 1500 + gi) * np.clip(rough * 1.5, 0.25, 0.6)
        tgt = np.rint(S + nz).astype(np.int16)
        hi_ = H[z0:z1, x0:x1]
        new = np.where(om & ~lk, np.maximum(hi_, tgt), hi_)
        new = np.minimum(new, np.maximum(hi_, 240))
        # 16칸 넘는 완전 평면 깨기(메운 칸 안에서): 평면 속 일부 덩이를 1칸 낮춤(원래 높이 아래로는 안 내림)
        for it in range(12):
            chg = new > hi_; bad = np.zeros(chg.shape, bool)
            for v in np.unique(new[chg]):
                lb, n = ndi.label(chg & (new == v))
                if n:
                    sz = np.bincount(lb.ravel()); bad |= (sz[lb] > 16) & (lb > 0)
            if not bad.any(): break
            n2 = noise(hh.shape, 3, 9000 + gi * 13 + it)
            sel = bad & (n2 > 0.3) & (new - 1 >= hi_)
            if not sel.any(): sel = bad & (n2 > -0.3) & (new - 1 >= hi_)
            new[sel] -= 1
        chg = new > hi_
        if not chg.any(): skipC += nb; continue
        fl16 = 0
        for v in np.unique(new[chg]):
            lb, n = ndi.label(chg & (new == v)); sz = np.bincount(lb.ravel())[1:]; fl16 += int((sz > 16).sum())
        flatleft += fl16
        # 지표 재질: 둘레 고리 주재질(거친 흙·안산암이면 그 다음)
        tops = M['top'][z0:z1, x0:x1][ring & ~lk]; u, c = np.unique(tops, return_counts=True); order = [int(a) for a in u[np.argsort(-c)] if str(nm[a]) not in BAN]
        tid = order[0] if order else idx.get('grass_block', 0)
        zz, xx = np.nonzero(chg)
        Hnew[z0 + zz, x0 + xx] = new[chg]; bits[z0 + zz, x0 + xx] |= BIT['C']; bits[z0 + zz, x0 + xx] &= ~np.uint8(BIT['A'] | BIT['B']) if False else 255; ctop[z0 + zz, x0 + xx] = tid
        doneC += nb; grpn += 1; cells += int(chg.sum())
        cz, cx = int(zz.mean()) + z0, int(xx.mean()) + x0; zone['C'][F.zone_of(cx, cz)] += nb
        crec.append(dict(x=cx, z=cz, 그릇=nb, 칸=int(chg.sum()), 최대올림=int((new - hi_).max()), 재질=str(nm[tid]), 평면16넘는=fl16))
    st['C 고칠 그릇'] = doneC; st['C 무리'] = grpn; st['C 잠금 10% 넘어 뺀 그릇'] = skipC; st['C 칸'] = cells; st['C 메운 면 16칸 넘는 평면'] = flatleft
    # C 가 덮은 칸의 A·B 는 C 로 합침
    cm = (bits & BIT['C']) > 0; bits[cm] = BIT['C']
    # ---------- E
    lobby = zone_lobby()
    if PASS > 1: M['fall'][:] = 0; M['cov'][:] = 0; f['E6mask'][:] = False; f['E7mask'][:] = False      # 2차부터는 A·B·C·뜬 블록만
    e1 = (M['fall'] > 0) & ~lock & ~fl; bits[e1] |= BIT['FALL']; st['E1 뜬 모래·자갈 열'] = int(e1.sum()); st['E1 무리(전체/고칠 것)'] = [len(f['E1']), sum(1 for x, z, c, zn in f['E1'] if e1[max(0, z - 2):z + 3, max(0, x - 2):x + 3].any())]
    e4 = (M['cov'] > 0) & ~lock & ~fl; bits[e4] |= BIT['COV']; st['E4 받침 없는 덮개 열'] = int(e4.sum()); st['E4 무리'] = len(f['E4'])
    e6 = f['E6mask'] & lobby & ~lock & ~fl; bits[e6] |= BIT['FLOAT']; st['E6 로비 뜬 덩어리 열'] = int(e6.sum()); st['E6 무리(전체/로비)'] = [len(f['E6']), sum(1 for r in f['E6'] if r[3] == '로비')]
    e7 = f['E7mask'] & lobby & ~lock & ~fl & (M['gap'] <= 4) & ~e6 & ((bits & BIT['FLOAT']) == 0); bits[e7] |= BIT['GAP']; st['E7 로비 껍질 밑 빈칸 열'] = int(e7.sum()); st['E7 무리(전체/로비)'] = [len(f['E7']), sum(1 for r in f['E7'] if r[3] == '로비')]
    if PASS > 1:
        # 앞 차수에 메운 그릇 안에서 뒤 차수 구멍·돌출 고치기로 다시 생긴 16칸 넘는 완전 평면 깨기: 5칸 넘는 덩이를 1칸 낮춤(1칸 구멍이 되지 않게 십자 열림)
        prevC = np.zeros((W, W), bool)
        for pz in sorted(ED.glob('결정*.npz')):
            if pz.name != f'결정{SFX}.npz': prevC |= (np.load(pz)['bits'] & BIT['C']) > 0
        regC = prevC | ((bits & BIT['C']) > 0); labC, nC = ndi.label(regC, S8); nbrk = 0; ncell = 0
        cross = ndi.generate_binary_structure(2, 1)
        nleft = 0
        for gi, sl in enumerate(ndi.find_objects(labC)):
            z0, z1, x0, x1 = max(0, sl[0].start - 3), min(W, sl[0].stop + 3), max(0, sl[1].start - 3), min(W, sl[1].stop + 3); m = labC[z0:z1, x0:x1] == gi + 1; new = Hnew[z0:z1, x0:x1].copy()
            free = m & ~lock[z0:z1, x0:x1] & ~fl[z0:z1, x0:x1] & ~cave[z0:z1, x0:x1]

            def badmask(a):
                bad = np.zeros(m.shape, bool)
                for v in np.unique(a[m]):
                    lb, n = ndi.label(m & (a == v), S8)
                    if n: sz = np.bincount(lb.ravel()); bad |= (sz[lb] > 16) & (lb > 0)
                return bad

            def resid(a):          # 1칸 구멍·돌출(3×3 닫힘·열림 나머지) 칸 수
                return int((ndi.grey_closing(a, size=(3, 3)) != a).sum() + (ndi.grey_opening(a, size=(3, 3)) != a).sum())
            org = new.copy(); bad = badmask(new); r0 = resid(new)
            for it in range(400):
                if not bad.any(): break
                n2 = noise(m.shape, 2 + it % 3, 7000 + gi * 17 + it * 5 + PASS); th = (0.35, 0.15, 0.0, -0.2)[it % 4]; cands = []
                base_ = bad & free & (new == org) & (n2 > th)
                c1 = ndi.binary_opening(base_, cross)
                if c1.any(): cands.append((c1, (-1, 1)))
                up = ndi.maximum_filter(new, footprint=cross) > new; dn = ndi.minimum_filter(new, footprint=cross) < new      # 옆 단에 붙여 등고선을 옮기는 후보
                if (base_ & up).any(): cands.append((base_ & up, (1,)))
                if (base_ & dn).any(): cands.append((base_ & dn, (-1,)))
                best = None
                for cm_, dvs in cands:
                    lbc, k = ndi.label(cm_, S8)
                    for ci in range(1, min(k, 12) + 1):
                        blob = lbc == ci
                        if blob.sum() > 14: continue
                        for dv in dvs:
                            t = new.copy(); t[blob] += dv
                            if dv > 0 and t[blob].max() > 240: continue
                            if resid(t) > r0 + (2 if it >= 200 else 0): continue
                            sc = int(badmask(t).sum())
                            if best is None or sc < best[0]: best = (sc, blob, dv)
                if best is not None and best[0] < int(bad.sum()):
                    new[best[1]] += best[2]; bad = badmask(new); r0 = resid(new)
            ch = new != org
            if ch.any():
                zz, xx = np.nonzero(ch); Hnew[z0 + zz, x0 + xx] = new[ch]; bits[z0 + zz, x0 + xx] = np.where(new[ch] < org[ch], BIT['B'], BIT['A']).astype(np.uint8); nbrk += 1; ncell += len(zz)
            nleft += int(bad.sum())
            if bad.any(): P('  평면 남음', x0, z0, '칸', int(bad.sum()))
        st['메운 그릇 속 16칸 넘는 평면에 남은 칸(설계)'] = nleft
        st['메운 그릇 속 평면 깨기(그릇/칸)'] = [nbrk, ncell]
    st['고칠 열 합계'] = int((bits > 0).sum())
    dH = (Hnew - H)[bits > 0]
    st['높이 변화(올림 최대/내림 최대)'] = [int(dH.max()), int(dH.min())]
    P(json.dumps(dict(st), ensure_ascii=False, indent=1))
    for k, v in zone.items(): P(' 지역별', k, v.most_common())
    np.savez_compressed(ED / f'결정{SFX}.npz', Hnew=Hnew, bits=bits, ctop=ctop, names=nm)
    json.dump(dict(통계=dict(st), 지역={k: dict(v) for k, v in zone.items()}, C=crec, A=[r[:2] for r in selA if okA[r[1], r[0]]][:0]), open(ED / f'결정{SFX}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    # 목록(고친 자리) 저장
    with open(ED / f'고친자리_A{SFX}.csv', 'w', encoding='utf-8-sig') as fh:
        fh.write('x,z,크기,깊이,둘레,지역\n'); [fh.write(f'{x},{z},{ar},{dp},{ctx},{zn}\n') for x, z, ar, dp, flag, ctx, zn in selA if okA[z, x]]
    with open(ED / f'고친자리_B{SFX}.csv', 'w', encoding='utf-8-sig') as fh:
        fh.write('x,z,크기,높이,둘레,지역\n'); [fh.write(f'{x},{z},{ar},{dp},{ctx},{zn}\n') for x, z, ar, dp, flag, ctx, zn in selB if okB[z, x]]
    with open(ED / f'고친자리_B뜬블록{SFX}.csv', 'w', encoding='utf-8-sig') as fh:
        fh.write('x,z,지역\n'); [fh.write(f'{r[0]},{r[1]},{r[-1]}\n') for r in selF if okF[r[1], r[0]]]

elif mode == 'apply':
    D = np.load(ED / f'결정{SFX}.npz'); Hnew = D['Hnew']; bits = D['bits']; ctop = D['ctop']; nm = [str(n) for n in D['names']]
    M = K.mosaic(SRC); topn = M['top']; abn = M['ab']; Hg = M['hg'].astype(np.int32)        # hg 는 0..383 인덱스
    SOIL = {'grass_block', 'podzol', 'mycelium'}
    def state(name, snowy=False):
        if name in SOIL: return io.REG.get(name, snowy='true' if snowy else 'false')
        if name in ('deepslate', 'basalt', 'bone_block'): return io.REG.get(name, axis='y')
        return io.REG.get(name)
    AIR = io.AIR; DIRT = io.REG.get('dirt'); STONE = io.REG.get('stone'); SNOWL = io.REG.get('snow', layers='1')
    flagged = bits > 0
    tot = collections.Counter(); hf = open(K.QA / '12-15_시작해시.txt', 'a', encoding='utf8')
    def nb_major(Z, X, arr, own):
        z0, z1, x0, x1 = max(0, Z - 1), min(W, Z + 2), max(0, X - 1), min(W, X + 2)
        a = arr[z0:z1, x0:x1].ravel(); fl_ = flagged[z0:z1, x0:x1].ravel()
        a = a[~fl_] if (~fl_).any() else a
        u, c = np.unique(a, return_counts=True)
        return [nm[int(i)] for i in u[np.argsort(-c)]], dict(zip([nm[int(i)] for i in u], c.tolist()))
    for rz in range(12):
        for rx in range(12):
            sl = (slice(rz * 512, rz * 512 + 512), slice(rx * 512, rx * 512 + 512))
            if not flagged[sl].any(): continue
            fn = f'r.{rx}.{rz}.mca'; npz = ED / f'바뀐칸_r.{rx}.{rz}.npz'; mark = ED / f'적용기록{SFX}_r.{rx}.{rz}.json'
            if mark.exists() and (K.DST / fn).exists(): continue          # 이어하기: 끝난 리전
            src = K.BASE / fn; dst = K.DST / fn
            if PASS == 1 or not dst.exists():
                shutil.copy2(src, dst); h = sha(dst); assert h == sha(src)
                hf.write(fn + chr(9) + h + chr(9) + '출발점=사본' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10)); hf.flush()
            raw = dst.read_bytes(); patches = {}; X, Y, Z, A_, B_ = [], [], [], [], []; t0 = time.time(); skipc = collections.Counter()
            fb = flagged[sl]
            for i in range(1024):
                lz, lx = (i >> 5) * 16, (i & 31) * 16
                if not fb[lz:lz + 16, lx:lx + 16].any(): continue
                pl = io.payload(raw, i)
                if pl is None: continue
                name, root = io.parse(pl); Pv = io.chunk_volume(root); v = Pv.copy(); T = C.tables()
                gz0, gx0 = rz * 512 + lz, rx * 512 + lx
                for cz_, cx_ in zip(*np.nonzero(fb[lz:lz + 16, lx:lx + 16])):
                    Zg, Xg = gz0 + cz_, gx0 + cx_; b = int(bits[Zg, Xg]); col = v[:, cz_, cx_]
                    T = C.tables()
                    grd = T['ground'][col]; hg0 = int(383 - np.argmax(grd[::-1])) if grd.any() else 0
                    if hg0 != Hg[Zg, Xg]: skipc['지면 높이가 지도와 다름'] += 1; continue
                    names_ = io.REG.names
                    def plant_stack(y):
                        ys = []
                        while y < 383 and T['plant'][col[y]] and not T['fluid'][col[y]]: ys.append(y); y += 1
                        return ys
                    if b & (BIT['A'] | BIT['C']):
                        tgt = int(Hnew[Zg, Xg]) + 64
                        if tgt <= hg0: continue
                        seg = col[hg0 + 1:tgt + 2]
                        if not (T['air'][seg] | T['plant'][seg]).all() or T['fluid'][seg].any() or T['tree'][seg].any(): skipc['메울 자리에 다른 블록'] += 1; continue
                        order, cnts = nb_major(Zg, Xg, topn, None)
                        if b & BIT['C'] and ctop[Zg, Xg] >= 0: tm = nm[int(ctop[Zg, Xg])]
                        else:
                            cand = [n for n in order if n not in BAN and not C.ART(n) and not C.FLUID(n) and n != 'air']
                            tm = cand[0] if cand else 'stone'
                        oldn = names_[col[hg0]]; ps = plant_stack(hg0 + 1); oldcov = int(col[ps[0]]) if len(ps) == 1 else None
                        abord, abc = nb_major(Zg, Xg, abn, None); snow = abc.get('snow', 0) >= 4
                        if oldn in SOIL: col[hg0] = DIRT; sub = DIRT
                        elif tm in SOIL or tm in ('dirt', 'rooted_dirt', 'mud', 'moss_block'): sub = DIRT if oldn in ('dirt', 'coarse_dirt', 'rooted_dirt', 'mud', 'clay', 'gravel', 'sand') or tgt - hg0 <= 3 else STONE
                        elif tm == 'snow_block': sub = int(col[hg0]) if oldn not in BAN and not T['fall'][col[hg0]] else STONE
                        elif tm in ('sand', 'red_sand', 'gravel'): sub = state(tm)
                        else: sub = state(tm) if oldn in BAN else int(col[hg0])
                        for y in ps: col[y] = AIR
                        col[hg0 + 1:tgt] = sub; col[tgt] = state(tm, snowy=snow)
                        if snow: col[tgt + 1] = SNOWL
                        elif oldcov is not None and tm == 'grass_block' and not T['snow'][oldcov] and not T['tallp'][oldcov]: col[tgt + 1] = oldcov
                        tot['메운 열'] += 1
                    elif b & BIT['B']:
                        tgt = int(Hnew[Zg, Xg]) + 64
                        if tgt >= hg0: continue
                        seg = col[tgt + 1:hg0 + 1]
                        if T['art'][seg].any() or T['tree'][seg].any() or T['fluid'][seg].any() or not T['ground'][col[tgt]]: skipc['깎을 자리에 다른 블록'] += 1; continue
                        ps = plant_stack(hg0 + 1); oldcov = int(col[ps[0]]) if len(ps) == 1 else None
                        for y in ps: col[y] = AIR
                        col[tgt + 1:hg0 + 1] = AIR
                        order, cnts = nb_major(Zg, Xg, topn, None); cand = [n for n in order if n not in BAN and not C.ART(n) and not C.FLUID(n) and n != 'air']
                        tm = cand[0] if cand else None; expn = names_[col[tgt]]
                        abord, abc = nb_major(Zg, Xg, abn, None); snow = abc.get('snow', 0) >= 4
                        if tm in SOIL | {'snow_block', 'sand', 'red_sand'} and expn in ('dirt', 'stone', 'andesite', 'coarse_dirt', 'tuff', 'deepslate', 'granite', 'diorite', 'gravel', 'cobblestone', 'grass_block') and expn != tm:
                            col[tgt] = state(tm, snowy=snow)
                        elif names_[col[tgt]] == 'grass_block': col[tgt] = state('grass_block', snowy=snow)
                        if snow: col[tgt + 1] = SNOWL
                        elif oldcov is not None and names_[col[tgt]] == 'grass_block' and not T['snow'][oldcov] and not T['tallp'][oldcov]: col[tgt + 1] = oldcov
                        tot['깎은 열'] += 1
                    if b & BIT['FLOAT']:
                        y = hg0; piece = []
                        while y > 0 and T['ground'][col[y]] and len(piece) <= 4: piece.append(y); y -= 1
                        if len(piece) > 4 or not T['air'][col[y]] or T['art'][col[piece]].any(): skipc['뜬 조각이 4칸 넘거나 밑이 공기 아님'] += 1
                        else:
                            for yy in plant_stack(hg0 + 1): col[yy] = AIR
                            col[piece] = AIR; tot['뜬 조각 지운 열'] += 1
                    if b & BIT['FALL']:
                        for _ in range(40):
                            fallm = T['fall'][col[1:]] & (T['air'][col[:-1]] | (T['plant'][col[:-1]] & ~T['fluid'][col[:-1]]))
                            ys = np.nonzero(fallm)[0] + 1
                            if not len(ys): break
                            for y in ys:
                                col[y] = AIR
                                for yy in plant_stack(y + 1): col[yy] = AIR
                            tot['뜬 모래·자갈 지운 칸'] += len(ys)
                    if b & BIT['COV']:
                        for _ in range(6):
                            pl_ = T['plant'][col] & ~T['tallp'][col]; cm_ = pl_[1:] & T['air'][col[:-1]]
                            ys = np.nonzero(cm_)[0] + 1
                            if not len(ys): break
                            col[ys] = AIR; tot['받침 없는 덮개 지운 칸'] += len(ys)
                    if b & BIT['GAP']:
                        y = hg0 - 1; gap = []
                        while y > 0 and T['air'][col[y]] and len(gap) <= 4: gap.append(y); y -= 1
                        if 0 < len(gap) <= 4 and T['ground'][col[y]]:
                            topn_ = names_[col[hg0]]; below = int(col[y])
                            fillb = DIRT if topn_ in SOIL or topn_ in ('dirt',) else (below if not T['fall'][below] and names_[below] not in BAN else STONE)
                            col[gap] = fillb; tot['껍질 밑 메운 칸'] += len(gap)
                        else: skipc['빈칸이 4칸 넘거나 밑이 땅 아님'] += 1
                ch = v != Pv
                if not ch.any(): continue
                for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
                    if t in root:
                        et, arr = root[t][1]
                        keep = [e for e in arr if not ch[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
                        if len(keep) != len(arr): root[t] = (9, (et, keep))
                io.store_volume(root, v, Pv)
                airt = C.tables()['air']; na = ~airt[v]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
                for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
                for sec in root['sections'][1][1]:
                    for kk in ('BlockLight', 'SkyLight'): sec.pop(kk, None)
                root['isLightOn'] = (1, b'\x00')
                patches[i] = io.serialize(name, root)
                ys, zs, xs = np.nonzero(ch)
                X.append(xs + gx0); Y.append(ys - 64); Z.append(zs + gz0); A_.append(Pv[ch]); B_.append(v[ch])
            if patches: io.write_region(dst, raw, patches)
            keys = np.array(io.REG.keys)
            if PASS > 1: pass
            elif X: np.savez_compressed(npz, x=np.concatenate(X).astype(np.int32), y=np.concatenate(Y).astype(np.int16), z=np.concatenate(Z).astype(np.int32), 전=keys[np.concatenate(A_)].astype(str), 후=keys[np.concatenate(B_)].astype(str))
            else: np.savez_compressed(npz, x=np.zeros(0, np.int32), y=np.zeros(0, np.int16), z=np.zeros(0, np.int32), 전=np.zeros(0, str), 후=np.zeros(0, str))
            tot['바뀐 칸'] += sum(len(a) for a in X); tot['바뀐 청크'] += len(patches); tot.update({'건너뜀: ' + k: v_ for k, v_ in skipc.items()})
            P(fn, '청크', len(patches), '칸', sum(len(a) for a in X), dict(skipc), '%.0f초' % (time.time() - t0))
            json.dump(dict(tot), open(mark, 'w', encoding='utf8'), ensure_ascii=False)
    hf.close(); P('이번 실행 합계', dict(tot))
