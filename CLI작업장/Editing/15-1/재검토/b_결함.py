"""새로 생긴 결함: 각 항목의 바뀐 칸 둘레(64칸 타일 + 여백 12)를 첫 백업(전)과 정본(후)으로 읽어 비교.
D_float 26방 뜬 덩어리 / D_fall 낙하블록 밑 약함 / D_leak 물 샘 / D_step 3칸↑ 새 턱 / D_line 곧은 16칸↑ 줄 / D_grass 위가 막힌 잔디"""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
from scipy import ndimage as ndi
import scan151 as S
M = 12; TS = 64
only = sys.argv[1] if len(sys.argv) > 1 else None
S26 = np.ones((3, 3, 3), bool)

def leak_mask(V, T):
    air = T['air'][V]; fl = T['fluid'][V]; lv = T['lvl'][V]; lava = T['lava'][V]
    below_air = np.zeros_like(air); below_air[1:] = air[:-1]
    below_solid = np.zeros_like(air); below_solid[1:] = ~(air[:-1] | fl[:-1])
    side = np.zeros_like(air)
    side[:, 1:] |= air[:, :-1]; side[:, :-1] |= air[:, 1:]; side[:, :, 1:] |= air[:, :, :-1]; side[:, :, :-1] |= air[:, :, 1:]
    spread = ((lv == 0) | ((lv >= 1) & (lv <= 6) & ~lava) | (lava & (lv >= 1) & (lv <= 4)) | ((lv >= 8) & below_solid))
    return fl & (below_air | (side & spread))

def floating(V, T):
    nonair = ~T['air'][V]
    lab, n = ndi.label(nonair, S26)
    ok = np.zeros(n+1, bool)
    for s in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): ok[np.unique(s)] = True
    ok[0] = True
    return lab, ok

def hmap(V, T):
    g = T['ground'][V]
    return np.where(g.any(0), 383-np.argmax(g[::-1], 0), 0).astype(np.int32)

def runs(b, minlen):
    """b: 2차원 bool, 축 1 방향(행 안에서) 연속 참 구간 ≥minlen → [(행, 시작, 길이)]"""
    out = []
    for r in range(b.shape[0]):
        row = b[r]; c = 0
        for i in range(len(row)+1):
            if i < len(row) and row[i]: c += 1
            else:
                if c >= minlen: out.append((r, i-c, c))
                c = 0
    return out

R = {}
for it, _ in ORDER:
    if only and it != only: continue
    cells = cells_of(it)
    tiles = collections.defaultdict(list)
    for c in cells: tiles[(c['x']//TS, c['z']//TS)].append(c)
    found = collections.defaultdict(dict)
    for (tx, tz), cl in sorted(tiles.items()):
        xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]
        x0, x1, z0, z1 = min(xs)-M, max(xs)+M, min(zs)-M, max(zs)+M
        A, (X0, Z0) = read_box(x0, z0, x1, z1, 'before'); B, _ = read_box(x0, z0, x1, z1, 'after')
        T = S.tables(); keys = io.REG.keys
        ch = np.zeros(A.shape, bool)
        for c in cells:
            xx, zz = c['x']-X0, c['z']-Z0
            if 0 <= xx < A.shape[2] and 0 <= zz < A.shape[1]: ch[c['y']+64, zz, xx] = True
        near = ndi.binary_dilation(ch, S26, iterations=3)
        own = np.zeros(A.shape[1:], bool)       # 이 타일 핵심(중복 방지)
        own[max(0, tx*TS-Z0*0-X0) if False else 0:, :] = True
        zz_, xx_ = np.meshgrid(np.arange(A.shape[1])+Z0, np.arange(A.shape[2])+X0, indexing='ij')
        own = (xx_//TS == tx) & (zz_//TS == tz)
        nearc = near & own[None]
        def P(y, z, x): return (int(x+X0), int(y-64), int(z+Z0))
        # 뜬 덩어리
        la, oka = floating(A, T); lb, okb = floating(B, T)
        fa = ~oka[la]; fb = ~okb[lb]
        ids = np.unique(lb[nearc & fb])
        for i in ids:
            m = lb == i; tot = int(m.sum()); was = int((m & fa).sum())
            if was*2 >= tot: continue
            y, z, x = [a[0] for a in np.nonzero(m)]
            u, k = np.unique(B[m], return_counts=True)
            found['D_float'][P(y, z, x)] = dict(n=tot, 전에도뜸=was, 블록={keys[a]: int(b) for a, b in zip(u, k)})
        del la, lb, fa, fb
        # 낙하 블록
        for V, nm_ in ((A, 'a'), (B, 'b')):
            weak = T['air'][V] | T['fluid'][V] | T['plant'][V]
            h = np.zeros(V.shape, bool); h[1:] = T['fall'][V][1:] & weak[:-1]
            if nm_ == 'a': ha = h
            else: hb = h
        for y, z, x in zip(*np.nonzero(hb & ~ha & nearc)): found['D_fall'][P(y, z, x)] = keys[B[y, z, x]]
        # 물 샘
        la_ = leak_mask(A, T); lb_ = leak_mask(B, T)
        for y, z, x in zip(*np.nonzero(lb_ & ~la_ & nearc)): found['D_leak'][P(y, z, x)] = keys[B[y, z, x]]
        # 위가 막힌 잔디
        for V, nm_ in ((A, 'a'), (B, 'b')):
            gr = np.array([n == 'grass_block' for n in io.REG.names])[V]
            sol = T['ground'][V] & ~T['snow'][V]
            m = np.zeros(V.shape, bool); m[:-1] = gr[:-1] & sol[1:]
            if nm_ == 'a': ga = m
            else: gb = m
        for y, z, x in zip(*np.nonzero(gb & ~ga & nearc)): found['D_grass'][P(y, z, x)] = keys[B[y+1, z, x]]
        # 높이 턱·직선
        ha2, hb2 = hmap(A, T), hmap(B, T)
        chc = ch.any(0); chn = ndi.binary_dilation(chc, iterations=1) & own
        for ax in (0, 1):
            da = np.diff(ha2, axis=ax); db = np.diff(hb2, axis=ax)
            if ax == 0: pair = chn[:-1] | chn[1:]
            else: pair = chn[:, :-1] | chn[:, 1:]
            nw = pair & (np.abs(db) >= 3) & (np.abs(da) < 3)
            for z, x in zip(*np.nonzero(nw)):
                found['D_step'][(int(x+X0), int(hb2[z, x]-64), int(z+Z0), 'z' if ax == 0 else 'x')] = int(db[z, x])
            # 곧은 줄: 같은 방향 턱(≥1)이 줄을 따라 16칸↑ 이어짐. ax=0(z 방향 턱) → x 따라 줄
            for sgn in (1, -1):
                eb = pair & (np.sign(db) == sgn) & (db != 0); ea = (np.sign(da) == sgn) & (da != 0)
                M2 = eb if ax == 0 else eb.T; Ma = ea if ax == 0 else ea.T
                for r, s0, L_ in runs(M2, 16):
                    if Ma[r, s0:s0+L_].mean() > 0.6: continue
                    if ax == 0: key = (int(s0+X0), int(hb2[r, s0]-64), int(r+Z0), f'x방향 {L_}칸 (z{r+Z0}|{r+Z0+1} 턱 {sgn:+d})')
                    else: key = (int(r+X0), int(hb2[s0, r]-64), int(s0+Z0), f'z방향 {L_}칸 (x{r+X0}|{r+X0+1} 턱 {sgn:+d})')
                    found['D_line'][key] = L_
        # 지표 재질 바뀐 칸 가장자리 직선
        ta = np.take_along_axis(A, ha2[None], 0)[0]; tb = np.take_along_axis(B, hb2[None], 0)[0]
        mat = (ta != tb) & own
        for ax in (0, 1):
            e = np.diff(mat.astype(np.int8), axis=ax) != 0
            E2 = e if ax == 0 else e.T
            for r, s0, L_ in runs(E2, 16):
                if ax == 0: key = (int(s0+X0), 0, int(r+Z0), f'재질경계 x방향 {L_}칸 z{r+Z0}|{r+Z0+1}')
                else: key = (int(r+X0), 0, int(s0+Z0), f'재질경계 z방향 {L_}칸 x{r+X0}|{r+X0+1}')
                found['D_matline'][key] = L_
        print(it, (tx, tz), {k: len(v) for k, v in found.items()}, flush=True)
    R[it] = {k: [[list(kk), v] for kk, v in d.items()] for k, d in found.items()}
    print('==', it, {k: len(v) for k, v in found.items()}, flush=True)
json.dump(R, open(ED/f'재검토/b_결함{"_"+only if only else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
