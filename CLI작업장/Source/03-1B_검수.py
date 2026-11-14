"""03-1B 검수: 저장한 작업장 월드를 다시 읽어 백업(원본)과 대조한다. 월드는 읽기만 한다.
출력: QA/03-1B_검수.json, Editing/03-1B_저장후지도.npz (렌더용)
실행: python -I Source/03-1B_검수.py
"""
import sys, json, time, hashlib
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, breadth_first_order, dijkstra
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
ED = WS/'Editing'; BK = WS/'백업/03-1'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)
REC = json.loads((QA/'03-1B_적용_기록.json').read_text(encoding='utf8'))
REGS = list(REC['리전'])
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(np.int32); sea = z['sea']
H, W = g0.shape
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; pnames = list(pm['names'])
h6 = np.load(ED/'03-1A_설계높이_9차.npy').astype(np.int32)          # 9차 높이장(변수 이름은 그대로)
AX = np.load(ED/'03-1A_설계6_보조.npz'); RAMP_OLD = AX['ramp']; RAMP = np.zeros_like(RAMP_OLD)   # 8차부터: 경사로 폐기
A8 = np.load(ED/'03-1A_설계9_보조.npz'); RANGE = A8['range']
EXP9 = json.loads((ED/'03-1A_탐험_9차.json').read_text(encoding='utf8'))
MK = [pm[f'm{i}'] for i in range(13)]
UNLOCK = (MK[8] | MK[10]) & (h6 != g0) & ~(MK[0] | MK[1] | MK[2] | MK[3] | MK[4] | MK[5] | MK[6] | MK[7] | MK[9] | MK[11] | MK[12])
A7 = np.load(ED/'03-1A_설계7_보조.npz')
D7 = json.loads((ED/'03-1A_설계수치_설계7.json').read_text(encoding='utf8'))
CAVESET = {(x, y, zc) for c in D7['해식동_칸'] for (x, zc, y0, y1) in c for y in range(y0, y1+1)}
CV = EXP9['은신동굴']; CAVE9SET = {(x, y, zc) for x, zc in CV['칸'] for y in range(CV['공기Y'][0], CV['공기Y'][1]+1)}
CAVESET |= CAVE9SET
CHG = h6 != g0
OUT = {}

PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose',
         'peony', 'lilac', 'sunflower', 'bush', 'vine', 'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner', 'head', 'skull', 'pane', 'bars', 'chain', 'door',
         'trapdoor', 'pressure_plate', 'frogspawn', 'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter', 'cactus_flower', 'firefly')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb', 'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light'}
def kind_of(n):
    if n.endswith('air'): return 0
    if n in ('water', 'lava', 'bubble_column'): return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3
def tables():
    nm = REG.names
    return (np.array([kind_of(n) for n in nm], np.int8), np.array([('leaves' in n) or n.endswith('_log') or n.endswith('_wood') for n in nm]),
            np.array([n.endswith('_log') or n.endswith('_wood') for n in nm]), np.array(['leaves' in n for n in nm]),
            np.array([n in ('water', 'lava') or 'waterlogged=true' in k for n, k in zip(nm, REG.keys)]),
            np.array([n.endswith('_wall') for n in nm]))

Wg = 12*512
GA = np.full((H, Wg), -64, np.int16); GB = GA.copy(); TA = GA.copy(); TB = GA.copy()
TIDA = np.zeros((H, Wg), np.int32); TIDB = TIDA.copy(); GIDA = TIDA.copy(); GIDB = TIDA.copy()
WALKA = GA.copy()                                  # 걷는 면 = 가장 높은 단단한 블록(지반·벽·통나무·잎 제외)
PRESDIFF = 0; UNLOCKDIFF = 0; BIOCHG = np.zeros((H//4, Wg//4), bool); BIOCNT = {}; FLUIDDIFF = np.zeros((H, Wg), bool); MODCOL = np.zeros((H, Wg), bool)
FLOAT = []; HOLE = []; LEAK_NEW = []; ORPH = dict(전=dict(줄기없는수관=0, 수관없는줄기=0), 후=dict(줄기없는수관=0, 수관없는줄기=0)); ORPH_POS = []
nchunks = 0; nmod = 0; CAVE_AIR = []

def maps(v, KIND, TREE):
    nonair = v != AIR
    k = KIND[v]
    isg = k == 3
    g = np.where(isg.any(0), 383-np.argmax(isg[::-1], 0), 0)-64
    t = np.where(nonair.any(0), 383-np.argmax(nonair[::-1], 0), 0)-64
    tid = np.take_along_axis(v, (t+64)[None], 0)[0]; gid = np.take_along_axis(v, (g+64)[None], 0)[0]
    return g, t, tid, gid

def sparse_comp(coords, Wn):
    key = (coords[:, 0].astype(np.int64)*Wn+coords[:, 1])*Wn+coords[:, 2]
    order = np.argsort(key); ks = key[order]; src = []; dst = []
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy, dz, dx) <= (0, 0, 0): continue
                nk = ks+(dy*Wn+dz)*Wn+dx; j = np.clip(np.searchsorted(ks, nk), 0, len(ks)-1); m = ks[j] == nk
                src.append(np.nonzero(m)[0]); dst.append(j[m])
    s = np.concatenate(src); d = np.concatenate(dst); n = len(ks)
    _, lab = connected_components(coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(n, n)), directed=False)
    out = np.empty(n, np.int64); out[order] = lab
    return out

for rname in REGS:
    rx, rz = map(int, rname.split('.')[1:3])
    ra = (REGION/rname).read_bytes(); rb = (BK/rname).read_bytes()
    VA = {}; VB = {}; rootA_ = {}; rootB_ = {}
    for i in range(1024):
        pa = payload(ra, i); pb = payload(rb, i)
        if pa is None: continue
        _, root = parse(pa); va = chunk_volume(root)
        cx, cz = gint(root, 'xPos'), gint(root, 'zPos')
        VA[(cx, cz)] = va
        if pa != pb:
            rootA_[(cx, cz)] = root
            _, rootb = parse(pb); VB[(cx, cz)] = chunk_volume(rootb); rootB_[(cx, cz)] = rootb
        else:
            VB[(cx, cz)] = va
        nchunks += 1
    KIND, TREE, LOG, LEAF, FLU, WALL = tables()
    for (cx, cz), va in VA.items():
        vb = VB[(cx, cz)]
        zs, xs = slice(cz*16, cz*16+16), slice(cx*16, cx*16+16)
        g, t, tid, gid = maps(va, KIND, TREE)
        GA[zs, xs] = g; TA[zs, xs] = t; TIDA[zs, xs] = tid; GIDA[zs, xs] = gid
        solid = (KIND[va] == 3) & ~TREE[va]
        WALKA[zs, xs] = np.where(solid.any(0), 383-np.argmax(solid[::-1], 0), 0)-64
        if va is vb:
            GB[zs, xs] = g; TB[zs, xs] = t; TIDB[zs, xs] = tid; GIDB[zs, xs] = gid; continue
        nmod += 1
        gb, tb, tidb, gidb = maps(vb, KIND, TREE)
        GB[zs, xs] = gb; TB[zs, xs] = tb; TIDB[zs, xs] = tidb; GIDB[zs, xs] = gidb
        delta = va != vb; dcol = delta.any(0); MODCOL[zs, xs] = dcol
        if cz*16 < H:
            PRESDIFF += int((dcol & pres[zs, xs] & ~UNLOCK[zs, xs]).sum()); UNLOCKDIFF += int((dcol & UNLOCK[zs, xs]).sum())
        BIOA = chunk_biomes(rootA_[(cx, cz)]); BIOB = chunk_biomes(rootB_[(cx, cz)]) if (cx, cz) in rootB_ else BIOA
        bd = (BIOA != BIOB)
        if bd.any():
            col = bd.reshape(24, 4, 4, 4).any((0, 1))                       # (z4, x4)
            BIOCHG[cz*4:cz*4+4, cx*4:cx*4+4] |= col
            for t_ in np.unique(BIOA[bd]): BIOCNT[BIO.names[t_]] = BIOCNT.get(BIO.names[t_], 0)+int(((BIOA == t_) & bd).sum())
        fa = FLU[va]; fb = FLU[vb]
        FLUIDDIFF[zs, xs] = (fa != fb).any(0) | ((fa & (va != vb)).any(0))
        # 떠 있는 블록: 바뀐 열에서 지반+1 위에 있는 나무 아닌 블록
        ys = np.arange(384)[:, None, None]-64
        above = ys > (g[None]+1)
        fl = above & (va != AIR) & ~TREE[va] & dcol[None]
        if fl.any():
            for (yy, zz_, xx_) in zip(*np.nonzero(fl)):
                FLOAT.append([cx*16+int(xx_), int(yy)-64, cz*16+int(zz_), REG.keys[int(va[yy, zz_, xx_])]])
        # 지반 속 빈칸: 바뀐 블록 중 지반 아래 공기
        hole = delta & (va == AIR) & (ys < g[None])
        for (yy, zz_, xx_) in zip(*np.nonzero(hole)):
            p_ = (cx*16+int(xx_), int(yy)-64, cz*16+int(zz_))
            if p_ in CAVESET: CAVE_AIR.append(list(p_)); continue        # 해식동(의도한 빈칸)
            HOLE.append(list(p_))
        # 유체 누수: 유체 칸 옆(수평·아래)이 공기 — 새로 생긴 것만
        def leaks(v):
            f = FLU[v] & (KIND[v] == 2)
            open_ = (v == AIR) | ((KIND[v] == 1) & ~TREE[v])
            res = np.zeros_like(f)
            res[1:] |= f[1:] & open_[:-1]
            res[:, 1:] |= f[:, 1:] & open_[:, :-1]; res[:, :-1] |= f[:, :-1] & open_[:, 1:]
            res[:, :, 1:] |= f[:, :, 1:] & open_[:, :, :-1]; res[:, :, :-1] |= f[:, :, :-1] & open_[:, :, 1:]
            return res
        ln = leaks(va) & ~leaks(vb)
        for (yy, zz_, xx_) in zip(*np.nonzero(ln)):
            LEAK_NEW.append([cx*16+int(xx_), int(yy)-64, cz*16+int(zz_)])
    # 줄기·수관 짝: 리전 안 나무 블록 성분(리전 경계 16칸 여유는 같은 리전 안만), 바뀐 청크에 닿는 성분만 센다
    for tag, VV in (('후', VA), ('전', VB)):
        cs = []
        for (cx, cz), v in VV.items():
            if not MODCOL[cz*16:cz*16+16, cx*16:cx*16+16].any() and VA[(cx, cz)] is VB[(cx, cz)]:
                # 바뀌지 않은 청크도 이웃 성분 연결을 위해 넣되, 바뀐 청크와 붙어 있는 것만
                if not any(((cx+a, cz+b) in VV and VA.get((cx+a, cz+b)) is not VB.get((cx+a, cz+b))) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    continue
            tm = TREE[v]
            yy, zz_, xx_ = np.nonzero(tm)
            if len(yy): cs.append(np.stack([yy, zz_+cz*16-rz*512, xx_+cx*16-rx*512, LOG[v[yy, zz_, xx_]].astype(int),
                                             np.full(len(yy), int(VA[(cx, cz)] is not VB[(cx, cz)]))], 1))
        if not cs: continue
        c = np.concatenate(cs); lab = sparse_comp(c[:, :3], 512)
        n = lab.max()+1
        nlog = np.bincount(lab, weights=c[:, 3], minlength=n); nall = np.bincount(lab, minlength=n)
        inmod = np.bincount(lab, weights=c[:, 4], minlength=n) > 0
        # 리전 가장자리(1칸 안)에 닿는 성분은 옆 리전으로 이어질 수 있어 빼고 센다
        edge = np.bincount(lab, weights=((c[:, 1] <= 0) | (c[:, 1] >= 511) | (c[:, 2] <= 0) | (c[:, 2] >= 511)).astype(int), minlength=n) > 0
        a = inmod & ~edge & (nlog == 0); b = inmod & ~edge & (nlog == nall)
        ORPH[tag]['줄기없는수관'] += int(a.sum()); ORPH[tag]['수관없는줄기'] += int(b.sum())
        if tag == '후':
            for k in np.nonzero(a | b)[0][:20]:
                m = lab == k; ORPH_POS.append([int(c[m, 2].mean())+rx*512, int(c[m, 0].mean())-64, int(c[m, 1].mean())+rz*512, '수관만' if a[k] else '줄기만', int(m.sum())])
    log(rname, '청크', len(VA), '바뀐청크 누계', nmod)

G2 = GA[:, :W].astype(np.int32); GB2 = GB[:, :W].astype(np.int32)
OUT['청크'] = dict(읽은청크=nchunks, 바뀐청크=nmod)
# ---- 1. 저장한 지반 vs 6차 높이장 ----
chg_saved = GA[:, :W] != GB[:, :W]
diff = (G2 != h6) & (CHG | chg_saved)
OUTC_like = diff & (G2 > h6) & ~RAMP
lip = diff & RAMP & (G2 == h6+1)
lab, n = ndi.label(diff)
OUT['지반_6차와_다른열'] = dict(합계=int(diff.sum()), 경사로턱벽=int(lip.sum()), 바위노두등_올라온열=int((OUTC_like).sum()), 낮아진열=int((diff & (G2 < h6)).sum()),
                         무리=[[int(np.mean(np.nonzero(lab == i)[1])), int(np.mean(np.nonzero(lab == i)[0])), int((lab == i).sum()), int((G2-h6)[lab == i].max()), int((G2-h6)[lab == i].min())]
                              for i in np.argsort(-ndi.sum(diff, lab, range(1, n+1)))[:12]+1] if n else [])
OUT['설계변경열중_저장지반일치'] = dict(변경열=int(CHG.sum()), 일치=int((CHG & (G2 == h6)).sum()))
# ---- 2. 보존 마스크·유체·범위 밖 ----
OUT['보존마스크_블록변화_열'] = PRESDIFF
OUT['유체블록_변화열'] = int(FLUIDDIFF.sum())
OUT['바다칸_지반변화'] = int((chg_saved & sea).sum())
man = json.loads((QA/'03-1B_적용전_리전해시.json').read_text(encoding='utf8'))
now = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(REGION.glob('*.mca'))}
changed_files = sorted(k for k in now if man.get(k) != now[k])
OUT['바뀐리전파일'] = changed_files
OUT['허용리전밖_바뀐파일'] = [f for f in changed_files if int(f.split('.')[2]) > 3]
OUT['리전파일수_전후'] = [len(man), len(now)]
# ---- 3. 떠 있는 블록·빈칸·누수·나무 짝 ----
OUT['떠있는블록'] = dict(수=len(FLOAT), 예=FLOAT[:15])
OUT['지반속_새빈칸'] = dict(수=len(HOLE), 예=HOLE[:10])
OUT['해식동_공기칸(의도)'] = dict(수=len(CAVE_AIR), 설계칸=len(CAVESET))
# 해변(높이 그대로, 겉면만 바꿈) 칸: 지반 높이 변화 0 이어야 한다
BEACH = (A7['beach_r'] | A7['beach_s']) & (h6 == g0)
OUT['해변_재질만바꾼칸'] = dict(칸=int(BEACH.sum()), 지반높이변화=int((BEACH & (GA[:, :W] != GB[:, :W])).sum()), 바다칸=int((BEACH & sea).sum()))
OUT['유체누수_새로생긴칸'] = dict(수=len(LEAK_NEW), 예=LEAK_NEW[:15])
OUT['줄기수관짝(바뀐청크에닿는성분)'] = ORPH; OUT['짝없는성분_위치'] = ORPH_POS[:20]
log('지도·대조 끝')
# ---- 4. 보행: 저장한 걷는 면으로 ----
WK2 = WALKA[:, :W].astype(np.int32)
def route_check(pts):
    # 경사로 구간은 따로(벽을 막은 경로) 잰다: 이웃한 두 칸이 모두 경사로 밖일 때만 단차를 센다
    ys = np.array([WK2[p[1], p[0]] for p in pts]); rp = np.array([RAMP[p[1], p[0]] for p in pts])
    ok = ~rp[:-1] & ~rp[1:]; st = np.diff(ys)[ok]
    return dict(길이=len(pts), 경사로밖_칸쌍=int(ok.sum()), 오르막최대=int(st.max(initial=0)), 내리막최대=int(-st.min(initial=0)), 오르막2이상=int((st >= 2).sum()))
DONG = json.loads((ED/'03-1A_동선_9차.json').read_text(encoding='utf8'))
OUT['동선4_저장면보행'] = [dict(이름=r['이름'][:40], **route_check(r['좌표'])) for r in DONG['동선']]
# 머리 공간: 동선 칸의 걷는 면 위 2칸이 비었는가(눈층·풀은 통과)
def headroom(pts):
    bad = 0
    for x, zc, _ in pts:
        if TA[zc, x] > WK2[zc, x]+1 and not (TIDA[zc, x] in ()):
            # 맨 위 블록이 걷는 면+1보다 높으면: 나무(잎) 아래인지 확인
            bad += int(TA[zc, x] <= WK2[zc, x]+2)
    return bad
OUT['동선4_머리공간막힘칸'] = [headroom(r['좌표']) for r in DONG['동선']]
# 연결성: 핵심 상자, 오르기1·내리기3, 보존 마스크 칸도 포함(3차 길·다리 위를 걸을 수 있게)
BC = (slice(380, 1780), slice(4600, 6000))
def comp_labels(h):
    a = h[BC]; hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); S_ = []; D_ = []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; ok = (dd <= 1) & (dd >= -3)
            S_.append(idx[p][ok]); D_.append(idx[q][ok])
    s = np.concatenate(S_); d = np.concatenate(D_)
    _, lab = connected_components(coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N, N)), directed=True, connection='strong')
    return lab.reshape(hh, ww)
KEYPTS = {'3차 끝 패드': (4752, 1257), 'NW 다리 남끝': (4752, 1355), '3차 산맥길(Y224)': (4753, 1184), '백설 마루': (5079, 1045),
          'C1 동 언덕': (5110, 1425), '설산 마루(새 최고)': (4813, 931), '북봉': (4773, 747), '3차 산맥길 서쪽 끝(흙길)': (4669, 1206),
          'NW 고원 정상': (4770, 1566), 'P3 배수 골 해변': (5746, 1300),
          'P1 협곡 해변': tuple(DONG['길목보행'][0]['출발']), 'P2 만 해변': tuple(DONG['길목보행'][1]['출발']),
          '남쪽 전망 턱': tuple(EXP9['전망턱'][0]['중심']), '서쪽 전망 턱': tuple(EXP9['전망턱'][1]['중심']), '삼거리': (EXP9['삼거리']['X'], EXP9['삼거리']['Z']),
          '은신 동굴 앞마당': tuple(EXP9['샛길2']['경유'][1][k] for k in ('X', 'Z')), '얼음 호수 가': tuple(EXP9['샛길2']['경유'][2][k] for k in ('X', 'Z')),
          '등산로 출발(서쪽 분지)': tuple(EXP9['주등산로']['경유'][0][k] for k in ('X', 'Z'))}
WB = np.where(MODCOL[:, :W], WK2, np.maximum(GB2, -64))
for nm_, hh_ in (('전', None), ('후', WK2)):
    pass
ISWALL = np.array([n.endswith('_wall') or n.endswith('_fence') for n in REG.names])[TIDA[:, :W]]
WK2b = WK2+100*(ISWALL & RAMP)                     # 이번에 놓은 경사로 턱(벽)은 못 지나가게. 기존 3차 울타리는 그대로(전후 같음)
labA = comp_labels(WK2b)
# 경사로 위 걷기: 벽을 막은 걷는 면에서 C1 동끝 → NE 고원 정상 최소 경로(오르막 1까지만)
def walk_path(h, a, b, box):
    zs, xs = box; A = h[zs, xs]; hh, ww = A.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); S_ = []; D_ = []; C_ = []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = A[q]-A[p]; ok = (dd <= 1) & (dd >= -3)
            S_.append(idx[p][ok]); D_.append(idx[q][ok]); C_.append(np.ones(int(ok.sum())))
    G = coo_matrix((np.concatenate(C_), (np.concatenate(S_), np.concatenate(D_))), shape=(N, N)).tocsr()
    na = (a[1]-zs.start)*ww+(a[0]-xs.start); nb = (b[1]-zs.start)*ww+(b[0]-xs.start)
    dist, pred = dijkstra(G, indices=na, return_predecessors=True)
    if not np.isfinite(dist[nb]): return dict(연결=False)
    path = []; n = nb
    while n != na: path.append(n); n = pred[n]
    path.append(na); path = path[::-1]
    ys = np.array([A.flat[i] for i in path]); st = np.diff(ys)
    onramp = int(sum(RAMP[i//ww+zs.start, i % ww+xs.start] for i in path))
    return dict(연결=True, 길이=len(path), 오르막최대=int(st.max()), 내리막최대=int(-st.min()), 경사로칸=onramp)
OUT['옛NE경사로자리_벽블록칸'] = int((ISWALL & ndi.binary_dilation(RAMP_OLD, iterations=3)).sum())
OUT['옛NE경사로자리_저장지반'] = dict(최고Y=int(G2[ndi.binary_dilation(RAMP_OLD, iterations=3) & ~pres].max()), 고원정상까지_연결=walk_path(WK2, (5285, 1479), (5317, 1478), (slice(1380, 1620), slice(5200, 5400))).get('연결'))
# 8차: 변경 범위 최고 높이(저장 지반), 산맥 구역, 확장층 7차 동일, 바이옴
cs = chg_saved & ~(pres & ~UNLOCK)
i_ = np.argmax(np.where(cs, G2, -999)); OUT['변경범위_저장지반_최고'] = dict(X=int(i_ % W), Z=int(i_//W), Y=int(G2.flat[i_]), 기준=240, 통과=bool(G2.flat[i_] <= 240))
i_ = np.argmax(np.where(cs & ~((TIDA[:, :W] > -1) & False), WK2, -999)); OUT['변경범위_걷는면_최고(나무 제외 단단한 블록)'] = dict(X=int(i_ % W), Z=int(i_//W), Y=int(WK2.flat[i_]))
OUT['푼마스크(m8·m10)_블록변화열'] = UNLOCKDIFF
h7p = QA/'03-1B_8차_리전해시.json'
if h7p.exists():
    h7m = json.loads(h7p.read_text(encoding='utf8'))
    exp = [k for k in now if int(k.split('.')[1]) <= 6 and int(k.split('.')[2]) <= 3]
    OUT['확장층리전_8차와같음'] = {k: (h7m.get(k) == now[k]) for k in sorted(exp) if k in h7m}
    OUT['8차대비_바뀐리전파일'] = sorted(k for k in now if h7m.get(k) != now[k])
# ---- 9차 탐험 요소 저장 확인 ----
NM_ = np.array([k.split('[')[0].split(':')[-1] for k in REG.keys])
def tops(m):
    u, c = np.unique(NM_[TIDA[:, :W][m]], return_counts=True); return {str(a): int(b) for a, b in sorted(zip(u, c), key=lambda t: -t[1])[:6]}
OUT['9차_노면_맨위블록'] = tops(A8['path'] & chg_saved)
OUT['9차_얼음호수_맨위블록'] = tops(A8['lake']); OUT['9차_전망턱_맨위블록'] = tops(A8['ledges'] & ~A8['path'])
OUT['9차_동굴_공기칸'] = dict(설계=len(CAVE9SET), 저장확인=len([p for p in CAVE_AIR if tuple(p) in CAVE9SET]))
gs = GIDA[:, :W]; core_ = (np.arange(W)[None, :] >= 4400)
RT = np.zeros_like(sea)
for r in DONG['동선']:
    for x, zc, _ in r['좌표']: RT[zc, x] = True
OUT['9차_거친흙'] = dict(동선2칸안_맨위=int(((NM_[TIDA[:, :W]] == 'coarse_dirt') & ndi.binary_dilation(RT, iterations=2)).sum()),
                     P1협곡_맨위=int(((NM_[TIDA[:, :W]] == 'coarse_dirt') & A7['canyon']).sum()))
OUT['9차_빙벽_얼음블록'] = dict(빙벽기둥=int(A8['icewall'].sum()))
# 칼날 보이는 높이: 얼음 열마다 20칸 안 저장 지반 − 백업 지반 최대
ice_ = A8['ice']; izs, ixs = np.nonzero(ice_); vis = []
h8d = np.load(ED/'03-1A_설계높이_8차.npy').astype(np.int32)
for zc, x in zip(izs[::5], ixs[::5]):
    vis.append(int((G2-h8d)[zc-20:zc+21, x-20:x+21].max()))
OUT['칼날_20칸안_저장지반_8차대비올림최대(얼음 열 표본)'] = dict(표본=len(vis), 최대=int(max(vis)), 중앙=float(np.median(vis)))
OUT['칼날_얼음블록변화열'] = int((MODCOL[:, :W] & ice_).sum())
OUT['바이옴_바뀐칸(3D 셀)_종류별'] = BIOCNT
bc4 = BIOCHG[:H//4, :W//4]
m7d = ndi.binary_dilation(MK[7], iterations=8)[2::4, 2::4][:H//4, :W//4]
own_ = np.load(WS/'참고/01_owner_W05.npz')['mask'][:H][2::4, 2::4][:H//4, :W//4]
OUT['바이옴_바뀐기둥'] = dict(기둥4x4=int(bc4.sum()), 바람고원정상띠안=int((bc4 & m7d).sum()), 화산owner1=int((bc4 & (own_ == 1)).sum()), 황혼owner3=int((bc4 & (own_ == 3)).sum()),
                         X3500미만=int(bc4[:, :3500//4].sum()), 바다칸=int((bc4 & sea[2::4, 2::4][:H//4, :W//4]).sum()))
zz4, xx4 = np.nonzero(bc4)
OUT['바이옴_바뀐범위'] = dict(X=[int(xx4.min()*4), int(xx4.max()*4+3)], Z=[int(zz4.min()*4), int(zz4.max()*4+3)]) if len(zz4) else None
rgz, rgx = np.nonzero(chg_saved & (np.arange(W)[None, :] >= 4400))
OUT['지형_바뀐범위(X≥4400)'] = dict(X=[int(rgx.min()), int(rgx.max())], Z=[int(rgz.min()), int(rgz.max())])
OUT['핵심점_같은성분(저장면, 오르기1·내리기3 강연결)'] = {k: int(labA[z_-BC[0].start, x_-BC[1].start]) for k, (x_, z_) in KEYPTS.items()}
# 3차 보행 트랙 마스크 칸이 핵심점 성분과 이어지는가
TR = pm[f"m{pnames.index('3차 보행 트랙(참고 json)+4')}"][BC]
big = labA[1257-BC[0].start, 4752-BC[1].start]
OUT['3차트랙마스크칸_패드성분비율(%)'] = round(float((labA[TR] == big).mean()*100), 2) if TR.any() else None
# ---- 5. 못 나오는 칸·함정 골(저장 지반) ----
def escape(h, box):
    zs, xs = box; a = h[zs, xs]; hh, ww = a.shape; N = hh*ww; idx = np.arange(N).reshape(hh, ww); src = []; dst = []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            ok = (a[q]-a[p]) <= 1; src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh, ww), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True; ex |= sea[zs, xs]
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    s = np.concatenate(src); d = np.concatenate(dst)
    G = coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N+1, N+1)).tocsr()
    order = breadth_first_order(G, N, directed=True, return_predecessors=False)
    r = np.zeros(N+1, bool); r[order] = True
    return r[:N].reshape(hh, ww)
esc = {}
for nm_, box in (('핵심', (slice(380, 1780), slice(4600, 6000))), ('화산북', (slice(200, 950), slice(200, 1850))), ('황혼북', (slice(350, 1100), slice(2000, 3500)))):
    ok = escape(WK2, box); bad = ~ok & chg_saved[box] & ~sea[box]
    lab_, n_ = ndi.label(bad)
    esc[nm_] = dict(못나오는칸=int(bad.sum()), 위치=[[int(np.mean(np.nonzero(lab_ == i)[1]))+box[1].start, int(np.mean(np.nonzero(lab_ == i)[0]))+box[0].start, int((lab_ == i).sum())] for i in range(1, min(n_, 8)+1)])
OUT['못나오는칸(저장 걷는면, 바뀐열)'] = esc
fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
c = ndi.grey_closing(G2, footprint=fp); ts = (c-G2 > 6) & chg_saved & ~ndi.binary_dilation(RAMP, iterations=2)
OUT['함정골(저장지반, 바뀐열, 경사로2칸밖)'] = int(ts.sum())
# ---- 재질 분포(바뀐 열 겉면) ----
names = np.array(REG.names, dtype=object)
def agg(a, m):
    u, cnt = np.unique(a[m], return_counts=True); d = {}
    for k, v in zip(u, cnt): d[str(names[k])] = d.get(str(names[k]), 0)+int(v)
    return dict(sorted(d.items(), key=lambda t: -t[1])[:20])
XXg = np.arange(W)[None, :]
for nm_, mm in (('핵심', chg_saved & (XXg >= 4600)), ('화산북', chg_saved & (XXg < 2000)), ('황혼북', chg_saved & (XXg >= 2000) & (XXg < 3500))):
    OUT[f'바뀐열_겉면재질_{nm_}'] = agg(GIDA[:, :W], mm); OUT[f'바뀐열_맨위블록_{nm_}'] = agg(TIDA[:, :W], mm)
(QA/'03-1B_검수.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
np.savez_compressed(ED/'03-1B_저장후지도.npz', GA=GA[:, :W], GB=GB[:, :W], TA=TA[:, :W], TB=TB[:, :W], TIDA=TIDA[:, :W], TIDB=TIDB[:, :W], WALKA=WALKA[:, :W])
(ED/'03-1B_블록번호.json').write_text(json.dumps(REG.keys, ensure_ascii=False), encoding='utf8')
print(json.dumps({k: v for k, v in OUT.items()}, ensure_ascii=False, default=int)[:6000])
log('끝')
