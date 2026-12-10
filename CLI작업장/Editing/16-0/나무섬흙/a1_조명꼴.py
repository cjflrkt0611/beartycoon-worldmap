"""16-0 나무섬흙 1: 도감 조명 나무(t289–t298)의 조명 꼴 판독(읽기만).
python -I -X utf8 a1_조명꼴.py"""
import numpy as np, json, collections
from scipy import ndimage as nd
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); T = ROOT/'review/claude/나무분류/나무'
OUT = Path(__file__).parent
res = {}
for t in [f't{i}' for i in range(289, 299)]:
    d = np.load(T/f'{t}.npz'); pal = [str(p).replace('minecraft:', '') for p in d['pal']]; v = d['v']
    nm = np.array([p.split('[')[0] for p in pal])
    N = nm[v]
    glass = np.char.endswith(N, 'stained_glass') | (N == 'glass')
    glow = N == 'glowstone'
    logm = np.char.endswith(N, '_log') | np.char.endswith(N, '_wood')
    leaf = np.char.endswith(N, '_leaves')
    solid_tree = logm | leaf
    ys, zs, xs = np.nonzero(logm | leaf)
    ybase = ys.min(); ytop = ys.max(); H = ytop-ybase+1
    # 줄기 축: 아래쪽 5칸 원목 평균
    ly, lz, lx = np.nonzero(logm)
    low = ly < ybase+5
    cz, cx = lz[low].mean(), lx[low].mean()
    lab, n = nd.label(glass | glow, structure=np.ones((3, 3, 3)))
    lights = []
    for i in range(1, n+1):
        m = lab == i; yy, zz, xx = np.nonzero(m)
        g = int((glow & m).sum()); gl = int((glass & m).sum())
        if g == 0 and gl < 3: continue
        bb = (int(yy.max()-yy.min()+1), int(zz.max()-zz.min()+1), int(xx.max()-xx.min()+1))
        # 붙는 것: 덩어리 6방 이웃 중 원목·잎
        dil = nd.binary_dilation(m, structure=nd.generate_binary_structure(3, 1)) & ~m
        sup = collections.Counter(N[dil & solid_tree].tolist())
        above = nd.binary_dilation(m, structure=np.array([[[0, 0, 0], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]]])) & ~m
        # 위쪽 칸(덩어리 바로 위)
        top_y = yy.max(); topcells = [(top_y+1, z, x) for (y, z, x) in zip(yy, zz, xx) if y == top_y]
        topn = collections.Counter(N[c] for c in topcells if c[0] < v.shape[0])
        under = [(yy.min()-1, z, x) for (y, z, x) in zip(yy, zz, xx) if y == yy.min()]
        undn = collections.Counter(N[c] for c in under)
        # 덩어리 6면 중 바깥(공기)으로 열린 비율
        air_n = int((dil & (N == 'air')).sum()); tot_n = int(dil.sum())
        cy = yy.mean()
        lights.append(dict(발광석=g, 유리=gl, 상자=bb, 높이비=round(float((cy-ybase)/H), 2), 줄기거리=round(float(np.hypot(zz.mean()-cz, xx.mean()-cx)), 1),
                           붙음=dict(sup), 위=dict(topn), 아래=dict(undn), 공기이웃비=round(air_n/max(tot_n, 1), 2),
                           유리색=sorted(set(N[m & glass].tolist()))))
    # 줄기 굵기: 바닥 줄기 단면 칸 수
    trunk_cs = int((logm[ybase+1]).sum())
    leafr = (ys.max()-ys.min()+1, zs.max()-zs.min()+1, xs.max()-xs.min()+1)
    res[t] = dict(높이=int(H), 상자=[int(a) for a in leafr], 줄기단면=trunk_cs, 조명=lights,
                  다른블록=dict(collections.Counter(N[(N != 'air') & ~solid_tree & ~glass & ~glow].tolist())))
    print(t, 'H', H, '줄기단면', trunk_cs, '조명', len(lights))
    for L_ in lights: print('   ', L_)
json.dump(res, open(OUT/'a1_조명꼴.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
