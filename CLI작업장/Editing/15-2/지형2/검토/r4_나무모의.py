"""독립 검토 4: e2 설계 스크립트의 build()를 메모리에서만 돌려, 이웃 타일 2×2를
(가) write 모드처럼 차례로(앞 타일 결과 위에 다음 타일) 얹은 것과 (나) plan --얹기처럼 타일마다 원래 세계에서 따로 얹은 것을 비교한다.
세계 쓰기 0: e2 원문에서 'if MODE == 'plan':' 아래(쓰기 부분)를 잘라내고, 출력 폴더를 검토/sim 으로 바꿔 실행한다.
python -I -X utf8 r4_나무모의.py [x0 z0]   (2×2 묶음의 왼쪽 위 타일, 없으면 나무 바뀜이 가장 많은 묶음)"""
import sys, json, collections, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); HERE = WS/'Editing/15-2/지형2'; OUT = HERE/'검토'; SIM = OUT/'sim'; SIM.mkdir(exist_ok=True)
src = (HERE/'e2_엘프고리설계.py').read_text(encoding='utf8')
cut = src.index("if MODE == 'plan':"); src = src[:cut]
src = src.replace("OUT = WS/'Editing/15-2/지형2/엘프'", f"OUT = Path(r'{SIM}')")
src = src.replace("gp = OUT/'판독.npz'", f"gp = Path(r'{HERE/'엘프/판독.npz'}')")
assert f"OUT = Path(r'{SIM}')" in src and '판독.npz' in src
argv_keep = sys.argv[1:]; sys.argv = ['e2', 'plan']
ns = {'__name__': 'e2sim', '__file__': str(HERE/'e2_엘프고리설계.py')}
exec(compile(src, 'e2sim', 'exec'), ns)
G, NEW, CHG, BX0, BZ0, BX1, BZ1, T = ns['G'], ns['NEW'], ns['CHG'], ns['BX0'], ns['BZ0'], ns['BX1'], ns['BZ1'], ns['T']
ref = np.load(HERE/'엘프/설계.npz'); assert (ref['NEW'] == NEW).all(), '설계 다시 계산이 설계.npz와 다름'
L, io, build, luts, TREE = ns['L'], ns['io'], ns['build'], ns['luts'], ns['TREE']
PRE = '--미리등록' in argv_keep; argv_keep = [a for a in argv_keep if a != '--미리등록']
if PRE:
    for s_, k in (('grass_block', dict(snowy='false')), ('dirt', {}), ('stone', {}), ('andesite', {}), ('coarse_dirt', {}), ('tuff', {}), ('short_grass', {})): io.REG.get('minecraft:'+s_, **k)
tl = ns['chg_tiles']()
if argv_keep:
    gx0, gz0 = int(argv_keep[0]), int(argv_keep[1])
else:
    score = {}
    for (x0, z0, sx, sz) in tl:
        score[(x0, z0)] = int((TREE & CHG)[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx].sum())
    best = max(((x0, z0) for (x0, z0) in score if (x0+T, z0) in score and (x0, z0+T) in score and (x0+T, z0+T) in score),
               key=lambda k: min(score[k], score[(k[0]+T, k[1])], score[(k[0], k[1]+T)], score[(k[0]+T, k[1]+T)]))
    gx0, gz0 = best
grp = [t for t in tl if t[0] in (gx0, gx0+T) and t[1] in (gz0, gz0+T)]
grp.sort(key=lambda t: (t[1], t[0]))            # tiles() 순서(z 바깥, x 안)와 같게
print('묶음', grp, flush=True)
xa, za = gx0, gz0; xb = max(t[0]+t[2] for t in grp); zb = max(t[1]+t[3] for t in grp)
W, (WX0, WZ0) = L.read_box(xa-48, za-48, xb+47, zb+47); ORIG = W.copy()
def pbox(x0, z0, sx, sz):
    X0, Z0 = (x0-24)//16*16, (z0-24)//16*16; X1, Z1 = (x0+sx+23)//16*16+16, (z0+sz+23)//16*16+16
    return X0, Z0, (slice(None), slice(Z0-WZ0, Z1-WZ0), slice(X0-WX0, X1-WX0))
t0 = time.time()
# (가) 차례로
SEQ = W.copy(); cnt_seq = collections.Counter()
for (x0, z0, sx, sz) in grp:
    X0, Z0, sl = pbox(x0, z0, sx, sz); V = SEQ[sl].copy(); cnt_seq += build(V, X0, Z0, x0, z0, sx, sz); SEQ[sl] = V
    print('차례', x0, z0, round(time.time()-t0), flush=True)
# (나) 따로: 타일마다 원래 세계에서 얹고, 코어 열만 모은다(plan --얹기와 같은 전제)
IND = ORIG.copy(); cnt_ind = collections.Counter()
for (x0, z0, sx, sz) in grp:
    X0, Z0, sl = pbox(x0, z0, sx, sz); V = ORIG[sl].copy(); cnt_ind += build(V, X0, Z0, x0, z0, sx, sz)
    cz, cx = slice(z0-Z0, z0-Z0+sz), slice(x0-X0, x0-X0+sx)
    IND[:, z0-WZ0:z0-WZ0+sz, x0-WX0:x0-WX0+sx] = V[:, cz, cx]
    print('따로', x0, z0, round(time.time()-t0), flush=True)
nm, soft, leaf, log, tp, nat, wat, art = luts()
core = (slice(za-WZ0, zb-WZ0), slice(xa-WX0, xb-WX0))
NEWc = NEW[za-BZ0:zb-BZ0, xa-BX0:xb-BX0]; Gc = G[za-BZ0:zb-BZ0, xa-BX0:xb-BX0]; CHGc = NEWc != Gc
def metrics(Wv, tag):
    out = {}
    top = 383-np.argmax(nat[Wv][::-1], 0)-64
    tc = top[core]; out['설계높이와다른열'] = int((tc != NEWc).sum())
    mis = np.argwhere(tc != NEWc)
    out['다른열_예'] = [[int(xa+b), int(za+a), int(tc[a, b]), int(NEWc[a, b])] for a, b in mis[:8]]
    # 땅속 새 빈칸(원래 공기 아님 → 지금 공기, 새 지면 밑)
    yy = np.arange(384)[:, None, None]-64
    air = np.isin(Wv, [io.AIR]) | soft[Wv] & False
    a0 = Wv[:, core[0], core[1]]; o0 = ORIG[:, core[0], core[1]]
    under = yy < tc[None]
    hole = under & (a0 == io.AIR) & (o0 != io.AIR)
    out['새지면밑_새빈칸'] = int(hole.sum()); out['새빈칸_있는열'] = int(hole.any(0).sum())
    hz = np.argwhere(hole.any(0))
    out['새빈칸_열예'] = [[int(xa+b), int(za+a)] for a, b in hz[:8]]
    # 땅속에 묻힌 나무 칸(새 지면 밑의 원목·잎) 새로 생긴 것
    tpa = tp[a0]; tpo = tp[o0]; topo = Gc
    bur = tpa & under; bur0 = tpo & (yy < topo[None])
    out['지면밑_나무칸_전후'] = [int(bur0.sum()), int(bur.sum())]
    # 나무 칸 총수(넓은 상자 전체)
    out['나무칸총수_전후'] = [int(tp[ORIG].sum()), int(tp[Wv].sum())]
    out['원목칸총수_전후'] = [int(log[ORIG].sum()), int(log[Wv].sum())]
    # 뜬 나무 덩어리(땅에 닿은 원목 없는 나무 부품 덩어리), 코어 안에 칸이 있는 것만
    sup = ~(tp | soft | wat)
    def floating(VV):
        m = tp[VV]; lab, k = nd.label(m, np.ones((3, 3, 3), bool))
        lg = log[VV]; y_, z_, x_ = np.nonzero(lg); ok = y_ > 0; b = sup[VV[y_[ok]-1, z_[ok], x_[ok]]]
        g = np.zeros(k+1, bool); g[np.unique(lab[y_[ok][b], z_[ok][b], x_[ok][b]])] = True; g[0] = False
        fl = (lab > 0) & ~g[lab]
        incore = np.zeros(m.shape, bool); incore[:, core[0], core[1]] = True
        ids = np.unique(lab[fl & incore]); ids = ids[ids > 0]
        if tag == 'seq':
            fo = fl & incore & ~FL0
            lab2, k2 = nd.label(fo, np.ones((3, 3, 3), bool)); det = []
            for i, sl3 in enumerate(nd.find_objects(lab2)):
                mm = lab2[sl3] == i+1; c = VV[sl3][mm]; was = ORIG[sl3][mm]
                det.append(dict(칸=int(mm.sum()), 원목=int(log[c].sum()), 자리=[int(WX0+(sl3[2].start+sl3[2].stop)//2), int(sl3[0].start-64), int(WZ0+(sl3[1].start+sl3[1].stop)//2)],
                                원래도나무였던칸비율=round(float((was == c).mean()), 2)))
                yy3, zz3, xx3 = np.nonzero(mm); lgm = log[c]
                if lgm.any():
                    i0 = np.argmin(np.where(lgm, yy3, 999)); y_, z_, x_ = yy3[i0]+sl3[0].start, zz3[i0]+sl3[1].start, xx3[i0]+sl3[2].start
                    col = VV[:, z_, x_]; top_ = int(383-np.argmax(nat[col][::-1]))
                    det[-1]['맨아래원목'] = [int(WX0+x_), int(y_-64), int(WZ0+z_)]; det[-1]['그밑블록'] = [nm[VV[y_-k, z_, x_]] for k in (1, 2, 3)]
                    det[-1]['그열_땅높이_지금'] = top_-64; det[-1]['그열_설계'] = int(NEW[WZ0+z_-BZ0, WX0+x_-BX0]) if (0 <= WZ0+z_-BZ0 < NEW.shape[0] and 0 <= WX0+x_-BX0 < NEW.shape[1]) else None
                    det[-1]['그열_옛땅'] = int(G[WZ0+z_-BZ0, WX0+x_-BX0]) if (0 <= WZ0+z_-BZ0 < NEW.shape[0] and 0 <= WX0+x_-BX0 < NEW.shape[1]) else None
            det.sort(key=lambda d: -d['칸']); out['새뜬덩어리_큰것'] = det[:12]; out['새뜬덩어리_수·칸'] = [len(det), int(fo.sum())]
            out['새뜬덩어리_원래자리그대로비율0.9이상_수'] = sum(1 for d in det if d['원래도나무였던칸비율'] >= 0.9)
        return int((fl & incore).sum()), len(ids), fl
    a_, b_, fl_ = floating(Wv); out['뜬나무칸_덩어리(코어)'] = [a_, b_]; out['_fl'] = fl_
    # 밑동: 원래 밑동(땅 바로 위 원목)이 있던 바뀐 열에서, 지금 새 지면 바로 위가 원목인가
    gy0 = 383-np.argmax(nat[ORIG][::-1], 0)
    o_base = log[np.take_along_axis(ORIG, np.clip(gy0+1, 0, 383)[None], 0)[0]][core]
    gy1 = 383-np.argmax(nat[Wv][::-1], 0)
    n_base = log[np.take_along_axis(Wv, np.clip(gy1+1, 0, 383)[None], 0)[0]][core]
    out['바뀐열_밑동_전→후있음/없음'] = [int((o_base & CHGc).sum()), int((o_base & CHGc & n_base).sum()), int((o_base & CHGc & ~n_base).sum())]
    # 남은 깎음 자리 이상 블록(물·용암 등) — 깎인 열의 새 지면 위 g+2까지
    lefto = collections.Counter()
    cz_, cx_ = np.nonzero(NEWc < Gc)
    for a, b in zip(cz_, cx_):
        col = Wv[:, core[0].start+a, core[1].start+b]
        for y in range(NEWc[a, b]+1, Gc[a, b]+3):
            c = col[y+64]
            if c != io.AIR and not (soft[c] or tp[c]): lefto[nm[c]] += 1
    out['깎인자리_남은블록'] = dict(lefto.most_common(10))
    return out
FL0 = np.zeros(ORIG.shape, bool)
mo = metrics(ORIG, 'orig'); FL0 = mo.pop('_fl')
ms = metrics(SEQ, 'seq'); ms.pop('_fl'); mi = metrics(IND, 'ind'); mi.pop('_fl')
res = dict(묶음=[list(map(int, t)) for t in grp], 원래_뜬나무칸_덩어리=mo['뜬나무칸_덩어리(코어)'], 차례로=ms, 따로=mi,
           세기_차례로=dict(cnt_seq), 세기_따로=dict(cnt_ind))
# 두 방식 코어 블록 차이(타일 경계 둘레에 몰리는가)
dif = (SEQ[:, core[0], core[1]] != IND[:, core[0], core[1]])
dcol = dif.any(0); dz, dx = np.nonzero(dcol)
bx = (xa+dx-xa) % T; bz = (za+dz-za) % T; near = (np.minimum(bx, T-1-bx) < 24) | (np.minimum(bz, T-1-bz) < 24)
res['차례로≠따로_칸'] = int(dif.sum()); res['차례로≠따로_열'] = int(dcol.sum()); res['그중_타일경계24칸안_열'] = int(near.sum())
res['차례로≠따로_원목칸'] = int((dif & (log[SEQ[:, core[0], core[1]]] | log[IND[:, core[0], core[1]]])).sum())
json.dump(res, open(OUT/f'r4_나무모의_{gx0}_{gz0}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
