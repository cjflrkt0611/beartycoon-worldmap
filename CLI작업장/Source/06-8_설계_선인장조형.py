"""06-8 설계 ②: 사막 큰 선인장 조형 다시 만들기.
- 옛 조형: green_concrete 칸 + 그것과 이어진(26이웃) 일반 terracotta 칸(콘크리트 최저 높이 이상) → 걷음. 둘레 지면보다 낮은 칸은 둘레 모래, 위는 공기.
- 새 조형: 옛 자리 ±10 안의 평평한 모래 자리에 하나하나 다른 사와로 선인장(줄기 지름 3–5 둥근 단면, 세로 골 줄무늬 = 초록 테라코타 주재료 + 초록 콘크리트 + 라임 테라코타,
  팔 1–4개 다른 높이·길이·굽는 높이, 둥근 꼭대기, 일부 꽃(분홍·노랑 테라코타 작은 무리)), 밑동 모래 둔덕·작은 바위·마른 풀.
  일부는 마른 선인장(갈색 테라코타)·쓰러진 선인장.
- 잠금: 05-0B5 외벽·랜드마크(피라미드·아치·화석·진입로)·시험 구역·인공 블록+3칸 → 새 칸 0. 작은 선인장(cactus) 칸과 수평 2칸 안 새 칸 0(생존 조건).
월드 쓰기 없음 → Editing/06-8_편집_선인장조형.npz, QA/06-8_선인장조형_설계.json
실행: python -I Source/06-8_설계_선인장조형.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR
from b41_vol import load_box
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-8'
rng = np.random.default_rng(6808)
def S(n, **p): return REG.get(n, **p)
def rnd(v): return int(math.floor(v+0.5))
nm_ = lambda: np.array(REG.names)
J = json.loads((QA/'06-8_콘크리트조사.json').read_text(encoding='utf8'))['green_concrete']['목록']
# 덩어리 → 자리(수평 12칸 안 묶음)
cent = []
for c in J:
    cx = (c['x'][0]+c['x'][1])/2; cz = (c['z'][0]+c['z'][1])/2
    for s in cent:
        if abs(s['cx']-cx) <= 12 and abs(s['cz']-cz) <= 12:
            s['parts'].append(c); break
    else: cent.append(dict(cx=cx, cz=cz, parts=[c]))
for s in cent:
    xs = [v for p in s['parts'] for v in p['x']]; zs = [v for p in s['parts'] for v in p['z']]; ys = [v for p in s['parts'] for v in p['y']]
    s['x0'], s['x1'], s['z0'], s['z1'], s['y0'], s['y1'] = min(xs), max(xs), min(zs), max(zs), min(ys), max(ys)
    s['cx'] = (s['x0']+s['x1'])/2; s['cz'] = (s['z0']+s['z1'])/2
    s['칸'] = sum(p['칸'] for p in s['parts'])
cent.sort(key=lambda s: (s['cz'], s['cx']))
print('자리', len(cent))
# 잠금(05-0B5)
D5 = np.load(ED/'05-0B5_설계.npz'); X5, Z5 = 1456, 1968
def lock_at(x0, z0, x1, z1):
    out = {}
    for k in ('WALL', 'LMK', 'TZ', 'LOCK', 'BASIN'):
        out[k] = D5[k][z0-Z5:z1-Z5, x0-X5:x1-X5]
    return out
LMKLAB, _nl = nd.label(D5['LMK'][2600-Z5:4150-Z5, 4000-X5:5950-X5])
LMKLAB = np.pad(LMKLAB, ((2600-Z5, D5['LMK'].shape[0]-(4150-Z5)), (4000-X5, D5['LMK'].shape[1]-(5950-X5))))
LMKSZ = np.bincount(LMKLAB.ravel())
ART_KW = ('brick', 'polished', 'smooth_', 'stairs', 'slab', 'chiseled', 'tiles', 'cut_', '_wall', 'dirt_path', 'planks', 'fence', 'glass', 'pillar', 'lantern', 'torch', 'wool', 'quartz', 'bone_block')
MAT = dict(gt=S('green_terracotta'), gc=S('green_concrete'), lt=S('lime_terracotta'), bt=S('brown_terracotta'), tc=S('terracotta'), lgt=S('light_gray_terracotta'),
           pink=S('pink_terracotta'), yel=S('yellow_terracotta'), sand=S('sand'), rsand=S('red_sand'), sst=S('sandstone'), ande=S('andesite'), cob=S('cobblestone'),
           gran=S('granite'), db=S('dead_bush'), sdg=S('short_dry_grass'), tdg=S('tall_dry_grass'))
nm = nm_()
E = {}      # (x,y,z) → (새, 옛)
def put(V, ox, oy, oz, x, y, z, s):
    iy, iz, ix = y-oy, z-oz, x-ox
    if not (0 <= iy < V.shape[0] and 0 <= iz < V.shape[1] and 0 <= ix < V.shape[2]): return False
    k = (x, y, z)
    old = E[k][1] if k in E else int(V[iy, iz, ix])
    E[k] = (int(s), old); V[iy, iz, ix] = s
    return True
# 자리별 다양성 계획: 종류·높이·팔 수(같은 모양 되풀이 0)
NS = len(cent)
kinds = ['산']*NS
order = rng.permutation(NS)
for i in order[:2]: kinds[i] = '마른'
for i in order[2:4]: kinds[i] = '쓰러진'
heights = rng.permutation(np.round(np.linspace(8, 22, NS)).astype(int))
arms_n = [int(v) for v in rng.permutation([1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 1, 2, 3, 4, 2, 3][:NS])]
flower = [bool(rng.random() < 0.45) for _ in range(NS)]
REPORT = []
BODYALL = []
for si, s in enumerate(cent):
    PAD = 30
    bx0, bz0, bx1, bz1 = int(s['x0'])-PAD, int(s['z0'])-PAD, int(s['x1'])+PAD+1, int(s['z1'])+PAD+1
    by0, by1 = s['y0']-14, s['y1']+16
    V = load_box(bx0, bz0, bx1, bz1, by0, by1, src=BK)
    for (ex_, ey_, ez_), (sn_, so_) in E.items():       # 앞 자리 편집이 겹치면 반영
        if bx0 <= ex_ < bx1 and by0 <= ey_ < by1 and bz0 <= ez_ < bz1: V[ey_-by0, ez_-bz0, ex_-bx0] = sn_
    V0 = V.copy()
    nm = nm_()
    N = nm[V]
    # 옛 조형 칸
    gc = N == 'green_concrete'
    cand = gc | (N == 'terracotta')
    cand[:max(0, s['y0']-by0)] = False
    lab, n = nd.label(cand, structure=np.ones((3, 3, 3), bool))
    ids = np.unique(lab[gc]); ids = ids[ids > 0]
    old = np.isin(lab, ids)
    # 둘레 지면(옛 조형 제외)
    sol = ~np.isin(N, ['air', 'cave_air', 'water', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus']) & ~old
    top = np.where(sol.any(0), V.shape[0]-1-np.argmax(sol[::-1], 0), -1)
    foot = old.any(0)
    ring = nd.binary_dilation(foot, iterations=3) & ~foot
    gH = int(np.median(top[ring]))
    tn = np.take_along_axis(N, np.clip(top, 0, None)[None], 0)[0]
    sandmat = 'red_sand' if (tn[ring] == 'red_sand').sum() > (tn[ring] == 'sand').sum() else 'sand'
    oy, oz, ox = np.nonzero(old)
    rm = dict(칸=int(old.sum()), 콘크리트=int(gc[old].sum()), 테라코타=int((N[old] == 'terracotta').sum()), 메움=0)
    for y, z, x in zip(oy, oz, ox):
        if y <= gH:
            put(V, bx0, by0, bz0, x+bx0, y+by0, z+bz0, MAT['sand'] if sandmat == 'sand' else MAT['rsand']); rm['메움'] += 1
        else:
            put(V, bx0, by0, bz0, x+bx0, y+by0, z+bz0, AIR)
    # 옛 발자국 안 지면 높이 맞추기(둘레보다 낮으면 모래로)
    for z, x in zip(*np.nonzero(foot)):
        for y in range(max(0, top[z, x]+1), gH+1):
            if nm[V[y, z, x]] in ('air', 'cave_air'): put(V, bx0, by0, bz0, x+bx0, y+by0, z+bz0, MAT['sand'] if sandmat == 'sand' else MAT['rsand']); rm['메움'] += 1
    # 잠금
    L = lock_at(bx0, bz0, bx1, bz1)
    N = nm_()[V]
    artc = np.vectorize(lambda n: any(k in n for k in ART_KW))(N).any(0)
    # 랜드마크 잠금 중 이 조형 자체를 잠근 덩어리(옛 발자국과 겹치고, 전체 크기가 조형 둘레 원판 정도)만 푼다. 크기는 전체 배열에서 잰다.
    lmk_full_lab = LMKLAB[bz0-Z5:bz1-Z5, bx0-X5:bx1-X5]
    ids_ = np.unique(lmk_full_lab[nd.binary_dilation(foot, iterations=2)]); ids_ = ids_[ids_ > 0]
    own = [int(i) for i in ids_ if LMKSZ[i] <= 1600]
    info_lmk = [dict(덩어리=int(i), 칸=int(LMKSZ[i]), 풀음=int(i) in own) for i in ids_]
    LMKown = np.isin(lmk_full_lab, own)
    if not own:
        # 큰 랜드마크 안의 옛 조형: 옛 중심 반지름 10 안만 푼다(인공 블록+3칸·외벽 잠금은 그대로)
        zz_g, xx_g = np.mgrid[0:V.shape[1], 0:V.shape[2]]
        LMKown = np.hypot(xx_g-(s['cx']-bx0), zz_g-(s['cz']-bz0)) <= 10
        info_lmk.append(dict(큰랜드마크안=True, 풀음='옛 중심 반지름 10'))
    LK = L['WALL'] | (L['LMK'] & ~LMKown) | L['TZ'] | nd.binary_dilation(artc, iterations=3)
    cac = (N == 'cactus').any(0)
    NOCAC = nd.binary_dilation(cac, structure=np.ones((3, 3), bool), iterations=2)
    sol = ~np.isin(N, ['air', 'cave_air', 'water', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'tall_grass', 'cactus'])
    top = np.where(sol.any(0), V.shape[0]-1-np.argmax(sol[::-1], 0), -1)
    tn = np.take_along_axis(N, np.clip(top, 0, None)[None], 0)[0]
    issand = np.isin(tn, ['sand', 'red_sand'])
    cx, cz = s['cx']-bx0, s['cz']-bz0
    info = dict(번호=si+1, 옛자리=[int(s['x0']), int(s['z0']), int(s['x1']), int(s['z1'])], 옛높이=[int(s['y0']), int(s['y1'])], 옛칸=s['칸'], 걷기=rm, 둘레모래=sandmat)
    info['랜드마크잠금'] = info_lmk
    x, z, gy = 0, 0, 0          # 모양은 (0,0,0) 기준으로 만든 뒤 자리를 고른다
    kind = kinds[si]; Ht = int(heights[si]); na = arms_n[si]
    rt = float(rng.choice([1.5, 2.0, 2.0, 2.5])) if Ht >= 12 else float(rng.choice([1.5, 1.5, 2.0]))
    phase = rng.uniform(0, 2*math.pi); nrib = int(rng.choice([8, 10, 12]))
    light = rng.uniform(0, 2*math.pi)
    body = {}     # (x,y,z) → 상태
    def rib_mat(dx_, dz_, kind_):
        a = math.atan2(dz_, dx_)
        rib = int(((a+phase) % (2*math.pi))/(2*math.pi)*nrib)
        lit = math.cos(a-light)
        if kind_ == '마른':
            return MAT['bt'] if rib % 3 else (MAT['tc'] if lit > 0 else MAT['lgt'])
        if rib % 2 == 1: return MAT['gc'] if lit < 0.3 else MAT['gt']
        return MAT['lt'] if (lit > 0.55 and rib % 4 == 0) else MAT['gt']
    def disc(cx_, cy_, cz_, rad, kind_, rough=0.0):
        R = int(math.ceil(rad))
        for ddz in range(-R, R+1):
            for ddx in range(-R, R+1):
                if ddx*ddx+ddz*ddz <= rad*rad+rough:
                    body[(cx_+ddx, cy_, cz_+ddz)] = rib_mat(ddx, ddz, kind_)
    arms = []
    if kind in ('산', '마른'):
        Hs = Ht if kind == '산' else max(8, Ht-int(rng.integers(2, 6)))
        for k in range(Hs):
            rr = rt
            if k >= Hs-2: rr = rt-(0.9 if k == Hs-1 else 0.35)       # 둥근 꼭대기
            if kind == '마른' and k >= Hs-3: rr = rt-0.6-(k-(Hs-3))*0.4
            disc(x, gy+1+k, z, max(rr, 0.6), kind, rough=rng.uniform(0.0, 0.7) if rng.random() < 0.3 else 0.0)
        # 팔
        hs_used = []
        dirs_used = []
        for ai in range(na):
            for _try in range(40):
                hy = int(rng.integers(int(Hs*0.3), max(int(Hs*0.3)+1, int(Hs*0.72))))
                ang = rng.uniform(0, 2*math.pi)
                if all(abs(hy-h2) >= 2 for h2 in hs_used) and all(abs(((ang-a2+math.pi) % (2*math.pi))-math.pi) > 0.9 for a2 in dirs_used): break
            hs_used.append(hy); dirs_used.append(ang)
            ra = 1.5 if rt >= 2 else float(rng.choice([1.0, 1.5]))
            out_len = int(rng.integers(2, 5))+int(rt)
            up_len = int(rng.integers(3, max(4, min(10, Hs-hy-1))+1)) if kind == '산' else int(rng.integers(1, 4))
            ux, uz = math.cos(ang), math.sin(ang)
            # 옆으로(조금 올라가며), 굽어 위로
            px, pz, py = float(x), float(z), float(gy+1+hy)
            for st_ in range(out_len*2):
                px += ux*0.5; pz += uz*0.5
                if st_ >= out_len*2-3: py += 0.5
                disc(rnd(px), rnd(py), rnd(pz), ra, kind)
            for k in range(up_len):
                py += 1
                rr = ra if k < up_len-1 else max(0.6, ra-0.5)
                disc(rnd(px), rnd(py), rnd(pz), rr, kind)
            arms.append(dict(높이=int(hy+1), 방위=int(math.degrees(ang) % 360), 옆=int(out_len), 위=int(up_len)))
        top_y = gy+Hs
        if kind == '산' and flower[si]:
            fl = 0
            for _ in range(int(rng.integers(3, 7))):
                ddx, ddz = int(rng.integers(-1, 2)), int(rng.integers(-1, 2))
                k = (x+ddx, top_y+1, z+ddz)
                if (x+ddx, top_y, z+ddz) in body:
                    body[k] = MAT['pink'] if rng.random() < 0.6 else MAT['yel']; fl += 1
            # 팔 끝에도 한두 송이
            info['꽃칸'] = fl
        if kind == '마른':
            # 마른 선인장: 갈색 줄기 사이 빈 골(갈비뼈처럼) — 줄기 바깥 고리 일부를 비움
            for (bx_, by_, bz_), m in list(body.items()):
                if (by_-gy) % 4 == 2 and m == MAT['lgt']: del body[(bx_, by_, bz_)]
        info.update(종류=kind, 높이=int(Hs+(1 if (kind == '산' and flower[si]) else 0)), 줄기높이=int(Hs), 줄기지름=rnd(rt*2), 팔수=len(arms), 팔=arms)
    else:
        # 쓰러진 선인장: 옆으로 누운 줄기(반쯤 묻힘), 꺾인 팔 하나, 밑동 그루터기
        Lf = int(np.clip(Ht*0.7, 7, 14)); ang = rng.uniform(0, 2*math.pi); ux, uz = math.cos(ang), math.sin(ang)
        dry = rng.random() < 0.5
        kind_m = '마른' if dry else '산'
        rr = 1.5
        stump = int(rng.integers(2, 4))
        for k in range(stump): disc(x, gy+1+k, z, rr, kind_m)
        for st_ in range(Lf*2):
            px = x+ux*(st_*0.5+2); pz = z+uz*(st_*0.5+2)
            cy = gy+1+(0 if st_ < Lf*2-4 else 0)
            # 누운 원통: 단면은 (수직, 옆) 원
            vx, vz = -uz, ux
            for a_ in np.linspace(-1.5, 1.5, 7):
                for h_ in (-1, 0, 1):
                    if a_*a_+h_*h_ <= 2.4:
                        qx, qz, qy = rnd(px+vx*a_), rnd(pz+vz*a_), cy+h_
                        if qy > gy-1:
                            ddx, ddz = a_, h_
                            body[(qx, qy, qz)] = rib_mat(ddx+0.01, ddz, kind_m) if not (dry and rng.random() < 0.25) else MAT['bt']
        # 꺾인 팔 하나(위로 비스듬)
        j = rng.uniform(0.4, 0.7)*Lf
        px, pz = x+ux*(j+2), z+uz*(j+2)
        side = 1 if rng.random() < 0.5 else -1
        for k in range(int(rng.integers(3, 6))):
            px += -uz*side*0.7; pz += ux*side*0.7
            disc(rnd(px), gy+2+k//2, rnd(pz), 0.9, kind_m)
        info.update(종류='쓰러진'+('(마른)' if dry else ''), 높이=int(stump+1), 길이=int(Lf+2), 줄기지름=3, 팔수=1)
    # ---------------- 자리 고르기: 옛 중심 ±10, 몸통 발자국(+1칸)이 잠금·작은 선인장 둘레 밖, 줄기 밑 모래, 평평, 몸통 칸이 비어 있음
    rel = np.array([(bx_, by_, bz_) for (bx_, by_, bz_) in body.keys()], int)
    fp = np.unique(rel[:, [0, 2]], axis=0)
    FREE = np.isin(nm_()[V], ['air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sand', 'red_sand'])
    def try_sel(LKx, rad):
        best = None; why = dict(잠금=0, 작은선인장=0, 모래아님=0, 기울기=0, 막힘=0, 통과=0)
        LKd = nd.binary_dilation(LKx, iterations=1)
        for dz in range(-rad, rad+1):
            for dx in range(-rad, rad+1):
                if dx*dx+dz*dz > rad*rad: continue
                x_, z_ = rnd(cx+dx), rnd(cz+dz)
                xs = fp[:, 0]+x_; zs = fp[:, 1]+z_
                if xs.min() < 1 or zs.min() < 1 or xs.max() >= V.shape[2]-1 or zs.max() >= V.shape[1]-1: continue
                if LKd[zs, xs].any(): why['잠금'] += 1; continue
                if NOCAC[zs, xs].any(): why['작은선인장'] += 1; continue
                if issand[z_-2:z_+3, x_-2:x_+3].mean() < 0.7: why['모래아님'] += 1; continue
                hh = top[z_-2:z_+3, x_-2:x_+3]
                if hh.max()-hh.min() > 2: why['기울기'] += 1; continue
                gy_ = int(top[z_, x_])
                ys = rel[:, 1]+gy_
                if ys.max() >= V.shape[0] or not FREE[ys, rel[:, 2]+z_, rel[:, 0]+x_].all(): why['막힘'] += 1; continue
                why['통과'] += 1
                sc = dx*dx+dz*dz+rng.random()*6
                if best is None or sc < best[0]: best = (sc, x_, z_)
        return best, why
    best, why = try_sel(LK, 10)
    info['자리검사'] = why
    if best is None:
        LK2 = L['WALL'] | (L['LMK'] & ~LMKown) | L['TZ'] | nd.binary_dilation(artc, iterations=1)
        best, why2 = try_sel(LK2, 12)
        info['자리검사_완화'] = dict(조건='인공 블록 둘레 3칸 → 1칸(+몸통 1칸 여유), 반지름 12', **why2)
        if best is None:
            best, why3 = try_sel(LK, 24)
            info['자리검사_멀리'] = dict(조건='잠금 그대로(인공+3), 반지름 24 — 화석 등 잠금 속 자리라 가장 가까운 빈 모래로 옮김', **why3)
    print(si+1, kind, info.get('자리검사'), info.get('자리검사_완화', ''))
    if best is None:
        info['새조형'] = '자리 없음'; REPORT.append(info); continue
    _, x, z = best
    gy = int(top[z, x])
    body = {(x+bx_, gy+by_, z+bz_): m for (bx_, by_, bz_), m in body.items()}
    SANDM = MAT['sand'] if sandmat == 'sand' else MAT['rsand']
    # 몸통 놓기(공기·풀·모래 칸에만; 잠금·작은 선인장 둘레 제외)
    placed = 0; skipped = 0
    BODYALL.extend((bx_+bx0, by_+by0, bz_+bz0) for (bx_, by_, bz_) in body)
    for (bx_, by_, bz_), m in body.items():
        if not (0 <= by_ < V.shape[0] and 0 <= bz_ < V.shape[1] and 0 <= bx_ < V.shape[2]): skipped += 1; continue
        if LK[bz_, bx_] or NOCAC[bz_, bx_]: skipped += 1; continue
        cur = nm_()[V[by_, bz_, bx_]]
        if cur in ('air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sand', 'red_sand'):
            put(V, bx0, by0, bz0, bx_+bx0, by_+by0, bz_+bz0, m); placed += 1
        else: skipped += 1
    # 몸통 밑 빈칸(땅이 1–2칸 낮은 곳)은 모래로 받침
    bfp = {}
    for (bx_, by_, bz_) in body:
        bfp[(bx_, bz_)] = min(by_, bfp.get((bx_, bz_), 999))
    under = 0
    for (bx_, bz_), ylo in bfp.items():
        if ylo > gy+2: continue                     # 팔 밑은 받치지 않음(땅에 닿는 줄기·그루터기 밑만)
        for yy_ in range(int(top[bz_, bx_])+1, ylo):
            if ylo-yy_ <= 3 and nm_()[V[yy_, bz_, bx_]] in ('air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'):
                put(V, bx0, by0, bz0, bx_+bx0, yy_+by0, bz_+bz0, SANDM); under += 1
    info['받침모래'] = under
    near_body = nd.binary_dilation(np.isin(np.arange(V.shape[1]*V.shape[2]).reshape(V.shape[1], V.shape[2]), [bz_*V.shape[2]+bx_ for (bx_, bz_) in bfp]), iterations=1)
    # 밑동: 모래 둔덕(반지름 3–5, 1–2칸), 작은 바위, 마른 풀
    mound_r = rng.uniform(3, 5.2); mh = int(rng.integers(1, 3))
    mn = rng.uniform(0, 2*math.pi)
    for ddz in range(-6, 7):
        for ddx in range(-6, 7):
            d_ = math.hypot(ddx, ddz)
            rad = mound_r*(1+0.25*math.cos(math.atan2(ddz, ddx)*2+mn))
            if d_ > rad: continue
            hgt = int(round(mh*(1-(d_/rad)**2)+0.3))
            xx_, zz_ = x+ddx, z+ddz
            if LK[zz_, xx_] or NOCAC[zz_, xx_]: continue
            for k in range(1, hgt+1):
                key = (xx_+bx0, int(top[zz_, xx_])+k+by0, zz_+bz0)
                if (xx_, int(top[zz_, xx_])+k, zz_) not in body:
                    iy_ = int(top[zz_, xx_])+k
                    if nm_()[V[iy_, zz_, xx_]] in ('air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'):
                        put(V, bx0, by0, bz0, xx_+bx0, iy_+by0, zz_+bz0, MAT['sand'] if sandmat == 'sand' else MAT['rsand'])
    # 바위 1–3개(1–4칸), 마른 풀
    rocks = 0
    for _ in range(int(rng.integers(1, 4))):
        a_ = rng.uniform(0, 2*math.pi); d_ = rng.uniform(3.5, 7)
        rx_, rz_ = int(round(x+math.cos(a_)*d_)), int(round(z+math.sin(a_)*d_))
        if not (1 <= rx_ < V.shape[2]-1 and 1 <= rz_ < V.shape[1]-1) or LK[rz_, rx_] or NOCAC[rz_, rx_] or near_body[rz_-1:rz_+2, rx_-1:rx_+2].any(): continue
        sol2 = ~np.isin(nm_()[V[:, rz_, rx_]], ['air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'])
        ty = int(np.nonzero(sol2)[0].max())
        mat = MAT[str(rng.choice(['sst', 'sst', 'ande', 'gran']))]
        put(V, bx0, by0, bz0, rx_+bx0, ty+1+by0, rz_+bz0, mat)
        for (ex, ez, ey) in ((1, 0, 0), (0, 1, 0), (0, 0, 1))[:int(rng.integers(0, 3))]:
            if not LK[rz_+ez, rx_+ex] and not NOCAC[rz_+ez, rx_+ex]: put(V, bx0, by0, bz0, rx_+ex+bx0, ty+1+ey+by0, rz_+ez+bz0, mat)
        rocks += 1
    # 마른 풀
    grass = 0
    for _ in range(int(rng.integers(4, 10))):
        a_ = rng.uniform(0, 2*math.pi); d_ = rng.uniform(2.5, 8)
        gx_, gz_ = int(round(x+math.cos(a_)*d_)), int(round(z+math.sin(a_)*d_))
        if not (1 <= gx_ < V.shape[2]-1 and 1 <= gz_ < V.shape[1]-1) or LK[gz_, gx_]: continue
        col = nm_()[V[:, gz_, gx_]]
        sol2 = ~np.isin(col, ['air', 'cave_air'])
        ty = int(np.nonzero(sol2)[0].max())
        if col[ty] not in ('sand', 'red_sand') or ty+2 >= V.shape[0] or (gx_, ty+1, gz_) in body: continue
        # 작은 선인장 옆 칸 금지
        if NOCAC[gz_, gx_]: continue
        pick = rng.random()
        if pick < 0.45: put(V, bx0, by0, bz0, gx_+bx0, ty+1+by0, gz_+bz0, MAT['db'])
        elif pick < 0.85: put(V, bx0, by0, bz0, gx_+bx0, ty+1+by0, gz_+bz0, MAT['sdg'])
        else:
            put(V, bx0, by0, bz0, gx_+bx0, ty+1+by0, gz_+bz0, MAT['tdg'])
        grass += 1
    info.update(새중심=[int(x+bx0), int(gy+1+by0), int(z+bz0)], 옛중심과거리=round(math.hypot(x+bx0-s['cx'], z+bz0-s['cz']), 1), 놓은몸통칸=placed, 못놓은칸=skipped, 바위=rocks, 마른풀=grass,
                바닥=str(tn[z, x]), 잠금칸=int(LK.sum()))
    REPORT.append(info)
    print(si+1, info.get('종류'), info.get('높이'), info.get('팔수'), info['새중심'], '옛칸', s['칸'], '몸통', placed, '빠짐', skipped)
# 저장
keys = list(E.keys())
e = np.array([(k[0], k[1], k[2], E[k][0]) for k in keys], np.int32); old = np.array([E[k][1] for k in keys], np.int32)
keep = e[:, 3] != old
e, old = e[keep], old[keep]
np.savez_compressed(ED/'06-8_편집_선인장조형.npz', e=e, old=old, tag=np.zeros(len(e), np.uint8), keys=np.array(REG.keys, dtype=object), box=np.array([4000, 2600, 5920, 4120, 0, 0]),
                    body=np.array(BODYALL, np.int32))
OUT = dict(자리=len(cent), 편집칸=int(len(e)), 목록=REPORT)
(QA/'06-8_선인장조형_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print('편집', len(e))
