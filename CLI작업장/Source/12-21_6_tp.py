"""12-21 확인 자리(읽기만): 지역마다 바뀐 열 2곳(메운 곳 1·깎은 곳 1 우선), 작업본 리전에서 그 열을 직접 읽어
발밑 고체·머리 위 2칸 비었는지 판독한 자리만. → Editing\\12-21\\tp.json"""
import sys, importlib.util, pathlib, json
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
import numpy as np
C, F, io, P, ED, W = K.C, K.F, K.io, K.P, K.ED, K.W
M0 = K.mosaic('전'); M1 = K.mosaic('후')
H0 = M0['hg'].astype(int) - 64; H1 = M1['hg'].astype(int) - 64
fx = np.zeros((W, W), np.int16)
for pz in sorted(ED.glob('결정*.npz')): f = np.load(pz)['fix']; fx = np.where(f != 0, f, fx)
zmap, zn = K.zone_map(); rng = np.random.default_rng(7); out = {}
T = C.tables()
for z_i, name in enumerate(zn):
    res = []
    for sign, what in ((1, '메운 구멍'), (-1, '깎은 돌출')):
        m = (np.sign(fx) == sign) & (zmap == z_i) & (H0 != H1)
        zz, xx = np.nonzero(m)
        for k in rng.permutation(len(zz))[:60]:
            x, z = int(xx[k]), int(zz[k]); y = int(H1[z, x])
            V = C.load_box(K.DST if (K.DST / f'r.{x >> 9}.{z >> 9}.mca').exists() else K.BASE, x, x + 1, z, z + 1, y - 1, y + 4)[:, 0, 0]
            T = C.tables(); nmr = io.REG.names
            foot = nmr[V[1]]; a1, a2 = V[2], V[3]
            free = lambda b: T['air'][b] or (T['plant'][b] and not T['fluid'][b] and not T['tallp'][b])
            if T['ground'][V[1]] and free(a1) and free(a2):
                res.append(dict(무엇=what, tp=f'/tp @s {x} {y + 1} {z}', 발밑=foot + (' + ' + nmr[a1] if not T['air'][a1] else ''), 높이=f'{H0[z, x]}→{H1[z, x]}'))
                break
    if res: out[name] = res; P(name, res)
json.dump(out, open(ED / 'tp.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
