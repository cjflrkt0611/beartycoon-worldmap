"""12-15 지형 오류 1단계 공통: 12-13 검사 코드(같은 기준)를 새 출발점·작업본에 돌리기 위한 틀.
출발점(읽기만) = 정본 백업 20261129_2222. 쓰는 곳 = 월드\\정본작업본_12-15\\region, Editing\\12-15, Preview\\12-15."""
import sys, importlib.util, pathlib, json, csv, collections, time, os
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
HERE = pathlib.Path(__file__).parent
s1 = importlib.util.spec_from_file_location('c13', str(HERE / '12-13_공통.py')); C = importlib.util.module_from_spec(s1); s1.loader.exec_module(C)
s2 = importlib.util.spec_from_file_location('f13', str(HERE / '12-13_2_찾기.py')); F = importlib.util.module_from_spec(s2); s2.loader.exec_module(F)
io = C.io
ROOT = C.ROOT
BASE_W = ROOT / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261129_2222'
BASE = BASE_W / 'dimensions/minecraft/overworld/region'
DST = ROOT / 'CLI작업장/월드/정본작업본_12-15/region'
ED = ROOT / 'CLI작업장/Editing/12-15'; PV = ROOT / 'CLI작업장/Preview/12-15'; QA = ROOT / 'CLI작업장/QA'
for p in (DST, ED, PV): p.mkdir(parents=True, exist_ok=True)
C.CANON = BASE_W; C.REGDIR = BASE; C.ED = ED; F.ED = ED       # 12-13 코드가 새 출발점·새 폴더를 보게
W = 6144; N = 6000
EXCL_CHUNKS = [(2304, 2415, 3168, 3279), (3664, 3775, 2592, 2703)]          # M4 망루 자리(청크 통째 제외) x0,x1,z0,z1
LANDMARK = [(3630, 3745, 325, 372, '툰드라 얼음 칼날'), (1728, 1768, 3776, 3806, 'M6 서봉 정상'), (1080, 1320, 1050, 1140, 'M15 용암 수로'), (3830, 3875, 975, 1020, '툰드라 얼음 기둥 무리')]


def P(*a): print(*a, flush=True)


def region_path(fn, which):
    """which='전' → 출발점, '후' → 작업본에 있으면 작업본"""
    if which == '후' and (DST / fn).exists(): return DST / fn
    return BASE / fn


def scan(which, only=None):
    """리전마다 열 지도(12-13 colmaps + 지표 ±8칸 안 유체 fln)를 Editing\\12-15\\지도_<which>\\ 에 뜬다. '후'는 작업본에 있는 리전만."""
    out = ED / ('지도_' + which); out.mkdir(exist_ok=True)
    files = sorted(p.name for p in BASE.glob('r.*.mca'))
    for fn in files:
        _, rx, rz, _ = fn.split('.'); rx = int(rx); rz = int(rz)
        if not (0 <= rx <= 11 and 0 <= rz <= 11): continue
        if which == '후' and not (DST / fn).exists(): continue
        if only is not None and fn not in only: continue
        o = out / (fn[:-4] + '.npz')
        src = region_path(fn, which)
        if o.exists() and os.path.getmtime(o) > os.path.getmtime(src): continue
        t = time.time(); raw = src.read_bytes(); M = None; BM = np.full((128, 128), -1, np.int16); n = 0; err = 0
        for i in range(1024):
            try:
                pl = io.payload(raw, i)
                if pl is None: continue
                root = io.parse(pl)[1]; v = io.chunk_volume(root)
            except Exception:
                err += 1; continue
            n += 1; cx = io.gint(root, 'xPos'); cz = io.gint(root, 'zPos'); lx, lz = (cx & 31) * 16, (cz & 31) * 16; m = C.colmaps(v)
            T = C.tables(); fl = T['fluid'][v]; hg = m['hg'].astype(np.int64); fln = np.zeros((16, 16), bool)
            for dy in range(-8, 9): fln |= np.take_along_axis(fl, np.clip(hg + dy, 0, 383)[None], 0)[0]
            m['fln'] = fln
            if M is None: M = {k: np.zeros((512, 512), a.dtype) for k, a in m.items()}
            for k, a in m.items(): M[k][lz:lz + 16, lx:lx + 16] = a
            bio = io.chunk_biomes(root); h4 = m['hg'][1::4, 1::4].astype(int); b3 = bio.reshape(24, 4, 4, 4); zz, xx = np.mgrid[0:4, 0:4]; BM[lz // 4:lz // 4 + 4, lx // 4:lx // 4 + 4] = b3[h4 // 16, (h4 % 16) // 4, zz, xx]
        if M is None: M = {}
        np.savez_compressed(o, names=np.array(list(C.GN)), bionames=np.array(io.BIO.names), bio=BM, chunks=n, err=err, mtime=os.path.getmtime(src), **M)
        P(fn, which, '청크', n, '오류', err, '%.0f초' % (time.time() - t))
    P('지도 끝', which)


def mosaic(which, force=False):
    f = ED / f'전체지도_{which}.npz'
    if f.exists() and not force:
        d = np.load(f); return {k: d[k] for k in d.files}
    M = {}; names = []; nid = {}; bn = []; bid = {}; chunks = 0; err = 0
    def g(n, tab, lst):
        if n not in tab: tab[n] = len(lst); lst.append(n)
        return tab[n]
    BIO = np.full((W // 4, W // 4), -1, np.int16)
    for p0 in sorted((ED / '지도_전').glob('r.*.npz')):
        p = ED / '지도_후' / p0.name if (which == '후' and (ED / '지도_후' / p0.name).exists()) else p0
        _, rx, rz, _ = p.name.split('.'); rx = int(rx); rz = int(rz); d = np.load(p)
        chunks += int(d['chunks']); err += int(d['err'])
        if 'hg' not in d.files: continue
        re = np.array([g(str(n), nid, names) for n in d['names']], np.int16); rb = np.array([g(str(n), bid, bn) for n in d['bionames']] + [-1], np.int16)
        sl = (slice(rz * 512, rz * 512 + 512), slice(rx * 512, rx * 512 + 512))
        for k in d.files:
            if k in ('names', 'bionames', 'bio', 'chunks', 'err', 'mtime'): continue
            if k not in M: M[k] = np.zeros((W, W), d[k].dtype)
            M[k][sl] = re[d[k]] if k in ('top', 'ab', 'sf') else d[k]
        BIO[rz * 128:rz * 128 + 128, rx * 128:rx * 128 + 128] = rb[d['bio']]
    M['bio'] = BIO; M['names'] = np.array(names); M['bionames'] = np.array(bn); M['chunks'] = np.array(chunks); M['err'] = np.array(err)
    np.savez_compressed(f, **M)
    return M


def find(M, tag, do_c=True, cache=True):
    """12-13 과 같은 기준으로 A·B·C·E 를 찾는다. 반환 dict(배열·목록)."""
    H, Hs, fluidcol, valid, excl, I = F.prep(M); nm = M['names']
    big = np.int16(400); Hc = np.where(valid, Hs, big)
    clo = ndi.grey_closing(Hc, size=(3, 3)); RA = (clo - Hc).astype(np.int16); RA[~valid] = 0
    Ho = np.where(valid, H, np.int16(-100)); opn = ndi.grey_opening(Ho, size=(3, 3)); RB = (Ho - opn).astype(np.int16); RB[~valid] = 0; RB[fluidcol & (M['hf'].astype(np.int16) - 64 >= H)] = 0
    roughA = (ndi.maximum_filter(clo, 5) - ndi.minimum_filter(clo, 5)).astype(np.int16)
    roughB = (ndi.maximum_filter(opn, 5) - ndi.minimum_filter(opn, 5)).astype(np.int16)
    rowsA = []
    for x, z, ar, dp in F.small_feats(RA, 4, M, H, excl, 'A'):
        ex = bool(excl[z, x]); tr = bool(M['tree'][max(0, z - 1):z + 2, max(0, x - 1):x + 2].any()); cv = int(M['cav'][z, x]); fl = bool(fluidcol[z, x])
        flag = '건물·인공' if ex else ('유체' if fl else ('동굴 입구?' if cv >= 4 or dp >= 6 else ('나무 밑' if tr else '')))
        ctx = '평탄 속' if roughA[z, x] <= 1 else ('완만' if roughA[z, x] <= 3 else '거친 비탈')
        rowsA.append((x, z, ar, dp, flag, ctx, F.zone_of(x, z)))
    rowsB = []
    for x, z, ar, dp in F.small_feats(RB, 4, M, H, excl, 'B'):
        ex = bool(excl[z, x]); gp = int(M['gap'][z, x]); tr = bool(M['tree'][z, x])
        flag = '건물·인공' if ex else ('뜬 블록' if gp > 0 else ('나무 열' if tr else ''))
        ctx = '평탄 속' if roughB[z, x] <= 1 else ('완만' if roughB[z, x] <= 3 else '거친 비탈')
        rowsB.append((x, z, ar, dp, flag, ctx, F.zone_of(x, z)))
    out = dict(H=H, Hs=Hs, fluidcol=fluidcol, valid=valid, excl=excl, clo=clo, opn=opn, RA=RA, RB=RB, rowsA=rowsA, rowsB=rowsB, roughA=roughA, roughB=roughB)
    if do_c:
        t0 = time.time(); dfile = ED / f'채움깊이_{tag}.npz'
        if dfile.exists() and cache: dep = np.load(dfile)['dep'].astype(np.int16)
        else:
            Hx = np.where(valid, Hs, np.int16(-200)); S = ~valid; fill = Hx.copy(); st = np.ones((3, 3), bool)
            lo, hi = int(Hx[valid].min()), int(Hx[valid].max())
            for L in range(lo, hi + 1):
                cand = (~S) & (Hx <= L)
                if not cand.any(): continue
                lab, n = ndi.label(cand, st); adj = ndi.binary_dilation(S, st) & cand; lut = np.zeros(n + 1, bool); lut[np.unique(lab[adj])] = True; lut[0] = False; new = lut[lab]
                fill[new] = np.maximum(Hx[new], L); S |= new
            dep = (fill - Hx).astype(np.int16); dep[~valid] = 0; np.savez_compressed(dfile, dep=np.clip(dep, 0, 127).astype(np.int8))
            P('   닫힌 오목 계산 %.0f초' % (time.time() - t0))
        Hf = Hs.astype(np.float32)
        m = dep > 0; lab, n = ndi.label(m, np.ones((3, 3))); idx = np.arange(1, n + 1); area = ndi.sum(m, lab, idx).astype(int); mxd = ndi.maximum(dep, lab, idx).astype(int)
        sel = np.nonzero((area >= 20) & (area <= 5000) & (mxd >= 2))[0] + 1; sl = ndi.find_objects(lab); lapl = np.abs(Hf - ndi.uniform_filter(Hf, 3)); rows = []
        for lb in sel:
            s = sl[lb - 1]; z0, z1, x0, x1 = max(0, s[0].start - 12), s[0].stop + 12, max(0, s[1].start - 12), s[1].stop + 12; mm = lab[z0:z1, x0:x1] == lb; a = int(mm.sum())
            if excl[z0:z1, x0:x1][mm].mean() > 0.2 or fluidcol[z0:z1, x0:x1][mm].mean() > 0.05: continue
            zz, xx = np.nonzero(mm); cz, cx = zz.mean(), xx.mean(); rmax = np.hypot(zz - cz, xx - cx).max() + 0.5; rnd = a / (np.pi * rmax ** 2)
            per = (mm[1:] != mm[:-1]).sum() + (mm[:, 1:] != mm[:, :-1]).sum(); circ = min(1.0, 4 * np.pi * a / (per * 0.82) ** 2)
            hh = Hf[z0:z1, x0:x1]; d = dep[z0:z1, x0:x1][mm]
            ring = ndi.binary_dilation(mm, iterations=10) & ~ndi.binary_dilation(mm, iterations=2); lin = lapl[z0:z1, x0:x1][mm].mean(); lout = lapl[z0:z1, x0:x1][ring].mean() if ring.any() else 0
            tops = M['top'][z0:z1, x0:x1][mm]; u, c = np.unique(tops, return_counts=True); share = c.max() / a
            rr = np.hypot(zz - cz, xx - cx); corr = float(np.corrcoef(rr, d)[0, 1]) if a > 5 and d.std() > 0 else 0
            smooth = float(np.clip(1 - lin / (lout + 0.08), 0, 1))
            score = 30 * rnd + 15 * circ + 20 * share + 15 * smooth + 10 * np.clip(-corr, 0, 1) + 10 * np.clip(d.max() / 6, 0, 1)
            k = int(np.argmax(d)); x = x0 + int(xx[k]); z = z0 + int(zz[k])
            rows.append((x, z, a, int(d.max()), round(float(score), 1), int(lb), str(nm[u[np.argmax(c)]]), F.zone_of(x, z)))
        rows.sort(key=lambda r: -r[4])
        out.update(dep=dep, clab=lab, rowsC=rows)
    # E
    def clusters(mask, it=2):
        mask = mask & valid & ~excl; lab, n = ndi.label(ndi.binary_dilation(mask, iterations=it)); idx = np.arange(1, n + 1)
        if n == 0: return []
        cnt = ndi.sum(mask, lab, idx).astype(int); pos = ndi.maximum_position(mask.astype(np.int8), lab, idx)
        return [(int(x), int(z), int(c), F.zone_of(x, z)) for c, (z, x) in zip(cnt, pos)]
    out['E1'] = clusters(M['fall'] > 0); out['E4'] = clusters(M['cov'] > 0)
    g = (M['gap'] > 0) & valid & ~excl; lab, n = ndi.label(g, np.ones((3, 3))); idx = np.arange(1, n + 1); area = ndi.sum(g, lab, idx).astype(int); sl = ndi.find_objects(lab); rows = []; e6mask = np.zeros(g.shape, bool)
    for lb in np.nonzero(area <= 60)[0] + 1:
        s = sl[lb - 1]; z0, z1, x0, x1 = max(0, s[0].start - 1), s[0].stop + 1, max(0, s[1].start - 1), s[1].stop + 1; mm = lab[z0:z1, x0:x1] == lb; ring = ndi.binary_dilation(mm, np.ones((3, 3))) & ~mm
        hin = H[z0:z1, x0:x1][mm]; hout = H[z0:z1, x0:x1][ring]
        if not ring.any() or hout.max() >= hin.min(): continue
        zz, xx = np.nonzero(mm); x = x0 + int(xx[0]); z = z0 + int(zz[0]); rows.append((x, z, int(mm.sum()), F.zone_of(x, z))); e6mask[z0:z1, x0:x1] |= mm
    out['E6'] = rows; out['E6mask'] = e6mask
    gz, gx = np.gradient(ndi.uniform_filter(Hs.astype(np.float32), 9)); s9 = np.hypot(gz, gx)
    e7 = (M['gap'] > 0) & (s9 < 0.4) & ~M['tree']
    out['E7'] = clusters(e7, it=1); out['E7mask'] = e7 & valid & ~excl
    return out
