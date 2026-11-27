"""12-1 보정 1차 (독립 검토 review\\claude\\12-1_검토.md 3절). 지금 작업본 위에 덧쓴다. M2·M9·M15·M16 은 건드리지 않는다.
사용: 12-1_보정1.py [m14|m12|m17] [dry]
 m14: 새 잔디 풀 덮개, 옛 조각 정리, 덩어리 안 잔디 섬 메움, 곧은 모래 경계 굽힘, 남긴 덩어리 크기 흩기
 m12: 12칸 미만 조각 합치기(둘레 원래 재질 포함), Y70 이상 새 진흙 되돌림, 새 잔디 밑 흙
 m17: 곧은 모래 경계 굽힘, 새 잔디 풀 덮개, 새 잔디 밑 흙"""
import sys, importlib.util, json, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
what = sys.argv[1]; dry = len(sys.argv) > 2 and sys.argv[2] == 'dry'
TALL = {'large_fern', 'tall_grass', 'sunflower', 'lilac', 'rose_bush', 'peony', 'pitcher_plant', 'snow', 'sugar_cane', 'cactus', 'bamboo', 'vine', 'moss_carpet', 'pale_moss_carpet'}
S8 = np.ones((3, 3), bool)


def above(Bx, k=1): return np.take_along_axis(Bx.V, np.clip(Bx.gi + k, 0, Bx.V.shape[0] - 1)[None], 0)[0]


def cover_ref(S, ref_mask):
    """둘레 원래 잔디 위 블록 분포 → (덮개 비율, 한 칸짜리 덮개 번호들, 확률)"""
    names, kind = C.tables()
    up = above(S)[ref_mask]
    tot = len(up); cov = kind[up] == 2
    ids, cnt = np.unique(up[cov], return_counts=True)
    ok = np.array([names[i] not in TALL and 'birch' not in names[i] for i in ids], bool)
    print('   둘레 원래 잔디', tot, '칸, 덮개', round(100 * float(cov.mean()), 1), '%:', sorted(zip(cnt.tolist(), names[ids].tolist()), reverse=True)[:10])
    ids, cnt = ids[ok], cnt[ok]
    by = collections.Counter()
    for i, c in zip(ids, cnt): by[str(names[i])] += int(c)
    print('   심을 종류(한 칸짜리만)', by.most_common())
    return float(cov.mean()), ids, cnt / cnt.sum()


def put_cover(B, mask, target, ids, pr, fade, seed):
    """mask(잔디 블록, 위 공기) 칸에 덩어리 노이즈로 덮개를 심는다. fade: 0..1 (물가 옅게)."""
    names, kind = C.tables()
    H, W = mask.shape
    ok = mask & (B.gname == 'grass_block') & (above(B) == C.AIR) & ~B.wet
    n1 = C.noise((H, W), 9, seed, 2); n1 /= n1.std()
    n2 = C.noise((H, W), 23, seed + 1, 1); n2 /= n2.std()
    w = np.clip(1 + 0.55 * n1 + 0.35 * n2, 0.05, 2.6) * fade
    w = w * (target / max(1e-6, float(w[ok].mean())))
    rng = np.random.default_rng(seed + 2)
    sel = ok & (rng.random((H, W)) < np.clip(w, 0, 0.75))
    zs, xs = np.nonzero(sel)
    B.V[B.gi[zs, xs] + 1, zs, xs] = rng.choice(ids, size=len(zs), p=pr)
    print('   덮개 심음', len(zs), '/ 대상', int(ok.sum()), '=', round(100 * len(zs) / max(1, int(ok.sum())), 1), '%')
    return sel


def paint(B, mask, mat):
    names, kind = C.tables()
    GR = C.R.get('grass_block', snowy='false'); DIRT = C.R.get('dirt')
    top = {'grass': GR, 'sand': C.R.get('sand'), 'mud': C.R.get('mud'), 'podzol': C.R.get('podzol', snowy='false'), 'gravel': C.R.get('gravel')}[mat]
    zs, xs = np.nonzero(mask)
    if not len(zs): return
    gi = B.gi[zs, xs]
    B.V[gi, zs, xs] = top
    if mat == 'grass':
        for k in (1, 2):
            b = B.V[gi - k, zs, xs]; m = np.isin(names[b], ['stone', 'gravel', 'podzol', 'sandstone', 'sand', 'mud', 'andesite'])
            if k == 2: m &= np.isin(names[B.V[gi - 1, zs, xs]], ['dirt'])
            B.V[gi[m] - k, zs[m], xs[m]] = DIRT
    if mat in ('sand', 'gravel'):
        up = B.V[gi + 1, zs, xs]; m = kind[up] == 2
        B.V[gi[m] + 1, zs[m], xs[m]] = C.AIR
        up2 = B.V[gi + 2, zs, xs]; m2 = m & (kind[up2] == 2)
        B.V[gi[m2] + 2, zs[m2], xs[m2]] = C.AIR


def refresh(B):
    B2 = C.Box.__new__(C.Box); B2.__dict__.update(B.__dict__); B2.analyze(); return B2


def straight_runs(A, Bm, minlen=16):
    """A|Bm 경계가 한 줄로 minlen 칸 이상 곧게 이어진 구간: [(축, 줄 번호, 시작, 끝)] (배열 좌표)"""
    out = []
    E = (A[1:] & Bm[:-1]) | (Bm[1:] & A[:-1])
    for r in np.nonzero(E.sum(1) >= minlen)[0]:
        d = np.diff(np.r_[0, E[r].astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
        out += [('h', int(r), int(a), int(b)) for a, b in zip(st, en) if b - a >= minlen]
    E = (A[:, 1:] & Bm[:, :-1]) | (Bm[:, 1:] & A[:, :-1])
    for c in np.nonzero(E.sum(0) >= minlen)[0]:
        d = np.diff(np.r_[0, E[:, c].astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
        out += [('v', int(c), int(a), int(b)) for a, b in zip(st, en) if b - a >= minlen]
    return out


def bend(A, Bm, can, minlen=16, seed=0, only=None):
    """곧은 A|Bm 경계를 1–2칸씩 덩어리로 밀고 당겨 굽힌다. A·Bm (bool) 를 고쳐 돌려준다. only: 고칠 수 있는 칸."""
    A = A.copy(); Bm = Bm.copy(); rng = np.random.default_rng(seed)
    for it in range(30):
        runs = straight_runs(A, Bm, minlen)
        if not runs: break
        for ax, r, a, b in runs:
            L = b - a
            t = nd.gaussian_filter1d(rng.standard_normal(L + 40), 2.5)[20:-20]; t /= max(1e-6, np.abs(t).max())
            if np.abs(t).max() < 0.5: t = np.sin(np.arange(L) / 3.0 + rng.uniform(0, 6))
            for i in range(L):
                p = a + i
                c0 = (r, p) if ax == 'h' else (p, r); c1 = (r + 1, p) if ax == 'h' else (p, r + 1)
                if abs(t[i]) < 0.3: continue
                # A 쪽 칸과 Bm 쪽 칸
                ca, cb = (c0, c1) if A[c0] else (c1, c0)
                if t[i] > 0 and can[cb]: A[cb] = True; Bm[cb] = False          # A 를 한 칸 밀어 넣음
                elif t[i] < 0 and can[ca]: A[ca] = False; Bm[ca] = True        # A 를 한 칸 물림
    return A, Bm, straight_runs(A, Bm, minlen)


def small_fix(B, mats, can, limit=12, rounds=4):
    """지표에서 같은 재질(4방향) 12칸 미만 조각을 둘레에서 가장 많은 재질로 합친다(can 칸만). 돌려줌: {재질: bool 마스크} 바꿀 칸"""
    gn = B.gname.copy()
    changed = np.zeros(gn.shape, bool)
    for _ in range(rounds):
        any_ = False
        for m_ in mats:
            mk = (gn == m_) & ~B.wet
            lab, n = nd.label(mk)
            if not n: continue
            sz = nd.sum(mk, lab, np.arange(1, n + 1))
            for i in np.nonzero(sz < limit)[0]:
                sl = nd.find_objects((lab == i + 1).astype(np.int8))[0]
                z0, z1, x0, x1 = max(sl[0].start - 1, 0), sl[0].stop + 1, max(sl[1].start - 1, 0), sl[1].stop + 1
                comp = lab[z0:z1, x0:x1] == i + 1
                if not can[z0:z1, x0:x1][comp].all(): continue
                ring = nd.binary_dilation(comp) & ~comp & ~B.wet[z0:z1, x0:x1]
                nb = [v for v in gn[z0:z1, x0:x1][ring].tolist() if v in mats and v != m_]
                if not nb: continue
                tgt = collections.Counter(nb).most_common(1)[0][0]
                gn[z0:z1, x0:x1][comp] = tgt; changed[z0:z1, x0:x1] |= comp; any_ = True
        if not any_: break
    return gn, changed


def small_count(B, mats, zone, limit=12):
    out = {}
    for m_ in mats:
        mk = (B.gname == m_) & ~B.wet
        lab, n = nd.label(mk)
        if not n: out[m_] = 0; continue
        sz = nd.sum(mk, lab, np.arange(1, n + 1)); has = nd.maximum(zone, lab, np.arange(1, n + 1))
        out[m_] = int(((sz < limit) & (has > 0)).sum())
    return out


# =====================================================================
if what == 'm14':
    X0, Z0, X1, Z1, Y0, Y1 = 90, 60, 1750, 2100, 56, 74
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
    names, kind = C.tables(); H, W = B.g.shape
    zz, xx = np.mgrid[0:H, 0:W]
    sea = S.wet & ((S.fi + Y0) == 62); lab, n = nd.label(sea); big = lab == (np.argmax(nd.sum(sea, lab, np.arange(1, n + 1))) + 1)
    dist = nd.distance_transform_edt(~big)
    solid_top = S.gi == S.V.shape[0] - 1
    land = ~S.wet & ~solid_top & S.have
    PG = ['podzol', 'gravel']
    wasband = land & np.isin(S.gname, PG) & (dist <= 46)
    L = S.locks(); lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음'] | solid_top
    zone = nd.binary_dilation(wasband, iterations=3) & land & ~lock          # 고칠 수 있는 구역(옛 띠와 그 3칸 둘레)
    gn = B.gname.copy()
    # (가) 옛 작은 조각(60칸 미만 회백토·자갈) → 잔디
    pg = np.isin(gn, PG) & land & (dist <= 46)
    lab, n = nd.label(pg, structure=S8); sz = nd.sum(pg, lab, np.arange(1, n + 1))
    old = np.isin(lab, np.nonzero(sz < 60)[0] + 1) & ~lock
    print('(가) 옛 작은 조각', int((sz < 60).sum()), '개', int(old.sum()), '칸 → 잔디', sorted(sz[sz < 60].astype(int).tolist()))
    gn[old] = 'grass_block'
    # (나) 남긴 덩어리 크기·모양 흩기: 2개 없애고 3개 줄임
    kept = [(i + 1, int(sz[i])) for i in range(n) if sz[i] >= 300 and (wasband & (lab == i + 1)).mean() > 0]
    info = []
    for i, s_ in kept:
        zs, xs = np.nonzero(lab == i); info.append((i, s_, int(xs.mean()) + X0, int(zs.mean()) + Z0))
    info = [t for t in info if not (270 <= t[2] <= 300 and 570 <= t[3] <= 640)]      # 띠에 닿지 않던 옛 큰 조각 2개(284,585/618)는 그대로
    info.sort(key=lambda t: (t[3] > 600, t[2] if t[3] <= 600 else t[3]))
    print('(나) 남긴 덩어리', [(t[2], t[3], t[1]) for t in info])
    plan = {2: 0.0, 9: 0.0, 0: 0.34, 5: 0.55, 7: 0.28, 11: 0.45}                      # 순번: 남길 넓이 비율(0 = 없앰)
    nzs = C.noise((H, W), 6, 881, 2); nzs /= nzs.std()
    for k, frac in plan.items():
        if k >= len(info): continue
        i, s_, cx, cz = info[k]; m = lab == i
        if frac == 0: gn[m] = 'grass_block'; print(f'    ({cx},{cz}) {s_}칸 → 없앰'); continue
        e = nd.distance_transform_edt(m) + 1.6 * nzs + 0.06 * (xx - (cx - X0)) * (1 if k % 2 else -1)       # 한쪽으로 치우치게
        thr = np.quantile(e[m], 1 - frac)
        keepm = m & (e >= thr)
        l2, n2 = nd.label(keepm)
        if n2 > 1: keepm = l2 == (np.argmax(nd.sum(keepm, l2, np.arange(1, n2 + 1))) + 1)
        keepm = nd.binary_opening(keepm, structure=np.ones((3, 3), bool)) | nd.binary_erosion(keepm)
        gn[m & ~keepm] = 'grass_block'; print(f'    ({cx},{cz}) {s_}칸 → {int(keepm.sum())}칸')
    # 줄이거나 없앤 자리의 물가는 모래(2–4칸, 둘레 모래와 이어지게)
    na = C.noise((H, W), 26, 502, 2); na /= na.std()
    cut = (B.gname != gn) & np.isin(B.gname, PG) & ~old
    gn[cut & (dist <= np.clip(3.0 + 1.0 * na, 2, 4.4))] = 'sand'
    # (다) 남긴 덩어리·모래 안 잔디 섬(12칸 미만) 메움 + 12칸 미만 조각 정리
    Bt = C.Box.__new__(C.Box); Bt.__dict__.update(B.__dict__); Bt.gname = gn
    gn, ch1 = small_fix(Bt, ['grass_block', 'podzol', 'gravel', 'sand'], zone)
    print('(다) 12칸 미만 조각 합침', int(ch1.sum()), '칸')
    # (라) 곧은 모래|잔디 경계 굽힘 (새 모래가 낀 경계만: 옛 띠 구역 안)
    A = (gn == 'sand') & land; G = (gn == 'grass_block') & land
    inz = nd.binary_dilation(wasband, iterations=2)
    r0 = [r for r in straight_runs(A & inz, G & inz, 16)]
    print('(라) 곧은 16칸↑ 모래|잔디 경계 전', [(ax, (r + Z0 if ax == 'h' else r + X0), (a + (X0 if ax == 'h' else Z0)), b - a) for ax, r, a, b in r0])
    A2, G2, left = bend(A & inz, G & inz, zone & (dist <= 7) & ~B.wet, 16, 5)
    gn[A2 & ~A] = 'sand'; gn[G2 & ~G] = 'grass_block'
    Bt.gname = gn
    gn, ch2 = small_fix(Bt, ['grass_block', 'podzol', 'gravel', 'sand'], zone)
    A = (gn == 'sand') & land; G = (gn == 'grass_block') & land
    left = straight_runs(A & inz, G & inz, 16); print('    후', len(left), left[:5])
    # ---- 칠하기
    for mat, nm_ in (('grass', 'grass_block'), ('sand', 'sand'), ('podzol', 'podzol'), ('gravel', 'gravel')):
        m = (gn == nm_) & (B.gname != nm_) & ~lock
        print('   칠함', mat, int(m.sum())); paint(B, m, mat)
    B2 = refresh(B)
    # (마) 새 잔디 덮개
    newg = (B2.gname == 'grass_block') & (S.gname != 'grass_block') & land
    ref = (S.gname == 'grass_block') & land & nd.binary_dilation(newg, iterations=40) & (B2.gname == 'grass_block') & ~newg
    for nm_, part, tgt, seed in (('북', zz + Z0 < 600, 0.19, 1201), ('서', zz + Z0 >= 600, 0.16, 1301)):
        print('(마) 덮개', nm_)
        dens, ids, pr = cover_ref(S, ref & part)
        fade = np.clip((dist - 2) / 12.0, 0.12, 1.0)
        put_cover(B2, newg & part, tgt, ids, pr, fade, seed)
    B.V = B2.V
    B3 = refresh(B)
    z12 = (dist >= 3) & (dist <= 12) & ~B3.wet & B3.have
    pg3 = np.isin(B3.gname, PG) & land
    print('후 3–12칸 띠 비율', round(100 * float((z12 & pg3).sum()) / int(z12.sum()), 2), '%')
    lab, n = nd.label(pg3 & (dist <= 46), structure=S8); sz = nd.sum(pg3, lab, np.arange(1, n + 1))
    exts = [int(np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)) for sl in nd.find_objects(lab)]
    print('후 해안 덩어리', n, '칸', sorted(sz.astype(int).tolist(), reverse=True), '길이', sorted(exts, reverse=True)[:6])
    print('후 12칸 미만 조각(구역 안)', small_count(B3, ['grass_block', 'podzol', 'gravel', 'sand'], zone))
    up = above(B3)
    for nm_, part in (('북', zz + Z0 < 600), ('서', zz + Z0 >= 600)):
        m = newg & part & (B3.gname == 'grass_block'); print('   새 잔디 덮개', nm_, round(100 * float((kind[up[m]] == 2).mean()), 2), '%  물가 8칸 안', round(100 * float((kind[up[m & (dist <= 8)]] == 2).mean()), 2), '% 안쪽(20칸 밖)', round(100 * float((kind[up[m & (dist > 20)]] == 2).mean()), 2), '%')
    print('높이 바뀐 열', int((B3.g != S.g).sum()), '물 열 변경', int(((B.V != B.V0).any(0) & S.wet).sum()), '구역 밖 변경', int(((B.V != B.V0).any(0) & ~zone).sum()))
    if not dry: B.save('M14_보정1')

elif what == 'm12':
    X0, Z0, X1, Z1, Y0, Y1 = 1250, 3966, 2350, 4018, 40, 120
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
    names, kind = C.tables(); H, W = B.g.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    L = S.locks(); lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음']
    band = (zz >= 3980) & (zz < 4004) & ~lock & np.isin(S.gname, ['mud', 'grass_block'])
    gn = B.gname.copy()
    hi = (gn == 'mud') & (S.gname == 'grass_block') & (B.g >= 70)
    print('Y70 이상 새 진흙', int(hi.sum()), '칸 → 잔디로 되돌림'); gn[hi] = 'grass_block'
    chz = nd.binary_dilation((B.gname != S.gname) | hi, iterations=2)
    Bt = C.Box.__new__(C.Box); Bt.__dict__.update(B.__dict__); Bt.gname = gn
    print('12칸 미만 조각 전(바뀐 칸 2칸 둘레)', small_count(Bt, ['mud', 'grass_block'], chz))
    gn, ch = small_fix(Bt, ['mud', 'grass_block'], band & chz | (band & nd.binary_dilation(chz, iterations=3)))
    # 합친 뒤 Y70 이상에 진흙이 다시 생기면 잔디로
    again = (gn == 'mud') & (S.gname == 'grass_block') & (B.g >= 70); gn[again] = 'grass_block'
    print('합친 칸', int(ch.sum()), '다시 되돌린 높은 진흙', int(again.sum()))
    for mat, nm_ in (('grass', 'grass_block'), ('mud', 'mud')):
        m = (gn == nm_) & (B.gname != nm_) & band
        # 원래도 그 재질이던 칸은 원본 블록 그대로 되돌린다
        print('   칠함', mat, int(m.sum())); paint(B, m, mat)
    back = (gn == S.gname) & (B.gname != S.gname)
    zs, xs = np.nonzero(back)
    for k in (0, -1, -2): B.V[S.gi[zs, xs] + k, zs, xs] = S.V[S.gi[zs, xs] + k, zs, xs]
    # 새 잔디(진흙→잔디) 밑 흙
    B2 = refresh(B)
    ng = (B2.gname == 'grass_block') & (S.gname == 'mud')
    paint(B, ng, 'grass')
    B3 = refresh(B)
    zs, xs = np.nonzero(ng); print('새 잔디', len(zs), '칸, 바로 밑', collections.Counter(names[B3.V[B3.gi[zs, xs] - 1, zs, xs]].tolist()).most_common(4))
    print('후 12칸 미만 조각', small_count(B3, ['mud', 'grass_block'], nd.binary_dilation(B3.gname != S.gname, iterations=2)))
    print('후 Y70 이상 새 진흙', int(((B3.gname == 'mud') & (S.gname != 'mud') & (B3.g >= 70)).sum()), '· 높이 바뀐 열', int((B3.g != S.g).sum()))
    if not dry: B.save('M12_보정1')

elif what == 'm17':
    X0, Z0, X1, Z1, Y0, Y1 = 3800, 1850, 3990, 2135, 40, 100
    BX = (3863, 3927, 1890, 2096)
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
    names, kind = C.tables(); H, W = B.g.shape
    zz, xx = np.mgrid[Z0:Z1, X0:X1]
    inbox = (xx >= BX[0]) & (xx < BX[1]) & (zz >= BX[2]) & (zz < BX[3])
    L = S.locks(); lock = L['건물'] | L['인공'] | L['길'] | L['나무'] | L['유체'] | L['없음']
    can = inbox & ~lock & np.isin(S.gname, ['sand', 'grass_block'])
    gn = B.gname.copy()
    A = (gn == 'sand') & ~B.wet; G = (gn == 'grass_block') & ~B.wet
    r0 = straight_runs(A & inbox, G & inbox, 16)
    print('곧은 16칸↑ 모래|잔디 경계 전', [(ax, (r + Z0 if ax == 'h' else r + X0), (a + (X0 if ax == 'h' else Z0)), b - a) for ax, r, a, b in r0])
    # 지시: 2–4칸 흔들기 → 두 번 굽힘(1–2칸씩)
    A2, G2, left = bend(A & inbox, G & inbox, can, 16, 3)
    A3, G3, left = bend(A2, G2, can, 10, 4)
    gn[A3 & ~A] = 'sand'; gn[G3 & ~G & inbox] = 'grass_block'
    Bt = C.Box.__new__(C.Box); Bt.__dict__.update(B.__dict__); Bt.gname = gn
    gn, ch = small_fix(Bt, ['sand', 'grass_block', 'gravel'], can)
    for mat, nm_ in (('grass', 'grass_block'), ('sand', 'sand')):
        m = (gn == nm_) & (B.gname != nm_) & can
        print('   칠함', mat, int(m.sum())); paint(B, m, mat)
    B2 = refresh(B)
    ng = (B2.gname == 'grass_block') & (S.gname != 'grass_block') & inbox
    paint(B, ng, 'grass')          # 밑 사암 → 흙
    B2 = refresh(B)
    A = (B2.gname == 'sand') & ~B2.wet; G = (B2.gname == 'grass_block') & ~B2.wet
    print('곧은 16칸↑ 경계 후', straight_runs(A & inbox, G & inbox, 16))
    ref = (S.gname == 'grass_block') & (B2.gname == 'grass_block') & ~ng & nd.binary_dilation(ng, iterations=40) & ~S.wet
    dens, ids, pr = cover_ref(S, ref)
    dist = nd.distance_transform_edt(~S.wet)
    put_cover(B2, ng, 0.123, ids, pr, np.clip((dist - 1) / 8.0, 0.2, 1.0), 1701)
    B.V = B2.V
    B3 = refresh(B)
    zs, xs = np.nonzero(ng); print('새 잔디', len(zs), '칸, 바로 밑', collections.Counter(names[B3.V[B3.gi[zs, xs] - 1, zs, xs]].tolist()).most_common(4), '덮개', round(100 * float((kind[above(B3)[ng]] == 2).mean()), 2), '%')
    print('12칸 미만 조각', small_count(B3, ['sand', 'grass_block', 'gravel'], nd.binary_dilation(B3.gname != S.gname, iterations=2)), '높이 바뀐 열', int((B3.g != S.g).sum()), '상자 밖 변경', int(((B.V != B.V0).any(0) & ~inbox).sum()))
    if not dry: B.save('M17_보정1')

elif what == 'm14sand':
    # 보정으로 이어진 새 모래 띠가 56칸 넘으면 가운데를 잔디로 끊는다
    X0, Z0, X1, Z1, Y0, Y1 = 90, 60, 1750, 2100, 56, 74
    S = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1).analyze()
    names, kind = C.tables(); H, W = B.g.shape
    gn = B.gname.copy(); cutm = np.zeros((H, W), bool)
    nzb = C.noise((H, W), 11, 501, 2); nzb /= nzb.std()
    for _ in range(20):
        ns = (gn == 'sand') & (S.gname != 'sand')
        ls, n = nd.label(ns, structure=S8); done = True
        for i, sl in enumerate(nd.find_objects(ls)):
            if np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) < 56: continue
            mm = ls[sl] == i + 1; zs_, xs_ = np.nonzero(mm)
            j = int(np.argsort(zs_ if (sl[0].stop - sl[0].start) > (sl[1].stop - sl[1].start) else xs_)[len(zs_) // 2])
            cz, cx = zs_[j] + sl[0].start, xs_[j] + sl[1].start
            z0, x0 = max(cz - 12, 0), max(cx - 12, 0)
            zz, xx = np.mgrid[z0:cz + 13, x0:cx + 13]
            blob = (np.hypot(zz - cz, xx - cx) * (1 + 0.2 * nzb[z0:cz + 13, x0:cx + 13]) < 6.5) & ns[z0:cz + 13, x0:cx + 13]
            gn[z0:cz + 13, x0:cx + 13][blob] = 'grass_block'; cutm[z0:cz + 13, x0:cx + 13] |= blob; done = False
        if done: break
    ns = (gn == 'sand') & (S.gname != 'sand'); ls, n = nd.label(ns, structure=S8)
    sz = nd.sum(ns, ls, np.arange(1, n + 1)); tiny = np.isin(ls, np.nonzero(sz < 12)[0] + 1)
    gn[tiny] = 'grass_block'; cutm |= tiny
    paint(B, cutm, 'grass')
    ls, n = nd.label((gn == 'sand') & (S.gname != 'sand'), structure=S8)
    print('끊은 칸', int(cutm.sum()), '새 모래 조각', n, '가장 긴', max(float(np.hypot(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start)) for sl in nd.find_objects(ls)))
    if not dry: B.save('M14_보정1b')
