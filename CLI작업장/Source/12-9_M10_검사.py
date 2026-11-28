"""12-9 M10 검사·그림: 작업본(정본작업본_12-9)을 기준 백업(20261128_0100)과 청크·칸 단위로 다시 비교한다. 세계는 읽기만.
사용: 12-9_M10_검사.py [diff|maps|fig|all]"""
import sys, importlib.util, json, collections, time
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
what = sys.argv[1] if len(sys.argv) > 1 else 'all'
sys.argv = ['x', 'none']
sp = importlib.util.spec_from_file_location('m10', str(Path(__file__).with_name('12-9_M10_화산평지.py'))); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
C, io, D = A.C, A.io, A.D
OX, OZ, H, W = A.OX, A.OZ, A.H, A.W
ED, PV, BASE, DST = A.ED, A.PV, A.BASE, A.DST
out = json.load(open(ED / 'M10_검사.json', encoding='utf8')) if (ED / 'M10_검사.json').exists() else {}
bb = None

if what in ('diff', 'all'):
    import gzip
    b = gzip.decompress((A.BASE_W / 'data/bt_place/command_storage.dat').read_bytes()); _, root = io.parse(b)
    boxes = [tuple(io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')) for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
    st = collections.Counter(); regs = {}; pairs = collections.Counter(); newbio = collections.Counter(); afterkeys = collections.Counter()
    DEC = np.load(ED / '결정.npz'); deccol = (DEC['top'] > 0) | (DEC['cover'] > 0); G84 = A.load_map(ED / '기준지도3.npz')['g'] >= 84
    for p in sorted(DST.glob('r.*.mca')):
        rx, rz = map(int, p.stem.split('.')[1:]); raw1 = p.read_bytes(); raw0 = (BASE / p.name).read_bytes()
        n0 = sum(1 for i in range(1024) if raw0[i * 4:i * 4 + 4] != bytes(4)); n1 = sum(1 for i in range(1024) if raw1[i * 4:i * 4 + 4] != bytes(4))
        rs = collections.Counter(청크0=n0, 청크1=n1)
        for i in range(1024):
            p0, p1 = io.payload(raw0, i), io.payload(raw1, i)
            if (p0 is None) != (p1 is None): rs['청크 있고 없음 다름'] += 1; continue
            if p0 is None or p0 == p1: continue
            _, r0 = io.parse(p0); _, r1 = io.parse(p1)
            v0, v1 = io.chunk_volume(r0), io.chunk_volume(r1); d = v0 != v1
            b0, b1 = io.chunk_biomes(r0), io.chunk_biomes(r1); bd = b0 != b1
            be0 = len(r0['block_entities'][1][1]) if 'block_entities' in r0 else 0; be1 = len(r1['block_entities'][1][1]) if 'block_entities' in r1 else 0
            rs['블록 엔티티 수 다른 청크'] += be0 != be1
            cx, cz = rx * 32 + (i & 31), rz * 32 + (i >> 5)
            names = np.array(io.REG.names); kind = A.kinds()
            if d.any():
                rs['블록 바뀐 청크'] += 1
                ys, zs, xs = np.nonzero(d); wx, wz = xs + cx * 16, zs + cz * 16
                rs['바뀐 블록'] += len(ys)
                rs['설계 상자 밖 블록'] += int(((wx < OX) | (wx >= OX + W) | (wz < OZ) | (wz >= OZ + H)).sum())
                inb = (wx >= OX) & (wx < OX + W) & (wz >= OZ) & (wz < OZ + H)
                m15 = (wx >= A.M15[0]) & (wx < A.M15[1]) & (wz >= A.M15[2]) & (wz < A.M15[3])
                rs['결정한 열 밖 블록(M15 상자 제외)'] += int((~inb & ~m15).sum()) + int((~deccol[wz[inb] - OZ, wx[inb] - OX] & ~m15[inb]).sum())
                rs['M15 상자 안 블록(M15 몫)'] += int(m15.sum())
                rs['지면 Y84 이상 열에서 바뀐 블록'] += int(G84[wz[inb] - OZ, wx[inb] - OX].sum())
                d_m10 = d.copy(); d_m10[ys[m15], zs[m15], xs[m15]] = False
                for bx1, bz1, bx2, bz2 in boxes:
                    rs['건물 상자(+8) 블록'] += int(((wx >= min(bx1, bx2) - 8) & (wx <= max(bx1, bx2) + 8) & (wz >= min(bz1, bz2) - 8) & (wz <= max(bz1, bz2) + 8)).sum())
                k0, k1 = kind[v0], kind[v1]
                rs['물·용암 칸 변경(M15 상자 밖)'] += int((d_m10 & (k0 == 1)).sum()); rs['용암 칸 변경(M15 상자 안)'] += int((d & ~d_m10 & (k0 == 1)).sum()); rs['새 유체'] += int((d & (k1 == 1)).sum())
                rs['나무 칸 변경'] += int((d & ((k0 == 3) | (k1 == 3))).sum()); rs['인공 칸 변경'] += int((d & ((k0 == 5) | (k1 == 5))).sum())
                s0, s1 = k0 >= 4, k1 >= 4
                g0 = 383 - np.argmax(s0[::-1], 0); g1 = 383 - np.argmax(s1[::-1], 0)
                rs['지면 높이 바뀐 열(M15 암반 포함)'] += int((g0 != g1).sum())
                cov = d & (k1 == 2)
                below = np.zeros_like(v1); below[1:] = v1[:-1]
                rs['새 덮개'] += int(cov.sum()); rs['새 덮개: 밑이 잔디 아님'] += int((cov & (names[below] != 'grass_block')).sum()); rs['새 덮개: 전에 공기 아님'] += int((cov & (v0 != C.AIR)).sum())
                above = np.zeros_like(v1); above[:-1] = v1[1:]
                rs['새 덮개: 위가 공기 아님'] += int((cov & (kind[above] != 0)).sum())
                ba = np.zeros_like(d); ba[1:] = (k1[:-1] == 0)
                rs['새 고체 밑 공기'] += int((d & (k1 >= 4) & ba & ~((k0 >= 4))).sum())
                t3 = np.zeros_like(d)
                for dy_ in (1, 2, 3): t3[:-dy_] |= (k0[dy_:] == 3)
                rs['나무 밑 3칸 안 변경'] += int((d & t3).sum())
                if (d & t3).any(): print('   나무 밑 변경', [(int(x_ + cx * 16), int(y_ - 64), int(z_ + cz * 16)) for y_, z_, x_ in zip(*np.nonzero(d & t3))][:6])
                u, c = np.unique(v0[d].astype(np.int64) * 100000 + v1[d], return_counts=True)
                for uu, cc in zip(u, c): pairs[(str(names[uu // 100000]), str(names[uu % 100000]))] += int(cc)
                u, c = np.unique(v1[d], return_counts=True)
                for uu, cc in zip(u, c): afterkeys[io.REG.keys[uu]] += int(cc)
                hms = r1['Heightmaps'][1]
                rs['높이 지도·빛 처리 안 된 청크'] += int(not ('WORLD_SURFACE' in hms and 'MOTION_BLOCKING' not in hms and r1['isLightOn'][1] == bytes(1)))
            if bd.any():
                rs['바이옴 바뀐 청크'] += 1; rs['바이옴 바뀐 4×4×4칸'] += int(bd.sum())
                secs, idx = np.nonzero(bd)
                for s_, i_ in zip(secs, idx):
                    newbio[(io.BIO.names[b0[s_, i_]], io.BIO.names[b1[s_, i_]])] += 1
                # 지표 −8 보다 아래를 바꿨는가
                s0 = A.kinds()[v0] >= 4; g0 = 383 - np.argmax(s0[::-1], 0) - 64
                for s_, i_ in zip(secs, idx):
                    yy, bz, bx = i_ >> 4, (i_ >> 2) & 3, i_ & 3
                    ytop = (s_ * 4 + yy) * 4 - 64 + 3
                    gmin = int(g0[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].min())
                    if ytop < gmin - 8: rs['바이옴: 지표−8 보다 아래에서 바뀐 칸'] += 1
                    wx, wz = cx * 16 + bx * 4, cz * 16 + bz * 4
                    if not (OX <= wx < OX + W and OZ <= wz < OZ + H) or not (DEC['bfinal'][(wz - OZ) // 4, (wx - OX) // 4]): rs['바이옴: 결정한 칸 밖'] += 1
                if not d.any():
                    rs['바이옴만 바뀐 청크'] += 1
            if not d.any() and not bd.any(): rs['칸 변화 없이 다시 쓴 청크'] += 1
        regs[p.name] = dict(rs, 해시=C.sha(p), 수정시각=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(p.stat().st_mtime)))
        st.update(rs); print(p.name, dict(rs), flush=True)
    print('합계', dict(st)); print('전→후', pairs.most_common(40)); print('바이옴 전→후', newbio.most_common())
    axis = [k for k in afterkeys if any(n in k for n in ('deepslate', 'basalt', '_log', '_wood', 'pillar', 'bone_block', 'hay_block')) and 'axis=' not in k]
    print('새로 쓴 블록 상태', afterkeys.most_common(40)); print('축 속성 빠진 새 블록', axis)
    changed = [n for n, r in regs.items() if r.get('바뀐 블록', 0) or r.get('바이옴 바뀐 4×4×4칸', 0)]
    for n, r in regs.items():
        if n not in changed and (ED / ('바뀐칸_' + n[:-4] + '.npz')).exists():
            np.savez_compressed(ED / ('바뀐칸_' + n[:-4] + '.npz'), x=np.zeros(0, np.int32), y=np.zeros(0, np.int16), z=np.zeros(0, np.int32), 전=np.zeros(0, str), 후=np.zeros(0, str)); print(n, '바뀐 칸 0 → 옛 목록을 빈 목록으로 덮어씀')
    (C.ROOT / '산출물/12-9_변경리전.txt').write_text(chr(10).join(changed) + chr(10), encoding='utf8')
    with open(C.QA / '12-9_저장해시.txt', 'w', encoding='utf8') as f:
        for n, r in regs.items(): f.write(n + chr(9) + r['해시'] + chr(9) + ('바뀜' if n in changed else '복사만') + chr(9) + r['수정시각'] + chr(10))
    out['diff'] = dict(합계=dict(st), 리전=regs, 전후=[(a, b_, c) for (a, b_), c in pairs.most_common(60)], 바이옴전후=[(a, b_, c) for (a, b_), c in newbio.most_common()], 새블록상태=afterkeys.most_common(60), 축빠짐=axis, 바뀐리전=changed)
    json.dump(out, open(ED / 'M10_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what in ('maps', 'all'):
    # 후 지도: 작업본에 없는 리전은 기준에서
    class Dir:
        def __truediv__(s, n): return (DST / n) if (DST / n).exists() else (BASE / n)
    A.scan_world(Dir(), ED / '후지도2.npz')
    M0 = A.load_map(ED / '기준지도3.npz'); M1 = A.load_map(ED / '후지도2.npz')
    names = np.array(io.REG.names); kind = A.kinds()
    Dc = A.decide(M0)
    g0n, g1n = names[M0['gid']], names[M1['gid']]
    sa = Dc['surf']
    ap = Dc['apply']
    zz_, xx_ = np.mgrid[OZ:OZ + H, OX:OX + W]; inM = (xx_ >= A.M15[0]) & (xx_ < A.M15[1]) & (zz_ >= A.M15[2]) & (zz_ < A.M15[3])
    res = {}
    res['결정 일치'] = dict(통계=dict(Dc['st']), 적용칸=int(ap.sum()), 일치=int((g1n[ap] == sa[ap]).sum()), 결정밖에서_지표바뀐칸_M15상자제외=int(((g0n != g1n) & ~ap & ~inM).sum()), 높이바뀐열_M15상자제외=int(((M0['g'] != M1['g']) & ~inM).sum()), Y84이상_지표바뀐열=int(((g0n != g1n) & (M0['g'] >= 84)).sum()), Y84이상_덮개바뀐열=int(((M0['up'] != M1['up']) & (M0['g'] >= 84)).sum()))
    print(res['결정 일치'])
    zz, xx = np.mgrid[OZ:OZ + H, OX:OX + W]
    rng_ = (xx >= 200) & (xx < 1900) & (zz >= 100) & (zz < 2300)
    hs = nd.uniform_filter(M0['g'].astype(np.float32), 3); gy, gx = np.gradient(hs); flat = np.hypot(gx, gy) < 0.3
    land = rng_ & ~M0['wet'] & (M0['g'] > -900)
    res['평지 맨 돌 비율'] = [round(100 * float((land & flat & (g == 'stone')).sum()) / int(land.sum()), 2) for g in (g0n, g1n)]
    print('평지 맨 돌 비율 전/후', res['평지 맨 돌 비율'])
    # 바이옴
    bn = np.array([A.short(n) for n in io.BIO.names] + ['?'])
    B0, B1 = bn[M0['bio']], bn[M1['bio']]
    def ring_stat(Bm):
        m = Bm == 'pale_garden'; lab, n = nd.label(m); m = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
        gz, gx_ = np.nonzero(m); wx, wz = gx_ * 4 + OX + 2, gz * 4 + OZ + 2
        ang = np.degrees(np.arctan2(wz - 1114, wx - 1080)) % 360; r = np.hypot(wx - 1080, wz - 1114)
        rr = np.array([r[(ang >= a) & (ang < a + 1)].max() if ((ang >= a) & (ang < a + 1)).any() else np.nan for a in range(360)])
        return dict(평균=round(float(np.nanmean(rr)), 1), 변동=round(float(np.nanstd(rr) / np.nanmean(rr)), 3), 최소최대=[int(np.nanmin(rr)), int(np.nanmax(rr))], 넓이=int(m.sum()))
    res['창백한 정원 경계'] = dict(전=ring_stat(B0), 후=ring_stat(B1)); print(res['창백한 정원 경계'])
    bch = B0 != B1
    res['지표 바이옴 바뀐 4×4칸'] = int(bch.sum()); res['지표 바이옴 전→후'] = collections.Counter(zip(B0[bch].tolist(), B1[bch].tolist())).most_common()
    nearb = nd.binary_dilation(bch, iterations=1)
    def small(Bm):
        c = 0; lst = []
        for v in np.unique(Bm[nearb]):
            m = Bm == v; lab, n = nd.label(m); sz = nd.sum(m, lab, np.arange(1, n + 1)); has = nd.maximum(nearb, lab, np.arange(1, n + 1))
            for i in np.nonzero((sz < 16) & (has > 0))[0]:
                zs, xs = np.nonzero(lab == i + 1); lst.append((str(v), int(sz[i]), int(xs.min() * 4 + OX), int(zs.min() * 4 + OZ)))
        return lst
    res['바이옴 16칸 미만 조각(바뀐 칸 옆)'] = dict(전=small(B0), 후=small(B1)); print(res['바이옴 16칸 미만 조각(바뀐 칸 옆)'])
    COLD = {'snowy_slopes', 'snowy_plains', 'frozen_peaks', 'jagged_peaks', 'grove', 'snowy_taiga', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'snowy_beach', 'deep_frozen_ocean'}
    res['눈 오는 바이옴으로 바뀐 칸'] = int(np.isin(B1[bch], list(COLD)).sum()); res['바뀐 뒤 바이옴 종류'] = sorted(set(B1[bch].tolist()))
    # 12칸 미만 재질 조각
    chz = nd.binary_dilation(g0n != g1n, iterations=1)
    def pieces(gn, wet):
        o = {}
        for m_ in ('grass_block', 'tuff', 'stone', 'basalt', 'gravel', 'smooth_basalt', 'blackstone'):
            mk = (gn == m_) & ~wet; lab, n = nd.label(mk)
            if not n: o[m_] = 0; continue
            sz = nd.sum(mk, lab, np.arange(1, n + 1)); has = nd.maximum(chz, lab, np.arange(1, n + 1)); o[m_] = int(((sz < 12) & (has > 0)).sum())
        return o
    res['12칸 미만 재질 조각(바뀐 칸 옆, 원래 재질 포함)'] = dict(전=pieces(g0n, M0['wet']), 후=pieces(g1n, M1['wet'])); print(res['12칸 미만 재질 조각(바뀐 칸 옆, 원래 재질 포함)'])
    sys.path.insert(0, str(C.ROOT / 'Editing/12-2')); import c12
    newg = (g1n == 'grass_block') & (g0n != 'grass_block'); newt = (g1n == 'tuff') & (g0n != 'tuff')
    Gm = (g1n == 'grass_block') & ~M1['wet']; Rm = np.isin(g1n, A.ROCK + ['tuff']) & ~M1['wet']
    se = A.straight_edges(Gm, Rm, nd.binary_dilation(g0n != g1n, iterations=1))
    res['곧은 16칸↑ 잔디|바위 경계(바뀐 칸 옆)'] = [((r_ + OX, a_ + OZ) if T_ else (a_ + OX, r_ + OZ)) + (b_ - a_, '남북' if T_ else '동서') for T_, r_, a_, b_ in se]; print('곧은 16칸↑ 잔디|바위 경계', res['곧은 16칸↑ 잔디|바위 경계(바뀐 칸 옆)'])
    res['곧은 16칸↑ 경계(개수, 최장)'] = dict(새응회암=c12.straight_runs(newt, 16), 바이옴바뀐칸_4x4=c12.straight_runs(bch, 8)); print(res['곧은 16칸↑ 경계(개수, 최장)'])
    # 덮개
    up1 = M1['up']; cov = kind[up1] == 2
    bA = np.repeat(np.repeat(B1, 4, 0), 4, 1)[:H, :W]
    lavad = nd.distance_transform_edt(~M0['lava'])
    og = (g0n == 'grass_block') & (g1n == 'grass_block') & ~M0['wet']; cov0 = kind[M0['up']] == 2
    edge_new = newg & nd.binary_dilation(og, iterations=6); edge_old = og & nd.binary_dilation(newg, iterations=6)
    res['덮개 경계 6칸(새 잔디 / 맞닿은 원래 잔디)'] = {b_: [round(100 * float(cov[edge_new & (bA == b_)].mean()), 1), round(100 * float(cov0[edge_old & (bA == b_)].mean()), 1)] for b_ in ('pale_garden', 'windswept_hills', 'meadow')}; print(res['덮개 경계 6칸(새 잔디 / 맞닿은 원래 잔디)'])
    bmask = bA == 'meadow'; bl = nd.binary_dilation(bmask, iterations=8) & nd.binary_dilation(bA == 'pale_garden', iterations=8)
    res['초원|정원 경계 8칸 새 잔디 덮개(초원 쪽 / 정원 쪽)'] = [round(100 * float(cov[newg & bl & bmask].mean()), 1), round(100 * float(cov[newg & bl & (bA == 'pale_garden')].mean()), 1)]; print(res['초원|정원 경계 8칸 새 잔디 덮개(초원 쪽 / 정원 쪽)'])
    res['덮개'] = dict(새잔디_창백한정원=round(100 * float(cov[newg & (bA == 'pale_garden')].mean()), 2), 새잔디_초원그밖=round(100 * float(cov[newg & (bA != 'pale_garden')].mean()), 2),
                     원래잔디_창백한정원=round(100 * float((kind[M0['up']] == 2)[(g0n == 'grass_block') & (np.repeat(np.repeat(B0, 4, 0), 4, 1)[:H, :W] == 'pale_garden')].mean()), 2),
                     용암8칸안_새덮개=int((cov & (kind[M0['up']] != 2) & (lavad <= 8)).sum()), 새덮개종류=collections.Counter(names[up1[cov & (kind[M0['up']] != 2)]].tolist()).most_common(14))
    print(res['덮개'])
    # /tp 6곳
    def tp(x, z, what_):
        g = int(M1['g'][z - OZ, x - OX]); r = dict(무엇=what_, tp=f'/tp @s {x} {g + 1} {z}', 발밑=str(g1n[z - OZ, x - OX]), 전발밑=str(g0n[z - OZ, x - OX]), 위=str(names[M1['up'][z - OZ, x - OX]]), 바이옴=str(B1[(z - OZ) // 4, (x - OX) // 4]), 전바이옴=str(B0[(z - OZ) // 4, (x - OX) // 4])); print(r); return r
    tps = []
    bay = np.repeat(np.repeat((B0 == 'pale_garden') & (B1 == 'meadow'), 4, 0), 4, 1)[:H, :W] & newg & (kind[up1] == 0)
    lab, n = nd.label(nd.binary_erosion(bay, iterations=6)); sz = np.bincount(lab.ravel())[1:]; order = np.argsort(-sz)[:2]
    for j in order:
        zs, xs = np.nonzero(lab == j + 1); k_ = len(zs) // 2; tps.append(tp(int(xs[k_] + OX), int(zs[k_] + OZ), '초원으로 바뀐 만'))
    tps.append(tp(560, 1000, '창백한 정원이 남은 곳')); tps.append(tp(690, 1090, 'Y84 이상 되돌린 곳')); tps.append(tp(955, 441, '눈 밑(되돌림)')); tps.append(tp(1887, 1879, '반점 정리한 곳')); tps.append(tp(424, 1700, '굽힌 자갈 선')); tps.append(tp(296, 1000, '서쪽 테두리 띠'))
    band = np.isin(g0n, ['basalt', 'gravel', 'smooth_basalt', 'blackstone']) & newg
    lab, n = nd.label(nd.binary_erosion(band, iterations=2)); sz = np.bincount(lab.ravel())[1:]; order = np.argsort(-sz)[:2]
    for j in order:
        zs, xs = np.nonzero(lab == j + 1); k_ = len(zs) // 2; tps.append(tp(int(xs[k_] + OX), int(zs[k_] + OZ), '끊긴 테두리 띠(잔디로)'))
    kept = np.isin(g1n, ['basalt', 'gravel']) & nd.binary_dilation(band, iterations=6) & ~M1['wet'] & (lavad > 40)
    lab, n = nd.label(kept); sz = np.bincount(lab.ravel())[1:]; j = int(np.argmax(sz)); zs, xs = np.nonzero(lab == j + 1); k_ = len(zs) // 2
    tps.append(tp(int(xs[k_] + OX), int(zs[k_] + OZ), f'남긴 바위 무리({int(sz[j])}칸)'))
    for x, z in ((1100, 1700), (1180, 1955), (1150, 1640)): tps.append(tp(x, z, '시안 눈높이 자리'))
    res['tp'] = tps
    out['maps'] = res
    json.dump(out, open(ED / 'M10_검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

if what in ('fig', 'all'):
    from PIL import Image
    M0 = A.load_map(ED / '기준지도3.npz'); M1 = A.load_map(ED / '후지도2.npz')
    names = np.array(io.REG.names); kind = A.kinds()
    bn = np.array([A.short(n) for n in io.BIO.names] + ['?'])
    GRASS = {'pale_garden': (119, 130, 114), 'meadow': (131, 187, 109), 'forest': (121, 192, 90), 'windswept_hills': (138, 182, 137), 'taiga': (134, 183, 131), 'plains': (145, 189, 89), 'swamp': (106, 112, 57), 'snowy_slopes': (128, 180, 151), 'dark_forest': (80, 122, 50), 'ocean': (142, 185, 113)}
    BCOL = {'pale_garden': (150, 150, 140), 'meadow': (120, 200, 100), 'forest': (60, 140, 50), 'windswept_hills': (150, 190, 170), 'taiga': (70, 120, 110), 'ocean': (50, 90, 200), 'snowy_slopes': (240, 245, 250), 'plains': (170, 210, 90)}
    lut = C.lut_colors().astype(np.float32)
    def top(Mp):
        gn = names[Mp['gid']]; rgb = lut[Mp['gid']].copy()
        bA = np.repeat(np.repeat(bn[Mp['bio']], 4, 0), 4, 1)[:H, :W]
        isg = gn == 'grass_block'
        for bname in np.unique(bA[isg]):
            rgb[isg & (bA == bname)] = GRASS.get(str(bname), (120, 170, 90))
        cov = kind[Mp['up']] == 2
        rgb[cov & isg] = rgb[cov & isg] * 0.82
        rgb[Mp['wet']] = (50, 90, 200); rgb[names[Mp['up']] == 'lava'] = (230, 100, 20); rgb[Mp['wet'] & Mp['lava'] & (names[Mp['up']] == 'lava')] = (230, 100, 20)
        h = Mp['g'].astype(np.float32); gy, gx = np.gradient(h); s = np.clip((gx * 0.5 + gy * 0.5 + 0.7) / np.sqrt(gx * gx + gy * gy + 1) / 0.98, 0, 1.3)
        rgb = rgb * np.where(Mp['wet'], 1.0, 0.5 + 0.6 * s)[..., None]
        return np.clip(rgb, 0, 255).astype(np.uint8)
    t0, t1 = top(M0), top(M1)
    def bmap(Mp):
        b = bn[Mp['bio']]; im = np.zeros(b.shape + (3,), np.uint8) + 90
        for k_, c in BCOL.items(): im[b == k_] = c
        return np.repeat(np.repeat(im, 2, 0), 2, 1)
    rows = [[(t0[::2, ::2], '전 위에서 x100–2050 z0–2400 (잔디는 바이옴 색, 덮개는 살짝 어둡게)'), (t1[::2, ::2], '후 위에서(같은 범위)')],
            [(bmap(M0), '전 지표 바이옴(회색=창백한 정원, 연두=초원, 청록=바람 부는 언덕)'), (bmap(M1), '후 지표 바이옴')]]
    # 눈높이: 작업본에 없는 리전은 기준에서 읽되 복사하지 않는다
    C.SRC = BASE; C.DST = DST
    C.ensure_region = lambda rx, rz: (DST / f'r.{rx}.{rz}.mca') if (DST / f'r.{rx}.{rz}.mca').exists() else ((BASE / f'r.{rx}.{rz}.mca') if (BASE / f'r.{rx}.{rz}.mca').exists() else None)
    for (x, z, yaw_to) in ((1100, 1700, (1100, 1500)), (560, 1000, (700, 1000)), (1180, 1955, (1180, 1800)), (1150, 1640, (1250, 1560)), (640, 1090, (760, 1090)), (263, 1180, (300, 1100))):
        g = int(M1['g'][z - OZ, x - OX]); eye = (x + .5, g + 2.62, z + .5); look = (yaw_to[0], g + 6, yaw_to[1])
        x0, z0 = min(x, yaw_to[0]) - 90, min(z, yaw_to[1]) - 90; x1, z1 = max(x, yaw_to[0]) + 90, max(z, yaw_to[1]) + 90
        ims = []
        for src, Mp in ((True, M0), (False, M1)):
            Bx = C.Box(x0, z0, x1, z1, 50, 200, src=src)
            bname = str(bn[Mp['bio'][(z - OZ) // 4, (x - OX) // 4]])
            C.COL['grass_block'] = GRASS.get(bname, (110, 160, 70)); C.COL['fern'] = tuple(int(c * 0.8) for c in C.COL['grass_block']); C.COL['bush'] = tuple(int(c * 0.7) for c in C.COL['grass_block'])
            ims.append(C.eye_image(Bx.V, x0, 50, z0, eye, look, maxd=170, size=(640, 340)))
        rows.append([(ims[0], f'전 눈높이 ({x},{g + 1},{z}) → {yaw_to} · 잔디색은 선 자리 바이옴 색'), (ims[1], '후(같은 시점, 덮개 포함)')])
    C.compose(rows, PV / 'M10_전후.png', '12-9 M10 화산 평지 — 2차 작은 안 + 테두리 띠 끊기')
    print('그림', PV / 'M10_전후.png')
