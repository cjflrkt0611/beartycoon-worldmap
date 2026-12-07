"""15-1 길 독립 검토 — 분석. 수집.npz·수집_3d.json → QA/15-1/검토_길.json"""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-1/검토_길'
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']; RH = C['RH']; GAP = C['GAP']; TOWN = C['TOWN']
S = np.load(OUT/'수집.npz'); K3 = json.load(open(OUT/'수집_3d.json', encoding='utf8'))
keys = [str(k) for k in S['keys']]; NM = np.array([k.split('[')[0].split(':')[-1] for k in keys])
def kv(i):
    k = keys[i]; return dict(p.split('=') for p in k[k.find('[')+1:-1].split(',')) if '[' in k else {}
SZ, SX = ROAD.shape
RZ, RX = S['RZ'], S['RX']; COLC = S['COLC']; COLB = S['COLB']
ROADMAT = set('dirt_path coarse_dirt gravel packed_mud rooted_dirt mud cobblestone mossy_cobblestone tuff_bricks sandstone smooth_sandstone mud_bricks'.split())
ROADSLAB = set('mossy_cobblestone_slab cobblestone_slab tuff_brick_slab sandstone_slab mud_brick_slab smooth_sandstone_slab'.split())
GAPOK = set('grass_block snow_block sand red_sand mud podzol'.split())
OPEN = set('air cave_air void_air light short_grass tall_grass fern large_fern bush snow leaf_litter wildflowers firefly_bush dandelion poppy cornflower oxeye_daisy azure_bluet '
           'pink_petals short_dry_grass tall_dry_grass sweet_berry_bush dead_bush moss_carpet allium lily_of_the_valley red_mushroom brown_mushroom vine glow_lichen '
           'pale_moss_carpet cactus_flower red_tulip orange_tulip white_tulip pink_tulip blue_orchid sunflower lilac rose_bush peony open_eyeblossom closed_eyeblossom '
           'torchflower torch wall_torch soul_torch redstone_torch hanging_roots spore_blossom pitcher_plant small_dripleaf'.split())
FLU = set('water lava bubble_column kelp kelp_plant seagrass tall_seagrass'.split())
def passable(n): return n in OPEN or n.endswith(('_carpet', '_sapling', '_button', '_pressure_plate'))
def blocking(n): return not passable(n) and n not in FLU
def is_bslab(i): return NM[i] in ROADSLAB and kv(i).get('type') == 'bottom'
known_br = [('분기 여울', 1689, 3413), ('고리길 밑 굴', 1680, 3364), ('해자 통로 북', 1796, 3807), ('해자 통로 남', 1788, 3902), ('길 굽이 밑 굴', 1545, 3956)]
OTHER = [('D1 다리(12/08 설치)', 3880, 2500, 4170, 2800), ('거인 뼈(12/08 설치)', 2480, 1960, 3000, 2220)]
def other_zone(x, z):
    for nm, a, b, c, d in OTHER:
        if a <= x <= c and b <= z <= d: return nm
    return ''
R = dict(기준={}, 결함={})
n = RZ.size
cat1 = collections.Counter(); D1 = []; HEAD = []; EFF = np.full((SZ, SX), np.nan, np.float32); SUB = collections.Counter(); topcnt = collections.Counter()
for idx in range(n):
    z, x = int(RZ[idx]), int(RX[idx]); r = int(RH[z, x]); c = COLC[idx]; nm = NM[c]
    wx, wz = x+OX, z+OZ
    slab = is_bslab(c[4]); top = nm[3]; up1 = nm[4]
    topcnt[top if not slab else up1+'(턱)'] += 1
    # 1) 노면
    if slab: kind = '턱반블록'
    elif top in ROADMAT: kind = '길재질'
    elif top in GAPOK and GAP[z, x]: kind = '풀틈'
    elif top.endswith('terracotta') and GAP[z, x]: kind = '풀틈'
    elif top in FLU: kind = '물·액체'
    elif passable(top): kind = '구멍(빈칸)'
    else: kind = '다른블록:'+top
    if blocking(up1) and not slab: kind2 = '윗칸덮임:'+up1
    else: kind2 = ''
    cat1[kind] += 1
    if kind in ('물·액체', '구멍(빈칸)') or kind.startswith('다른블록') or kind2:
        D1.append(dict(x=wx, y=r, z=wz, 종류=kind2 or kind, 위=list(nm[3:7]), 백업=list(NM[COLB[idx]][3:7]), 다른작업=other_zone(wx, wz)))
    # 유효 높이
    if slab: e = r+1.5
    elif blocking(top):
        e = r+2 if blocking(up1) else r+1
        if blocking(up1) and is_bslab(c[5]): e = r+2.5
    else:
        e = np.nan
        for k in (2, 1, 0):
            if blocking(nm[k]): e = r-3+k+1; break
        if np.isnan(e): e = r-3
    EFF[z, x] = e
    # 2) 머리 위(길 윗면 위 1–3칸, 턱 반블록 빼고)
    rng = (5, 6) if slab else (4, 5, 6)
    bl = [(k, nm[k]) for k in rng if blocking(nm[k])]
    wet = [k for k in (4, 5) if nm[k] in FLU]
    if bl:
        walk = [k for k, _ in bl if k in ((5, 6) if slab else (4, 5))]
        sub = '걷기막힘' if walk else '점프칸막힘'
        SUB[sub] += 1
        HEAD.append(dict(x=wx, y=r, z=wz, 막힘=sorted({b for _, b in bl}), 높이=[r-3+k for k, _ in bl], 구분=sub,
                         백업=[NM[COLB[idx][k]] for k, _ in bl], 다른작업=other_zone(wx, wz)))
    if wet: SUB['물에잠김'] += 1
R['노면_분류'] = dict(cat1); R['노면_윗블록상위'] = topcnt.most_common(25)
R['결함']['노면끊김'] = D1; R['결함']['머리위막힘'] = HEAD; R['머리위_구분'] = dict(SUB)
# 3) 이웃 길 칸 높이 차
STEP = []; st = collections.Counter()
for dz, dx in ((0, 1), (1, 0)):
    a = EFF[:SZ-dz, :SX-dx]; b = EFF[dz:, dx:]
    m = ~np.isnan(a) & ~np.isnan(b); d = np.abs(a-b)
    for v in (0.5, 1.0, 1.5, 2.0):
        st[str(v)] += int((m & (np.abs(d-v) < 0.01)).sum())
    st['2.5이상'] += int((m & (d >= 2.49)).sum())
    z1_, x1_ = np.nonzero(m & (np.abs(d-1.0) < 0.01))
    R.setdefault('참고_한칸턱_반블록없음', []).extend(dict(x=int(x+OX), z=int(z+OZ), 높이=[float(a[z, x]), float(b[z, x])], 방향='동' if dx else '남', 다른작업=other_zone(int(x+OX), int(z+OZ))) for z, x in zip(z1_, x1_))
    zz, xx = np.nonzero(m & (d >= 1.49))
    for z, x in zip(zz, xx):
        STEP.append(dict(x=int(x+OX), z=int(z+OZ), 높이=[float(a[z, x]), float(b[z, x])], 차=float(d[z, x]), 방향='동' if dx else '남'))
R['이웃높이차_쌍수'] = dict(st); R['결함']['높이차'] = STEP
# 4) 중심선 빈칸(물 앞 끊김)
CL = S['CL']; CLR = S['CLR']; WT = S['WATERTOP']; TOPC = S['TOPC']; H = S['H']
gapm = CL & ~ROAD
lab, nl = nd.label(nd.binary_dilation(gapm, iterations=2) & ~ROAD); lab = np.where(gapm, lab, 0)
WB = []
for k in range(1, nl+1):
    zz, xx = np.nonzero(lab == k)
    if zz.size == 0: continue
    w = int(WT[zz, xx].sum()); tops = collections.Counter(NM[TOPC[zz, xx]].tolist()).most_common(4)
    cx, cz = int(np.median(xx))+OX, int(np.median(zz))+OZ
    near = min(known_br, key=lambda b: np.hypot(b[1]-cx, b[2]-cz)); dk = float(np.hypot(near[1]-cx, near[2]-cz))
    WB.append(dict(x=cx, y=int(np.median(H[zz, xx])), z=cz, 칸=int(zz.size), 물칸=w, 윗블록=tops, 가까운알려진다리=near[0] if dk <= 30 else '', 거리=round(dk, 1),
                   다른작업=other_zone(cx, cz)))
R['중심선빈칸_묶음'] = WB
R['결함']['물앞끊김'] = [w for w in WB if w['물칸'] > 0 and not w['가까운알려진다리'] and not w['다른작업']]
R['알려진다리자리'] = [w for w in WB if w['물칸'] > 0 and w['가까운알려진다리']]
# 6) 3차원 새 것
def tagz(L_):
    for e in L_: e['다른작업'] = other_zone(e['x'], e['z'])
    return L_
FL = tagz(K3['FLOAT']); HG = tagz(K3['HANG']); LK = tagz(K3['LEAK']); FN = tagz(K3['FLOWNEW'])
R['뜬덩어리_전체'] = FL
R['결함']['새뜬덩어리'] = [e for e in FL if not e['다른작업'] and not e['백업도뜸']]
R['결함']['걸린모래'] = [e for e in HG if not e['다른작업']]
R['결함']['물샐자리'] = [e for e in LK if not e['다른작업']]
R['결함']['새흐르는물'] = [e for e in FN if not e['다른작업']]
R['백업없는리전'] = K3['백업없는리전']
# 7) 둑 새 턱(3칸↑), 곧은 절단면
HB = S['HB']; CHG = S['CHG']; TOPB = S['TOPB']
dout = nd.distance_transform_edt(~ROAD)
Hf = H.astype(np.int32); HBf = HB.astype(np.int32)
LED = np.zeros((SZ, SX), bool); LED2 = np.zeros((SZ, SX), bool); ledinfo = {}
for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    nb = np.roll(Hf, (-dz, -dx), (0, 1)); nbb = np.roll(HBf, (-dz, -dx), (0, 1)); nch = np.roll(CHG, (-dz, -dx), (0, 1))
    rise = Hf-nb; riseb = HBf-nbb
    valid = (Hf > -900) & (nb > -900) & (dout <= 7) & (np.roll(dout, (-dz, -dx), (0, 1)) <= 7) & (CHG | nch)
    LED |= valid & (rise >= 3) & (riseb < 3)
    LED2 |= valid & (rise == 2) & (riseb < 2)
for z in (0, SZ-1): LED[z] = False
LED[:, [0, SX-1]] = False
lab, nl = nd.label(LED, np.ones((3, 3)))
LEDGES = []
for k, sl in enumerate(nd.find_objects(lab), 1):
    zz, xx = np.nonzero(lab[sl] == k); zz = zz+sl[0].start; xx = xx+sl[1].start
    gx, gz = xx+OX, zz+OZ
    pts = np.c_[gx, gz].astype(float); ln = 0.0; dev = 0.0
    if len(pts) >= 3:
        c0 = pts.mean(0); u, s_, vt = np.linalg.svd(pts-c0); pr = (pts-c0)@vt[0]; pe = (pts-c0)@vt[1]
        ln = float(pr.max()-pr.min()+1); dev = float(np.abs(pe).max())
    hmax = int(max(Hf[z, x]-min(Hf[max(z-1, 0):z+2, max(x-1, 0):x+2].min(), Hf[z, x]) for z, x in zip(zz, xx)))
    e = dict(x=int(np.median(gx)), y=int(np.median(Hf[zz, xx])), z=int(np.median(gz)), 칸=int(zz.size), 길이=round(ln, 1), 직선벗어남=round(dev, 1),
             최대높이차=hmax, 길안칸=int(ROAD[zz, xx].sum()), 다른작업=other_zone(int(np.median(gx)), int(np.median(gz))))
    e['곧음'] = bool(ln >= 16 and dev <= 1.0)
    LEDGES.append(e)
R['결함']['새턱3칸이상'] = [e for e in LEDGES if not e['다른작업']]
R['새턱2칸_칸수'] = int((LED2 & ~LED).sum())
# 둑 손댄 칸 중 원래 3칸 이상이 남은 길 옆 벽(길 칸 바로 옆 3칸↑, 새로 생긴 것)
# 8) 29행: 손댄 둘레 끝 단차, 새 흙·잔디 층
offch = CHG & ~ROAD & (dout <= 6)
NAMEC = NM[S['TOPC']]; NAMEB = NM[TOPB]
SOIL = set('grass_block dirt podzol coarse_dirt rooted_dirt mud moss_block snow_block mycelium dirt_path farmland pale_moss_block'.split())
newsoil = offch & np.isin(NAMEC, ['grass_block', 'dirt']) & ~np.isin(NAMEB, list(SOIL)) & (Hf != HBf)
ns = []; zz, xx = np.nonzero(newsoil)
for z, x in zip(zz, xx):
    if not other_zone(int(x+OX), int(z+OZ)): ns.append(dict(x=int(x+OX), y=int(Hf[z, x]), z=int(z+OZ), 지금=str(NAMEC[z, x]), 원래=str(NAMEB[z, x]), 높이차=int(Hf[z, x]-HBf[z, x])))
R['결함']['새흙잔디층'] = ns
edge = 0; edge2 = 0; EDG = []
for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    nb = np.roll(Hf, (-dz, -dx), (0, 1)); nbb = np.roll(HBf, (-dz, -dx), (0, 1)); nch = np.roll(CHG, (-dz, -dx), (0, 1)); nrd = np.roll(ROAD, (-dz, -dx), (0, 1))
    m = offch & ~nch & ~nrd & (nb > -900) & (np.abs(Hf-nb) >= 1) & (np.abs(Hf-nb) > np.abs(HBf-nbb))
    edge += int(m.sum()); m2 = m & (np.abs(Hf-nb) >= 2); edge2 += int(m2.sum())
    zz, xx = np.nonzero(m2)
    for z, x in zip(zz, xx):
        if not other_zone(int(x+OX), int(z+OZ)): EDG.append(dict(x=int(x+OX), y=int(Hf[z, x]), z=int(z+OZ), 차=int(Hf[z, x]-nb[z, x]), 원래차=int(HBf[z, x]-nbb[z, x])))
R['손댄끝단차_1이상_쌍'] = edge; R['결함']['손댄끝단차2이상'] = EDG
R['손댄열_길밖'] = int(offch.sum())
cnts = {k: len(v) for k, v in R['결함'].items()}
R['결함수'] = cnts
json.dump(R, open(WS/'QA/15-1/검토_길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps(cnts, ensure_ascii=False))
print('노면', dict(cat1)); print('머리', dict(SUB)); print('높이차', dict(st))
print('중심선빈칸', [(w['x'], w['z'], w['칸'], w['물칸'], w['가까운알려진다리'], w['윗블록'][:2], w['다른작업']) for w in WB])
