"""07-0A 배치 공용(읽기만): 세이브 옮길 칸 집합 만들기, 회전·이동, 지형 맞춤 수치."""
import numpy as np
from pathlib import Path
from scipy import ndimage as ndi
from b70_save import cat, short
WS = Path(__file__).resolve().parents[1]

def rot_xz(dx, dz, k):
    """위에서 볼 때 시계 방향 k*90도. 북(0,-1) → k=1 → 동(1,0)."""
    k %= 4
    if k == 0: return dx, dz
    if k == 1: return -dz, dx
    if k == 2: return -dx, -dz
    return dz, -dx

def load_vol(name, tag):
    d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz')
    return d['vol'], list(d['keys']), int(d['X0']), int(d['Y0']), int(d['Z0'])

def set_magic(part='A'):
    """마술학원 옮길 칸: 본관+바위(A). 반환 dict(vol 부분, 마스크, 원점, 기준 높이 등)."""
    vol, keys, X0, Y0, Z0 = load_vol('마술학원', '본체')
    lab = np.load(WS/'Editing/07-0A_마술학원_lab.npz')['lab']
    cats = np.array([cat(k) for k in keys], np.int8); C = cats[vol]
    YCUT = 80
    boxes = {'A': (596, 752, 1088, 1292), 'B': (434, 595, 1228, 1290), 'C': (630, 760, 920, 1062)}
    a, b, e, f = boxes[part]
    sl = (slice(None), slice(e-Z0, f-Z0+1), slice(a-X0, b-X0+1))
    v = vol[sl]; c = C[sl]; lb = lab[sl]; ys = np.arange(v.shape[0])[:, None, None]+Y0
    artm = (lb == 1)
    if part == 'A':
        fp_art = ndi.binary_dilation(artm.any(0), iterations=4)
        solid_nat = (c == 1)
        # 평지(Y80) 위로 이어진 자연 기둥 꼭대기
        p0 = YCUT-Y0; N = solid_nat[p0:]; brk = ~N; brk[-1] = True
        ctop = np.argmax(brk, 0)+YCUT-1; ctop = np.where(N[0], ctop, YCUT-1)
        # 바위 받침: 건물 둘레 4칸 + 확실히 솟은 바위(윗면 Y105↑, 평지보다 25칸↑). 그 밖 평지는 옮기지 않고 맵 지형으로 잇는다.
        fp = fp_art | (ctop >= 105)
        fp = ndi.binary_opening(fp, iterations=2) | fp_art
        lab2, n = ndi.label(fp); s = np.bincount(lab2.ravel()); s[0] = 0; fp = lab2 == np.argmax(s); fp = ndi.binary_fill_holes(fp)
        m = (c != 0) & (ys >= YCUT) & fp[None]
        base = np.full(fp.shape, YCUT, np.int32)
    elif part == 'B':
        # 수도교: 땅 위 인공 칸만(묻힌 돌층 Y63–79 제외). 기둥은 땅까지.
        g = np.load(WS/'Editing/07-0A_마술학원_열.npz'); gx0, gz0 = int(g['X0']), int(g['Z0'])
        gt = g['gtop'][e-gz0:f-gz0+1, a-gx0:b-gx0+1]
        # 수도교 기둥·상판에 돌(자연 재질)도 쓰여서 gtop이 상판 높이가 된다 → 넓은 창(31칸) 하위 20% 높이를 땅으로 본다
        plain = ndi.percentile_filter(gt, 20, size=31)
        cols = ndi.binary_dilation((artm & (ys >= 80)).any(0), iterations=2)
        m = (c != 0) & (ys > plain[None]) & cols[None]; fp = m.any(0); base = plain+1; ctop = plain
    else:
        g = np.load(WS/'Editing/07-0A_마술학원_열.npz'); gx0, gz0 = int(g['X0']), int(g['Z0'])
        gt = g['gtop'][e-gz0:f-gz0+1, a-gx0:b-gx0+1]
        m = (artm | (c == 3)) & (ys > gt[None]) & ndi.binary_dilation(artm.any(0), iterations=2)[None]; fp = m.any(0); base = gt+1; ctop = gt
    return dict(name='마술학원'+part, vol=v, keys=keys, mask=m, fp=fp, X0=a, Z0=e, Y0=Y0, base=base, ctop=ctop)

def set_wind(floating=False):
    vol, keys, X0, Y0, Z0 = load_vol('바람', '전체')
    lab = np.load(WS/'Editing/07-0A_바람_lab.npz')['lab']; P = np.load(WS/'Editing/07-0A_바람_부분.npz')
    rtop, abot = P['rtop'], P['abot']
    cats = np.array([cat(k) for k in keys], np.int8)
    ys = np.arange(vol.shape[0])[:, None, None]+Y0
    main = lab == 1
    if floating:
        m = (cats[vol] != 0) & (lab > 0)
        base = np.where(m.any(0), np.argmax(m, 0)+Y0, 999)
    else:
        # 밑면 바위 버림: 바위 윗면-3 아래는 옮기지 않음(고원 지형이 받침). 바위 없는 열(구름다리)은 그대로.
        keep = np.where(rtop > -999, rtop-3, -999)
        m = (cats[vol] != 0) & main & (ys >= keep[None])
        base = np.where(rtop > -999, rtop-3, np.where(m.any(0), np.argmax(m, 0)+Y0, 999))
    fp = m.any(0)
    ctop = np.where(rtop > -999, rtop, base-1)
    return dict(name='바람'+('뜬섬' if floating else ''), vol=vol, keys=keys, mask=m, fp=fp, X0=X0, Z0=Z0, Y0=Y0, base=base, rtop=rtop, ctop=ctop)

def place_cols(S, k, cx_s, cz_s, cx_m, cz_m):
    """발자국 열을 맵 좌표로. 반환 (mx, mz, sx_idx, sz_idx)"""
    zz, xx = np.nonzero(S['fp'])
    dx = xx+S['X0']-cx_s; dz = zz+S['Z0']-cz_s
    rx, rz = rot_xz(dx, dz, k)
    return rx+cx_m, rz+cz_m, xx, zz

def evaluate(S, M, k, cx_s, cz_s, cx_m, cz_m, dy, solid_top=None):
    """지형 맞춤: 열마다 세이브 밑면(base)+dy-1 높이에 맵 지면이 있어야 한다.
    fill = 밑면 아래 빈 칸(물 포함), cut = 세이브가 비어 있는데 맵 지면이 올라온 칸(대략)."""
    mx, mz, sx, sz = place_cols(S, k, cx_s, cz_s, cx_m, cz_m)
    X0, Z0 = M['X0'], M['Z0']; ix = mx-X0; iz = mz-Z0
    H, W = M['ground'].shape
    ok = (ix >= 0) & (ix < W) & (iz >= 0) & (iz < H)
    if not ok.all(): return None
    g = M['ground'][iz, ix].astype(np.int32); fl = M['fluid'][iz, ix].astype(np.int32)
    b = S['base'][sz, sx].astype(np.int32)+dy
    gap = np.maximum(0, b-1-g)
    st = (S['ctop'][sz, sx]+dy) if 'ctop' in S else b-1
    cut = np.maximum(0, g-np.maximum(b-1, st))
    wet = fl > g
    art = M['artc'][iz, ix] > 0
    logs = M['logc'][iz, ix] > 0
    return dict(fill=int(gap.sum()), cut=int(cut.sum()), fill_cols=int((gap > 0).sum()), cut_cols=int((cut > 0).sum()),
                gap_max=int(gap.max()), cut_max=int(cut.max()), water_cols=int(wet.sum()), art_cols=int(art.sum()), tree_cols=int(logs.sum()),
                cols=int(len(mx)), bbox=[int(mx.min()), int(mx.max()), int(mz.min()), int(mz.max())], mx=mx, mz=mz, gap_a=gap, cut_a=cut, g=g, b=b)

def count_trees(M, mx, mz, pad=0):
    """발자국(+pad) 안 나무 수(줄기·잎 열 덩어리 수로 근사)"""
    H, W = M['ground'].shape; m = np.zeros((H, W), bool); m[mz-M['Z0'], mx-M['X0']] = True
    if pad: m = ndi.binary_dilation(m, iterations=pad)
    lg = (M['logc'] > 0) & m
    lab, n = ndi.label(lg); return int(n)

def ring_stats(M, mx, mz, base_y, width=24):
    H, W = M['ground'].shape; m = np.zeros((H, W), bool); m[mz-M['Z0'], mx-M['X0']] = True
    ring = ndi.binary_dilation(m, iterations=width) & ~m
    g = M['ground'][ring].astype(np.int32); wet = (M['fluid'] > M['ground'])[ring]
    d = g-base_y
    return dict(ring_cols=int(ring.sum()), ring_wet=int(wet.sum()), ring_low_gt8=int((d < -8).sum()), ring_high_gt8=int((d > 8).sum()),
                ring_dmed=float(np.median(d)))
