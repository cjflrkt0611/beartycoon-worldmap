"""03-2B3 동부·중앙 접경 적용: Editing/03-2B3_설계.npz·json 을 작업장 월드에 쓴다. 늘 백업/03-2B3/(= B3 적용 전 작업장, B1·B2 결과)에서 다시 만든다.
(백업/03-2/·백업/03-2B2/ 는 쓰지 않는다 — B1·B2 결과가 지워지므로)
순서(리전마다): 백업 해시 확인 → 볼륨 읽기(이웃 32칸 포함, 이웃도 백업본) → 나무 지우기(줄기·수관 통째) → 바닥 맨 위·노출면·받침(사암)·덮개
           → 나무 심기(로비 참나무 틀, 안 맞으면 되돌림) → 선인장(모래 위, 옆 4칸 빈칸일 때만) → 보존 칸 되돌림 → 바이옴 → 저장
보존(쓰지 않음): 지역 본체, 03-1 핵심층 3칸, 03-1 9차 열, B1·B2에서 바뀐 열, 바람 진입로·공사 흔적 둘레 16칸, 허용 36리전 밖, 유체 칸, 블록 엔티티 칸. 지형(지반 높이) 변경 0.
결과적으로 바뀐 청크가 없는 리전은 백업 바이트 그대로 둔다.
실행: python -I Source/03-2B3_적용.py [write] [only=r.6.5]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from b31_io import *
from b23_접경 import ALLOW
WRITE = 'write' in sys.argv
ONLY = [a.split('=')[1] for a in sys.argv if a.startswith('only=')]
WORLD = WS/'월드/BearTycoon_W07_6000'; REGION = WORLD/'dimensions/minecraft/overworld/region'
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/03-2B3'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)
Z = np.load(ED/'03-2B3_설계.npz'); J = json.loads((ED/'03-2B3_설계.json').read_text(encoding='utf8'))
NEWTOP = Z['newtop']; NEWCOV = Z['newcov']; BIOT = Z['biot']; B12 = Z['b12']; ENTRY16 = Z['entry16']
KEYS = J['KEYS']; BIONAMES = J['바이옴']; SWAP = J['교체']; CACT = J['선인장']; REGS = J['리전']
S0 = np.load(ED/'03-2B2_저장후판독.npz'); g0 = S0['g'].astype(np.int32)
own = np.load(ED/'03-2A_측정.npz')['own']; _dg = np.load(ED/'03-2A_진단.npz'); core = _dg['core31']; CHG9 = _dg['chg9']
H, W = g0.shape
AMR = set(ALLOW)
assert all(r[:-4] in AMR for r in REGS)
TPL = json.loads((ED/'03-2B3_나무틀.json').read_text(encoding='utf8'))
def key_state(k):
    if k in ('', 'AIR'): return AIR
    if '[' not in k: return REG.get(k)
    nm, rest = k.split('[', 1)
    return REG.get(nm, **dict(kv.split('=') for kv in rest[:-1].split(',')))
def rot_key(k, rot):
    if rot % 2 == 1 and 'axis=' in k:
        k = k.replace('axis=x', 'axis=#').replace('axis=z', 'axis=x').replace('axis=#', 'axis=z')
    return k
TPL_IDS = {kn: [[(b[0], b[1], b[2], b[3]) for b in t['블록']] for t in lst] for kn, lst in TPL.items()}
TPL_RAD = {kn: [t['반지름'] for t in lst] for kn, lst in TPL.items()}
KEYID = np.array([key_state(k) for k in KEYS], np.int32)
STATE_CACHE = {}
def tstate(k, rot):
    kk = (k, rot % 4)
    if kk not in STATE_CACHE: STATE_CACHE[kk] = key_state(rot_key(k, rot))
    return STATE_CACHE[kk]
for _kn, _lst in TPL_IDS.items():
    for _t in _lst:
        for (_, _, _, _k) in _t:
            for _r in range(4): tstate(_k, _r)
S = lambda n, **p: REG.get(n, **p)
DIRT, CDIRT = S('dirt'), S('coarse_dirt')
SANDSTONE, RSANDSTONE = S('sandstone'), S('red_sandstone')
CACTUS = S('cactus', age='0')
SAND_ID, RSAND_ID = S('sand'), S('red_sand')
PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony',
         'lilac', 'sunflower', 'bush', 'vine', 'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern', 'campfire', 'rail',
         'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner', 'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate',
         'frogspawn', 'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter', 'cactus_flower', 'firefly', 'shroomlight')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb', 'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus',
               'fire', 'soul_fire', 'light'}
SOFT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'bush', 'leaf_litter', 'dandelion', 'poppy',
        'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'lily_of_the_valley',
        'lilac', 'rose_bush', 'peony', 'sunflower', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'firefly_bush'}
DOUBLE = {'tall_grass', 'large_fern', 'lilac', 'rose_bush', 'peony', 'sunflower'}
def kind_of(n):
    if n.endswith('air'): return 0
    if n in ('water', 'lava', 'bubble_column'): return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3
ROCKSET = {'stone', 'andesite', 'cobblestone', 'gravel', 'terracotta'}
SOFTGROUND = {'dirt', 'grass_block', 'podzol', 'coarse_dirt', 'rooted_dirt', 'moss_block'}
def tables():
    nm = REG.names; ks = REG.keys
    kind = np.array([kind_of(n) for n in nm], np.int8)
    islog = np.array([(n.endswith('_log') or n.endswith('_wood')) for n in nm])
    isleaf = np.array(['leaves' in n for n in nm])
    soft = np.array([n in SOFT for n in nm]); dbl = np.array([n in DOUBLE for n in nm])
    rock = np.array([n in ROCKSET for n in nm]); softg = np.array([n in SOFTGROUND for n in nm])
    snowl = np.array([n == 'snow' for n in nm]); vine = np.array([n in ('vine', 'cocoa', 'bee_nest') for n in nm])
    fluid = np.array([(n in ('water', 'lava', 'bubble_column')) or ('waterlogged=true' in k) for n, k in zip(nm, ks)])
    lava = np.array([n == 'lava' for n in nm])
    fall = np.array([n in ('sand', 'red_sand', 'gravel') for n in nm])
    return kind, islog, isleaf, soft, dbl, rock, softg, snowl, vine, fluid, lava, fall
# ---------------- 백업 확인(B3 적용 전 작업장 해시) ----------------
REF = {}
for l in (QA/'리전해시_작업장월드.txt').read_text(encoding='utf8').splitlines():
    p_ = l.split('\t')
    if p_[0].startswith('region/'): REF[p_[0][7:]] = p_[2]
for rn in REGS:
    if not (BK/rn).exists(): raise SystemExit(f'{rn}: 백업/03-2B3 에 없다 — 먼저 Source/03-2B3_백업.py')
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != REF.get(rn): raise SystemExit(f'{rn}: 백업이 B3 적용 전 작업장 해시와 다르다 — 중단')
log('백업 확인', len(REGS))
RESTORE = [p_.name for p_ in sorted(BK.glob('*.mca')) if p_.name not in REGS]
if WRITE:
    for rn in RESTORE: shutil.copy2(BK/rn, REGION/rn)
YLO, YHI = 30, 320; NY = YHI-YLO; OFF = YLO+64; HALO = 32
presM = (own > 0) | core | B12 | CHG9 | ENTRY16
AMm = np.zeros((H, W), bool)
for r in ALLOW:
    a, b = map(int, r.split('.')[1:3]); AMm[b*512:(b+1)*512, a*512:(a+1)*512] = True
STATS = dict(리전={}, 되돌린리전=RESTORE, 나무={}, 선인장={})
SWX = np.array([s['x'] for s in SWAP]); SWZ = np.array([s['z'] for s in SWAP])
TREE_LOG = {}; CACT_LOG = {}
for rn in REGS:
    rx, rz = map(int, rn.split('.')[1:3])
    if ONLY and f'r.{rx}.{rz}' not in ONLY: continue
    X0, Z0 = rx*512-HALO, rz*512-HALO; Wn = 512+2*HALO
    vol = np.full((NY, Wn, Wn), -1, np.int32); roots = {}; raws = {}
    for czz in range((Z0)//16, (Z0+Wn)//16):
        for cxx in range((X0)//16, (X0+Wn)//16):
            if cxx < 0 or czz < 0 or cxx >= 375 or czz >= 375: continue
            rxx, rzz = cxx//32, czz//32; pn = f'r.{rxx}.{rzz}.mca'
            if pn not in raws:
                src = BK/pn if (BK/pn).exists() else REGION/pn
                raws[pn] = src.read_bytes() if src.exists() else None
            if raws[pn] is None: continue
            b = payload(raws[pn], 32*(czz % 32)+cxx % 32)
            if b is None: continue
            nm_, root = parse(b)
            v = chunk_volume(root)
            lz0, lx0 = czz*16-Z0, cxx*16-X0
            vol[:, lz0:lz0+16, lx0:lx0+16] = v[OFF:OFF+NY]
            if (rxx, rzz) == (rx, rz):
                be = {(gint(e, 'x'), gint(e, 'y'), gint(e, 'z')) for e in root['block_entities'][1][1]}
                roots[(cxx, czz)] = (nm_, root, v, be)
    loaded = vol[0] >= 0
    V = vol.copy(); V[V < 0] = AIR
    Vold = V.copy()
    KIND, ISLOG, ISLEAF, SOFTT, DBL, ROCKT, SOFTG, SNOWL, VINE, FLUID, LAVA, FALL = tables()
    isg = KIND[V] == 3
    G = np.where(isg.any(0), NY-1-np.argmax(isg[::-1], axis=0), -1)+YLO
    def crop(a, fill=0):
        out = np.full((Wn, Wn), fill, a.dtype)
        zi = slice(max(Z0, 0)-Z0, min(Z0+Wn, H)-Z0); xi = slice(max(X0, 0)-X0, min(X0+Wn, W)-X0)
        out[zi, xi] = a[max(Z0, 0):min(Z0+Wn, H), max(X0, 0):min(X0+Wn, W)]
        return out
    gg0 = crop(g0, -64); ntop = crop(NEWTOP); ncov = crop(NEWCOV)
    pres = crop(presM, True) | ~crop(AMm, False) | ~loaded
    act = ((ntop > 0) | (ncov > 0)) & loaded
    mism = act & (G != gg0)
    st = dict(바꿀열=int(act[HALO:-HALO, HALO:-HALO].sum()), 판독불일치열=int(mism.sum()))
    if mism.sum() > max(30, act.sum()*0.001):
        mz, mx = np.nonzero(mism)
        raise SystemExit(f'{rn}: 지반이 판독과 다르다 {int(mism.sum())} 예 {[(int(a+X0), int(b+Z0), int(G[b, a]), int(gg0[b, a])) for a, b in list(zip(mx, mz))[:6]]}')
    act &= ~mism
    own_ = np.zeros((Wn, Wn), bool); own_[HALO:HALO+512, HALO:HALO+512] = True
    # ---------- 나무 지우기 ----------
    sel = np.nonzero((SWX >= X0+8) & (SWX < X0+Wn-8) & (SWZ >= Z0+8) & (SWZ < Z0+Wn-8))[0] if len(SWAP) else np.zeros(0, int)
    removed = {}
    nskip = dict(줄기여럿=0, 상자끝=0, 물잠김잎=0, 밑동없음=0, 보존칸=0)
    for i in sel:
        s_ = SWAP[i]
        lx, lz = s_['x']-X0, s_['z']-Z0; y0 = s_['y']+1-YLO
        bz0, bz1, bx0, bx1 = lz-8, lz+9, lx-8, lx+9
        sub = V[max(y0-1, 0):min(y0+42, NY), bz0:bz1, bx0:bx1]
        L = ISLOG[sub]; F = ISLEAF[sub]
        yb = 1 if y0 >= 1 else 0
        base = np.zeros_like(L); base[yb, 6:11, 6:11] = L[yb, 6:11, 6:11]
        if not base.any(): nskip['밑동없음'] += 1; continue
        lab, n = ndi.label(L, structure=np.ones((3, 3, 3)))
        ks = np.unique(lab[base]); ks = ks[ks > 0]
        if len(ks) != 1: nskip['줄기여럿'] += 1; continue
        comp = lab == ks[0]
        g0l = ndi.label(L[yb])[0]; u = np.unique(g0l[comp[yb]]); u = u[u > 0]
        if len(u) != 1 or comp[:yb].any(): nskip['줄기여럿'] += 1; continue
        if comp[:, [0, -1], :].any() or comp[:, :, [0, -1]].any() or comp[-1].any(): nskip['상자끝'] += 1; continue
        dd, ind = ndi.distance_transform_edt(~L, return_indices=True)
        lv = F & (lab[ind[0], ind[1], ind[2]] == ks[0]) & (dd <= 6)
        if FLUID[sub][lv | comp].any(): nskip['물잠김잎'] += 1; continue
        rm = comp | lv
        above = np.zeros_like(rm); above[1:] = rm[:-1]
        rm |= above & SNOWL[sub]
        rm |= ndi.binary_dilation(rm, iterations=1) & VINE[sub]
        yy, zz, xx = np.nonzero(rm)
        yy = yy+max(y0-1, 0); zz = zz+bz0; xx = xx+bx0
        if pres[zz, xx].any(): nskip['보존칸'] += 1; continue
        removed[i] = (yy, zz, xx, V[yy, zz, xx].copy())
        V[yy, zz, xx] = AIR
    HN = G.copy()
    # ---------- 바닥 맨 위·노출면·받침·덮개 ----------
    ew = act & ~pres
    hz, hx = np.nonzero(ew & (ntop > 0))
    yi = HN[hz, hx]-YLO
    tops = KEYID[ntop[hz, hx]]
    below = V[np.maximum(yi-1, 0), hz, hx]
    cur = V[yi, hz, hx]
    okt = KIND[cur] == 3
    # 모래·붉은 모래·자갈 아래가 공기(또는 풀)면 사암으로 받친다. 아래가 물이면 그 열은 바꾸지 않는다
    fallt = FALL[tops]
    belowfluid = FLUID[below]
    okt &= ~(fallt & belowfluid)
    need_sup = okt & fallt & (KIND[below] != 3)
    sup_id = np.where(tops == RSAND_ID, RSANDSTONE, SANDSTONE)
    V[np.maximum(yi-1, 0)[need_sup], hz[need_sup], hx[need_sup]] = sup_id[need_sup]
    V[yi[okt], hz[okt], hx[okt]] = tops[okt]
    st['바닥_바꾼열'] = int(okt.sum()); st['사암받침'] = int(need_sup.sum()); st['아래물이라_안바꿈'] = int((fallt & belowfluid).sum())
    hnf = HN.astype(np.int32); nbmin = hnf.copy()
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): nbmin = np.minimum(nbmin, np.roll(hnf, sh, (0, 1)))
    rk = okt & ROCKT[tops] & ~FALL[tops]           # 돌·안산암·조약돌·테라코타: 드러난 옆면도 같은 재질(흙 옆면이 보이지 않게)
    nf = 0
    for z_, x_, t_, y_ in zip(hz[rk], hx[rk], tops[rk], yi[rk]):
        lo = int(nbmin[z_, x_])-YLO
        if y_-lo < 2: continue
        for yy in range(max(lo+1, y_-8), y_):
            if SOFTG[V[yy, z_, x_]]: V[yy, z_, x_] = t_; nf += 1
    st['노출면_블록'] = nf
    cz_, cx_ = np.nonzero(ew & (ncov > 0))
    yc = HN[cz_, cx_]+1-YLO
    okc = (yc >= 1) & (yc < NY-1)
    cz_, cx_, yc = cz_[okc], cx_[okc], yc[okc]
    curc = V[yc, cz_, cx_]
    newc = KEYID[ncov[cz_, cx_]]
    can = (curc == AIR) | SOFTT[curc]
    can &= KIND[V[yc-1, cz_, cx_]] == 3
    up = V[yc+1, cz_, cx_]
    clr_up = can & DBL[curc] & DBL[up]             # 두 칸 풀 윗부분(이름으로 판정)
    V[yc[clr_up]+1, cz_[clr_up], cx_[clr_up]] = AIR
    V[yc[can], cz_[can], cx_[can]] = newc[can]
    st['덮개_바꾼칸'] = int((can & (curc != newc)).sum()); st['두칸풀_윗부분지움'] = int(clr_up.sum())
    # ---------- 나무 심기 ----------
    KIND, ISLOG, ISLEAF, SOFTT, DBL, ROCKT, SOFTG, SNOWL, VINE, FLUID, LAVA, FALL = tables()
    planted = 0; restored = 0; PL = []
    for i in sel:
        s_ = SWAP[i]
        if i not in removed: continue
        lx, lz = s_['x']-X0, s_['z']-Z0
        base = int(HN[lz, lx])+1-YLO
        kn = s_['틀종류']; rot = s_['회전']
        order = list(s_['틀후보'])+[o for o in np.argsort(TPL_RAD[kn]).tolist() if o not in s_['틀후보']][:6]
        done = False
        for ti in order:
            cells = []; ok = True
            for (dx, dy, dz, k) in TPL_IDS[kn][ti]:
                for _ in range(rot): dx, dz = -dz, dx
                tz_, tx_, ty_ = lz+dz, lx+dx, base+dy
                if not (0 <= tz_ < Wn and 0 <= tx_ < Wn and 0 <= ty_ < NY) or pres[tz_, tx_]: ok = False; break
                c = V[ty_, tz_, tx_]
                if not (c == AIR or (KIND[c] == 1 and not ISLOG[c] and not ISLEAF[c])): ok = False; break
                if ty_ <= HN[tz_, tx_]-YLO: ok = False; break
                cells.append((ty_, tz_, tx_, tstate(k, rot)))
            if ok:
                for ty_, tz_, tx_, sid in cells: V[ty_, tz_, tx_] = sid
                gb = V[base-1, lz, lx]
                if REG.names[gb] in ('snow_block', 'ice', 'packed_ice', 'gravel', 'mud', 'sand', 'red_sand'): V[base-1, lz, lx] = DIRT
                for (ty_, tz_, tx_, sid) in cells:
                    if ty_+1 < NY and DBL[V[ty_+1, tz_, tx_]] and not DBL[sid]: V[ty_+1, tz_, tx_] = AIR
                planted += 1; done = True; PL.append([s_['x'], int(HN[lz, lx]), s_['z'], kn, int(ti)])
                TREE_LOG[i] = ('심음', kn, int(ti))
                break
        if not done:
            yy, zz, xx, vv = removed[i]; V[yy, zz, xx] = vv; restored += 1; TREE_LOG.setdefault(i, ('되돌림',))
    st.update(나무_지움=len(removed), 나무_심음=planted, 나무_자리없어되돌림=restored, 나무_건너뜀=nskip)
    # ---------- 선인장 ----------
    ncact = 0; cskip = 0
    for ci, c_ in enumerate(CACT):
        lx, lz = c_['x']-X0, c_['z']-Z0
        if not (HALO <= lz < HALO+512 and HALO <= lx < HALO+512): continue
        if pres[lz, lx]: cskip += 1; CACT_LOG[ci] = '보존칸'; continue
        yb = int(HN[lz, lx])-YLO
        if V[yb, lz, lx] not in (SAND_ID, RSAND_ID): cskip += 1; CACT_LOG[ci] = '모래아님'; continue
        hgt = int(c_['높이']); ok = True
        for k in range(1, hgt+1):
            y_ = yb+k
            if y_ >= NY-1: ok = False; break
            c = V[y_, lz, lx]
            if not (c == AIR or (SOFTT[c] and not DBL[c])): ok = False; break
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n_ = V[y_, lz+dz, lx+dx]
                if KIND[n_] == 3 or LAVA[n_] or ISLOG[n_] or ISLEAF[n_]: ok = False; break
            if not ok: break
        if ok and V[yb+hgt+1, lz, lx] != AIR and not SOFTT[V[yb+hgt+1, lz, lx]]: ok = False
        if not ok: cskip += 1; CACT_LOG[ci] = '옆칸막힘'; continue
        for k in range(1, hgt+1): V[yb+k, lz, lx] = CACTUS
        if SOFTT[V[yb+hgt+1, lz, lx]]: V[yb+hgt+1, lz, lx] = AIR
        ncact += 1; CACT_LOG[ci] = '심음'
    st.update(선인장_심음=ncact, 선인장_건너뜀=cskip)
    # ---------- 되돌림(보존·유체·엔티티·범위 밖) ----------
    keep = np.broadcast_to((pres | ~own_)[None], V.shape) | FLUID[Vold]
    nrev = int(((V != Vold) & keep).sum())
    V = np.where(keep, Vold, V)
    for (cxx, czz), (_, _, _, be) in roots.items():
        for (x, y, z) in be:
            yi_, lz, lx = y-YLO, z-Z0, x-X0
            if 0 <= yi_ < NY and V[yi_, lz, lx] != Vold[yi_, lz, lx]: V[yi_, lz, lx] = Vold[yi_, lz, lx]; nrev += 1
    st['되돌린블록'] = nrev
    # ---------- 줄기·수관 검사(교체 상자 안, 전후) ----------
    orph = [0, 0]; bare = [0, 0]
    for i in sel:
        s_ = SWAP[i]; lx, lz = s_['x']-X0, s_['z']-Z0
        if not (HALO <= lz < HALO+512 and HALO <= lx < HALO+512): continue
        y0 = s_['y']+1-YLO
        for k_, VV in enumerate((Vold, V)):
            sub = VV[max(y0-2, 0):min(y0+42, NY), max(lz-14, 0):lz+15, max(lx-14, 0):lx+15]
            L = ISLOG[sub]; F = ISLEAF[sub]
            if not L.any():
                inner = F[:, 6:-6, 6:-6].sum() if F.shape[1] > 12 else F.sum(); orph[k_] += int(inner); continue
            dd = ndi.distance_transform_edt(~L)
            o = F & (dd > 6); orph[k_] += int(o[:, 6:-6, 6:-6].sum())
            lab, n = ndi.label(L, structure=np.ones((3, 3, 3)))
            if n:
                df = ndi.distance_transform_edt(~F) if F.any() else np.full(L.shape, 99.0)
                mind = ndi.minimum(df, lab, np.arange(1, n+1))
                cz = ndi.center_of_mass(L, lab, np.arange(1, n+1))
                for m_, c_ in zip(mind, cz):
                    if m_ > 2 and 6 <= c_[1] < sub.shape[1]-6 and 6 <= c_[2] < sub.shape[2]-6: bare[k_] += 1
    st['수관없는잎_전후'] = orph; st['잎없는줄기_전후'] = bare
    # ---------- 청크 쓰기(블록 + 바이옴) ----------
    patches = {}; nblk = 0; nbcell = 0
    for (cxx, czz), (name, root, v, be) in roots.items():
        lz0, lx0 = czz*16-Z0, cxx*16-X0
        nv = v.copy(); nv[OFF:OFF+NY] = V[:, lz0:lz0+16, lx0:lx0+16]
        delta = nv != v
        bold = chunk_biomes(root); bnew = bold.copy()
        tg = BIOT[czz*4:czz*4+4, cxx*4:cxx*4+4]
        if tg.shape == (4, 4) and (tg >= 0).any():
            hcol = HN[lz0:lz0+16, lx0:lx0+16]
            for bz in range(4):
                for bx_ in range(4):
                    t_ = int(tg[bz, bx_])
                    if t_ < 0: continue
                    if pres[lz0+bz*4:lz0+bz*4+4, lx0+bx_*4:lx0+bx_*4+4].any(): continue
                    bid = BIO.get(BIONAMES[t_])
                    gmin = int(hcol[bz*4:bz*4+4, bx_*4:bx_*4+4].min())
                    c0 = max(0, (gmin-8+64)//4)
                    for c in range(c0, 96):
                        n_, k_ = c//4, (c % 4)*16+bz*4+bx_
                        if bold[n_, k_] >= 0 and bnew[n_, k_] != bid: bnew[n_, k_] = bid; nbcell += 1
        if not delta.any() and (bnew == bold).all(): continue
        nblk += int(delta.sum())
        if delta.any():
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]
                    root[tag] = (9, (et, [e for e in arr if not delta[gint(e, 'y')+64, gint(e, 'z') % 16, gint(e, 'x') % 16]]))
            store_volume(root, nv, v)
            top_ = 384-np.argmax((nv != AIR)[::-1], axis=0); top_[~(nv != AIR).any(0)] = 0
            root['Heightmaps'][1]['WORLD_SURFACE'] = (12, pack_heightmap(top_))
        store_biomes(root, bnew, bold)
        patches[32*(czz % 32)+cxx % 32] = serialize(name, root)
    st.update(바뀐청크=len(patches), 바뀐블록=nblk, 바이옴_바꾼칸=nbcell)
    if WRITE and patches:
        write_region(REGION/rn, raws[rn], patches)
        st['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
    elif WRITE and not patches:
        shutil.copy2(BK/rn, REGION/rn); st['저장'] = '바뀐 청크 없음(백업 그대로)'
    STATS['리전'][rn] = st
    (ED/f'03-2B3_심은나무_{rn}.json').write_text(json.dumps(PL), encoding='utf8')
    log(rn, json.dumps(st, ensure_ascii=False))
    del vol, V, Vold
STATS['나무'] = {str(k): v for k, v in TREE_LOG.items()}
STATS['선인장'] = {str(k): v for k, v in CACT_LOG.items()}
(QA/('03-2B3_적용_기록.json' if WRITE else '03-2B3_적용_시험.json')).write_text(json.dumps(STATS, ensure_ascii=False, indent=1), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
