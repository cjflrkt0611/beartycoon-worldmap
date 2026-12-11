"""13번 전/후: 길정리 리전 15개는 백업(전)으로 바꿔 같은 셈. 두 기준(잔디만 / 잔디+숲흙)."""
import sys, json, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from common import *
import g3_scanlib as S, g3_scanlib_b as SB
def count(TOP, SNOW, WAT):
    N = np.array(io.REG.names); TN = N[TOP]; dp = TN == 'dirt_path'
    g1 = ((TN == 'grass_block') & ~SNOW) | np.isin(TN, ('podzol', 'mycelium'))
    g2 = g1 | np.isin(TN, ('coarse_dirt', 'rooted_dirt', 'dirt', 'moss_block'))
    natural = ~dp & ~WAT & np.isin(TN, ('grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite',
                                         'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'sand', 'red_sand', 'sandstone', 'snow_block', 'powder_snow', 'mud', 'clay', 'packed_mud',
                                         'basalt', 'smooth_basalt', 'blackstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'white_terracotta', 'brown_terracotta', 'yellow_terracotta', 'light_gray_terracotta', 'magma_block', 'sulfur'))
    k = np.ones((11, 11)); yy, xx = np.mgrid[-5:6, -5:6]; k[(yy**2+xx**2) > 25] = 0
    cn = nd.convolve(natural.astype(float), k, mode='constant')
    out = {}
    for nm_, g in (('잔디만', g1), ('잔디+숲흙', g2)):
        r = np.where(cn > 0, nd.convolve(g.astype(float), k, mode='constant')/np.maximum(cn, 1), 1.0)
        out[nm_] = dp & (r < 0.5)
    snowp = dp & SNOW
    sandp = dp & np.isin(N[TOP], ('sand',))
    return dp, out, snowp
if __name__ == '__main__':
    fns = sorted(p.name for p in L.AR.glob('r.*.mca')); fns = [f for f in fns if all(0 <= int(v) < 12 for v in f.split('.')[1:3])]
    gj = json.load(open(WS/'QA/16-0/16-0_길정리_write.json', encoding='utf8'))['리전']
    sh = (12*512, 12*512)
    A = {s: dict(TOP=np.zeros(sh, np.int32), SNOW=np.zeros(sh, bool), WAT=np.zeros(sh, bool)) for s in ('now', 'pre')}
    with Pool(10) as P:
        for s, fn_list, f in (('now', fns, S.region_top), ('pre', gj, SB.region_top_pre)):
            for fn, rx, rz, T, Sn, W, Hh, keys in P.imap_unordered(f, fn_list):
                remap = np.array([norm(k) for k in keys], np.int32)
                A[s]['TOP'][rz*512:rz*512+512, rx*512:rx*512+512] = remap[T]; A[s]['SNOW'][rz*512:rz*512+512, rx*512:rx*512+512] = Sn; A[s]['WAT'][rz*512:rz*512+512, rx*512:rx*512+512] = W
    # pre: 길정리 리전 밖은 지금과 같음
    regm = np.zeros(sh, bool)
    for fn in gj:
        rx, rz = map(int, fn.split('.')[1:3]); regm[rz*512:rz*512+512, rx*512:rx*512+512] = True
    for k in ('TOP', 'SNOW', 'WAT'): A['pre'][k] = np.where(regm, A['pre'][k], A['now'][k])
    BOXES = [('엘프 고리 안', 650, 2510, 1365, 3225), ('사막 외벽 안', 4030, 2635, 5800, 4155), ('바람 고원군', 4250, 1330, 5830, 2540),
             ('화산', 256, 227, 1940, 2010), ('바다 섬', 2700, 4050, 4200, 5450), ('로비 상자', 2600, 2650, 3850, 3700)]
    outside = np.ones(sh, bool)
    for nm_, a, b, c, d in BOXES: outside[b:d+1, a:c+1] = False
    res = {}
    for s in ('pre', 'now'):
        dp, bad, snowp = count(A[s]['TOP'], A[s]['SNOW'], A[s]['WAT'])
        N = np.array(io.REG.names)
        res[s] = dict(밖_흙길=int((dp & outside).sum()), 밖_눈위흙길=int((snowp & outside).sum()),
                      **{f'밖_잔디아닌곳위_{k}': int((v & outside).sum()) for k, v in bad.items()},
                      밖_길정리리전_잔디아닌곳위_숲흙포함=int((bad['잔디+숲흙'] & outside & regm).sum()))
        if s == 'now':
            lab, n = nd.label(bad['잔디+숲흙'] & outside, np.ones((3, 3))); rows = []
            for i, sl in enumerate(nd.find_objects(lab), 1):
                m = lab[sl] == i; zz, xx = np.nonzero(m); rows.append((int(m.sum()), int(xx.mean()+sl[1].start), int(zz.mean()+sl[0].start)))
            rows.sort(reverse=True); res['now_무리_잔디+숲흙'] = rows[:30]; res['now_무리수'] = n
    print(json.dumps(res, ensure_ascii=False, indent=1))
    json.dump(res, open(HERE/'g3b_흙길전후.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
