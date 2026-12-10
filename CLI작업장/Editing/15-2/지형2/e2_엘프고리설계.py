"""15-2 엘프 고리 칸 설계(사용자 12/10 체크리스트 4–7 권장안): 트지 않고 ② 봉우리 3·안부 4 + ③ 바깥 가지 능선 5줄.
python -I -X utf8 e2_엘프고리설계.py plan|write [--다시] [--얹기]
plan : 정본 읽기만. 판독(캐시) → 설계 높이 → 검사 수치 → 그림. --얹기 = 바뀌는 타일을 메모리에서 블록까지 얹어 나무·뜬 잎을 셈(세계 쓰기 0).
write: 게임 꺼짐 확인 → 세계잠금 → 리전 백업(백업/15-2/엘프고리_전) → 타일마다 다시 읽어 같은 설계를 얹고 write_box → 다시 읽어 대조 → 잠금 풂.
지킬 곳: 엘프 폭포(1271–1350, 2791–2854)+20, 여행자 야영지(707,3005) r45, 고목 원(1040,2880) r210, 물 6칸, 길 4칸, 인공 4칸, 설치 건물 상자 4칸.
높이는 '바뀐 양'만 부드럽게 해서 얹는다(지금 땅의 결은 그대로 남음). 나무는 밑동 땅과 함께 오르내린다."""
import sys, os, json, shutil, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2/지형2/엘프'; OUT.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/15-2'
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
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([n.endswith(('_log', '_wood')) and 'stripped' not in n for n in nm])
    # 나무 부품: 잎·원목·나무 울타리(가지)·덩굴, 엘프 조명 나무의 색유리·발광석(12/10 고목 둘레 나무 도감)
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone') or n.endswith(('_stained_glass', '_planks')) for n in nm])   # 2판: 판자(엘프 나무 도감 부품)
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab') for n in nm]))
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
D2 = rel*(f-1)*band*(1+0.15*fbm(3, (36, 14), (1, .5)))
# ---------------------------------------------------------------- 5. ③ 바깥 가지 능선 5줄 (각도°, 길이) — 2판(독립 검토 B)
# 길이는 테 바깥 절벽 끝(마루에서 바깥으로 처음 8칸 넘게 낮아지는 곳)부터 센다. 높이는 그 자리 테 높이에서 바깥 들 +6까지 빨리 내려감.
# 가로 단면은 가장자리 기울기 0(스무스스텝), 폭은 길이 따라 크게 출렁임, 굽이(느린 사인 + 작은 흔들림), 곁가지 1줄, 부드러운 최대로 잇기.
SPURS = [(40, 230), (130, 200), (215, 260), (300, 190), (275, 150)]
def smax(a, b, k=6.0): return 0.5*(a+b+np.sqrt((a-b)**2+k*k))
SPUR = np.full(G.shape, -1e4); SPATH = []
def spur_field(pk, hstart, base, wd0, j, k_):
    mm = np.ones(G.shape, bool); S = np.zeros(G.shape)
    for i_, (qx, qz) in enumerate(pk):
        ix, iz = int(qx)-BX0, int(qz)-BZ0
        if 0 <= ix < SX and 0 <= iz < SZ: mm[iz, ix] = False; S[iz, ix] = i_/(len(pk)-1)
    dist, (iz_, ix_) = nd.distance_transform_edt(mm, return_indices=True); s = S[iz_, ix_]
    hh = base+6+(hstart-base-6)*(1-s)**1.8
    wd = np.maximum((wd0-0.5*wd0*s)*(1+0.45*fbm(400+j*7+k_, (30, 10), (1, .5))), 10)
    prof = sstep(1-dist/wd)
    return np.where(dist < wd, base+(hh-base)*prof+4*fbm(500+j*7+k_, (12, 5), (1, .6))*prof, -1e4)
USE_SPUR = '--가지' in sys.argv        # 12/10 3판: 가지 능선은 두 번 다 인위적(검토 B·2판 확대) → 따로 다시 설계. 기본은 ② 봉우리·안부만
for j, (a0, ln) in enumerate(SPURS if USE_SPUR else []):
    g = np.random.default_rng(300+j); t = np.radians(a0)
    rs = np.arange(int(rcs[a0]), int(rcs[a0])+200); xs = (CX+rs*np.cos(t)).astype(int)-BX0; zs = (CZ+rs*np.sin(t)).astype(int)-BZ0
    ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ); hp = Gs[zs[ok], xs[ok]]
    i_lip = int(np.argmax(hp < top[a0]-8)) if (hp < top[a0]-8).any() else 0; r_lip = int(rs[ok][i_lip]); hstart = float(hp[max(i_lip-1, 0)])-2
    ring = (R > r_lip+ln) & (R < r_lip+ln+80) & (np.abs((TH-a0+180) % 360-180) < 25)
    base = float(np.percentile(Gs[ring], 50)) if ring.any() else fl[a0]
    ph = g.uniform(0, 6.28); amp = g.uniform(0.2, 0.4); rw = 0.0
    px, pz = CX+(r_lip-6)*np.cos(t), CZ+(r_lip-6)*np.sin(t); pts = []
    for s_ in np.arange(0, ln, 3):
        rw += g.normal(0, 0.04); head = t+amp*np.sin(2*np.pi*0.8*s_/ln+ph)+rw
        px += 3*np.cos(head); pz += 3*np.sin(head); pts.append((px, pz))
    pk = np.array(pts); SPATH.append(pk.tolist())
    SPUR = smax(SPUR, spur_field(pk, hstart, base, 60, j, 0))
    # 곁가지: 본 줄기 35–55% 자리에서 ±45–65° 갈라져 본 길이의 35%
    i0 = int(len(pk)*g.uniform(0.35, 0.55)); sd = g.choice([-1, 1])*np.radians(g.uniform(45, 65)); h0 = base+6+(hstart-base-6)*(1-i0/len(pk))**1.8
    qx, qz = pk[i0]; hd = t+sd; bp = []
    for s_ in np.arange(0, 0.35*ln, 3):
        hd += g.normal(0, 0.06)-0.03*np.sin(hd-t-sd); qx += 3*np.cos(hd); qz += 3*np.sin(hd); bp.append((qx, qz))
    bp = np.array(bp); SPATH.append(bp.tolist())
    SPUR = smax(SPUR, spur_field(bp, h0, base, 34, j, 1))
    print('가지', a0, '절벽끝 r', r_lip, '시작Y', int(hstart), '바깥들Y', int(base), flush=True)
SPUR = np.where(SPUR > -1e3, SPUR, -1e4)*1.0
SPW = sstep((R-rcm)/20)                       # 마루 안쪽은 건드리지 않게(20칸에 걸쳐)
# ---------------------------------------------------------------- 6. 새 지면 높이 = 지금 + 부드럽게 한 바뀐 양
H2 = Gs+D2
H2 = np.where(SPUR > -1e3, H2+(smax(H2, SPUR)-H2)*SPW, H2)
# 지킬 곳 둘레 줄임 거리 = 14 + 바뀔 양(크게 바뀌는 곳은 길게 줄여 지킬 곳 옆에 벽이 서지 않게, 비탈 평균 1칸/칸 이하)
DP = nd.distance_transform_edt(~PROT)
LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs)*EF, 6)
FADE = sstep(DP/LF)*EF
DEL = nd.gaussian_filter((H2-Gs)*FADE, 2.0)
DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
NEW = np.where(PROT, G, G+np.round(DEL).astype(int))
NEW = np.minimum(NEW, np.maximum(G, 235))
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
for nm_, (a0, kk, w) in [('봉우리60', PEAK[0]), ('봉우리235', PEAK[1]), ('봉우리290', PEAK[2]), ('안부110', SAD[0]), ('안부20', SAD[1]), ('안부262', SAD[2]), ('안부318', SAD[3])]:
    st['마루'][nm_] = [int(top[a0]), int(top2[a0])]
dz = np.abs(np.diff(NEW, axis=0)); dx = np.abs(np.diff(NEW, axis=1)); cz2 = CHG[1:] | CHG[:-1]; cx2 = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dz[cz2], dx[cx2]].clip(0, 8).tolist()).items()))
st['바뀐곳_이웃높이차_원래'] = dict(sorted(collections.Counter(np.r_[np.abs(np.diff(G, axis=0))[cz2], np.abs(np.diff(G, axis=1))[cx2]].clip(0, 8).tolist()).items()))
st['나무열_바뀜'] = int((TREE & CHG).sum())
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, PROT=PROT, origin=np.array([BX0, BZ0]))
json.dump(dict(st, 봉우리=PEAK, 안부=SAD, 가지능선=SPURS, 가지길=SPATH), open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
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
        fl_ = (lf | lg) & ~grounded(lab_, k, lg, V)[lab_] & (grounded(lab0, k0, lg0, V0b)[lab0] | anym[lab_]) & ~protv[None]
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
        json.dump(dict(st, 봉우리=PEAK, 안부=SAD, 가지능선=SPURS, 가지길=SPATH), open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        print(json.dumps(st['얹기'], ensure_ascii=False), st['얹은뒤_설계높이와다른열'])
    sys.exit(0)
# ---------------------------------------------------------------- write
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '엘프고리'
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
json.dump(res, open(WS/'QA/15-2/엘프고리_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
