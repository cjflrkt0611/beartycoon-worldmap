"""06-4 적용: 화산 용암 천 + 뒷정리. 늘 백업/06-4/ 에서 다시 만든다(06-0 규칙 1).
순서: ① 불 안전 구역(새 용암에서 가로 7칸 안)과 높이 바뀌는 칸의 나무 통째로 걷기 + 덮개 식물 걷기
      ② 열: 천(용암 원천, 바닥 1–3칸) · 섬 · 둑(용암면+1↑) · 골짜기 깎기(1:1) · 전이(현무암→응회암 무리)
      ③ 봉인: 용암 아래 빈칸 받침, 용암 옆 빈칸은 그 아래가 용암(폭포 받이)이 아니면 막음
      ④ 뜬 블록(QA/06-4_뜬블록2_모두.json + 06-4_뜬블록_모두.json 새것 + 동굴① 2칸) 걷기 — 다시 확인 후
      ⑤ 바이옴: 남쪽 비탈 높이 눈(Editing/06-4_높이눈.npz)
      → 쓰기(write 인자일 때만)
실행: python -I Source/06-4_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-4'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
YB0, YB1 = 0, 320
BJ = json.loads((QA/'06-4_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
D = np.load(ED/'06-4_설계.npz'); A = np.load(ED/'06-4_전판독.npz'); K = np.load(ED/'06-4_잠금.npz')
CHm = D['CH']; LV = D['LV'].astype(np.int32); FLR = D['FLR'].astype(np.int32); ISL = D['ISL']; NT = D['NT'].astype(np.int32); MAT = D['MAT']; ZONE = D['ZONE']
LVN = D['LVN'].astype(np.int32); DCH = D['DCH'].astype(np.int32); BANK = D['BANK']
FB = K['FB']; g = A['g'].astype(np.int32)
H, W = g.shape
STAT = {}
S = REG.get
LAVA = S('lava', level='0'); BASALT = S('basalt', axis='y'); BLACK = S('blackstone'); SBAS = S('smooth_basalt'); MAGMA = S('magma_block'); OBSID = S('obsidian'); TUFF = S('tuff'); STONE = S('stone')
MATB = {1: BASALT, 2: BLACK, 3: SBAS, 4: MAGMA, 5: OBSID, 6: TUFF}
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen', 'coral')
TBL = {}
def tables():
    n = len(REG.names)
    if TBL.get('n') == n: return TBL
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm]); lav = np.array([a == 'lava' for a in nm])
    log_ = np.array([(a.endswith('_log') or a.endswith('_wood') or (a.endswith('_stem') and a != 'mushroom_stem')) for a in nm])
    leaf = np.array([('leaves' in a) or a in ('vine', 'cocoa', 'bee_nest') for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'snow_block') and not a.endswith('coral_block'))
                      for a, l, f, ar, w, ai in zip(nm, log_, leaf, art, wat, air)])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | log_ | leaf | art | plant | mush | lav)
    snowl = np.array([a == 'snow' for a in nm])
    flam = log_ | leaf | (plant & ~snowl & ~np.array(['mushroom' in a or 'coral' in a or a in ('cobweb', 'sea_pickle') for a in nm])) | \
        np.array([any(k in a for k in ('planks', 'wool', 'carpet', 'hay_block', 'bookshelf', 'scaffold', 'dried_kelp', 'bee', 'target', 'lectern', 'composter')) for a in nm])
    flowlav = np.array([a == 'lava' and 'level=0' not in k for a, k in zip(nm, ks)])
    TBL.update(n=n, air=air, wat=wat, lav=lav, log=log_, leaf=leaf, art=art, plant=plant, mush=mush, terr=terr, flam=flam, flowlav=flowlav,
               repl=air | plant)          # 용암이 흘러 들어갈 수 있는 칸(공기·풀)
    return TBL

CH = {}; _raw = {}
def rawof(rn):
    if rn not in _raw: _raw[rn] = (BK/rn).read_bytes()
    return _raw[rn]
def chunk(cx, cz):
    k = (cx, cz)
    if k in CH: return CH[k]
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in BJ: CH[k] = None; return None
    pl = payload(rawof(rn), 32*(cz % 32)+cx % 32)
    if pl is None: CH[k] = None; return None
    _, root = parse(pl)
    v = chunk_volume(root)[YB0+64:YB1+64]
    c = dict(v=v.astype(np.int32), nv=v.astype(np.int32).copy(), bio=chunk_biomes(root))
    CH[k] = c; return c
def ncol(x, z):
    c = chunk(x//16, z//16); return None if c is None else c['nv'][:, z % 16, x % 16]
def ocol(x, z):
    c = chunk(x//16, z//16); return None if c is None else c['v'][:, z % 16, x % 16]
def getv(x, y, z, key='nv'):
    c = chunk(x//16, z//16)
    if c is None or not (YB0 <= y < YB1): return None
    return int(c[key][y-YB0, z % 16, x % 16])
def setv(x, y, z, s):
    c = chunk(x//16, z//16)
    if c is None or not (YB0 <= y < YB1): return False
    c['nv'][y-YB0, z % 16, x % 16] = s; return True
def get_box(x0, x1, z0, z1, y0, y1, key='nv'):
    V = np.full((y1-y0, z1-z0, x1-x0), AIR, np.int32)
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            c = chunk(cx, cz)
            if c is None: continue
            ax0, ax1 = max(x0, cx*16), min(x1, cx*16+16); az0, az1 = max(z0, cz*16), min(z1, cz*16+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = c[key][y0-YB0:y1-YB0, az0-cz*16:az1-cz*16, ax0-cx*16:ax1-cx*16]
    return V

# ------------------------------------------------------------------ 대상 열
CHANGE_H = ZONE & (NT != -999) & (NT != g)
FZ = (DCH <= 7) & ~FB                          # 불 안전 구역(새 용암에서 가로 7칸 안, 잠금 밖)
TREEZ = FZ | CHANGE_H | CHm                    # 나무를 걷는 기둥
need = TREEZ | ZONE
zz_, xx_ = np.nonzero(nd.binary_dilation(need, iterations=2))
for (cx, cz) in sorted(set(zip((xx_//16).tolist(), (zz_//16).tolist()))): chunk(cx, cz)
log('청크', len(CH), '편집 열', int(ZONE.sum()), '불 안전 열', int(FZ.sum()), '높이 바뀌는 열', int(CHANGE_H.sum()))
STAT['열수'] = dict(편집=int(ZONE.sum()), 불안전=int(FZ.sum()), 높이바뀜=int(CHANGE_H.sum()), 용암=int(CHm.sum()))

# ------------------------------------------------------------------ ① 나무·덮개
S26 = np.ones((3, 3, 3), bool)
TREES = dict(걷음=[], 걷은칸=0, 떠있던잎=0, 인공섞여건너뜀=[])
done = set()
tz_, tx_ = np.nonzero(TREEZ)
T = tables()
seeds = []
for z, x in zip(tz_.tolist(), tx_.tolist()):
    col = ncol(x, z)
    if col is None: continue
    y0 = max(YB0, int(g[z, x])-2); y1 = min(YB1, int(g[z, x])+48)
    T = tables()
    m = T['log'][col[y0:y1]] | T['leaf'][col[y0:y1]]
    if m.any():
        for yy in (np.nonzero(m)[0]+y0).tolist(): seeds.append((x, yy, z))
log('나무 씨앗 칸', len(seeds))
for (x, y, z) in seeds:
    if (x, y, z) in done: continue
    b = getv(x, y, z); T = tables()
    if b is None or not (T['log'][b] or T['leaf'][b]): continue
    R = 16; bx0, bz0, by0 = x-R, z-R, max(YB0, y-30)
    V = get_box(bx0, x+R+1, bz0, z+R+1, by0, min(YB1, y+40)); T = tables()
    lg = T['log'][V]; lf = T['leaf'][V]
    if T['leaf'][b]:
        if not lg.any():
            setv(x, y, z, AIR); TREES['떠있던잎'] += 1; done.add((x, y, z)); continue
        dist_, ind = nd.distance_transform_edt(~lg, return_indices=True)
        if dist_[y-by0, R, R] > 7.0:
            setv(x, y, z, AIR); TREES['떠있던잎'] += 1; done.add((x, y, z)); continue
        sy, sz, sx = ind[0][y-by0, R, R], ind[1][y-by0, R, R], ind[2][y-by0, R, R]
    else:
        sy, sz, sx = y-by0, R, R
        dist_, ind = nd.distance_transform_edt(~lg, return_indices=True)
    lab, _ = nd.label(lg, structure=S26)
    cid = lab[sy, sz, sx]
    comp = lab == cid
    near_lab = lab[ind[0], ind[1], ind[2]]
    vox = comp | (lf & (near_lab == cid) & (dist_ <= 7.0))
    if T['art'][V[nd.binary_dilation(vox, iterations=1)]].any():
        TREES['인공섞여건너뜀'].append([x, y, z]); done.add((x, y, z)); continue
    vy, vz, vx = np.nonzero(vox)
    kinds = {}
    for b_, c_, a_ in zip(vy, vz, vx):
        X_, Y_, Z_ = int(a_+bx0), int(b_+by0), int(c_+bz0)
        kinds[REG.names[V[b_, c_, a_]]] = kinds.get(REG.names[V[b_, c_, a_]], 0)+1
        setv(X_, Y_, Z_, AIR); done.add((X_, Y_, Z_))
    cy, cz2, cx2 = np.nonzero(comp)
    k0 = int(np.argmin(cy))
    TREES['걷음'].append(dict(밑동=[int(cx2[k0]+bx0), int(cy[k0]+by0), int(cz2[k0]+bz0)], 칸=int(len(vy)), 종류=kinds))
    TREES['걷은칸'] += int(len(vy))
# 밑동이 상자 밖으로 남았는지(큰 나무) → 남은 통나무가 있으면 한 번 더
log('나무', dict(걷음=len(TREES['걷음']), 걷은칸=TREES['걷은칸'], 떠있던잎=TREES['떠있던잎'], 인공섞임=len(TREES['인공섞여건너뜀'])))
COVER = 0
fz_, fx_ = np.nonzero(FZ | ZONE)
for z, x in zip(fz_.tolist(), fx_.tolist()):
    col = ncol(x, z)
    if col is None: continue
    T = tables()
    y0 = max(YB0, int(g[z, x])-3); y1 = min(YB1, int(g[z, x])+6)
    seg = col[y0:y1]
    m = T['flam'][seg] & ~T['log'][seg] & ~T['leaf'][seg]
    if m.any():
        col[y0:y1][m] = AIR; COVER += int(m.sum())
STAT['덮개걷음칸'] = COVER
log('덮개 식물 걷음', COVER)

# ------------------------------------------------------------------ ② 열
CST = dict(용암열=0, 용암칸=0, 섬열=0, 돋움열=0, 깎음열=0, 윗면바꿈열=0, 바닥받침칸=0, 건너뜀_인공=0)
def solidb(b): T = tables(); return bool(T['terr'][b] or T['art'][b] or T['log'][b] or T['mush'][b])
zs, xs = np.nonzero(ZONE)
for z, x in zip(zs.tolist(), xs.tolist()):
    col = ncol(x, z); o = ocol(x, z)
    if col is None: continue
    T = tables()
    g0 = int(g[z, x])
    if T['art'][o[g0]] if 0 <= g0 < YB1 else False: CST['건너뜀_인공'] += 1; continue
    topb = int(o[g0]) if T['terr'][o[g0]] else STONE
    if CHm[z, x]:
        L = int(LV[z, x]); F = int(FLR[z, x])
        ytop = min(YB1-1, max(g0, L)+8)
        for y in range(F+1, ytop+1):
            if not T['art'][col[y]]: col[y] = AIR
        for y in range(F+1, L+1): col[y] = LAVA
        col[F] = MATB.get(int(MAT[z, x]), BASALT)
        y = F-1; k = 0
        while y > YB0 and k < 24 and not solidb(col[y]):
            col[y] = BASALT; y -= 1; k += 1; CST['바닥받침칸'] += 1
        CST['용암열'] += 1; CST['용암칸'] += L-F
        continue
    t = int(NT[z, x]) if NT[z, x] != -999 else g0
    mcode = int(MAT[z, x])
    if t > g0:
        for y in range(g0+1, t): col[y] = BASALT
        col[t] = MATB.get(mcode, BASALT) if mcode not in (0, 7) else BASALT
        for y in range(t+1, min(YB1, t+4)):
            if T['plant'][col[y]]: col[y] = AIR
        CST['섬열' if ISL[z, x] else '돋움열'] += 1
    elif t < g0:
        for y in range(t+1, min(YB1, g0+6)):
            if T['terr'][col[y]] or T['plant'][col[y]] or T['mush'][col[y]]: col[y] = AIR
        col[t] = MATB[mcode] if mcode in MATB else topb
        if T['fall'][col[t]] if 'fall' in T else False: pass
        CST['깎음열'] += 1
        if ISL[z, x]: CST['섬열'] += 1
    else:
        if mcode in MATB and T['terr'][col[g0]]:
            col[g0] = MATB[mcode]; CST['윗면바꿈열'] += 1
            for y in range(g0+1, min(YB1, g0+4)):
                if T['plant'][col[y]]: col[y] = AIR
    # 모래·자갈이 공중에 걸리지 않게
    tt = min(t, g0)
    nmb = REG.names[col[tt]]
    if nmb in ('sand', 'gravel', 'red_sand') and not solidb(col[tt-1]): col[tt-1] = STONE
log('열', CST)

# ------------------------------------------------------------------ ③ 봉인
SEAL = dict(용암아래받침=0, 옆막음=0, 옆막음_잠금이라못함=[], 폭포받이옆=0, 물닿음=0)
def is_lav(b): return b is not None and tables()['lav'][b]
cols = set()
cz_, cx_ = np.nonzero(nd.binary_dilation(ZONE, iterations=2))
cols = set(zip(cx_.tolist(), cz_.tolist()))
LAVCELLS = []
for (x, z) in cols:
    col = ncol(x, z)
    if col is None: continue
    T = tables()
    ly = np.nonzero(T['lav'][col])[0]
    for y in ly.tolist(): LAVCELLS.append((x, y, z))
log('봉인 검사 용암 칸', len(LAVCELLS))
for it in range(3):
    fixed = 0
    for (x, y, z) in LAVCELLS:
        T = tables()
        b = getv(x, y-1, z)
        if b is not None and T['repl'][b]:
            yy = y-1; k = 0
            while yy > YB0 and k < 24 and T['repl'][getv(x, yy, z)]:
                setv(x, yy, z, BASALT); yy -= 1; k += 1; SEAL['용암아래받침'] += 1; fixed += 1
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x+dx, z+dz
            bn = getv(xn, y, zn)
            if bn is None: continue
            T = tables()
            if T['wat'][bn]: SEAL['물닿음'] += 1; continue
            if not T['repl'][bn]: continue
            yy = y-1
            while yy > YB0 and T['repl'][getv(xn, yy, zn)]: yy -= 1
            if T['lav'][getv(xn, yy, zn)]:
                if it == 0: SEAL['폭포받이옆'] += 1
                continue
            if 0 <= zn < H and 0 <= xn < W and FB[zn, xn] and not ZONE[zn, xn]:
                SEAL['옆막음_잠금이라못함'].append([xn, y, zn]); continue
            for y2 in range(yy+1, y+1): setv(xn, y2, zn, BASALT)
            SEAL['옆막음'] += 1; fixed += 1
    log('봉인', it, fixed)
    if fixed == 0: break
SEAL['옆막음_잠금이라못함'] = SEAL['옆막음_잠금이라못함'][:30]
log('봉인', {k: (v if not isinstance(v, list) else len(v)) for k, v in SEAL.items()})

# ------------------------------------------------------------------ ④ 뜬 블록
FLT = dict(대상=[], 걷음=0, 다시확인실패=[])
cells = []
d2 = json.loads((QA/'06-4_뜬블록2_모두.json').read_text(encoding='utf8'))
for r in d2['덩어리']:
    cells.append(dict(단계=r['단계'], 칸=[c[:3] for c in r['칸']]))
d1 = json.loads((QA/'06-4_뜬블록_모두.json').read_text(encoding='utf8'))
have = {tuple(c) for r in cells for c in r['칸']}
for r in d1['새것']:
    if tuple(r['자리']) not in have: cells.append(dict(단계=r['만든단계'], 칸=[r['자리']]))
cells.append(dict(단계='04-1E(동굴①)', 칸=[[4353, 164, 1957]])); cells.append(dict(단계='04-1E(동굴①)', 칸=[[4364, 157, 1970]]))
for r in cells:
    for (x, y, z) in r['칸']: chunk(x//16, z//16)
for r in cells:
    grp = {tuple(c) for c in r['칸']}
    ok = True
    T = tables()
    for (x, y, z) in grp:
        b = getv(x, y, z)
        if b is None or T['air'][b]: ok = False; break
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            p = (x+dx, y+dy, z+dz)
            if p in grp: continue
            bn = getv(*p)
            if bn is None: ok = False; break
            if not (T['air'][bn] or (T['plant'][bn] and REG.names[bn] != 'snow') or REG.names[bn] == 'snow'): ok = False; break
        if not ok: break
    if not ok: FLT['다시확인실패'].append(r); continue
    blocks = []
    for (x, y, z) in grp:
        blocks.append(REG.names[getv(x, y, z)]); setv(x, y, z, AIR); FLT['걷음'] += 1
        ab = getv(x, y+1, z)
        if ab is not None and REG.names[ab] in ('snow',) or (ab is not None and tables()['plant'][ab]): setv(x, y+1, z, AIR)
    FLT['대상'].append(dict(단계=r['단계'], 칸=[list(c) for c in sorted(grp)], 블록=blocks, 리전=f'r.{r["칸"][0][0]//512}.{r["칸"][0][2]//512}.mca'))
log('뜬 블록 걷음', FLT['걷음'], '덩어리', len(FLT['대상']), '확인 실패', len(FLT['다시확인실패']))

# ------------------------------------------------------------------ ⑤ 바이옴(높이 눈)
NB = np.load(ED/'06-4_높이눈.npz')['NB']; BN = json.loads((ED/'06-4_높이눈_이름.json').read_text(encoding='utf8'))
nb_id = {i: BIO.get(n) for i, n in enumerate(BN)}
BST = dict(바뀐층칸=0)
newbio = {}
z4, x4, l4 = np.nonzero(NB != 255)
for (cx, cz) in sorted(set(zip((x4//4).tolist(), (z4//4).tolist()))): chunk(cx, cz)
groups = {}
for a, b_, l in zip(z4.tolist(), x4.tolist(), l4.tolist()): groups.setdefault((b_//4, a//4), []).append((a, b_, l))
for (cx, cz), lst in groups.items():
    c = chunk(cx, cz)
    if c is None: continue
    bb = c['bio'].copy()
    for (a, b_, l) in lst:
        sec, yq = l//4, l % 4; k = yq*16+(a % 4)*4+(b_ % 4)
        v = nb_id[int(NB[a, b_, l])]
        if bb[sec, k] >= 0 and bb[sec, k] != v: bb[sec, k] = v; BST['바뀐층칸'] += 1
    newbio[(cx, cz)] = bb
log('바이옴', BST)

# ------------------------------------------------------------------ 쓰기
byreg = {}
for (cx, cz), c in CH.items():
    if c is None: continue
    byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
newbytes = {}; rstat = {}
for rn in sorted(byreg):
    if rn not in BJ: continue
    raw = rawof(rn); patches = {}; nb_ = 0; nbe = 0; nt = 0; nbio = 0
    for (cx, cz) in byreg[rn]:
        c = CH[(cx, cz)]
        dband = c['nv'] != c['v']; bnew = newbio.get((cx, cz))
        if not dband.any() and bnew is None: continue
        i = 32*(cz % 32)+cx % 32
        name, root = parse(payload(raw, i))
        v = chunk_volume(root); nv = v.copy(); nv[YB0+64:YB1+64] = c['nv']
        delta = nv != v
        if delta.any():
            nb_ += int(delta.sum())
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]; n0 = len(arr)
                    arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                    nt += n0-len(arr2); root[tag] = (9, (et, arr2))
            if 'block_entities' in root:
                et, arr = root['block_entities'][1]; n0 = len(arr)
                arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                nbe += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
            store_volume(root, nv, v)
            T = tables(); nonair = ~T['air'][nv]
            t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
            hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
            for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        if bnew is not None:
            bold = chunk_biomes(root); nbio += int((bnew != bold).sum()); store_biomes(root, bnew, bold)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb_, 지운틱=nt, 지운블록엔티티=nbe, 바이옴칸=nbio)
    if patches: log(rn, rstat[rn])
STAT.update(리전=rstat, 열=CST, 나무=TREES, 봉인=SEAL, 뜬블록=FLT, 바이옴=BST)
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'06-4_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'06-4_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', len(ch))
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험해시'] = hashlib.sha256(build_region(raw, patches)).hexdigest()
(QA/('06-4_적용_기록.json' if WRITE else '06-4_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
