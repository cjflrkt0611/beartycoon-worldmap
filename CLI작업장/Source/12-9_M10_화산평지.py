"""12-9 M10 화산 평지 "2차 작은 안 + 테두리 띠 끊기" 적용·검사. 설계 = Editing\\12-2\\M10_설계2_작은안.npz.
기준 = 정본 백업 20261128_0100 (읽기만). 쓰는 곳 = 월드\\정본작업본_12-9\\region 뿐.
사용: 12-9_M10_화산평지.py scan | apply | verify
 scan  : 기준 세계를 읽어 지면 지도(Editing\\12-9\\기준지도.npz)를 만들고 설계와 대조
 apply : 리전을 복사한 뒤 지면·덮개·바이옴을 리전 단위로 씀
 verify: 저장한 리전을 기준과 청크·칸 단위로 다시 비교(후 지도 Editing\\12-9\\후지도.npz)"""
import sys, importlib.util, json, collections, shutil, time, struct
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', str(Path(__file__).with_name('12-1_공통.py'))); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from scipy import ndimage as nd
io = C.io
BASE_W = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261128_0100')
BASE = BASE_W / 'dimensions/minecraft/overworld/region'
DST = C.ROOT / '월드/정본작업본_12-9/region'; ED = C.ROOT / 'Editing/12-9'; PV = C.ROOT / 'Preview/12-9'
for p in (DST, ED, PV): p.mkdir(parents=True, exist_ok=True)
mode = sys.argv[1]
D = np.load(C.ROOT / 'Editing/12-2/M10_설계2_작은안.npz')
OX, OZ = [int(v) for v in D['origin']]; H, W = D['changed'].shape
DN = D['names']; BN = D['biome_names']
REGS = [(rx, rz) for rz in range(OZ // 512, (OZ + H - 1) // 512 + 1) for rx in range(OX // 512, (OX + W - 1) // 512 + 1)]
M15 = (1080, 1321, 1050, 1141)          # 건드리지 않는 상자 x0,x1,z0,z1(끝 미포함)
TALL = {'large_fern', 'tall_grass', 'sunflower', 'lilac', 'rose_bush', 'peony', 'pitcher_plant', 'snow', 'sugar_cane', 'cactus', 'bamboo', 'vine', 'moss_carpet', 'pale_moss_carpet', 'sweet_berry_bush', 'cave_vines', 'cave_vines_plant'}
_kc = [np.zeros(0, np.int8)]


def kinds():
    n = len(io.REG.names)
    if len(_kc[0]) < n: _kc[0] = np.concatenate([_kc[0], np.array([C.kind_of(x) for x in io.REG.names[len(_kc[0]):]], np.int8)])
    return _kc[0]


def chunks_of(rx, rz):
    """설계 상자와 겹치는 청크 (i, cx, cz)"""
    for i in range(1024):
        cx, cz = rx * 32 + (i & 31), rz * 32 + (i >> 5)
        if cx * 16 + 16 <= OX or cx * 16 >= OX + W or cz * 16 + 16 <= OZ or cz * 16 >= OZ + H: continue
        yield i, cx, cz


def scan_world(regdir, out):
    """지면 지도: g(지면 Y), gid(지면 블록 전역 번호), up(바로 위 블록 번호), lava(지면±12 안 용암 있음), wet(지면 위 유체), bio(지표 바이옴 4×4)"""
    g = np.full((H, W), -999, np.int16); gid = np.zeros((H, W), np.int32); up = np.zeros((H, W), np.int32)
    lava = np.zeros((H, W), bool); wet = np.zeros((H, W), bool); bio = np.full((H // 4, (W + 3) // 4), -1, np.int32)
    tree3 = np.zeros((H, W), bool); art = np.zeros((H, W), bool)
    for rx, rz in REGS:
        p = regdir / f'r.{rx}.{rz}.mca'
        if not p.exists(): continue
        raw = p.read_bytes()
        for i, cx, cz in chunks_of(rx, rz):
            pl = io.payload(raw, i)
            if pl is None: continue
            _, root = io.parse(pl); v = io.chunk_volume(root); k = kinds()[v]
            sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0); gi[~sol.any(0)] = 0
            fl = k == 1; fi = 383 - np.argmax(fl[::-1], 0); fi[~fl.any(0)] = -1
            zz, xx = np.mgrid[0:16, 0:16]
            names = np.array(io.REG.names)
            lv = names[v] == 'lava'
            lcol = np.zeros((16, 16), bool)
            for dy in range(-12, 13):
                lcol |= lv[np.clip(gi + dy, 0, 383), zz, xx]
            ax0, az0 = max(OX, cx * 16), max(OZ, cz * 16); ax1, az1 = min(OX + W, cx * 16 + 16), min(OZ + H, cz * 16 + 16)
            s_ = (slice(az0 - cz * 16, az1 - cz * 16), slice(ax0 - cx * 16, ax1 - cx * 16)); d_ = (slice(az0 - OZ, az1 - OZ), slice(ax0 - OX, ax1 - OX))
            t3 = np.zeros((16, 16), bool); a3 = np.zeros((16, 16), bool)
            for dy in range(-3, 5):
                kk = k[np.clip(gi + dy, 0, 383), zz, xx]
                t3 |= kk == 3                       # 지면 아래 3칸~위 4칸의 나무(묻힌 줄기 포함)
                a3 |= kk == 5
            tree3[d_] = t3[s_]; art[d_] = a3[s_]
            g[d_] = (gi - 64)[s_]; gid[d_] = v[gi, zz, xx][s_]; up[d_] = v[np.clip(gi + 1, 0, 383), zz, xx][s_]; lava[d_] = lcol[s_]; wet[d_] = (fi > gi)[s_]
            cb = io.chunk_biomes(root)
            for bz in range(4):
                for bx in range(4):
                    wx, wz = cx * 16 + bx * 4, cz * 16 + bz * 4
                    if not (OX <= wx < OX + W and OZ <= wz < OZ + H): continue
                    gy = int(gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].max()); y4 = min(95, (gy + 1) // 4); sec, yy = y4 // 4, y4 % 4
                    bio[(wz - OZ) // 4, (wx - OX) // 4] = cb[sec, (yy << 4) | (bz << 2) | bx]
        print('  읽음', p.name, flush=True)
    np.savez_compressed(out, g=g, gid=gid, up=up, lava=lava, wet=wet, bio=bio, tree3=tree3, art=art, keys=np.array(io.REG.keys), bionames=np.array(io.BIO.names))
    return dict(g=g, gid=gid, up=up, lava=lava, wet=wet, bio=bio, tree3=tree3, art=art)


def load_map(path):
    Z = np.load(path)
    # 저장 때의 번호 → 지금 번호
    def gidmap(key):
        name, _, pr = str(key).partition('[')
        props = dict(kv.split('=') for kv in pr.rstrip(']').split(',')) if pr else {}
        return io.REG.get(name, **props)
    lut = np.array([gidmap(k) for k in Z['keys']], np.int32)
    bl = np.array([io.BIO.get(str(n)) for n in Z['bionames']] + [-1], np.int32)
    return dict(g=Z['g'], gid=lut[Z['gid']], up=lut[Z['up']], lava=Z['lava'], wet=Z['wet'], bio=bl[Z['bio']], tree3=Z['tree3'] if 'tree3' in Z.files else np.zeros(Z['wet'].shape, bool), art=Z['art'] if 'art' in Z.files else np.zeros(Z['wet'].shape, bool))


def short(n): return str(n).split(':')[-1]


ROCK = ['gravel', 'basalt', 'smooth_basalt', 'blackstone', 'stone', 'andesite']


def straight_edges(G, Rk, near, minlen=16):
    """잔디|바위 경계가 한 줄로 곧게 minlen 칸 이상 이어진 구간: [(축, 줄, 시작, 끝)]. near: 바뀐 칸이 낀 경계만."""
    out = []
    for T in (False, True):
        g = G.T if T else G; r = Rk.T if T else Rk; n = near.T if T else near
        E = ((g[1:] & r[:-1]) | (r[1:] & g[:-1])) & (n[1:] | n[:-1])
        for row in np.nonzero(E.sum(1) >= minlen)[0]:
            d = np.diff(np.r_[0, E[row].astype(np.int8), 0]); st = np.nonzero(d == 1)[0]; en = np.nonzero(d == -1)[0]
            out += [(T, int(row), int(a), int(b)) for a, b in zip(st, en) if b - a >= minlen]
    return out


def decide(Mp):
    """보정 1차(검토 12-9_검토.md): Y84↑ 되돌림, 바위 반점 정리, 곧은 바위 선 굽힘, 테두리 띠 더 끊기, 덮개 밀도 이음."""
    names = np.array(io.REG.names); kind = kinds()
    zz, xx = np.mgrid[OZ:OZ + H, OX:OX + W]
    inM15 = (xx >= M15[0]) & (xx < M15[1]) & (zz >= M15[2]) & (zz < M15[3])
    ch = D['changed']; sb = DN[D['surf_before']]; sa = DN[D['surf_after']]
    gname = names[Mp['gid']]; g = Mp['g'].astype(np.float32); wet = Mp['wet']
    same = (Mp['g'] == D['h_before']) & (gname == sb)
    st = collections.Counter()
    rng = np.random.default_rng(1209)
    # --- 1. 높이: Y84 이상은 그대로, Y78–84 는 9칸 평균 경사와 노이즈로 들쭉날쭉하게
    gy, gx = np.gradient(nd.uniform_filter(g, 9)); slope9 = np.hypot(gx, gy)
    nlow = C.noise((H, W), 14, 1301, 2); nlow /= nlow.std()
    hi_ok = (g < 78) | ((g < 84) & (slope9 <= 0.15) & (nlow > -1.2 + 2.4 * (g - 78) / 6.0))
    snow_up = names[Mp['up']] == 'snow'
    lockc = inM15 | wet | Mp['tree3'] | Mp['art'] | snow_up
    lavad = nd.distance_transform_edt(~Mp['lava'])
    st['설계 바뀌는 칸'] = int(ch.sum()); st['기준과 "전"이 다른 칸'] = int((ch & ~same).sum())
    st['Y84 이상이라 뺀 칸'] = int((ch & same & (g >= 84)).sum()); st['Y78–84 전환대에서 뺀 칸'] = int((ch & same & (g >= 78) & (g < 84) & ~hi_ok).sum())
    st['나무 밑·인공·눈 밑·물·M15 라 뺀 칸'] = int((ch & same & hi_ok & lockc).sum())
    apply = ch & same & hi_ok & ~lockc
    st['설계대로 적용'] = int(apply.sum())
    surf = gname.copy(); surf[apply] = sa[apply]
    free = ~lockc & (g < 84) & (lavad > 6) & hi_ok                       # 설계 밖 칸을 잔디로 바꿀 수 있는 조건
    isrock0 = np.isin(gname, ROCK)
    # --- 2c. 테두리 띠 더 끊기(남는 비율 40% 안팎)
    gy3, gx3 = np.gradient(nd.uniform_filter(g, 3)); flat = np.hypot(gx3, gy3) < 0.3
    rr = np.hypot(xx - 1080, zz - 1114)
    band0 = np.isin(gname, ['basalt', 'gravel', 'smooth_basalt', 'blackstone']) & (rr > 560) & flat & (lavad > 40) & ~wet & (g < 84)
    lab, n = nd.label(band0, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel()); band = band0 & (sz[lab] >= 200)
    remain = band & (surf == gname)
    r0 = remain.sum() / max(1, band.sum())
    nb = C.noise((H, W), 34, 1302, 2); nb /= nb.std()
    want = max(0.0, (r0 - 0.40) / max(r0, 1e-6))
    cand = remain & free
    thr = np.quantile(nb[cand], 1 - want) if cand.any() and want > 0 else 9
    extra = cand & (nb > thr)
    surf[extra] = 'grass_block'
    st['테두리 띠 칸'] = int(band.sum()); st['띠 남는 비율 설계/보정'] = [round(float(r0), 3), round(float((band & (surf == gname)).sum() / max(1, band.sum())), 3)]; st['띠에서 더 잔디로'] = int(extra.sum())
    # --- 2b. 곧은 바위 선 굽히기(바위 쪽을 1–2칸씩 덩어리로 잔디로)
    chg = lambda: surf != gname
    for it in range(25):
        G = (surf == 'grass_block') & ~wet; Rk = np.isin(surf, ROCK + ['tuff']) & ~wet
        runs = straight_edges(G, Rk, nd.binary_dilation(chg(), iterations=1))
        if it == 0: st['곧은 16칸↑ 잔디|바위 경계 고치기 전'] = len(runs)
        if not runs: break
        for T, row, a, b in runs:
            p = a + int(rng.integers(2, 6))
            while p < b - 1:
                L = int(rng.integers(2, 5))
                for q in range(p, min(b, p + L)):
                    for rr_ in (row, row + 1):
                        c = (q, rr_) if T else (rr_, q)
                        if Rk[c] and free[c]:
                            surf[c] = 'grass_block'
                            # 가끔 한 칸 더 깊이
                            c2 = (q, rr_ + (1 if rr_ == row + 1 else -1)) if T else (rr_ + (1 if rr_ == row + 1 else -1), q)
                            if 0 <= c2[0] < H and 0 <= c2[1] < W and Rk[c2] and free[c2] and rng.random() < 0.5: surf[c2] = 'grass_block'
                p += L + int(rng.integers(5, 10))
    G = (surf == 'grass_block') & ~wet; Rk = np.isin(surf, ROCK + ['tuff']) & ~wet
    st['곧은 16칸↑ 잔디|바위 경계 남음'] = len(straight_edges(G, Rk, nd.binary_dilation(chg(), iterations=1)))
    # --- 2a. 잔디 한가운데 바위 반점(12칸 미만 조각을 2칸 안끼리 묶은 무리, 둘레 2칸의 80%↑가 잔디, 용암 12칸 밖) → 잔디
    def specks():
        zone = nd.binary_dilation(chg(), iterations=1)
        P = np.zeros((H, W), bool)
        for m_ in ROCK:
            mk = (surf == m_) & ~wet; lab, n = nd.label(mk)
            if not n: continue
            sz = np.bincount(lab.ravel()); touch = np.zeros(n + 1, bool); touch[np.unique(lab[zone & mk])] = True
            P |= mk & (sz[lab] < 12) & touch[lab]
        labg, ng = nd.label(nd.binary_dilation(P, structure=np.ones((3, 3), bool)), structure=np.ones((3, 3)))
        labg = np.where(P, labg, 0)
        conv = np.zeros((H, W), bool); cnt = 0
        for i, sl in enumerate(nd.find_objects(labg)):
            if sl is None: continue
            z0, z1, x0, x1 = max(sl[0].start - 3, 0), min(sl[0].stop + 3, H), max(sl[1].start - 3, 0), min(sl[1].stop + 3, W)
            cells = labg[z0:z1, x0:x1] == i + 1
            ring = nd.binary_dilation(cells, iterations=2) & ~cells & ~wet[z0:z1, x0:x1]
            if not ring.any(): continue
            if (surf[z0:z1, x0:x1][ring] == 'grass_block').mean() >= 0.8 and lavad[z0:z1, x0:x1][cells].min() > 12 and free[z0:z1, x0:x1][cells].all():
                conv[z0:z1, x0:x1] |= cells; cnt += 1
        return conv, cnt, int(P.sum())
    tot_g = 0; tot_c = 0
    for _ in range(3):
        conv, cnt, np_ = specks()
        if not cnt: break
        surf[conv] = 'grass_block'; tot_g += cnt; tot_c += int(conv.sum())
    st['바위 반점 정리: 무리/칸'] = [tot_g, tot_c]
    conv, cnt, np_ = specks(); st['남은 12칸 미만 바위 조각 칸(바뀐 칸 옆) / 그중 반점 무리'] = [np_, cnt]
    newg = (surf == 'grass_block') & (gname != 'grass_block'); tuff = (surf == 'tuff') & (gname != 'tuff')
    assert not (newg & lockc).any() and not ((newg | tuff) & (g >= 84)).any()
    st['→ 잔디'] = int(newg.sum()); st['→ 응회암'] = int(tuff.sum()); st['설계 밖에서 잔디로 바꾼 칸'] = int((newg & ~ch).sum())
    # ---- 바이옴(설계 그대로 + 작은 조각 정리)
    bionames = np.array([short(n) for n in io.BIO.names] + ['?'])
    bb = BN[D['biome_before']]; ba = BN[D['biome_after']]; bc = D['biome_changed'].copy()
    wb = bionames[Mp['bio']][:, :bc.shape[1]]
    bsame = (wb == bb)
    gz, gx_ = np.mgrid[0:bc.shape[0], 0:bc.shape[1]]; bx0, bz0 = gx_ * 4 + OX, gz * 4 + OZ
    bM15 = (bx0 + 4 > M15[0]) & (bx0 < M15[1]) & (bz0 + 4 > M15[2]) & (bz0 < M15[3])
    bapply = bc & bsame & ~bM15
    after = np.where(bapply, ba, wb)
    hcell = Mp['g'][:after.shape[0] * 4, :].astype(np.int32); hmax = np.full(after.shape, -999)
    for dz_ in range(4):
        for dx_ in range(4):
            sl = hcell[dz_::4, dx_::4]; hmax[:sl.shape[0], :sl.shape[1]] = np.maximum(hmax[:sl.shape[0], :sl.shape[1]], sl)
    ALLOW = {('pale_garden', 'meadow'), ('windswept_hills', 'pale_garden'), ('taiga', 'pale_garden'), ('forest', 'pale_garden'), ('meadow', 'pale_garden'), ('taiga', 'windswept_hills')}
    nearb = nd.binary_dilation(bapply, iterations=1); fixed = 0
    for _ in range(6):
        any_ = False
        for nm_ in np.unique(after[nearb]):
            m = after == nm_; lab, n = nd.label(m)
            if not n: continue
            sz = nd.sum(m, lab, np.arange(1, n + 1)); has = nd.maximum(nearb, lab, np.arange(1, n + 1))
            for i in np.nonzero((sz < 16) & (has > 0))[0]:
                comp = lab == i + 1; ring = nd.binary_dilation(comp) & ~comp
                if (bM15[comp]).any(): continue
                for tgt, _c in collections.Counter(after[ring].tolist()).most_common():
                    hi_lim = (hmax[comp] >= 84).any() and tgt != 'windswept_hills'
                    if not hi_lim and all(((a_, tgt) in ALLOW) or (b_ == tgt) for a_, b_ in zip(after[comp].tolist(), wb[comp].tolist())):
                        after[comp] = tgt; fixed += int(comp.sum()); any_ = True; break
        if not any_: break
    st['바이옴 작은 조각 정리 칸'] = fixed
    bfinal = after != wb; st['바이옴 적용 칸(4×4)'] = int(bfinal.sum())
    print('  바이옴 전→후', collections.Counter(zip(wb[bfinal].tolist(), after[bfinal].tolist())).most_common())
    # ---- 3. 덮개: 바이옴별 목표 밀도를 부드럽게 이어 붙임
    bA = np.repeat(np.repeat(after, 4, 0), 4, 1)[:H, :W]; bB = np.repeat(np.repeat(wb, 4, 0), 4, 1)[:H, :W]
    nong = (~(surf == 'grass_block') & ~wet) | Mp['lava']
    drock = nd.distance_transform_edt(~nong)
    T = np.full((H, W), 0.20, np.float32)
    T[bA == 'pale_garden'] = 0.235; T[bA == 'windswept_hills'] = 0.14; T[bA == 'meadow'] = 0.19
    T = nd.gaussian_filter(T, 5.0)                                             # 바이옴 경계 양쪽 약 10칸에서 섞임
    T = T * np.where(bA == 'pale_garden', 0.55 + 0.45 * np.clip(drock / 8.0, 0, 1), 1.0)   # 창백한 정원은 바위·용암 가까운 쪽에서만 성기게
    n1 = C.noise((H, W), 9, 1210, 2); n1 /= n1.std(); n2 = C.noise((H, W), 23, 1211, 1); n2 /= n2.std()
    wgt = np.clip(1 + 0.55 * n1 + 0.35 * n2, 0.05, 2.6)
    okc = newg & (Mp['up'] == C.AIR) & (lavad > 8)
    wgt = wgt / max(1e-6, float(wgt[okc].mean()))
    sel = okc & (rng.random((H, W)) < np.clip(T * wgt, 0, 0.75))
    cover = np.zeros((H, W), np.int32); info = {}
    isg0 = (gname == 'grass_block') & ~wet; near = nd.binary_dilation(newg, iterations=40)
    for cls, refm, tgtm in (('창백한 정원', isg0 & (bB == 'pale_garden') & near, sel & (bA == 'pale_garden')), ('초원·그 밖', isg0 & (bB != 'pale_garden') & near, sel & (bA != 'pale_garden'))):
        upr = Mp['up'][refm]; cov = kind[upr] == 2
        ids, cnt = np.unique(upr[cov], return_counts=True)
        ok = np.array([names[i] not in TALL and 'birch' not in names[i] for i in ids], bool); ids, cnt = ids[ok], cnt[ok]
        cover[tgtm] = rng.choice(ids, size=int(tgtm.sum()), p=cnt / cnt.sum())
        by = collections.Counter()
        for i_, c_ in zip(ids, cnt): by[str(names[i_])] += int(c_)
        info[cls] = dict(심음=int(tgtm.sum()), 종류=by.most_common(10))
    for bname in ('pale_garden', 'windswept_hills', 'meadow'):
        m = okc & (bA == bname); info['밀도 ' + bname] = round(100 * float(sel[m].mean()), 2) if m.any() else None
    print('  덮개', info)
    st['덮개 심는 칸'] = int((cover > 0).sum())
    return dict(apply=newg | tuff, newg=newg, tuff=tuff, cover=cover, wb=wb, after=after, bfinal=bfinal, st=st, cover_info=info, same=same, surf=surf)


def stamp_light(root, new):
    airt = np.isin(np.array(io.REG.names), list(C.AIRS))
    na = ~airt[new]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
    hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
    for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
    for sec in root['sections'][1][1]:
        for kk in ('BlockLight', 'SkyLight'): sec.pop(kk, None)
    root['isLightOn'] = (1, b'\x00')


if mode == 'scan':
    Mp = scan_world(BASE, ED / '기준지도3.npz') if not (ED / '기준지도3.npz').exists() else load_map(ED / '기준지도3.npz')
    Dc = decide(Mp); print(dict(Dc['st']))
    json.dump(dict(통계=Dc['st'], 덮개=Dc['cover_info']), open(ED / 'M10_설계대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)

elif mode == 'apply':
    Mp = load_map(ED / '기준지도3.npz')
    Dc = decide(Mp); print(dict(Dc['st']))
    json.dump(dict(통계=Dc['st'], 덮개=Dc['cover_info']), open(ED / 'M10_설계대조.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
    GR = io.REG.get('grass_block', snowy='false'); DIRT = io.REG.get('dirt'); TF = io.REG.get('tuff')
    top = np.where(Dc['newg'], GR, np.where(Dc['tuff'], TF, 0)).astype(np.int32)
    cover = Dc['cover']; bfinal = Dc['bfinal']; after = Dc['after']; wb = Dc['wb']
    need = (top > 0) | (cover > 0)
    np.savez_compressed(ED / '결정.npz', top=top, cover=cover, bfinal=bfinal, after=after, keys=np.array(io.REG.keys))
    hf = open(C.QA / '12-9_시작해시.txt', 'a', encoding='utf8')
    tot = collections.Counter()
    for rx, rz in REGS:
        n = f'r.{rx}.{rz}.mca'; src = BASE / n
        if not src.exists(): continue
        # 이 리전에 바뀔 것이 있는가
        x0, z0 = max(OX, rx * 512), max(OZ, rz * 512); x1, z1 = min(OX + W, rx * 512 + 512), min(OZ + H, rz * 512 + 512)
        if not need[z0 - OZ:z1 - OZ, x0 - OX:x1 - OX].any() and not bfinal[(z0 - OZ) // 4:(z1 - OZ + 3) // 4, (x0 - OX) // 4:(x1 - OX + 3) // 4].any():
            if (DST / n).exists() and C.sha(DST / n) != C.sha(src):
                shutil.copy2(src, DST / n); print(n, '바뀔 것 없음 → 기준으로 되돌림', flush=True)
                hf.write(n + chr(9) + C.sha(DST / n) + chr(9) + '기준으로 되돌림(변경 없음)' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10))
            continue
        dst = DST / n; shutil.copy2(src, dst); h = C.sha(dst); assert h == C.sha(src)
        hf.write(n + chr(9) + h + chr(9) + '기준(20261128_0100)=사본' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10))
        raw = dst.read_bytes(); patches = {}
        X, Y, Z, A, Bf = [], [], [], [], []; BX, BZ, BY, BA_, BB_ = [], [], [], [], []
        for i, cx, cz in chunks_of(rx, rz):
            ax0, az0 = max(OX, cx * 16), max(OZ, cz * 16); ax1, az1 = min(OX + W, cx * 16 + 16), min(OZ + H, cz * 16 + 16)
            d_ = (slice(az0 - OZ, az1 - OZ), slice(ax0 - OX, ax1 - OX)); s_ = (slice(az0 - cz * 16, az1 - cz * 16), slice(ax0 - cx * 16, ax1 - cx * 16))
            t16 = np.zeros((16, 16), np.int32); c16 = np.zeros((16, 16), np.int32); t16[s_] = top[d_]; c16[s_] = cover[d_]
            bz4, bx4 = (cz * 16 - OZ) // 4, (cx * 16 - OX) // 4
            bsel = [(bz, bx) for bz in range(4) for bx in range(4) if 0 <= bz4 + bz < bfinal.shape[0] and 0 <= bx4 + bx < bfinal.shape[1] and bfinal[bz4 + bz, bx4 + bx]]
            if not t16.any() and not c16.any() and not bsel: continue
            pl = io.payload(raw, i)
            if pl is None: tot['청크 없음'] += 1; continue
            name, root = io.parse(pl); P = io.chunk_volume(root); new = P.copy(); k = kinds()[P]
            sol = k >= 4; gi = 383 - np.argmax(sol[::-1], 0)
            zs, xs = np.nonzero(t16)
            if len(zs):
                g_ = gi[zs, xs]; new[g_, zs, xs] = t16[zs, xs]
                isg = t16[zs, xs] == GR
                for dk in (1, 2, 3):
                    b = P[g_ - dk, zs, xs]; nb = np.array(io.REG.names)[b]
                    m = isg & (kinds()[b] >= 4) & ~np.isin(nb, ['bedrock', 'dirt', 'grass_block', 'obsidian', 'magma_block']) & (kinds()[b] != 5)
                    new[g_[m] - dk, zs[m], xs[m]] = DIRT
            zs, xs = np.nonzero(c16)
            if len(zs):
                g_ = gi[zs, xs]; m = (new[g_ + 1, zs, xs] == C.AIR) & (new[g_, zs, xs] == GR)
                new[g_[m] + 1, zs[m], xs[m]] = c16[zs[m], xs[m]]
            ch = new != P
            if ch.any():
                for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
                    if t in root:
                        et, arr = root[t][1]
                        keep = [e for e in arr if not ch[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
                        if len(keep) != len(arr): root[t] = (9, (et, keep))
                io.store_volume(root, new, P); stamp_light(root, new)
                ys, zs2, xs2 = np.nonzero(ch)
                X.append(xs2 + cx * 16); Y.append(ys - 64); Z.append(zs2 + cz * 16); A.append(P[ch]); Bf.append(new[ch]); tot['블록 칸'] += int(ch.sum())
            if bsel:
                cb = io.chunk_biomes(root); old = cb.copy()
                for bz, bx in bsel:
                    gy = int(gi[bz * 4:bz * 4 + 4, bx * 4:bx * 4 + 4].min()) - 64
                    y4s = max(0, (gy - 8 + 64) // 4); nid = io.BIO.get('minecraft:' + after[bz4 + bz, bx4 + bx])
                    for y4 in range(y4s, 96):
                        sec, yy = y4 // 4, y4 % 4; idx = (yy << 4) | (bz << 2) | bx
                        if cb[sec, idx] >= 0 and cb[sec, idx] != nid:
                            BX.append(cx * 16 + bx * 4); BZ.append(cz * 16 + bz * 4); BY.append(y4 * 4 - 64); BB_.append(int(cb[sec, idx])); BA_.append(nid)
                            cb[sec, idx] = nid
                io.store_biomes(root, cb, old); tot['바이옴 청크'] += 1
            if ch.any() or bsel: patches[i] = io.serialize(name, root)
        if patches: io.write_region(dst, raw, patches)
        keys = np.array(io.REG.keys); bn = np.array(io.BIO.names)
        if X: np.savez_compressed(ED / f'바뀐칸_r.{rx}.{rz}.npz', x=np.concatenate(X).astype(np.int32), y=np.concatenate(Y).astype(np.int16), z=np.concatenate(Z).astype(np.int32), 전=keys[np.concatenate(A)].astype(str), 후=keys[np.concatenate(Bf)].astype(str))
        if BX: np.savez_compressed(ED / f'바이옴_r.{rx}.{rz}.npz', x=np.array(BX, np.int32), y=np.array(BY, np.int16), z=np.array(BZ, np.int32), 전=bn[np.array(BB_)].astype(str), 후=bn[np.array(BA_)].astype(str), 설명=np.array('x·y·z = 4×4×4칸 바이옴 칸의 가장 작은 좌표'))
        tot['바이옴 4×4×4 칸'] += len(BX)
        print(n, '청크', len(patches), '블록', sum(len(a) for a in X), '바이옴 칸', len(BX), flush=True)
    hf.close(); print(dict(tot))
