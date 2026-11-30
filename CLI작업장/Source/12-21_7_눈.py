"""12-21 눈 보정: 바뀐 열과 그 8방에서 새로 생긴 '눈밭 속 눈 없는 1칸'(8방 중 7칸↑ 눈)에 눈층을 얹는다.
사용: 12-21_7_눈.py plan | apply   → 결정_눈.npz (fix=9 표시, 높이 변화 없음)"""
import sys, importlib.util, pathlib, json, collections, time
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
from scipy import ndimage as ndi
C, F, io, P, ED, W, S8 = K.C, K.F, K.io, K.P, K.ED, K.W, K.S8
mode = sys.argv[1]
M0 = K.mosaic('전'); M1 = K.mosaic('후')
fx = np.zeros((W, W), bool)
for pz in sorted(ED.glob('결정*.npz')):
    fx |= np.load(pz)['fix'] != 0          # 앞 눈 보정 열도 넣어 둘레 번짐까지 봄
H0 = M0['hg']; H1 = M1['hg']; chg = fx | (H0 != H1); zone = ndi.binary_dilation(chg, S8)
nm0 = [str(n) for n in M0['names']]; nm1 = [str(n) for n in M1['names']]; i0 = {n: i for i, n in enumerate(nm0)}; i1 = {n: i for i, n in enumerate(nm1)}
def sm(M, idx): return np.isin(M['ab'], [idx['snow']]) | np.isin(M['top'], [idx[n] for n in ('snow_block', 'powder_snow') if n in idx])
s0 = sm(M0, i0); s1 = sm(M1, i1)
n0 = ndi.uniform_filter(s0.astype(np.float32), 3) * 9 - s0; n1 = ndi.uniform_filter(s1.astype(np.float32), 3) * 9 - s1
hole = (~s1 & (n1 >= 6.5)) & ~(~s0 & (n0 >= 6.5)) & zone
zz, xx = np.nonzero(hole)
for z, x in zip(zz, xx): P('눈 구멍', int(x), int(H1[z, x]) - 64, int(z), '지표', nm1[int(M1['top'][z, x])], '위', nm1[int(M1['ab'][z, x])], '바뀐 열' if chg[z, x] else '옆 열', '전 지표/위', nm0[int(M0['top'][z, x])], nm0[int(M0['ab'][z, x])])
if mode == 'plan': sys.exit()
SOIL = {'grass_block', 'podzol', 'mycelium'}; SNOWL = io.REG.get('snow', layers='1')
done = np.zeros((W, W), np.int8); tot = collections.Counter()
for rz, rx in sorted({(int(z) >> 9, int(x) >> 9) for z, x in zip(zz, xx)}):
    dst = K.DST / f'r.{rx}.{rz}.mca'; raw = dst.read_bytes(); patches = {}
    cells = [(int(z), int(x)) for z, x in zip(zz, xx) if (z >> 9, x >> 9) == (rz, rx)]
    for i in sorted({((z >> 4) & 31) * 32 + ((x >> 4) & 31) for z, x in cells}):
        name, root = io.parse(io.payload(raw, i)); Pv = io.chunk_volume(root); v = Pv.copy(); T = C.tables(); nmr = io.REG.names
        for z, x in cells:
            if ((z >> 4) & 31) * 32 + ((x >> 4) & 31) != i: continue
            col = v[:, z & 15, x & 15]; g = T['ground'][col]; hg = int(383 - np.argmax(g[::-1]))
            a1 = col[hg + 1]
            if not (T['air'][a1] or (T['plant'][a1] and not T['fluid'][a1] and not T['tallp'][a1])) or nmr[col[hg]] == 'ice' or T['art'][col].any() or T['tree'][col].any(): tot['못 얹음'] += 1; continue
            col[hg + 1] = SNOWL
            if nmr[col[hg]] in SOIL: col[hg] = io.REG.get(nmr[col[hg]], snowy='true')
            done[z, x] = 9; tot['눈층 얹음'] += 1
        ch = v != Pv
        if not ch.any(): continue
        for t in ('fluid_ticks', 'block_ticks', 'block_entities'):
            if t in root:
                et, arr = root[t][1]; keep = [e for e in arr if not ch[io.gint(e, 'y') + 64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]
                if len(keep) != len(arr): root[t] = (9, (et, keep))
        io.store_volume(root, v, Pv)
        airt = C.tables()['air']; na = ~airt[v]; t_ = 384 - np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for sec in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): sec.pop(kk, None)
        root['isLightOn'] = (1, b'\x00'); patches[i] = io.serialize(name, root)
    if patches: io.write_region(dst, raw, patches)
prev = np.load(ED / '결정_눈.npz')['fix'] if (ED / '결정_눈.npz').exists() else 0; np.savez_compressed(ED / '결정_눈.npz', fix=np.where(done != 0, done, prev).astype(np.int8))
P('눈 보정', dict(tot))
