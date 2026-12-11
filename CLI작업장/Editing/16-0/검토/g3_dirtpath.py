"""13번: 맵 전체 흙길 윗면 중 둘레(반지름 5) 자연 윗면에서 잔디·숲흙이 50% 미만인 칸 = 잔디 아닌 땅 위 흙길. 구역별로 셈(지금/길정리 전은 길정리 리전만)."""
import sys, json, collections, time
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from common import *
import g3_scanlib as S
if __name__ == '__main__':
    t0 = time.time()
    fns = sorted(p.name for p in L.AR.glob('r.*.mca'))
    fns = [f for f in fns if all(0 <= int(v) < 12 for v in f.split('.')[1:3])]
    RX = max(int(f.split('.')[1]) for f in fns)+1; RZ = max(int(f.split('.')[2]) for f in fns)+1
    TOP = np.zeros((RZ*512, RX*512), np.int32); SNOW = np.zeros(TOP.shape, bool); WAT = np.zeros(TOP.shape, bool); H = np.full(TOP.shape, -999, np.int16)
    with Pool(10) as P:
        for fn, rx, rz, T, Sn, W, Hh, keys in P.imap_unordered(S.region_top, fns):
            remap = np.array([norm(k) for k in keys], np.int32)
            TOP[rz*512:rz*512+512, rx*512:rx*512+512] = remap[T]; SNOW[rz*512:rz*512+512, rx*512:rx*512+512] = Sn
            WAT[rz*512:rz*512+512, rx*512:rx*512+512] = W; H[rz*512:rz*512+512, rx*512:rx*512+512] = Hh
    print('판독', len(fns), '리전', round(time.time()-t0), '초', flush=True)
    N = np.array(io.REG.names)
    TN = N[TOP]
    dp = TN == 'dirt_path'
    grass = ((TN == 'grass_block') & ~SNOW) | np.isin(TN, ('podzol', 'mycelium'))
    natural = ~dp & ~WAT & np.isin(TN, ('grass_block', 'podzol', 'mycelium', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'calcite',
                                         'deepslate', 'cobblestone', 'mossy_cobblestone', 'gravel', 'sand', 'red_sand', 'sandstone', 'snow_block', 'powder_snow', 'mud', 'clay', 'packed_mud',
                                         'basalt', 'smooth_basalt', 'blackstone', 'terracotta', 'red_terracotta', 'orange_terracotta', 'white_terracotta', 'brown_terracotta', 'yellow_terracotta', 'light_gray_terracotta', 'magma_block', 'sulfur'))
    k = np.ones((11, 11)); yy, xx = np.mgrid[-5:6, -5:6]; k[(yy**2+xx**2) > 25] = 0
    cg = nd.convolve(grass.astype(float), k, mode='constant'); cn = nd.convolve(natural.astype(float), k, mode='constant')
    ratio = np.where(cn > 0, cg/np.maximum(cn, 1), 1.0)
    bad = dp & (ratio < 0.5)
    BOXES = [('엘프 고리 안', 650, 2510, 1365, 3225), ('사막 외벽 안', 4030, 2635, 5800, 4155), ('바람 고원군', 4250, 1330, 5830, 2540),
             ('화산', 256, 227, 1940, 2010), ('바다 섬', 2700, 4050, 4200, 5450), ('로비 상자', 2600, 2650, 3850, 3700)]
    zone = np.full(TOP.shape, '밖', dtype=object)
    for nm_, a, b, c, d in BOXES: zone[b:d+1, a:c+1] = nm_
    res = {}
    for z_ in ['밖']+[b[0] for b in BOXES]:
        m = zone == z_
        res[z_] = dict(흙길=int((dp & m).sum()), 잔디아닌곳위=int((bad & m).sum()))
    print(res)
    # 밖의 잔디 아닌 곳 흙길: 무리와 둘레 주재질
    lab, n = nd.label(bad & (zone == '밖'), np.ones((3, 3)))
    rows = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = lab[sl] == i; zz, xx = np.nonzero(m)
        z0, x0 = sl[0].start, sl[1].start
        win = TN[max(0, z0-5):sl[0].stop+5, max(0, x0-5):sl[1].stop+5]; nat = natural[max(0, z0-5):sl[0].stop+5, max(0, x0-5):sl[1].stop+5]
        main = collections.Counter(win[nat].tolist()).most_common(3)
        rows.append(dict(칸=int(m.sum()), x=int(xx.mean()+x0), z=int(zz.mean()+z0), y=int(H[sl][m].max()), 둘레=main, 눈=bool(SNOW[sl][m].any())))
    rows.sort(key=lambda r: -r['칸'])
    print('밖 잔디 아닌 곳 흙길 무리', n, '칸', sum(r['칸'] for r in rows))
    for r in rows[:25]: print('  ', r)
    # 밑 재질로 나눔
    cls = collections.Counter()
    for r in rows:
        top = r['둘레'][0][0] if r['둘레'] else '?'
        cls[top] += r['칸']
    print('둘레 주재질별 칸', cls.most_common())
    # 길정리 리전(15개) 안만: 전/후 비교는 g3b 에서
    json.dump(dict(구역=res, 밖무리=rows), open(HERE/'g3_흙길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    np.savez_compressed(HERE/'g3_흙길.npz', bad=bad, dp=dp, ratio=ratio.astype(np.float16))
