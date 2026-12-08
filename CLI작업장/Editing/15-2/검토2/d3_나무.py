"""검토2-3: 나무 검사(정본 최종 상태). 단계(황혼|엘프|지형)마다 바뀐 칸 둘레 나무 덩어리를 26-이웃으로 묶어 잰다.
 - 뜬 나무: 덩어리 전체가 받침(땅·돌·건물)에 한 칸도 닿지 않음
 - 줄기 없는 잎: 덩어리에 줄기(통나무·껍질나무·버섯대)가 없음(잎·울타리 가지만)
 - 줄기 밑 빈칸: 맨 아래 두 층 줄기 칸 밑이 공기·풀
 - 묻힌 줄기: 맨 아래 줄기에서 위로, 옆 4칸이 땅(또는 같은 줄기)이고 땅이 하나 이상인 층이 3층↑
 - 물 줄기: 맨 아래 두 층 줄기 칸 밑이 물이거나 옆이 물
 - 길 위: 길 칸(길지도 SRC>0) 위 RH+1..RH+6 에 이번에 새로 생긴 나무 칸
 - 건물 곁: 새 줄기 칸이 설치상자(15-1) 2칸 안
 - 자작: 덩어리 안 자작 블록 수
python -I -X utf8 d3_나무.py <단계>"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2/검토2'
st = sys.argv[1]
keys0 = json.load(open(OUT/'keys.json', encoding='utf8'))
for k in keys0:                                    # 같은 번호 체계로 맞춤
    nm = k.split('[')[0]; pr = {}
    if '[' in k:
        for kv in k[k.index('[')+1:-1].split(','): a, b = kv.split('='); pr[a] = b
    io.REG.get(nm, **pr)
assert io.REG.keys[:len(keys0)] == keys0
d = np.load(OUT/f'diff_{st}.npz'); DX, DY, DZ, DA, DB = d['x'], d['y'], d['z'], d['a'], d['b']
BEFORE = len(sys.argv) > 2 and sys.argv[2] == '전'
BK = WS/'백업/15-2'; BDIR = {'황혼': BK/'나무_황혼_전/region', '엘프': BK/'나무_엘프_전/region', '지형': BK/'가운데들지형_전/region'}[st]
TER = BK/'가운데들지형_전/region'
def read_box(x0, z0, x1, z1):
    """전 모드: 이 단계 백업 리전 → 없으면(이 단계가 안 쓴 리전) 지형 백업 → 정본"""
    if not BEFORE: return L.read_box(x0, z0, x1, z1)
    X0, Z0 = x0//16*16, z0//16*16; X1, Z1 = x1//16*16+16, z1//16*16+16
    V = np.full((384, Z1-Z0, X1-X0), io.AIR, np.int32); cache = {}
    for Z in range(Z0, Z1, 16):
        for X in range(X0, X1, 16):
            nmf = f'r.{X//512}.{Z//512}.mca'
            f = next(p for p in (BDIR/nmf, TER/nmf, L.AR/nmf) if p.exists())
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, Z-Z0:Z-Z0+16, X-X0:X-X0+16] = io.chunk_volume(io.parse(p)[1])
    return V, (X0, Z0)
if BEFORE: DB = DA
RD = np.load(WS/'Editing/15-2/길지도.npz'); SRC = RD['SRC']; RH = RD['RH']
INST = json.load(open(WS/'Editing/15-1/나무시안/설치상자.json', encoding='utf8'))
SOFTN = {'air', 'cave_air', 'snow', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'leaf_litter', 'moss_carpet', 'pale_moss_carpet', 'short_dry_grass',
         'tall_dry_grass', 'wildflowers', 'pink_petals', 'firefly_bush', 'sweet_berry_bush', 'glow_lichen', 'hanging_roots', 'cave_vines', 'cave_vines_plant', 'lily_pad', 'sugar_cane'}
FLOW = ('dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'sunflower', 'peony', 'rose_bush', 'lilac', 'torchflower')
DECO = lambda n: 'stained_glass' in n or n in ('glowstone', 'shroomlight', 'spruce_planks', 'sea_lantern', 'ochre_froglight', 'lantern')
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud', 'deepslate',
       'snow_block', 'pale_moss_block', 'red_sand', 'diorite', 'calcite', 'dirt_path', 'mycelium', 'sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'blackstone'}
def luts():
    nm = io.REG.names
    log = np.array([(n.endswith(('_log', '_wood')) or n in ('mushroom_stem',)) for n in nm])
    leaf = np.array([n.endswith('_leaves') or n in ('vine', 'brown_mushroom_block', 'red_mushroom_block') or (n.endswith('_fence') and 'nether' not in n) for n in nm])
    soft = np.array([n in SOFTN or n in FLOW or n.endswith(('_tulip', '_sapling', '_mushroom')) for n in nm])
    wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    deco = np.array([DECO(n) for n in nm]); birch = np.array(['birch' in n for n in nm]); nat = np.array([n in NAT or n.endswith('_ore') for n in nm])
    return log, leaf, soft, wat, deco, birch, nat
T, MG = 256, 14
x0a, x1a, z0a, z1a = DX.min(), DX.max(), DZ.min(), DZ.max()
res = collections.Counter(); sites = collections.defaultdict(list); s26 = np.ones((3, 3, 3), bool)
roadcells = []; FIXF = []; FIXG = []
for tz in range(z0a//T*T, z1a+1, T):
    for tx in range(x0a//T*T, x1a+1, T):
        sel = (DX >= tx-MG) & (DX < tx+T+MG) & (DZ >= tz-MG) & (DZ < tz+T+MG)
        if not ((DX >= tx) & (DX < tx+T) & (DZ >= tz) & (DZ < tz+T)).any(): continue
        V, (X0, Z0) = read_box(tx-MG, tz-MG, tx+T+MG-1, tz+T+MG-1)
        log, leaf, soft, wat, deco, birch, nat = luts()
        ylo, yhi = max(int(DY[sel].min())+64-8, 1), min(int(DY[sel].max())+64+8, 383)
        v = V[ylo:yhi]; Hh, Zn, Xn = v.shape
        NEW = np.zeros(v.shape, bool); CHG = np.zeros(v.shape, bool)
        iy, iz, ix = DY[sel]+64-ylo, DZ[sel]-Z0, DX[sel]-X0
        ok = (iy >= 0) & (iy < Hh) & (iz >= 0) & (iz < Zn) & (ix >= 0) & (ix < Xn)
        CHG[iy[ok], iz[ok], ix[ok]] = True
        bnew = DB[sel][ok]; tpn = (log | leaf | deco)[bnew]
        NEW[iy[ok][tpn], iz[ok][tpn], ix[ok][tpn]] = True
        LG = log[v]; TP = LG | leaf[v] | (deco[v] & NEW); W = wat[v]; SOFT = soft[v]
        SUP = ~TP & ~W & ~SOFT & ~deco[v] & ~leaf[v] & ~LG
        adj = SUP.copy()
        for ax in range(3):
            adj |= np.roll(SUP, 1, ax) | np.roll(SUP, -1, ax)
        lab, n = nd.label(TP, s26)
        if n == 0: continue
        CHGd = nd.binary_dilation(CHG, s26)
        touched = np.bincount(lab[TP & CHGd], minlength=n+1) > 0; touched[0] = False
        cid = np.nonzero(touched)[0]
        if not len(cid): continue
        flat = lab.ravel(); u, first = np.unique(flat, return_index=True)
        fy, fz, fx = np.unravel_index(first, lab.shape)
        core = np.zeros(n+1, bool)
        incore = (fz+Z0 >= tz) & (fz+Z0 < tz+T) & (fx+X0 >= tx) & (fx+X0 < tx+T)
        core[u[incore]] = True; cid = cid[core[cid]]
        cnt = np.bincount(flat, minlength=n+1); nlog = np.bincount(lab[LG], minlength=n+1); nsup = np.bincount(lab[TP & adj], minlength=n+1)
        nnew = np.bincount(lab[NEW & TP], minlength=n+1); nbir = np.bincount(lab[TP & birch[v]], minlength=n+1)
        res['덩어리'] += len(cid); res['새칸있는덩어리'] += int((nnew[cid] > 0).sum()); res['자작칸'] += int(nbir[cid].sum())
        # 뜬 나무 / 줄기 없는 잎
        for c in cid:
            if nsup[c] == 0:
                for (yy_, zz_, xx_) in np.argwhere(lab == c): FIXF.append((int(xx_+X0), int(yy_+ylo-64), int(zz_+Z0), io.REG.keys[v[yy_, zz_, xx_]]))
                k = '뜬덩어리_새칸' if nnew[c] else '뜬덩어리_남은조각'
                res[k] += 1; res[k+'_칸'] += int(cnt[c])
                if len(sites[k]) < 400:
                    yy, zz, xx = np.unravel_index(first[np.searchsorted(u, c)], lab.shape); sites[k].append((int(xx+X0), int(yy+ylo-64), int(zz+Z0), int(cnt[c])))
            if nlog[c] == 0:
                k = '줄기없는잎_새칸' if nnew[c] else '줄기없는잎_남은조각'
                res[k] += 1; res[k+'_칸'] += int(cnt[c])
                if len(sites[k]) < 400:
                    yy, zz, xx = np.unravel_index(first[np.searchsorted(u, c)], lab.shape); sites[k].append((int(xx+X0), int(yy+ylo-64), int(zz+Z0), int(cnt[c]), int(nsup[c] > 0)))
        # 밑동
        sel_c = np.zeros(n+1, bool); sel_c[cid] = True
        ly, lz, lx = np.nonzero(LG & sel_c[lab]); lc = lab[ly, lz, lx]
        if len(lc):
            ymin = np.full(n+1, 9999); np.minimum.at(ymin, lc, ly)
            low = ly <= ymin[lc]+1
            by, bz, bx, bc = ly[low], lz[low], lx[low], lc[low]
            below = np.clip(by-1, 0, None)
            bl_tp = TP[below, bz, bx]; bl_sup = SUP[below, bz, bx]; bl_w = W[below, bz, bx]
            gap = ~bl_tp & ~bl_sup & ~bl_w & (by > 0)
            gapc = np.unique(bc[gap]); newc = nnew[gapc] > 0
            res['밑빈칸_덩어리_새'] += int(newc.sum()); res['밑빈칸_칸'] += int(gap.sum())
            okc = np.zeros(n+1, bool); okc[gapc[newc]] = True
            for j in np.nonzero(gap & okc[bc])[0]:
                gxw, gzw = int(bx[j]+X0), int(bz[j]+Z0)
                if tx <= gxw < tx+T and tz <= gzw < tz+T: FIXG.append((gxw, int(by[j]+ylo-64), gzw, io.REG.keys[v[by[j], bz[j], bx[j]]], io.REG.keys[v[by[j]-1, bz[j], bx[j]]]))
            for c in gapc[newc][:50]:
                m = gap & (bc == c); j = np.nonzero(m)[0][0]
                if len(sites['밑빈칸']) < 600: sites['밑빈칸'].append((int(bx[j]+X0), int(by[j]+ylo-64), int(bz[j]+Z0), int(m.sum()), int(nlog[c])))
            # 물
            sidew = np.zeros(len(by), bool)
            for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                zz_ = np.clip(bz+dz_, 0, Zn-1); xx_ = np.clip(bx+dx_, 0, Xn-1); sidew |= W[by, zz_, xx_]
            wet = (bl_w | sidew) & ~bl_tp
            wetc = np.unique(bc[wet]); wnew = wetc[nnew[wetc] > 0]
            res['물줄기_덩어리_새'] += len(wnew)
            for c in wnew[:50]:
                j = np.nonzero(wet & (bc == c))[0][0]
                if len(sites['물줄기']) < 300: sites['물줄기'].append((int(bx[j]+X0), int(by[j]+ylo-64), int(bz[j]+Z0)))
            # 묻힘: 맨 아래 줄기 칸에서 위로 옆이 땅인 층 수
            base = ly == ymin[lc]
            bury = collections.Counter()
            for y_, z_, x_, c in zip(ly[base], lz[base], lx[base], lc[base]):
                dep = 0; y2 = y_
                while y2 < Hh and LG[y2, z_, x_]:
                    nb = [(z_+1, x_), (z_-1, x_), (z_, x_+1), (z_, x_-1)]
                    if not all(0 <= a < Zn and 0 <= b < Xn for a, b in nb): break
                    s = [SUP[y2, a, b] for a, b in nb]; lgn = [LG[y2, a, b] for a, b in nb]
                    if sum(s) >= 1 and all(p or q for p, q in zip(s, lgn)): dep += 1; y2 += 1
                    else: break
                bury[c] = max(bury[c], dep)
            for c, dep in bury.items():
                if dep >= 3 and nnew[c]:
                    res['묻힘3층_덩어리_새'] += 1
                    j = np.nonzero(base & (lc == c))[0][0]
                    if len(sites['묻힘']) < 300: sites['묻힘'].append((int(lx[j]+X0), int(ly[j]+ylo-64), int(lz[j]+Z0), dep))
                if dep >= 3 and not nnew[c]: res['묻힘3층_덩어리_옛'] += 1
        # 길 위 새 나무 칸(이 타일 안 칸만)
        ny, nz, nx = np.nonzero(NEW & TP)
        gx, gz = nx+X0, nz+Z0; inT = (gx >= tx) & (gx < tx+T) & (gz >= tz) & (gz < tz+T)
        ny, gx, gz = ny[inT], gx[inT], gz[inT]; yw = ny+ylo-64
        rs = SRC[gz, gx] > 0; rh = RH[gz, gx]
        onr = rs & (yw > rh) & (yw <= rh+6)
        res['길위6칸_새나무칸'] += int(onr.sum())
        for a, b, c in zip(gx[onr], yw[onr], gz[onr]): roadcells.append((int(a), int(b), int(c)))
        # 건물 곁 새 줄기
        nlg = log[v] & NEW
        ny, nz, nx = np.nonzero(nlg); gx, gz = nx+X0, nz+Z0; yw = ny+ylo-64
        inT = (gx >= tx) & (gx < tx+T) & (gz >= tz) & (gz < tz+T); gx, gz, yw = gx[inT], gz[inT], yw[inT]
        for bxx in INST:
            a0, b0, a1, b1, y0, y1 = bxx['box']
            m = (gx >= a0-2) & (gx <= a1+2) & (gz >= b0-2) & (gz <= b1+2) & (yw >= y0-2) & (yw <= y1+2)
            if m.any():
                res['건물2칸안_새줄기칸'] += int(m.sum()); sites['건물곁'].append((bxx['label'], bxx['n'], int(m.sum()), int(gx[m][0]), int(yw[m][0]), int(gz[m][0])))
        print(st, tx, tz, dict(res), flush=True)
# 길 칸 무리
if roadcells:
    rc = np.array(roadcells); g = collections.Counter(zip((rc[:, 0]//8*8).tolist(), (rc[:, 2]//8*8).tolist()))
    sites['길위_무리8칸'] = [(k[0], k[1], v) for k, v in g.most_common(60)]
    sites['길위_예'] = roadcells[:80]
json.dump(dict(뜬칸_걷기=FIXF, 밑빈칸_줄기칸과밑=FIXG), open(OUT/f'고칠칸_나무_{st}{"_전" if BEFORE else ""}.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(수=dict(res), 자리=sites), open(OUT/f'd3_나무_{st}{"_전" if BEFORE else ""}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝', st, dict(res))
