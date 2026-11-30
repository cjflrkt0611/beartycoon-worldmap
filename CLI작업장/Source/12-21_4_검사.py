"""12-21 4단계 검사(읽기만): diff = 작업본을 출발점과 칸 단위로 비교(잠금·유체·재질·바뀐칸 npz·변경리전·저장해시),
again = 다시 잰 지도로 전/후 수치(12-13 구멍·돌출, 기준 대상, 64칸 창 거칠기, 재질 반점, 눈 구멍, 유체), tp = 지역별 확인 자리.
사용: 12-21_4_검사.py diff | again | rough <회차>   (again 전에 1_지도 후, 2_찾기 후 91 을 돌려 둠)"""
import sys, importlib.util, pathlib, json, collections, time, hashlib
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
C, F, io, P, ED, W, S8 = K.C, K.F, K.io, K.P, K.ED, K.W, K.S8
what = sys.argv[1]
out = json.load(open(ED / '검사.json', encoding='utf8')) if (ED / '검사.json').exists() else {}


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def fixunion():
    u = np.zeros((W, W), bool)
    for pz in sorted(ED.glob('결정*.npz')): u |= np.load(pz)['fix'] != 0
    return u


def windows64(H0, H1, valid, chg):
    """64칸 창(32칸 간격 겹침)별 거칠기 전/후와 바뀐 열 비율"""
    r0 = K.rough64(H0, valid); r1 = K.rough64(H1, valid)
    def box(a):
        c = np.cumsum(np.cumsum(np.pad(a.astype(np.float64), ((1, 0), (1, 0))), 0), 1)
        st = np.arange(0, W - 64 + 1, 32)
        return c[st[:, None] + 64, st[None, :] + 64] - c[st[:, None], st[None, :] + 64] - c[st[:, None] + 64, st[None, :]] + c[st[:, None], st[None, :]]
    n = box(valid); ok = n >= 2048
    g0 = box(r0) / np.maximum(n, 1); g1 = box(r1) / np.maximum(n, 1); ratio = box(chg & valid) / np.maximum(n, 1)
    return g0, g1, ratio, ok


if what == 'diff':
    fx = fixunion()
    M0 = K.mosaic('전'); H, Hs, fluidcol, valid, excl, I = F.prep(M0); L, lock = K.locks(M0, H, valid, fluidcol)
    top0 = M0['top']; nm0 = [str(n) for n in M0['names']]
    st = collections.Counter(); regs = {}; pairs = collections.Counter(); lockc = collections.Counter(); dhc = collections.Counter(); banc = collections.Counter()
    for p in sorted(K.DST.glob('r.*.mca')):
        rx, rz = map(int, p.stem.split('.')[1:]); raw1 = p.read_bytes(); raw0 = (K.BASE / p.name).read_bytes(); rs = collections.Counter(); NX, NY, NZ, NA, NB = [], [], [], [], []
        for i in range(1024):
            p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
            rs['청크0'] += p0 is not None; rs['청크1'] += p1 is not None
            if p0 is None or p1 is None or p0 == p1: continue
            try:
                _, r0 = io.parse(p0); _, r1 = io.parse(p1); v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1)
            except Exception:
                rs['다시 읽기 오류'] += 1; continue
            d = v0 != v1
            rs['바이옴 다른 청크'] += int(not np.array_equal(io.chunk_biomes(r0), io.chunk_biomes(r1)))
            be0 = len(r0['block_entities'][1][1]) if 'block_entities' in r0 else 0; be1 = len(r1['block_entities'][1][1]) if 'block_entities' in r1 else 0
            rs['블록 엔티티 수 다른 청크'] += be0 != be1
            if not d.any(): rs['칸 변화 없이 다시 쓴 청크'] += 1; continue
            rs['바뀐 청크'] += 1; T = C.tables(); nmr = np.array(io.REG.names)
            lz, lx = (i >> 5) * 16, (i & 31) * 16; gz0, gx0 = rz * 512 + lz, rx * 512 + lx
            ys, zs, xs = np.nonzero(d); Zg, Xg = zs + gz0, xs + gx0
            NX.append(Xg); NY.append(ys - 64); NZ.append(Zg); NA.append(v0[d]); NB.append(v1[d])
            rs['바뀐 칸'] += len(ys)
            rs['고칠 열 밖 변경'] += int((~fx[Zg, Xg]).sum())
            for k, mk in L.items(): lockc[k] += int(mk[Zg, Xg].sum())
            rs['잠금 열 변경(합)'] += int(lock[Zg, Xg].sum())
            rs['물·용암 칸 변경'] += int(T['fluid'][v0[d]].sum()); rs['새 유체 칸'] += int(T['fluid'][v1[d]].sum())
            fl1 = T['fluid'][v1]; adj = np.zeros_like(d)
            adj[1:] |= fl1[:-1]; adj[:-1] |= fl1[1:]; adj[:, 1:] |= fl1[:, :-1]; adj[:, :-1] |= fl1[:, 1:]; adj[:, :, 1:] |= fl1[:, :, :-1]; adj[:, :, :-1] |= fl1[:, :, 1:]
            rs['유체에 맞닿은 바뀐 칸(청크 안 6방)'] += int((d & adj).sum())
            rs['나무 칸 변경'] += int((T['tree'][v0[d]] | T['tree'][v1[d]]).sum()); rs['인공 칸 변경'] += int((T['art'][v0[d]] | T['art'][v1[d]]).sum())
            t3 = np.zeros_like(d); tr0 = T['tree'][v0]
            for dy in (1, 2, 3): t3[:-dy] |= tr0[dy:]
            rs['나무 밑 3칸 변경'] += int((d & t3).sum())
            g1 = T['ground'][v1]; a1 = T['air'][v1]; ba = np.zeros_like(d); ba[1:] = a1[:-1]
            rs['새 고체 칸 밑이 공기'] += int((d & g1 & ba).sum())
            newn = nmr[v1[d]]; oldn = nmr[v0[d]]
            nb_ = np.isin(newn, ['coarse_dirt', 'andesite']) & (newn != oldn)
            if nb_.any():
                for xx_, zz_, nn in zip(Xg[nb_], Zg[nb_], newn[nb_]): banc['출발점 지표가 같은 재질' if nm0[int(top0[zz_, xx_])] == nn else '다른 재질 자리(위반)'] += 1
            rs['새 자작 블록'] += int(np.char.find(newn.astype(str), 'birch').__ge__(0).sum())
            # 열 지면 높이 변화
            gg0 = T['ground'][v0]; hh0 = 383 - np.argmax(gg0[::-1], 0); hh1 = 383 - np.argmax(g1[::-1], 0); colm = d.any(0)
            dh = (hh1 - hh0)[colm]
            for a in dh.tolist(): dhc[int(a)] += 1
            rs['지면 Y240 넘은 열(높아져서)'] += int(((hh1 - 64 > 240) & (hh1 > hh0))[colm].sum())
            u, c = np.unique(v0[d].astype(np.int64) * 100000 + v1[d], return_counts=True)
            for uu, cc in zip(u, c): pairs[(str(nmr[uu // 100000]), str(nmr[uu % 100000]))] += int(cc)
            hms = r1['Heightmaps'][1]
            rs['높이 지도·빛 처리 안 된 청크'] += int(not ('WORLD_SURFACE' in hms and 'MOTION_BLOCKING' not in hms and r1['isLightOn'][1] == bytes(1)))
        keys_ = np.array(io.REG.keys)
        if NX: np.savez_compressed(ED / f'바뀐칸_{p.stem}.npz', x=np.concatenate(NX).astype(np.int32), y=np.concatenate(NY).astype(np.int16), z=np.concatenate(NZ).astype(np.int32), 전=keys_[np.concatenate(NA)].astype(str), 후=keys_[np.concatenate(NB)].astype(str))
        else: np.savez_compressed(ED / f'바뀐칸_{p.stem}.npz', x=np.zeros(0, np.int32), y=np.zeros(0, np.int16), z=np.zeros(0, np.int32), 전=np.zeros(0, str), 후=np.zeros(0, str))
        regs[p.name] = dict(rs, 해시=sha(p)); st.update(rs); P(p.name, {k: v for k, v in rs.items() if v and k not in ('청크0', '청크1')})
    st['리전 청크 수 다른 리전'] = sum(1 for r in regs.values() if r.get('청크0') != r.get('청크1'))
    P('합계', dict(st)); P('잠금별 바뀐 칸', dict(lockc)); P('열 높이 변화', dict(sorted(dhc.items()))); P('새 거친 흙·안산암', dict(banc)); P('전→후 상위', pairs.most_common(30))
    changed = [n for n, r in regs.items() if r.get('바뀐 칸', 0)]
    (K.ROOT / 'CLI작업장/산출물/12-21_변경리전.txt').write_text(chr(10).join(changed) + chr(10), encoding='utf8')
    with open(K.QA / '12-21_저장해시.txt', 'w', encoding='utf8') as fh:
        for n, r in regs.items(): fh.write(n + chr(9) + r['해시'] + chr(9) + ('바뀜' if n in changed else '복사만') + chr(10))
    out['diff'] = dict(합계=dict(st), 잠금별=dict(lockc), 열높이변화=dict(sorted(dhc.items())), 새거친흙안산암=dict(banc), 전후=[(a, b, c) for (a, b), c in pairs.most_common(60)], 리전={k: {kk: vv for kk, vv in v.items()} for k, v in regs.items()}, 바뀐리전=changed)
    json.dump(out, open(ED / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what == 'rough':
    # 회차 사이 거칠기 재기: 출발점 지도 vs 지금 후 지도
    q = int(sys.argv[2])
    M0 = K.mosaic('전'); M1 = K.mosaic('후')
    H0, _, _, valid, _, _ = F.prep(M0); H1 = M1['hg'].astype(np.int16) - 64
    chg = H0 != H1
    g0, g1, ratio, ok = windows64(H0, H1, valid, chg)
    res = {}
    for th in (0.01, 0.02, 0.05):
        m = ok & (ratio >= th)
        res[f'바뀐 열 {int(th * 100)}%↑ 창'] = dict(창=int(m.sum()), 거칠기_전평균=round(float(g0[m].mean()), 4) if m.any() else None, 거칠기_후평균=round(float(g1[m].mean()), 4) if m.any() else None,
                                              줄어든창_2퍼이상=int((m & (g1 < g0 * 0.98)).sum()), 줄어든창_5퍼이상=int((m & (g1 < g0 * 0.95)).sum()), 가장많이준비율=round(float((1 - g1[m] / np.maximum(g0[m], 1e-6)).max()), 4) if m.any() else None)
    m = ok & (ratio > 0)
    res['바뀐 열 있는 창'] = dict(창=int(m.sum()), 거칠기_전평균=round(float(g0[m].mean()), 4), 거칠기_후평균=round(float(g1[m].mean()), 4), 줄어든창_5퍼이상=int((m & (g1 < g0 * 0.95)).sum()), 바뀐비율_최대=round(float(ratio[ok].max()), 4))
    res['높이 바뀐 열'] = int((chg & valid).sum())
    P(json.dumps(res, ensure_ascii=False, indent=1))
    out[f'거칠기_{q}회차뒤'] = res
    json.dump(out, open(ED / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what == 'again':
    M0 = K.mosaic('전'); M1 = K.mosaic('후')
    f0 = K.K.find(M0, '전', do_c=False); f1 = K.K.find(M1, '후', do_c=False)
    fx = fixunion(); near = ndi.binary_dilation(fx, iterations=2); res = {}
    CTX = ['평탄 속', '완만', '거친 비탈']
    for key, rk, Rk in (('A 구멍', 'rowsA', 'RA'), ('B 돌출', 'rowsB', 'RB')):
        def cnt(rows):
            o = dict(전체=len(rows), 표시없음=sum(1 for r in rows if r[4] == ''))
            for c in CTX: o['표시없음 깊이1 ' + c] = sum(1 for r in rows if r[4] == '' and r[3] == 1 and r[5] == c)
            o['표시없음 깊이1–2'] = sum(1 for r in rows if r[4] == '' and r[3] <= 2)
            return o
        newf = [r for r in f1[rk] if r[4] == '' and f0[Rk][r[1], r[0]] < 1 and near[r[1], r[0]]]
        res[key] = dict(전=cnt(f0[rk]), 후=cnt(f1[rk]), 바뀐열2칸안_새로생긴것=len(newf), 새로생긴_깊이=dict(collections.Counter(r[3] for r in newf)))
        P(key, json.dumps(res[key], ensure_ascii=False))
    # 기준 대상(좁힌 기준 통과) 전/후: 후보1(출발점) vs 후보91(작업본, 같은 기준·출발점 밀도)
    a = np.load(ED / '후보1.npz')['rows']; b = np.load(ED / '후보91.npz')['rows']
    zmap, zn = K.zone_map()
    t0 = a[a[:, 12] == 0]; t1 = b[b[:, 12] == 0]
    s0 = set(map(tuple, t0[:, :3].astype(int).tolist())); s1 = set(map(tuple, t1[:, :3].astype(int).tolist()))
    new = [t for t in s1 if t not in s0]
    tg = {}
    for kind, kn in ((0, '구멍'), (1, '돌출')):
        tg[kn] = dict(전=int((t0[:, 2] == kind).sum()), 후=int((t1[:, 2] == kind).sum()), 후_새로생긴것=sum(1 for t in new if t[2] == kind),
                     후_원래있던것=int((t1[:, 2] == kind).sum()) - sum(1 for t in new if t[2] == kind))
        tg[kn]['감소율'] = round(100 * (1 - tg[kn]['후'] / max(1, tg[kn]['전'])), 2)
        tg[kn]['원래것_감소율'] = round(100 * (1 - tg[kn]['후_원래있던것'] / max(1, tg[kn]['전'])), 2)
        tg[kn]['후_사유'] = dict(collections.Counter(int(r) for r in b[(b[:, 2] == kind)][:, 12]))
    tg['지역별_전'] = {zn[z]: int((t0[:, 6] == z).sum()) for z in range(len(zn))}; tg['지역별_후'] = {zn[z]: int((t1[:, 6] == z).sum()) for z in range(len(zn))}
    res['기준대상'] = tg; P('기준 대상', json.dumps(tg, ensure_ascii=False))
    # 거칠기
    H0, _, fl0, valid, _, _ = F.prep(M0); H1 = M1['hg'].astype(np.int16) - 64
    chg = (H0 != H1) | fx
    g0, g1, ratio, ok = windows64(H0, H1, valid, chg); rr = {}
    for th in (0.005, 0.01, 0.02, 0.05):
        m = ok & (ratio >= th)
        rr[f'바뀐 열 {th * 100:g}%↑ 창'] = dict(창=int(m.sum()), 거칠기_전=round(float(g0[m].mean()), 4) if m.any() else None, 거칠기_후=round(float(g1[m].mean()), 4) if m.any() else None,
                                           줄어든창_2퍼이상=int((m & (g1 < g0 * 0.98)).sum()), 줄어든창_5퍼이상=int((m & (g1 < g0 * 0.95)).sum()), 줄어든창_10퍼이상=int((m & (g1 < g0 * 0.90)).sum()))
    rr['바뀐 열 비율 최대'] = round(float(ratio[ok].max()), 4)
    m = ok & (ratio > 0); rr['바뀐 열 있는 창 전체'] = dict(창=int(m.sum()), 거칠기_전=round(float(g0[m].mean()), 4), 거칠기_후=round(float(g1[m].mean()), 4), 줄어든창_5퍼이상=int((m & (g1 < g0 * 0.95)).sum()))
    res['거칠기'] = rr; P('거칠기', json.dumps(rr, ensure_ascii=False))
    # 재질 반점·눈 구멍(바뀐 열과 8방)
    nm0 = [str(n) for n in M0['names']]; nm1 = [str(n) for n in M1['names']]
    assert nm1[:len(nm0)] == nm0 or nm0[:len(nm1)] == nm1
    tA, tB = M0['top'], M1['top']; zone = ndi.binary_dilation(chg, S8)
    i0 = K.iso(tA); i1 = K.iso(tB)
    newiso = i1 & zone & ~(i0 & (tA == tB))
    pairs = collections.Counter((nm0[int(tA[z, x])], nm1[int(tB[z, x])]) for z, x in zip(*np.nonzero(newiso)))
    res['재질'] = dict(새_1칸반점=int(newiso.sum()), 그중_바뀐열=int((newiso & chg).sum()), 없어진_반점=int((i0 & zone & ~(i1 & (tA == tB))).sum()), 쌍=dict((f'{a}→{b}', c) for (a, b), c in pairs.most_common(12)))
    idx0 = {n: i for i, n in enumerate(nm0)}; idx1 = {n: i for i, n in enumerate(nm1)}
    def snowmask(M, idx):
        s = np.isin(M['ab'], [idx[n] for n in ('snow',) if n in idx]) | np.isin(M['top'], [idx[n] for n in ('snow_block', 'powder_snow') if n in idx]); return s
    s0 = snowmask(M0, idx0); s1 = snowmask(M1, idx1)
    n0 = ndi.uniform_filter(s0.astype(np.float32), 3) * 9 - s0; n1 = ndi.uniform_filter(s1.astype(np.float32), 3) * 9 - s1
    h0 = ~s0 & (n0 >= 6.5); h1 = ~s1 & (n1 >= 6.5)
    res['눈'] = dict(눈밭속_눈없는칸_새로=int((h1 & ~h0 & zone).sum()), 없어진것=int((h0 & ~h1 & zone).sum()), 바뀐열_눈있음에서없음=int((s0 & ~s1 & chg).sum()), 바뀐열_없음에서있음=int((~s0 & s1 & chg).sum()))
    # 풀 사이 흙·돌 노출(바뀐 열에서 새로): 잔디 둘러싸인 흙·돌 지표 위 공기
    def expo(M, idx):
        g = np.isin(M['top'], [idx['grass_block']]); e = np.isin(M['top'], [idx[n] for n in ('dirt', 'stone') if n in idx]) & np.isin(M['ab'], [idx['air']])
        return e & (ndi.uniform_filter(g.astype(np.float32), 3) * 9 >= 6)
    e0 = expo(M0, idx0); e1 = expo(M1, idx1); res['재질']['잔디 속 흙·돌 노출 새로(바뀐 열)'] = int((e1 & ~e0 & chg).sum())
    P('재질', res['재질'], '눈', res['눈'])
    # 유체
    _, _, fl1, _, _, _ = F.prep(M1)
    res['유체'] = dict(수면열_전후=[int(fl0.sum()), int(fl1.sum())], 끊긴유체벽칸_전후=[int(M0['fls'].astype(int).sum()), int(M1['fls'].astype(int).sum())], 뜬유체칸_전후=[int(M0['flo'].astype(int).sum()), int(M1['flo'].astype(int).sum())],
                    수면높이다른열=int(((M0['hf'] != M1['hf']) & (fl0 | fl1)).sum()))
    P('유체', res['유체'])
    dH = (H1.astype(int) - H0.astype(int))
    res['높이'] = dict(높이바뀐열=int((dH != 0).sum()), 고칠열밖_높이바뀐열=int(((dH != 0) & ~fx & valid).sum()), 분포=dict(sorted(collections.Counter(dH[dH != 0].tolist()).items())), 바뀐열_최고Y=int(H1[chg].max()) if chg.any() else None)
    res['리전'] = dict(청크_전=int(M0['chunks']), 청크_후=int(M1['chunks']), 읽기오류_후=int(M1['err']))
    P('높이', res['높이'], res['리전'])
    # 지역별 바뀐 열
    res['지역별_바뀐열'] = {zn[z]: int((chg & (zmap == z)).sum()) for z in range(len(zn)) if (chg & (zmap == z)).any()}
    P('지역별', res['지역별_바뀐열'])
    out['again'] = res
    json.dump(out, open(ED / '검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
