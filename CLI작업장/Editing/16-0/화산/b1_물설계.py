"""16-0 화산 물 걷기 설계 (세계 읽기만). 온천·건물 안 물·경계 밖 물은 두고, 걷을 무리마다 방식을 골라 칸 목록을 만든다.
방식: 메움(둘레 높이로 고르게, 둘레 지면 재질 이어 씀 + 풀 덮개) / 균열(곧은 물 홈을 메우고 그 가운데 굽은 마른 균열) /
      화구(재 바닥: 응회암·자갈·현무암) / 분출구(현무암·흑암 + 마그마 드문드문) / 용암(물 → 용암 원천, 같은 높이)
출력: 물설계.npz(X,Y,Z,B,A 번호 + 열쇠표), 물설계.json(자리별 수치), 물설계_높이.npz(자리별 전후 지면 — 그림용)
실행: python -I -X utf8 b1_물설계.py"""
import sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
lab = np.load(hc.HERE/'물무리_lab.npy'); LX0, LZ0 = hc.BX0, hc.BZ0
rows = {r['id']: r for r in json.load(open(hc.HERE/'물무리_분류.json', encoding='utf8'))}
METHOD = {3: '균열', 4: '균열', 5: '균열', 9: '균열', 15: '균열', 26: '균열', 6: '메움', 7: '메움', 13: '화구', 16: '분출구', 14: '용암'}
WHY = {'균열': '곧은 네모·줄 모양 물 홈(인공 티). 메우고 가운데에 굽은 마른 균열(설정집 화산 소형 요소 "균열·식은 용암")을 남김',
       '메움': '초지 한가운데 바닷물 바이옴 호수. 화산 초지에 맞게 둘레 높이로 고르게 메우고 둘레 지면·풀을 이어 씀',
       '화구': '본체 북서 비탈의 둥근 못. 물을 빼면 5칸 구덩이 → 바닥을 2칸 남기고 재(응회암·자갈) 바닥의 마른 화구로',
       '분출구': '본체 서쪽 비탈 못(나선 턱길 바로 옆). 현무암·흑암 바닥에 마그마를 드문드문 둔 식은 분출구로',
       '용암': '용암 수로에서 11칸, 돌 비탈 속 못. 데스마운틴처럼 같은 높이 용암 고임으로(둘레가 돌이라 불 번질 것 없음)'}
SEED = 16010
OUT = '물설계'
if len(sys.argv) > 1 and sys.argv[1] == '22':          # 사용자 답(12/11): 경계 띠 물 22번도 걷음 → 따로 설계(물설계22)
    METHOD = {22: '메움'}; OUT = '물설계22'
    WHY['메움'] = '화산 동쪽 경계 띠(타이가 끝)의 작은 바닷물 바이옴 웅덩이(78칸). 사용자 답대로 걷고, 둘레 높이로 메워 둘레의 거친 흙·자갈·풀 바닥을 이어 씀'
def K(name, **p):
    return io.REG.keys[io.REG.get(name, **p)]
def noise(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sig, mode='reflect'); return a/(a.std()+1e-9)
def laplace_fill(H, unk, it=4000):
    """unk 칸을 둘레 고정값으로 조화 보간(야코비)."""
    T = H.astype(float).copy(); T[unk] = np.median(H[~unk])
    for _ in range(it):
        A = 0.25*(np.roll(T, 1, 0)+np.roll(T, -1, 0)+np.roll(T, 1, 1)+np.roll(T, -1, 1))
        T[unk] = A[unk]
    return T
PLANTS1 = {'fern', 'bush', 'short_dry_grass', 'tall_dry_grass', 'short_grass', 'dead_bush', 'leaf_litter', 'dandelion', 'oxeye_daisy', 'cornflower',
           'azure_bluet', 'poppy', 'snow', 'sweet_berry_bush', 'wildflowers', 'orange_tulip', 'red_tulip', 'moss_carpet'}
FLAM = PLANTS1 - {'snow'} | {'large_fern', 'tall_grass'}
plan = {}         # (x,y,z) -> (before_key, after_key)
stats = []; heights = {}
for sid, meth in METHOD.items():
    r = rows[sid]; m = 14
    x0, z0, x1, z1 = r['x0']-m, r['z0']-m, r['x1']+m, r['z1']+m
    V, (RX, RZ) = L.read_box(x0, z0, x1, z1); CAT.refresh()
    sub = V[:, z0-RZ:z1-RZ+1, x0-RX:x1-RX+1]; SZ, SX = sub.shape[1:]
    names = np.array(io.REG.names); keys = io.REG.keys
    comp = lab[z0-LZ0:z1-LZ0+1, x0-LX0:x1-LX0+1] == sid
    wat = CAT.water[sub] & nd.binary_dilation(comp, iterations=1)[None]
    W2 = wat.any(0)
    wtop = hc.top_index(wat)-64; wbot = hc.bottom_index(wat)-64
    gmask = CAT.natural[sub] | CAT.art[sub]
    HG = hc.top_index(gmask)-64                                            # 물 칸 열에서는 물 밑 바닥
    zz, xx = np.mgrid[0:SZ, 0:SX]
    topg = sub[np.maximum(HG+64, 0), zz, xx]; topn = names[topg]
    above = sub[np.clip(HG+65, 0, 383), zz, xx]; aboven = names[above]
    ring = nd.binary_dilation(W2, iterations=3) & ~W2
    # 둘레 높이 고정 → 조화 보간
    Hfix = np.where(W2, np.nan, HG).astype(float)
    T = laplace_fill(np.where(W2, 0, HG), W2)
    rng = np.random.default_rng(SEED+sid)
    nz = noise((SZ, SX), 5, SEED+sid)
    dist = nd.distance_transform_edt(W2)
    # 둘레 재질 이어 쓰기: 흔든 좌표에서 가장 가까운 둘레 칸
    jx = np.clip(np.round(xx+noise((SZ, SX), 6, SEED+sid*3)*5), 0, SX-1).astype(int)
    jz = np.clip(np.round(zz+noise((SZ, SX), 6, SEED+sid*7)*5), 0, SZ-1).astype(int)
    ringsrc = ring & (np.isin(topn, list(hc.NATURAL)))
    _, (ni, nj) = nd.distance_transform_edt(~ringsrc, return_indices=True)
    srcz, srcx = ni[jz, jx], nj[jz, jx]
    # 둘레 풀 덮개 분포(잔디 둘레 칸)
    gr = ring & (topn == 'grass_block')
    cov = collections.Counter(keys[a] for a, n_ in zip(above[gr], aboven[gr]) if n_ in PLANTS1)
    cover_rate = sum(cov.values())/max(gr.sum(), 1)
    covk = list(cov.keys()); covp = np.array([cov[k] for k in covk], float); covp = covp/covp.sum() if len(covp) else covp
    covn = noise((SZ, SX), 3, SEED+sid*11)
    newH = np.full((SZ, SX), -999, int); newTop = np.full((SZ, SX), '', object)
    changed = 0
    def setb(x, y, z, k):
        b = keys[sub[y+64, z, x]]
        if b != k: plan[(x+x0, y, z+z0)] = (b, k)
    STONE = K('stone'); DIRT = K('dirt')
    def mat_stack(top_key, depth):
        nm = top_key.split('[')[0].split(':')[1]
        if nm == 'grass_block': return [top_key] + [DIRT]*min(depth, 3) + [STONE]*max(depth-3, 0)
        if nm in ('sand', 'gravel'): return [top_key] + [K('stone')]*depth
        return [top_key]*(min(depth, 3)+1) + [STONE]*max(depth-3, 0)
    # ---- 방식별 목표 높이·윗면 재질
    if meth == '용암':
        LAV = K('lava', level=0)
        for z, x in zip(*np.nonzero(W2)):
            for y in range(wbot[z, x], wtop[z, x]+1):
                if CAT.water[sub[y+64, z, x]]: setb(x, y, z, LAV)
        # 불 번질 풀(용암 칸 둘레 3칸, 위아래 2칸)
        lv = np.zeros(sub.shape, bool)
        for z, x in zip(*np.nonzero(W2)): lv[wbot[z, x]+64:wtop[z, x]+65, z, x] = True
        near = nd.binary_dilation(lv, structure=np.ones((3, 3, 3)), iterations=3) & ~lv
        fl = near & np.isin(names[sub], list(FLAM))
        for y, z, x in zip(*np.nonzero(fl)): setb(x, y-64, z, K('air'))
        # 담김 검사: 용암 칸 옆·밑이 공기면 새는 것
        leak = 0
        for y, z, x in zip(*np.nonzero(lv)):
            for dy, dz, dx in ((-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                yy_, zz_, xx_ = y+dy, z+dz, x+dx
                if lv[yy_, zz_, xx_]: continue
                if CAT.air[sub[yy_, zz_, xx_]] or CAT.plant[sub[yy_, zz_, xx_]]: leak += 1
        newH[W2] = wtop[W2]
        stats.append(dict(id=sid, 방식=meth, 왜=WHY[meth], 자리=(r['cx'], r['cz']), 용암칸=int(lv.sum()), 불번질풀_걷음=int(fl.sum()), 샘자리=leak))
        heights[sid] = dict(origin=(x0, z0), W2=W2, H0=np.where(W2, wtop, HG), H1=np.where(W2, wtop, HG), kind='용암')
        continue
    Tn = T + nz*0.6
    if meth == '메움':
        tgt = np.round(Tn).astype(int)
    elif meth == '화구':
        tgt = np.round(T - np.clip(dist/3, 0, 1)*2.2 + nz*0.4).astype(int)
    elif meth == '분출구':
        tgt = np.round(T - np.clip(dist/2.5, 0, 1)*2.8 + nz*0.4).astype(int)
    elif meth == '균열':
        tgt = np.round(Tn).astype(int)
    tgt = np.where(W2, tgt, HG)
    # 균열 중심선: 물 열의 긴 축(PCA)
    crack = np.zeros((SZ, SX), bool); cdep = np.zeros((SZ, SX), int)
    if meth == '균열':
        pz, px = np.nonzero(W2); c0 = np.array([pz.mean(), px.mean()]); P = np.stack([pz, px], 1)-c0
        ev, evec = np.linalg.eigh(np.cov(P.T)); ax = evec[:, -1]; side = np.array([-ax[1], ax[0]])
        proj = P@ax; Lh = (proj.max()-proj.min())/2*0.88
        s = np.linspace(-Lh, Lh, int(Lh*4)+2)
        wob = nd.gaussian_filter1d(rng.standard_normal(len(s)), len(s)/10, mode='nearest'); wob = wob/(np.abs(wob).max()+1e-9)*1.6
        wid = 0.6+1.5*np.sin(np.linspace(0, np.pi, len(s)))**0.7*(0.75+0.25*nd.gaussian_filter1d(rng.standard_normal(len(s)), 4))
        dep = np.round(1+3.2*np.sin(np.linspace(0, np.pi, len(s)))**0.8).astype(int)
        for k_ in range(len(s)):
            q = c0+ax*s[k_]+side*wob[k_]
            sel = (np.hypot(zz-q[0], xx-q[1]) <= wid[k_]) & W2
            crack |= sel; cdep[sel] = np.maximum(cdep[sel], dep[k_])
    # 윗면 재질
    for z, x in zip(*np.nonzero(W2)):
        h = int(tgt[z, x]); old = int(HG[z, x]); wt = int(wtop[z, x])
        if meth in ('메움', '균열'):
            src = keys[topg[srcz[z, x], srcx[z, x]]]
            # 잔디가 아닌 둘레 재질은 물가에서 3–6칸까지만 이어 씀(큰 판 금지) — 그 안쪽은 잔디
            if src.split('[')[0] != 'minecraft:grass_block' and dist[z, x] > 4.5+1.5*nz[z, x] and (ring & (topn == 'grass_block')).sum() > 0.3*ring.sum():
                src = K('grass_block', snowy='false')
        elif meth == '화구':
            v = nz[z, x]+0.5*covn[z, x]
            src = K('tuff') if v < 0.35 else (K('gravel') if v < 1.1 else K('basalt', axis='y'))
        else:
            v = nz[z, x]
            src = K('basalt', axis='y') if v < 0.2 else (K('smooth_basalt') if v < 0.9 else K('blackstone'))
            if dist[z, x] >= 3 and covn[z, x] > 0.9: src = K('magma_block')
        stack = mat_stack(src, 8)
        wb = int(wbot[z, x])
        colg = gmask[:wb+64, z, x]
        bed = (int(np.nonzero(colg)[0].max())-64) if colg.any() else wb-1
        for y in range(wb, wt+1):                                # 원래 물 → 새 높이 위는 공기
            if y > h and CAT.water[sub[y+64, z, x]]: setb(x, y, z, K('air'))
        if h >= bed:                                             # 메움: 물 바닥 위를 채움(묻히는 바닥 블록은 그대로)
            for y in range(bed, h+1):
                d_ = h-y
                if y == bed and d_ > 0: continue
                setb(x, y, z, stack[min(d_, len(stack)-1)])
        else:                                                    # 깎음: 바닥까지 걷고 새 바닥
            for y in range(h+1, bed+1): setb(x, y, z, K('air'))
            for y in range(h-2, h+1): setb(x, y, z, stack[h-y])
        newH[z, x] = h; newTop[z, x] = stack[0]
    # 균열 파기
    if meth == '균열':
        wallk = [K('basalt', axis='y'), K('smooth_basalt'), K('blackstone')]
        for z, x in zip(*np.nonzero(crack)):
            h = int(newH[z, x]); d_ = int(cdep[z, x])
            for y in range(h-d_+1, h+1): setb(x, y, z, K('air'))
            fl_ = K('magma_block') if (covn[z, x] > 0.6 and d_ >= 3) else wallk[int(abs(nz[z, x]*7)) % 3]
            setb(x, h-d_, z, fl_)
            newH[z, x] = h-d_
            # 균열 벽: 이웃 열의 깎인 면을 어두운 돌로
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                z2, x2 = z+dz, x+dx
                if crack[z2, x2]: continue
                h2 = int(newH[z2, x2]) if newH[z2, x2] > -999 else int(HG[z2, x2])
                for y in range(h-d_+1, h2):
                    k2 = wallk[int(abs(nz[z2, x2]*5+y)) % 3]
                    b2 = plan.get((x2+x0, y, z2+z0), (None, keys[sub[y+64, z2, x2]]))[1]
                    if b2.split('[')[0].split(':')[1] in ('dirt', 'grass_block', 'stone', 'gravel', 'sand'): setb(x2, y, z2, k2)
    # 풀 덮개: 새 잔디 칸 위
    ncov = 0
    for z, x in zip(*np.nonzero(W2 & ~crack)):
        if not str(newTop[z, x]).startswith('minecraft:grass_block') or len(covk) == 0: continue
        h = int(newH[z, x])
        if covn[z, x]*0.5+rng.random() < 1-cover_rate*1.1:
            continue
        k = covk[rng.choice(len(covk), p=covp)]
        b = keys[sub[h+65, z, x]]
        after = plan.get((x+x0, h+1, z+z0), (b, b))[1]
        if after == K('air') or (CAT.air[sub[h+65, z, x]] and (x+x0, h+1, z+z0) not in plan):
            plan[(x+x0, h+1, z+z0)] = (b, k); ncov += 1
    H0 = np.where(W2, wtop, HG); H1 = np.where(W2, newH, HG)
    heights[sid] = dict(origin=(x0, z0), W2=W2, H0=H0, H1=H1, kind=meth, crack=crack)
    stats.append(dict(id=sid, 방식=meth, 왜=WHY[meth], 자리=(r['cx'], r['cz']), 물칸=int(wat.sum()), 물열=int(W2.sum()),
                      새높이=[int(newH[W2].min()), int(newH[W2].max())], 둘레높이=[int(HG[ring].min()), int(HG[ring].max())],
                      균열칸=int(crack.sum()), 풀덮개=ncov, 둘레덮개율=round(cover_rate, 2)))
    print(stats[-1])
# ---- 저장
items = sorted(plan.items())
kl = sorted({k for _, (b, a) in items for k in (b, a)}); ki = {k: i for i, k in enumerate(kl)}
X = np.array([p[0] for p, _ in items], np.int32); Y = np.array([p[1] for p, _ in items], np.int32); Z = np.array([p[2] for p, _ in items], np.int32)
B = np.array([ki[b] for _, (b, a) in items], np.int32); A = np.array([ki[a] for _, (b, a) in items], np.int32)
np.savez_compressed(hc.HERE/f'{OUT}.npz', X=X, Y=Y, Z=Z, B=B, A=A)
json.dump(dict(열쇠=kl, 자리=stats, 칸수=len(items),
               바뀜=collections.Counter(f"{b.split('[')[0][10:]}→{a.split('[')[0][10:]}" for _, (b, a) in items).most_common(40)),
          open(hc.HERE/f'{OUT}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
np.savez_compressed(hc.HERE/f'{OUT}_높이.npz', **{f'{k}_{n}': np.asarray(v) for k, d in heights.items() for n, v in d.items() if n != 'kind'},
                    kinds=np.array([f'{k}:{d["kind"]}' for k, d in heights.items()]))
print('바꿀 칸', len(items))
print(collections.Counter(f"{b.split('[')[0][10:]}→{a.split('[')[0][10:]}" for _, (b, a) in items).most_common(25))
