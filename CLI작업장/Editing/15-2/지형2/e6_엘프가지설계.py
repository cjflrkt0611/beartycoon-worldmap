"""15-2 엘프 고리 ③ 바깥 가지 능선 3판(12/11): 봉우리·안부는 12/10에 정본에 씀. 가지 능선은 1·2판(굵은 관을 얹음)이 두 번 다 인위적이어서 방식을 바꿈.
등줄기(테 마루 탁자 안쪽에서 시작, 굽이치며 그 자리 땅까지 내려감) + 곁가지 → 옆 비탈 0.7–1.3 텐트(높이 잡음) → 물 흐름을 모아 채운 흙만 깎아 골짜기를 냄.
python -I -X utf8 e6_엘프가지설계.py plan|write [--다시] [--얹기]
판독은 지금 정본(봉우리·안부 쓴 뒤)을 새로 읽음(가지/판독.npz). 큰 버섯(붉은 버섯 갓·버섯 자루)은 나무처럼 땅과 함께 옮김(2판까지는 인공으로 잡혀 바깥 북서쪽이 막혔음).
지킬 곳·나무 옮기기·쓰기 안전장치는 e2와 같음. 원목 없이 기대 있던 잎 조각이 떠 버리면 함께 걷음(12/10 정본 검토)."""
import sys, os, json, shutil, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2/지형2/가지'; OUT.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/15-2'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
BX0, BZ0, BX1, BZ1 = 380, 2260, 1560, 3400        # 2판: 북·서로 넓힘(가지 끝이 상자 경계 줄임에 눌리지 않게)
T = 128; CX, CZ = 960, 2880
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    # 나무 부품: 잎·원목·나무 울타리(가지)·덩굴, 엘프 조명 나무의 색유리·발광석(12/10 고목 둘레 나무 도감)
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])   # 2판: 판자(엘프 나무 도감 부품)
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab', 'cave_vines', 'cave_vines_plant') for n in nm]))
    return nm, soft, leaf, log, tp, nat, wat, art
def tiles(): return [(x, z) for z in range(BZ0, BZ1, T) for x in range(BX0, BX1, T)]
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
SX, SZ = BX1-BX0, BZ1-BZ0
# ---------------------------------------------------------------- 1. 판독
gp = OUT/'판독.npz'
if gp.exists() and '--다시' not in sys.argv:
    d = np.load(gp); G, ART, TREE, WAT, WTOP, TOPN = d['G'], d['ART'], d['TREE'], d['WAT'], d['WTOP'], d['TOPN']
else:
    G = np.zeros((SZ, SX), int); ART = np.zeros((SZ, SX), bool); TREE = np.zeros((SZ, SX), bool); WAT = np.zeros((SZ, SX), bool)
    WTOP = np.full((SZ, SX), -999, int); TOPN = np.zeros((SZ, SX), np.int16)
    for (x0, z0) in tiles():
        x1, z1 = min(x0+T, BX1)-1, min(z0+T, BZ1)-1
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
        nm, soft, leaf, log, tp, nat, wat, art = luts()
        sx, sz = x1-x0+1, z1-z0+1
        v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]
        gy = 383-np.argmax(nat[v][::-1], 0)
        sl = (slice(z0-BZ0, z0-BZ0+sz), slice(x0-BX0, x0-BX0+sx))
        G[sl] = gy-64; TOPN[sl] = np.take_along_axis(v, gy[None], 0)[0]
        yy = np.arange(384)[:, None, None]
        plank = np.array([q.endswith('_planks') for q in nm]); near = nd.binary_dilation((leaf | log)[v], np.ones((3, 3, 3), bool), iterations=2)
        ART[sl] = ((art[v] | (plank[v] & ~near)) & (yy > gy[None]-12)).any(0)      # 나무에서 2칸 넘게 떨어진 판자는 인공(건물)
        TREE[sl] = (tp[v] & (yy > gy[None])).any(0)
        wv = wat[v] & (yy >= gy[None]-1); WAT[sl] = wv.any(0)
        WTOP[sl] = np.where(wv.any(0), 383-np.argmax(wv[::-1], 0)-64, -999)
        print('판독', x0, z0, flush=True)
    np.savez_compressed(gp, G=G, ART=ART, TREE=TREE, WAT=WAT, WTOP=WTOP, TOPN=TOPN, names=np.array(io.REG.names))
ZZ, XX = np.mgrid[BZ0:BZ1, BX0:BX1]; R = np.hypot(XX-CX, ZZ-CZ); TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)) % 360
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(G.shape), s); o += a*n/(n.std()+1e-9)
    return o/sum(amps)
# ---------------------------------------------------------------- 2. 지킬 곳
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ1, BX0:BX1] > 0
BOX = np.zeros(G.shape, bool); boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')); nbox = 0
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]
    if x2 < BX0-4 or x1 > BX1+4 or z2 < BZ0-4 or z1 > BZ1+4: continue
    BOX |= (XX >= min(x1, x2)-4) & (XX <= max(x1, x2)+4) & (ZZ >= min(z1, z2)-4) & (ZZ <= max(z1, z2)+4); nbox += 1
FALLS = (XX >= 1251) & (XX <= 1370) & (ZZ >= 2771) & (ZZ <= 2874)
CAMP = np.hypot(XX-707, ZZ-3005) < 45
ANC = np.hypot(XX-1040, ZZ-2880) < 210
PROT = (nd.binary_dilation(WAT, np.ones((13, 13), bool)) | nd.binary_dilation(ART, np.ones((9, 9), bool)) | nd.binary_dilation(ROAD, np.ones((9, 9), bool))
        | BOX | FALLS | CAMP | ANC)
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
FADE = sstep(nd.distance_transform_edt(~PROT)/14)*EF
# ---------------------------------------------------------------- 3. 테 마루(각도별)
Gs = nd.median_filter(G, 5).astype(float)
def crest(H):
    rc = np.zeros(360); top = np.zeros(360); fl = np.zeros(360)
    for a in range(360):
        r = np.radians(a); rs = np.arange(150, 421)
        xs = (CX+rs*np.cos(r)).astype(int)-BX0; zs = (CZ+rs*np.sin(r)).astype(int)-BZ0
        ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); h = H[zs[ok], xs[ok]]; i = int(np.argmax(h)); rc[a] = rs[ok][i]; top[a] = h[i]
        ri = np.arange(30, 150); fl[a] = np.median(H[(CZ+ri*np.sin(r)).astype(int)-BZ0, (CX+ri*np.cos(r)).astype(int)-BX0])
    return rc, top, fl
rc, top, fl = crest(Gs)
rcs = nd.uniform_filter1d(rc, 21, mode='wrap'); fls = nd.uniform_filter1d(fl, 21, mode='wrap')
rcm = rcs[TH.astype(int) % 360]; flm = fls[TH.astype(int) % 360]
# ---------------------------------------------------------------- 4. ② 봉우리·안부 (각도°, 배율, 반폭°)
PEAK = [(60, 1.18, 14), (235, 1.16, 16), (290, 1.10, 10)]
SAD = [(110, 0.55, 12), (20, 0.72, 9), (262, 0.70, 8), (318, 0.62, 9)]
THW = TH+5*fbm(21, (40, 15), (1, .4))        # 2판: 각도 경계가 곧은 반지름 선이 되지 않게 ±5° 휘게
def bump(a0, w): dd = (THW-a0+180) % 360-180; return np.exp(-0.5*(dd/w)**2)
f = np.ones(G.shape)
for a0, kk, w in PEAK+SAD: f += (kk-1)*bump(a0, w)
band = np.exp(-0.5*((R-rcm)/70)**2)
rel = np.maximum(Gs-flm, 0)
D2 = np.zeros(G.shape)      # 봉우리·안부는 12/10에 정본에 씀(이번 판독이 그 결과)
# ---------------------------------------------------------------- 5. ③ 바깥 가지 능선 3판
SPURS = [(50, 120), (215, 230), (265, 160), (310, 170), (335, 140)]   # 남쪽(100–170°)은 길이 절벽 밑 15–80칸에 붙어 자리 없음
KK, CC, NIT = 1.25, 0.08, 12
ON = {50, 215, 310}      # 3판d(검토): 265°는 평행 벽·칼날, 335°는 둥근 혹+홈 → 뺌(사용자 정할 것)
def smax(a, b, k=4.0): return 0.5*(a+b+np.sqrt((a-b)**2+k*k))
def fbm2(seed, scales, amps, shape):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for sc, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(shape), sc); o += a*n/(n.std()+1e-9)
    return o/sum(amps)
def crest_at(a0):
    t = np.radians(a0); rs = np.arange(150, 421); xs = (CX+rs*np.cos(t)).astype(int)-BX0; zs = (CZ+rs*np.sin(t)).astype(int)-BZ0
    ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); h = Gs[zs[ok], xs[ok]]; i = int(np.argmax(h)); return int(rs[ok][i]), float(h[i])
dPROT = nd.distance_transform_edt(~PROT); GL = nd.gaussian_filter(Gs, 10)
def flowacc(S):
    """D8 물 흐름 모음(가장 낮은 이웃으로). 반환: 모인 칸 수, 내려가는 기울기."""
    h, w = S.shape; P = np.pad(S, 1, mode='edge'); best = np.zeros_like(S); rec = np.full(S.shape, -1, np.int64)
    idx = np.arange(h*w).reshape(h, w)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dz == 0 and dx == 0: continue
            dd = (S-P[1+dz:1+dz+h, 1+dx:1+dx+w])/np.hypot(dz, dx)
            zz = np.clip(np.arange(h)+dz, 0, h-1)[:, None]; xx = np.clip(np.arange(w)+dx, 0, w-1)[None, :]
            m = dd > best; best[m] = dd[m]; rec[m] = (zz*w+xx+np.zeros((h, w), np.int64))[m]
    acc = np.ones(h*w); order = np.argsort(-S.ravel(), kind='stable'); rr = rec.ravel()
    for i in order:
        j = rr[i]
        if j >= 0: acc[j] += acc[i]
    return acc.reshape(h, w), best
DBG = []
def design(seed_off=0):
    T = np.full(G.shape, -1e4); info = []
    for j, (a0, ln) in enumerate(SPURS):
        g = np.random.default_rng(700+j+seed_off); t = np.radians(a0)
        if a0 not in ON: continue
        rc, top = crest_at(a0)
        # 절벽 끝: 마루에서 바깥으로 처음 8칸 넘게 낮아지는 곳
        rs = np.arange(rc, rc+250); xs = (CX+rs*np.cos(t)).astype(int)-BX0; zs = (CZ+rs*np.sin(t)).astype(int)-BZ0
        ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); hp = Gs[zs[ok], xs[ok]]; rr_ = rs[ok]
        il = int(np.argmax(hp < top-8)); r_lip = int(rr_[il])
        base = float(np.median(hp[-60:]))
        # 길(4칸 여유+줄임)에 닿기 전에 끝냄
        rd = rr_[(dPROT[zs[ok], xs[ok]] < 12) & (rr_ > r_lip)]      # 지킬 곳 12칸 앞에서 끝(가까우면 높이가 먼저 줄어듦)
        lnr = min(ln, int(rd[0])-r_lip-10) if len(rd) else ln
        # 등줄기: 마루 탁자 안쪽(절벽 끝 - 25)에서 시작, 굽이(느린 사인 + 걸음 흔들림)
        r0 = r_lip-25; px, pz = CX+r0*np.cos(t), CZ+r0*np.sin(t); head = t; ph = g.uniform(0, 6.28); amp = g.uniform(0.35, 0.6); ph2 = g.uniform(0, 6.28); rw = 0.0
        L = lnr+25
        def at(M, x, z): return M[int(np.clip(z-BZ0, 0, SZ-1)), int(np.clip(x-BX0, 0, SX-1))]
        def stop(x, z): return at(dPROT, x, z) < 22 or at(EF, x, z) < 0.7      # 지킬 곳 22칸 앞·상자 끝에서 멈춤(멈춘 데서 땅에 닿게 높이를 다시 나눔)
        pos = []
        for sd in np.arange(0, L, 2.0):
            rw += g.normal(0, 0.05); hd = t+sstep(sd/50)*(amp*np.sin(2*np.pi*0.7*sd/L+ph)+0.4*amp*np.sin(2*np.pi*1.9*sd/L+ph2)+rw)      # 뿌리는 바깥(반지름) 방향
            px += 2*np.cos(hd); pz += 2*np.sin(hd)
            if sd > 30 and stop(px, pz): break
            pos.append((px, pz))
        La = 2.0*len(pos); pts = []
        for i_, (px, pz) in enumerate(pos):
            q = np.clip((2.0*i_-25)/max(La-25, 10), 0, 1); gl = at(GL, px, pz)
            pts.append((px, pz, gl+2+(top-5-gl)*(1-q)**1.5))      # 끝은 그 자리 땅에 닿음
        info.append(dict(각=a0, 마루r=rc, 마루Y=int(top), 절벽끝r=r_lip, 바깥들Y=int(base), 길이=int(La-25)))
        # 곁가지 1–2줄: 본 줄기 30–60%에서 갈라짐
        branches = [pts]
        for b_ in range(g.integers(1, 3)):
            i0 = int(len(pts)*g.uniform(0.3, 0.6)); sd_ = g.choice([-1, 1])*np.radians(g.uniform(40, 70))
            qx, qz, h0 = pts[i0]; bq = []; Lb = L*g.uniform(0.25, 0.4); pb = g.uniform(0, 6.28); ab = g.uniform(0.3, 0.5); rwb = 0.0
            for sd in np.arange(0, Lb, 2.0):      # 3판c: 곁가지도 굽이침(곧은 곁가지는 옆 비탈 테두리가 곧은 선이 됨)
                rwb += g.normal(0, 0.04); hd = t+sd_*(1-0.4*sd/Lb)+ab*np.sin(2*np.pi*1.1*sd/Lb+pb)+rwb; qx += 2*np.cos(hd); qz += 2*np.sin(hd)
                if stop(qx, qz): break
                bq.append((qx, qz))
            Lb = 2.0*len(bq)
            bp = [(qx, qz, at(GL, qx, qz)+2+(h0-at(GL, qx, qz)-2)*(1-2.0*i_/max(Lb, 2))**1.3) for i_, (qx, qz) in enumerate(bq)]
            if len(bp) > 5: branches.append(bp)
        # 텐트: 등줄기 점마다 (높이 - 옆 비탈 × 거리)의 최대. 옆 비탈은 0.55–1.0 사이로 출렁임
        x0w, x1w = int(min(p[0] for b in branches for p in b))-200, int(max(p[0] for b in branches for p in b))+200
        z0w, z1w = int(min(p[1] for b in branches for p in b))-200, int(max(p[1] for b in branches for p in b))+200
        x0w, z0w = max(x0w, BX0), max(z0w, BZ0); x1w, z1w = min(x1w, BX0+SX), min(z1w, BZ0+SZ)
        sl = (slice(z0w-BZ0, z1w-BZ0), slice(x0w-BX0, x1w-BX0))
        zz, xx = ZZ[sl], XX[sl]; kk = KK*(1+0.18*fbm2(900+j+seed_off, (60,), (1,), zz.shape))      # 3판b: 작은 출렁임은 둥근 혹이 돼서 큰 것만
        Tw = np.full(zz.shape, -1e4)
        WX = 32*fbm2(960+j+seed_off, (40, 14), (1, .45), zz.shape); WZ = 32*fbm2(970+j+seed_off, (40, 14), (1, .45), zz.shape)   # 3판c: 자리 비틀기(둥근 부채꼴 테두리를 깸)
        for b in branches:
            for (px, pz, hh) in b[::1]:
                dd = np.hypot(xx+WX-px, zz+WZ-pz); ke = kk*(1+0.6*np.clip((hh-base)/90, 0, 1)); Tw = np.maximum(Tw, hh-1.12*ke*np.where(dd < 14, dd*dd/28, 7+7*(((dd-7)/7)**0.85-1)))      # 3판d: 옆 비탈 오목(멀수록 완만) — 곧은 평면 비탈 방지      # 높은 데는 옆 비탈 가파르게(바위), 아래는 완만      # 마루는 둥글게(반지름 14)
        T[sl] = np.maximum(T[sl], Tw)
        DBG.append(dict(a0=a0, sl=[x0w, x1w, z0w, z1w], b=[[list(map(float, q)) for q in b] for b in branches]))
        print('가지', a0, '창', x0w, x1w, z0w, z1w, '줄', [(len(b), int(b[0][0]), int(b[0][1]), int(b[-1][0]), int(b[-1][1]), int(b[0][2]), int(b[-1][2])) for b in branches], flush=True)
    # 높이 잡음(골짜기 씨앗) — 높이 차에 비례
    # 3판c: 지킬 곳(건물 상자는 네모)에서 잰 거리를 그대로 쓰면 줄이는 선이 상자 변과 나란한 곧은 선이 됨 → 거리를 출렁이게
    Traw = T.copy()
    DPW = np.where(PROT, 0, np.maximum(dPROT+14*fbm2(990+seed_off, (20, 8), (1, .5), G.shape), 0.5))
    T = Gs+np.clip(T-Gs, 0, None)*sstep((DPW-4)/45)*EF      # 지킬 곳·상자 끝에 가까우면 등줄기가 먼저 낮아짐
    nz = fbm2(950+seed_off, (6, 2.5), (1, .4), G.shape)      # 3판b: 큰 잡음(14칸)은 둥근 혹이 돼서 뺌
    rel = np.clip(T-Gs, 0, None)
    nz2 = fbm2(955+seed_off, (14, 6), (1, .5), G.shape)
    T = T+nz*np.clip(rel*0.06, 0, 3)+nz2*np.clip(rel*0.07, 0, 7)      # 3판d: 올린 높이에 비례한 옆면 돌출·홈
    S = np.where(T > Gs, smax(Gs, T), Gs)
    FILL = (T > Gs+0.5) & (R > 0)
    # 물길 깎기: 채운 흙만(원래 지면 밑으로는 안 깎음)
    bb = nd.find_objects(nd.binary_dilation(FILL, np.ones((9, 9), bool)).astype(int))[0]
    Sw = S[bb].copy(); Gw = Gs[bb]; Fw = nd.binary_dilation(FILL[bb], np.ones((5, 5), bool))
    for it in range(NIT):
        acc, slp = flowacc(Sw)
        E = np.clip(CC*np.sqrt(acc)*np.minimum(slp, 1.5), 0, 2.5)
        Sw = np.where(Fw, np.maximum(Sw-E, Gw), Sw)
        lap = nd.uniform_filter(Sw, 3)-Sw
        Sw = np.where(Fw, np.maximum(Sw+0.35*lap, Gw), Sw)
    # 3판d(검토): 물길 깎기 뒤 닫힌 웅덩이 메우기(채운 곳 안에서만, 바깥 테두리에서 물이 빠지는 높이까지)
    mk = np.full(Sw.shape, 1e4); mk[0, :], mk[-1, :], mk[:, 0], mk[:, -1] = Sw[0, :], Sw[-1, :], Sw[:, 0], Sw[:, -1]
    for _ in range(3000):
        m2 = np.maximum(Sw, nd.minimum_filter(mk, 3))
        if np.array_equal(m2, mk): break
        mk = m2
    Sw = np.where(Fw & (mk > Sw), mk, Sw)
    S[bb] = Sw
    np.savez_compressed(OUT/'디버그.npz', Traw=Traw.astype(np.float32), DPW=DPW.astype(np.float32), T=T.astype(np.float32), S=S.astype(np.float32), bb=np.array([bb[0].start, bb[0].stop, bb[1].start, bb[1].stop]))
    # 마루 안쪽은 건드리지 않음 + 지킬 곳 둘레 줄임(바뀐 양에 비례)
    rcs = np.zeros(360)
    for a in range(360): rcs[a] = crest_at(a)[0]
    rcs = nd.uniform_filter1d(rcs, 21, mode='wrap'); rcm = rcs[TH.astype(int) % 360]
    SPW = sstep((R-rcm+10)/20)
    H2 = Gs+(S-Gs)*SPW
    LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs), 6)
    FADE = sstep(np.minimum(DPW, dPROT*1.6)/LF)
    DEL = nd.gaussian_filter((H2-Gs)*FADE, 1.2); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
    lb_, nl_ = nd.label(np.abs(DEL) >= 0.5, np.ones((3, 3), bool))
    if nl_:
        szl = nd.sum(np.ones(G.shape), lb_, range(1, nl_+1)); DEL[np.isin(lb_, 1+np.nonzero(szl < 3000)[0])] = 0     # 본 가지와 떨어진 작은 혹은 버림
    NEW = np.where(PROT, G, G+np.round(DEL))
    NEW = np.minimum(NEW, np.maximum(G, 235))
    return NEW, info, H2
NEW, SPATH, H2 = design()
json.dump(DBG, open(OUT/'디버그_줄.json', 'w'))
CHG = NEW != G
OUTCROP = (fbm(11, (5, 2), (1, .5)) > 1.4) & (NEW-G > 6)
MATN = fbm(77, (3, 1.2), (1, .5)); CDN = fbm(78, (4, 1.5), (1, .5))
# ---------------------------------------------------------------- 7. 검사
st = dict(설치상자=nbox, 바뀐열=int(CHG.sum()), 올림열=int((NEW > G).sum()), 깎음열=int((NEW < G).sum()), 올림최대=int((NEW-G).max()), 깎음최대=int((G-NEW).max()),
          새최고Y=int(NEW.max()), 옛최고Y=int(G.max()))
st['지킬곳_바뀐열'] = dict(물=int((CHG & WAT).sum()), 길=int((CHG & ROAD).sum()), 인공=int((CHG & ART).sum()), 건물상자=int((CHG & BOX).sum()), 폭포=int((CHG & FALLS).sum()),
                         야영지=int((CHG & CAMP).sum()), 고목원=int((CHG & ANC).sum()))
leak = 0
for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_, 0), dx_, 1)
    leak += int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum())
st['물샘'] = leak
lab, n = nd.label(WAT, np.ones((3, 3), bool)); fid = np.unique(lab[FALLS & WAT]); fid = fid[fid > 0]
FW = np.isin(lab, fid)
st['폭포물_칸'] = int(FW.sum())
st['폭포물에서_가장가까운_바뀐칸'] = float(nd.distance_transform_edt(~FW)[CHG].min()) if CHG.any() else None
sad318 = CHG & (np.abs((TH-318+180) % 360-180) < 25)
st['318안부_바뀐칸에서_폭포물까지'] = float(nd.distance_transform_edt(~FW)[sad318].min()) if sad318.any() else None
st['318안부_바뀐칸에서_폭포상자까지'] = float(nd.distance_transform_edt(~FALLS)[sad318].min()) if sad318.any() else None
# 폭포 물이 고이는 곳(폭포 상자 안 가장 높은 물)보다 낮아지는 칸이 그 물과 30칸 안에 있는가
fwtop = int(WTOP[FW].max()) if FW.any() else -999
near = nd.distance_transform_edt(~FW) < 30
st['폭포물_가장높은물Y'] = fwtop; st['폭포물30칸안_물높이보다낮아진칸'] = int((near & CHG & (NEW < fwtop) & (G >= fwtop)).sum())
rc2, top2, _ = crest(nd.median_filter(NEW, 5).astype(float))
st['마루'] = dict(전_최저최고=[int(top.min()), int(top.max())], 후_최저최고=[int(top2.min()), int(top2.max())],
                 전_높이표준편차=round(float(top.std()), 1), 후_높이표준편차=round(float(top2.std()), 1),
                 전_반지름변동=round(float(rc.std()/rc.mean()), 3), 후_반지름변동=round(float(rc2.std()/rc2.mean()), 3))
dz = np.abs(np.diff(NEW, axis=0)); dx = np.abs(np.diff(NEW, axis=1)); cz2 = CHG[1:] | CHG[:-1]; cx2 = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dz[cz2], dx[cx2]].clip(0, 8).tolist()).items()))
st['바뀐곳_이웃높이차_원래'] = dict(sorted(collections.Counter(np.r_[np.abs(np.diff(G, axis=0))[cz2], np.abs(np.diff(G, axis=1))[cx2]].clip(0, 8).tolist()).items()))
st['나무열_바뀜'] = int((TREE & CHG).sum())
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, PROT=PROT, origin=np.array([BX0, BZ0]))
json.dump(dict(st, 가지능선=SPURS, 가지=SPATH), open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------------------------------------------------------- 8. 블록 얹기
def build(V, X0, Z0, x0, z0, sx, sz):
    V0b = V.copy()
    S = lambda s_, **k: io.REG.get('minecraft:'+s_, **k)        # 2판: 새 블록을 먼저 등록하고 성질표를 만든다(검토 E)
    GR = S('grass_block', snowy='false'); DI = S('dirt'); ST = S('stone'); AN = S('andesite'); CD = S('coarse_dirt'); TU = S('tuff'); SG = S('short_grass'); AIR = io.AIR
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    n = collections.Counter(); H_, Zn, Xn = V.shape
    gyV = 383-np.argmax(nat[V][::-1], 0)
    dlt = np.zeros((Zn, Xn), int)
    zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn); inz = (zs >= BZ0) & (zs < BZ1); inx = (xs >= BX0) & (xs < BX1)
    zi_, xi_ = np.ix_(np.nonzero(inz)[0], np.nonzero(inx)[0])
    dlt[zi_, xi_] = (NEW-G)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    protv = np.ones((Zn, Xn), bool); protv[zi_, xi_] = PROT[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]   # 상자 밖도 지킴
    # 나무 옮기기(2판): 나무 부품을 3차원으로 이은 덩어리 단위. 덩어리의 밑동(땅 바로 위 원목)이 모두 같은 만큼 움직이면 통째로,
    # 밑동마다 다르면(수관이 맞닿은 나무들) 칸마다 같은 덩어리 안 가장 가까운 밑동을 따른다. 덩어리는 첫 밑동이 이 타일 안일 때만 맡는다.
    tpV = tp[V]; logV = log[V]
    above = np.arange(384)[:, None, None] > gyV[None]
    lab_t, kt = nd.label(tpV & above, np.ones((3, 3, 3), bool))
    bz_, bx_ = np.nonzero(np.take_along_axis(logV, np.clip(gyV+1, 0, 383)[None], 0)[0])
    by_ = gyV[bz_, bx_]+1; bl = lab_t[by_, bz_, bx_]; keep_ = bl > 0; bz_, bx_, by_, bl = bz_[keep_], bx_[keep_], by_[keep_], bl[keep_]
    bdel = dlt[bz_, bx_]
    core = np.zeros((Zn, Xn), bool); core[z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx] = True
    order = np.lexsort((bx_, bz_, bl)); first = np.ones(len(order), bool); first[1:] = bl[order][1:] != bl[order][:-1]
    owner = np.zeros(kt+1, bool); owner[bl[order][first]] = core[bz_[order][first], bx_[order][first]]
    dmin = np.full(kt+1, 10**6); dmax = np.full(kt+1, -10**6)
    np.minimum.at(dmin, bl, bdel); np.maximum.at(dmax, bl, bdel)
    uni = owner & (dmin == dmax) & (dmin != 0)
    mixc = np.zeros(kt+1, bool); mixc[1:] = (dmin[1:] != dmax[1:]) & (dmin[1:] < 10**6)
    cells = np.nonzero(lab_t > 0); cl = lab_t[cells]
    mv_d = np.zeros(len(cl), int); sel = uni[cl].copy(); mv_d[sel] = dmin[cl[sel]]
    if mixc.any():          # 수관이 맞닿은 숲 덩어리: 칸마다 가장 가까운 밑동을 따르고, 그 밑동이 이 타일 안이면 맡는다
        bmask = np.zeros((Zn, Xn), bool); bmask[bz_[mixc[bl]], bx_[mixc[bl]]] = True
        _, (oz, ox) = nd.distance_transform_edt(~bmask, return_indices=True)
        mm = mixc[cl]; oz_, ox_ = oz[cells[1][mm], cells[2][mm]], ox[cells[1][mm], cells[2][mm]]
        mv_d[mm] = dlt[oz_, ox_]; sel[mm] = core[oz_, ox_]
        n['나무덩어리_밑동여럿다름'] += int(mixc.sum())
    sel &= ~protv[cells[1], cells[2]]          # 2판: 지킬 곳 열의 나무 칸은 옮기지 않음
    mv_cells = tuple(c[sel] for c in cells); mv_d = mv_d[sel]
    nz_ = mv_d != 0; mv_cells = tuple(c[nz_] for c in mv_cells); mv_d = mv_d[nz_]
    mv_ids = V[mv_cells]
    V[mv_cells] = AIR; n['나무칸옮김대상'] += len(mv_ids); n['옮긴나무덩어리_한그루'] += int(uni.sum())
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; X, Z = x0+xi, z0+zi
            g, nw = int(G[gz, gx]), int(NEW[gz, gx])
            if nw == g: continue
            col = V[:, Z-Z0, X-X0]
            if int(gyV[Z-Z0, X-X0])-64 != g: n['판독과다른열_건너뜀'] += 1; continue
            mt = MATN[gz, gx]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU; cdq = CDN[gz, gx] > 0.6
            steep = max(abs(int(NEW[min(gz+1, SZ-1), gx])-int(NEW[max(gz-1, 0), gx])), abs(int(NEW[gz, min(gx+1, SX-1)])-int(NEW[gz, max(gx-1, 0)])))
            topwas = nm[col[g+64]]
            if nw > g:
                for y in range(g+1, nw+1):
                    c_ = col[y+64]
                    if tp[c_] and not log[c_]: n['메움_잎묻음'] += 1          # 옆 나무 잎이 올라온 땅에 묻힘(덮어씀)
                    elif not (soft[c_] or c_ == AIR): n['메움_막힘_'+nm[c_]] += 1; continue
                    d_ = nw-y
                    if d_ <= 1 and OUTCROP[gz, gx]: b = ROCK
                    elif d_ == 0: b = (GR if topwas in ('grass_block', 'dirt', 'podzol', 'moss_block') else ROCK) if steep <= 2 else ROCK if steep >= 4 else (CD if cdq else GR)
                    elif d_ <= 3: b = DI if steep < 4 else ROCK
                    else: b = ROCK if mt > 1.0 else ST
                    col[y+64] = b
                if nm[col[g+64]] == 'grass_block': col[g+64] = DI
                n['메움칸'] += nw-g
            else:
                for y in range(nw+1, g+3):
                    if col[y+64] != AIR and (soft[col[y+64]] or nat[col[y+64]]): col[y+64] = AIR; n['깎음칸'] += 1
                b = GR if steep <= 2 else (CD if cdq else GR) if steep <= 3 else ROCK
                col[nw+64] = b
                if b in (GR, CD):
                    for k in (1, 2):
                        if not nat[col[nw-k+64]]: break
                        if nm[col[nw-k+64]] in ('stone', 'andesite', 'tuff', 'deepslate', 'granite', 'diorite', 'calcite'): col[nw-k+64] = DI
            if nm[col[nw+64]] == 'grass_block' and (X*7+Z*13) % 9 == 0 and col[nw+65] == AIR: col[nw+65] = SG
            V[:, Z-Z0, X-X0] = col
    # 나무 한 그루 = 가장 가까운 밑동이 같은 칸들. 놓을 자리가 막힌 칸이 8% 넘는 나무는 구멍 난 채 두지 않고 통째로 걷는다.
    ny = mv_cells[0]+mv_d; ok = (ny >= 0) & (ny < 384)
    put = np.zeros(len(ny), bool); put[ok] = soft[V[ny[ok], mv_cells[1][ok], mv_cells[2][ok]]]
    if len(ny):
        bm = np.zeros((Zn, Xn), bool); bm[bz_, bx_] = True
        _, (oz2, ox2) = nd.distance_transform_edt(~bm, return_indices=True)
        gid = oz2[mv_cells[1], mv_cells[2]]*Xn+ox2[mv_cells[1], mv_cells[2]]
        u_, inv = np.unique(gid, return_inverse=True)
        tot_ = np.bincount(inv); bad_ = np.bincount(inv, weights=~put)
        drop = (bad_/tot_ > 0.08)[inv]
        n['나무걷음_자리막힘_그루'] += int((bad_/tot_ > 0.08).sum()); n['나무걷음_자리막힘_칸'] += int(drop.sum())
        n['옮긴나무_그루'] += len(u_)
        put &= ~drop
    V[ny[put], mv_cells[1][put], mv_cells[2][put]] = mv_ids[put]
    MOVEDV = np.zeros(V.shape, bool); MOVEDV[ny[put], mv_cells[1][put], mv_cells[2][put]] = True
    n['나무칸놓음'] += int(put.sum()); n['나무칸못놓음_구멍'] += int((~put).sum()-n.get('_d', 0)) if False else 0
    # 드러난 옆면 흙 → 돌(이웃보다 3칸↑)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    dirtish = np.array([q in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol') for q in nm])
    topV = 383-np.argmax(nat[V][::-1], 0)
    FZ = nd.binary_dilation(CHG, np.ones((5, 5), bool))
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi
            if not FZ[gz, gx]: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0; t_ = topV[Zv, Xv]
            lowest = min(topV[Zv+a, Xv+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if t_-lowest < 3: continue
            mt = MATN[gz, gx]; RK = ST if mt < 0.35 else AN if mt < 1.0 else TU
            for y in range(lowest+1, t_):
                if dirtish[V[y, Zv, Xv]]: V[y, Zv, Xv] = RK; n['옆면돌'] += 1
    # 땅에 선 줄기를 잃은 나무 덩어리 걷기
    lf = tp[V] & ~log[V]; lg = log[V]; lf0 = tp[V0b] & ~log[V0b]; lg0 = log[V0b]
    lab_, k = nd.label(lf | lg, np.ones((3, 3, 3), bool)); lab0, k0 = nd.label(lf0 | lg0, np.ones((3, 3, 3), bool))
    if k:
        sup = ~(tp | soft | wat)
        def grounded(L_, K_, LG_, VV):
            gy_, gz_, gx_ = np.nonzero(LG_); okb = gy_ > 0; b_ = sup[VV[gy_[okb]-1, gz_[okb], gx_[okb]]]
            g_ = np.zeros(K_+1, bool); g_[np.unique(L_[gy_[okb][b_], gz_[okb][b_], gx_[okb][b_]])] = True; g_[0] = False; return g_
        anym = np.zeros(k+1, bool); anym[lab_[MOVEDV & (lab_ > 0)]] = True; anym[0] = False   # 2판(검토 A): 옮긴 칸이 든 덩어리도 봄
        S6 = nd.generate_binary_structure(3, 1)
        def leaning(L_, K_, VV, LG_):      # 원목 없는 잎 조각이 땅·벽에 기대 있나(12/10 정본 검토: 밑 땅을 깎으면 공중에 남음)
            t_ = np.zeros(K_+1, bool); t_[np.unique(L_[nd.binary_dilation(sup[VV], S6) & (L_ > 0)])] = True
            hl = np.zeros(K_+1, bool); hl[np.unique(L_[LG_ & (L_ > 0)])] = True; t_[0] = False; return t_ & ~hl
        okn = grounded(lab_, k, lg, V) | leaning(lab_, k, V, lg); ok0 = grounded(lab0, k0, lg0, V0b) | leaning(lab0, k0, V0b, lg0)
        fl_ = (lf | lg) & ~okn[lab_] & (ok0[lab0] | anym[lab_]) & ~protv[None]
        n['뜬나무걷음'] += int(fl_.sum()); V[fl_] = AIR
    return n
def chg_tiles():
    out = []
    for (x0, z0) in tiles():
        sx, sz = min(x0+T, BX1)-x0, min(z0+T, BZ1)-z0
        if CHG[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx].any(): out.append((x0, z0, sx, sz))
    return out
if MODE == 'plan':
    if '--얹기' in sys.argv:
        tot = collections.Counter(); NT = G.copy()
        for (x0, z0, sx, sz) in chg_tiles():
            V, (X0, Z0) = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23)
            tot += build(V, X0, Z0, x0, z0, sx, sz)
            nm, soft, leaf, log, tp, nat, wat, art = luts()
            v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]; NT[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = 383-np.argmax(nat[v][::-1], 0)-64
            print('얹기', x0, z0, dict(tot), flush=True)
        st['얹기'] = dict(tot); st['얹은뒤_설계높이와다른열'] = int((NT != NEW).sum())
        json.dump(dict(st, 가지능선=SPURS, 가지=SPATH), open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        print(json.dumps(st['얹기'], ensure_ascii=False), st['얹은뒤_설계높이와다른열'])
    sys.exit(0)
# ---------------------------------------------------------------- write
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '엘프가지'
if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
CT = chg_tiles()
regs = sorted({(x >> 9, z >> 9) for (x0, z0, sx, sz) in CT for x in (x0-24, x0+sx+24) for z in (z0-24, z0+sz+24)})
bk = WS/f'백업/15-2/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
for a, b in regs:
    f_ = L.AR/f'r.{a}.{b}.mca'
    if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
if len(list(bk.glob('*.mca'))) < sum((L.AR/f'r.{a}.{b}.mca').exists() for a, b in regs): sys.exit('백업 개수 부족')
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
tot = collections.Counter(); bad = 0
try:
    for (x0, z0, sx, sz) in CT:
        V, (X0, Z0) = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23); V0 = V.copy()
        tot += build(V, X0, Z0, x0, z0, sx, sz)
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        V2, _ = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23)
        bad += int((V2 != V).sum()); print('씀', x0, z0, dict(tot), bad, flush=True)
        if bad: raise SystemExit(f'다시 읽기 불일치 {bad} — 멈춤(백업 {bk})')
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
res = dict(st, 쓴칸=dict(tot), 다시읽기불일치=bad, 백업=str(bk), 리전=[f'r.{a}.{b}.mca' for a, b in regs])
json.dump(res, open(WS/'QA/15-2/엘프가지_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
