"""16-0 늪 개선안 네 안의 개념 배치(읽기만, 칸 설계 아님). 판독_늪개선.npz·늪_마스크.npz → 안_개념.npz, 안_수치.json
A 물길 그물·못 무리(+둔덕은 남은 땅), B 젖은 숲 무리·물가 덮개·수련, C 남·동 띠 둔덕·갯벌·바이옴 경계 굽힘, D 잠긴 폐허 2곳·곧은 물가/좁은 둑 다듬기."""
import json, heapq, math, time, os
T0=time.time()
def log(*a): print(round(time.time()-T0), *a, flush=True)
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
d = np.load(HERE/'판독_늪개선.npz'); M = np.load(HERE/'늪_마스크.npz'); NM = json.load(open(HERE/'판독_늪개선_이름.json', encoding='utf8'))
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG
SW, SEA, IW, LAND, VIL, INST = [M[k] for k in ('SW', 'SEA', 'IW', 'LAND', 'VIL', 'INST')]
ART, PATH, TREE = d['art'], d['path'], d['tree']
rng = np.random.default_rng(1611)
def box(a, b, c, e):
    m = np.zeros_like(SW); m[max(b-Z0, 0):e-Z0, max(a-X0, 0):c-X0] = True; return m
def field(sig, seed):
    r = np.random.default_rng(seed).standard_normal(HG.shape).astype(np.float32)
    f = nd.gaussian_filter(r, sig); return (f-f.mean())/f.std()
def soft_zone(a, b, c, e, seed, amp=25):
    """상자를 굽은 테두리로(곧은 선 금지): 거리장 + 잡음"""
    m = box(a, b, c, e); dist = nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)
    return (dist+field(18, seed)*amp*0.6) > amp*0.4
dist = lambda m: nd.distance_transform_edt(~m)
ACAD = box(1549, 4524, 1868, 4914)
PROT_A = (dist(PATH) <= 5) | (dist(ART) <= 6) | (dist(VIL) <= 10) | (dist(INST) <= 8) | nd.binary_dilation(ACAD, iterations=12)
D_IW0 = dist(IW); D_SEA = dist(SEA); D_OUT = dist(~SW & ~SEA); D_LOW = dist(LAND & (HG <= 65))
out = {}
# =============== 안 A: 물길 그물·못 무리 ===============
ZA = {'A1 큰 물 서쪽 땅': (1100, 3985, 1390, 4440), 'A2 서남 들': (1110, 4540, 1520, 4920),
      'A3 큰 물 북동 땅(곧은길 서쪽)': (1560, 3985, 1860, 4240), 'A4 남쪽 띠 북쪽 물가': (1880, 4770, 2250, 4970)}
NOISE = field(6, 3); NOISE2 = field(14, 4); WIDN = field(10, 5)
NEWW = np.zeros_like(SW); NEWDEP = np.zeros(HG.shape, np.int8); zstat = {}
def route(cost, s, t):
    """2칸 격자 다익스트라(8방)"""
    H_, W_ = cost.shape; D_ = np.full(cost.shape, np.inf); D_[s] = 0; prev = {}
    pq = [(0.0, s)]
    while pq:
        dd, u = heapq.heappop(pq)
        if u == t: break
        if dd > D_[u]: continue
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not dz and not dx: continue
                v = (u[0]+dz, u[1]+dx)
                if not (0 <= v[0] < H_ and 0 <= v[1] < W_) or not np.isfinite(cost[v]): continue
                nd_ = dd+cost[v]*(1.414 if dz and dx else 1)
                if nd_ < D_[v]: D_[v] = nd_; prev[v] = u; heapq.heappush(pq, (nd_, v))
    if t not in prev: return None
    p = [t]
    while p[-1] != s: p.append(prev[p[-1]])
    return p[::-1]
for zi, (zn, (a, b, c, e)) in enumerate(ZA.items()):
    Z = soft_zone(a, b, c, e, 10+zi)
    CAND = Z & LAND & (HG <= 70) & ~PROT_A & (D_SEA > 8) & (D_OUT > 4) & (D_LOW > 3)
    # 노드: 둘레 기존 물가 점 + 안쪽 낮은 땅 점(간격 ~45)
    shore = IW & nd.binary_dilation(CAND, iterations=3)
    pts = []
    cz, cx = np.nonzero(CAND & (HG <= 67))
    order = rng.permutation(len(cz))
    for i in order:
        p = (int(cz[i]), int(cx[i]))
        if all((p[0]-q[0])**2+(p[1]-q[1])**2 > 40**2 for q, _ in pts): pts.append((p, 'in'))
    sz_, sx_ = np.nonzero(shore)
    for i in rng.permutation(len(sz_))[:4000]:
        p = (int(sz_[i]), int(sx_[i]))
        if all((p[0]-q[0])**2+(p[1]-q[1])**2 > 70**2 for q, _ in pts): pts.append((p, 'shore'))
    log(zn, '노드', len(pts))
    # MST(유클리드, 140 이하 간선)
    n = len(pts); inT = [False]*n; inT[0] = True; edges = []
    best = [(math.dist(pts[0][0], pts[j][0]), 0) for j in range(n)]
    for _ in range(n-1):
        j = min((k for k in range(n) if not inT[k]), key=lambda k: best[k][0], default=None)
        if j is None or best[j][0] > 140:
            if j is None: break
            inT[j] = True; continue
        edges.append((best[j][1], j)); inT[j] = True
        for k in range(n):
            if not inT[k]:
                dk = math.dist(pts[j][0], pts[k][0])
                if dk < best[k][0]: best[k] = (dk, j)
    # 길 찾기: 2칸 격자 비용
    s2 = (slice(max(b-Z0-40, 0), e-Z0+40, 2), slice(max(a-X0-40, 0), c-X0+40, 2)); oz, ox = s2[0].start, s2[1].start
    ok = (CAND | shore)[s2]
    nearw = (D_IW0[s2] >= 1) & (D_IW0[s2] < 7)          # 기존 물가 7칸 안을 따라가는 물길(물가 고리) 막기
    cost = np.where(ok, 1+2.5*np.clip(NOISE[s2]+2.5, 0.2, None)+2.0*np.clip(HG[s2]-66, 0, 6)+12*nearw, np.inf)
    zw = np.zeros_like(SW); nseg = 0
    log(zn, '간선', len(edges))
    for (i, j) in edges:
        (p, kp), (q, kq) = pts[i], pts[j]
        if kp == 'shore' and kq == 'shore': continue
        s = ((p[0]-oz)//2, (p[1]-ox)//2); t = ((q[0]-oz)//2, (q[1]-ox)//2)
        if not (0 <= s[0] < ok.shape[0] and 0 <= s[1] < ok.shape[1] and 0 <= t[0] < ok.shape[0] and 0 <= t[1] < ok.shape[1]): continue
        if not (ok[s] and ok[t]): continue
        path = route(cost, s, t); log('  길', len(path) if path else None)
        if not path: continue
        main = 'shore' in (kp, kq)
        L_ = np.zeros_like(SW)
        for (u0, u1) in path: L_[oz+u0*2, ox+u1*2] = True
        L_ = nd.binary_dilation(L_, iterations=1)
        dl = dist(L_)
        w = (4.0 if main else 1.6)+(2.2 if main else 1.1)*(WIDN+1.2)        # 반폭: 주 수로 ≈3–6(폭 6–12), 지류 ≈1–2.5(폭 2–5)
        zw |= (dl <= np.clip(w, 1, 6)) & CAND; nseg += 1
    # 못: 안쪽 노드 1/3에 굽은 못
    nponds = 0
    for (p, k) in pts:
        if k != 'in' or rng.random() > 0.6: continue
        r0 = rng.uniform(9, 24); yy, xx = np.ogrid[-30:31, -30:31]
        ang = np.arctan2(yy, xx); rr = r0*(1+0.35*np.sin(3*ang+rng.uniform(0, 6))+0.2*np.sin(5*ang+rng.uniform(0, 6)))*rng.uniform(0.7, 1.0)
        blob = (np.hypot(yy*rng.uniform(0.6, 1), xx) <= rr)
        z0_, x0_ = p[0]-30, p[1]-30
        if z0_ < 0 or x0_ < 0: continue
        sub = zw[z0_:z0_+61, x0_:x0_+61]; sub |= blob & CAND[z0_:z0_+61, x0_:x0_+61]; nponds += 1
    # 작은 조각 지우기(30칸 미만), 기존 물과 이어지지도 않고 120칸 미만인 것 지우기
    lab, nn = nd.label(zw); szs = nd.sum(zw, lab, range(1, nn+1))
    touch = nd.binary_dilation(IW, iterations=1)
    keep = np.zeros(nn+1, bool)
    for i in range(nn):
        m_ = lab == i+1
        keep[i+1] = szs[i] >= 120 or (szs[i] >= 30 and (m_ & touch).any())
    zw = keep[lab] & zw
    NEWW |= zw
    zstat[zn] = dict(새물칸=int(zw.sum()), 물길줄=nseg, 못=nponds, 상자=[a, b, c, e])
# 깊이: 가장자리 1, 안 2, 폭 6↑ 가운데 3
dd = nd.distance_transform_edt(NEWW)
NEWDEP = np.where(NEWW, np.where(dd <= 1.5, 1, np.where(dd >= 4.5, 3, 2)), 0).astype(np.int8)
HG_A = HG.copy(); HG_A[NEWW] = 66-NEWDEP[NEWW]
WY_A = WY.copy(); WY_A[NEWW] = 66
WET_A = WET | NEWW
# 물 샘: 새 물 옆(4방)이 마른 땅인데 그 땅 윗면 < 66
leak = 0
for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    nb_wet = np.roll(np.roll(WET_A, dz, 0), dx, 1); nb_h = np.roll(np.roll(HG_A, dz, 0), dx, 1)
    leak += int((NEWW & ~nb_wet & (nb_h < 66)).sum())
sw_after = (IW | NEWW).sum()
out['A'] = dict(이름='물길 그물·못 무리', 구역=zstat, 새물칸=int(NEWW.sum()), 깊이=dict(zip(['1', '2', '3'], [int((NEWDEP == k).sum()) for k in (1, 2, 3)])),
                물대땅_전=f"{IW.sum()/SW.sum()*100:.1f} : {100-IW.sum()/SW.sum()*100:.1f}", 물대땅_후=f"{sw_after/SW.sum()*100:.1f} : {100-sw_after/SW.sum()*100:.1f}",
                판낸땅_평균깊이=float(np.mean((HG-HG_A)[NEWW])), 물샘후보=leak, 길_마을_학원_설치상자와_겹침=int((NEWW & PROT_A).sum()))
# 남은 땅 중 둔덕(수면+1~+4, 지름 12–60) 셈: A 구역 안
ZALL = np.zeros_like(SW)
for zi, (zn, bx) in enumerate(ZA.items()): ZALL |= soft_zone(*bx, 10+zi)
land_after = ZALL & SW & ~WET_A
lab, nn = nd.label(land_after); szs = nd.sum(land_after, lab, range(1, nn+1))
out['A']['구역안_땅덩어리'] = dict(전=int(nd.label(ZALL & LAND)[1]), 후=int(nn), 후_지름12to60=int(((szs >= 110) & (szs <= 2800)).sum()))
log('A 끝')
# =============== 안 B: 젖은 숲·덮개·수련 ===============
PROT_B = (dist(PATH) <= 3) | (dist(ART) <= 4) | (dist(VIL) <= 6) | (dist(INST) <= 6) | nd.binary_dilation(ACAD, iterations=6)
# 시선 통로(나무 안 심음): 북쪽 곧은길 → 학원, 장대 마을 섬 서쪽 → 학원, 석교 → 학원
def corridor(p, q, w):
    m = np.zeros_like(SW); n_ = int(math.dist(p, q))
    for t in np.linspace(0, 1, n_):
        x = int(p[0]+(q[0]-p[0])*t)-X0; z = int(p[1]+(q[1]-p[1])*t)-Z0
        if 0 <= z < m.shape[0] and 0 <= x < m.shape[1]: m[z, x] = True
    return dist(m) <= w/2
CORR = corridor((1907, 4112), (1800, 4600), 34) | corridor((2032, 4299), (1830, 4560), 30) | corridor((1940, 4430), (1840, 4480), 20)
D_IW = dist(IW); D_LAND = dist(LAND)
CLU = field(22, 7)+0.6*field(8, 8)
shore_w = np.clip(1-D_IW/14, 0, 1)
score = 1.3*CLU+1.8*shore_w
ELB = SW & ~PROT_B & ~CORR & ((LAND & (HG-66 <= 9)) | (IW & ((WY-HG) <= 2) & (D_LAND <= 3)))
thr = np.quantile(score[ELB], 0.80)
FOREST = ELB & (score >= thr)
trees = []
cz, cx = np.nonzero(ELB); pr = rng.permutation(len(cz)); occ = np.zeros_like(SW)
for i in pr:
    z, x = int(cz[i]), int(cx[i]); inF = FOREST[z, x]
    if not inF and rng.random() > 0.004: continue
    sp = rng.uniform(5, 8) if inF else rng.uniform(18, 30)
    r_ = int(sp)
    if occ[max(z-r_, 0):z+r_+1, max(x-r_, 0):x+r_+1].any(): continue
    wet = IW[z, x]; h = HG[z, x]-66
    if wet or D_IW[z, x] <= 2: kind = '맹그로브'
    elif rng.random() < 0.10: kind = '고사목'
    elif h <= 3: kind = '덩굴 참나무'
    else: kind = '짙은 참나무'
    cr = {'맹그로브': rng.uniform(3, 4.5), '덩굴 참나무': rng.uniform(3, 5), '짙은 참나무': rng.uniform(4, 6), '고사목': 1}[kind]
    trees.append((x+X0, z+Z0, kind, round(cr, 1)))
    occ[max(z-r_//2, 0):z+r_//2+1, max(x-r_//2, 0):x+r_//2+1] = True
CROWN = np.zeros_like(SW)
for (x, z, k, cr) in trees:
    xi, zi = x-X0, z-Z0; r_ = int(math.ceil(cr))
    yy, xx = np.ogrid[-r_:r_+1, -r_:r_+1]
    zs, xs = slice(max(zi-r_, 0), zi+r_+1), slice(max(xi-r_, 0), xi+r_+1)
    sub = CROWN[zs, xs]; disk = (yy**2+xx**2 <= cr*cr)[:sub.shape[0], :sub.shape[1]]; sub |= disk
LILY = IW & (D_LAND <= 7) & (field(4, 9) > 0.9) & ~nd.binary_dilation(VIL, iterations=3)
from collections import Counter
kc = Counter(t[2] for t in trees)
COVER_T = 0.50
out['B'] = dict(이름='젖은 숲 무리·물가 덮개·수련', 나무=len(trees), 종류=dict(kc), 숲무리_자리칸=int(FOREST.sum()),
                나무덮임_전=round(float(TREE[SW].mean())*100, 2), 나무덮임_후=round(float((TREE | CROWN)[SW].mean())*100, 1),
                수련칸=int(LILY.sum()), 수련_물대비=round(float(LILY.sum()/IW.sum())*100, 1), 땅덮개_전=18.6, 땅덮개_목표=COVER_T*100,
                덮개_더할칸=int(COVER_T*LAND.sum()-(d['soft'][LAND] > 0).sum()), 시선통로칸=int((CORR & SW).sum()))
log('B 끝')
# =============== 안 C: 남·동 띠 ===============
ZS = soft_zone(1890, 4840, 2400, 5160, 21) & SW & ~SEA
ZE = soft_zone(2240, 4100, 2400, 4560, 22) & ~SEA & (D_SEA > 3)
PROT_C = (dist(PATH) <= 4) | (dist(ART) <= 5) | (dist(INST) <= 6)
# 갯벌: 바다에서 0–26칸, 땅 윗면 Y67 이하 → Y62(드러난 갯벌), 갯골은 Y60–61로 바다 물이 들어옴
ZT = soft_zone(1890, 4840, 2400, 5180, 21) & ~SEA
TID = ZT & ~WET & (D_SEA <= 26+8*field(12, 23)) & (HG <= 68) & ~PROT_C & (dist(IW) > 8)
# 갯골: 바다에서 안으로 들어가는 굽은 골 4–6줄
gz = np.zeros_like(SW); sea_edge = SEA & nd.binary_dilation(TID, iterations=2)
sz_, sx_ = np.nonzero(sea_edge); starts = []
for i in rng.permutation(len(sz_)):
    p = (int(sz_[i]), int(sx_[i]))
    if all(math.dist(p, q) > 70 for q in starts): starts.append(p)
    if len(starts) >= 6: break
ang_f = field(10, 24)
for p in starts:
    z, x = float(p[0]), float(p[1])
    tz, tx = np.nonzero(TID); k_ = np.argmax(D_SEA[TID]); goal = (tz[k_], tx[k_])
    hd = math.atan2(goal[0]-z, goal[1]-x)
    for step in range(60):
        zi, xi = int(z), int(x)
        if not (0 <= zi < SW.shape[0] and 0 <= xi < SW.shape[1]) or not (TID[zi, xi] or SEA[zi, xi]):
            if step > 5: break
        w = 1.5+1.2*(1-step/60)
        yy, xx = np.ogrid[-4:5, -4:5]; m_ = yy**2+xx**2 <= w*w
        gz[max(zi-4, 0):zi+5, max(xi-4, 0):xi+5] |= m_[:gz[max(zi-4, 0):zi+5, max(xi-4, 0):xi+5].shape[0], :gz[max(zi-4, 0):zi+5, max(xi-4, 0):xi+5].shape[1]]
        hd += 0.35*ang_f[min(zi, SW.shape[0]-1), min(xi, SW.shape[1]-1)]
        z += math.sin(hd)*2; x += math.cos(hd)*2
GOL = gz & TID
# 둔덕: 남쪽 띠 안쪽(갯벌 밖) + 동쪽 띠, 군락(지름 12–60, +2~+5)
HUMM = np.zeros(HG.shape, np.float32); centers = []
for Zm, nmx, seed in ((ZS & ~TID & ~WET & ~PROT_C & (D_SEA > 30), 34, 31), (ZE & ~WET & ~PROT_C & (D_SEA > 12), 14, 32)):
    cl = field(30, seed) > 0.2; cz, cx = np.nonzero(Zm & cl)
    for i in rng.permutation(len(cz)):
        p = (int(cz[i]), int(cx[i]))
        if all(math.dist(p, q) > 34 for q in centers): centers.append(p)
        else: continue
        r0 = rng.uniform(6, 30); hgt = rng.uniform(2, 5)
        R_ = int(r0*1.5)+2; yy, xx = np.ogrid[-R_:R_+1, -R_:R_+1]
        sx = rng.uniform(0.55, 1.0); a_ = rng.uniform(0, math.pi)
        u = (xx*math.cos(a_)+yy*math.sin(a_)); v = (-xx*math.sin(a_)+yy*math.cos(a_))/sx
        rr = np.hypot(u, v)/r0
        bump = hgt*np.clip(np.cos(np.clip(rr, 0, 1)*math.pi/2), 0, 1)**1.3
        zs, xs = slice(p[0]-R_, p[0]+R_+1), slice(p[1]-R_, p[1]+R_+1)
        if p[0]-R_ < 0 or p[1]-R_ < 0: continue
        HUMM[zs, xs] = np.maximum(HUMM[zs, xs], bump[:HUMM[zs, xs].shape[0], :HUMM[zs, xs].shape[1]])
        if len(centers) >= nmx+(0 if seed == 31 else 34): break
HUMM = np.clip(HUMM*(1+0.2*field(3, 33)), 0, 5); HUMM = np.where(Zm_all := ((ZS | ZE) & ~WET & ~TID & ~PROT_C), np.round(HUMM), 0)
HG_C = HG.copy(); HG_C = HG_C+HUMM.astype(np.int32); HG_C[TID] = 62; HG_C[GOL] = 60
WY_C = WY.copy(); WY_C[GOL] = 62; WET_C = WET | GOL
# 동쪽 바이옴 경계 굽힘: 지금 경계(늪/들)에서 ±40칸 흔들기
SWB = M['SWB']; ex_d = nd.distance_transform_edt(SWB)-nd.distance_transform_edt(~SWB)
newSWB = (ex_d+38*field(26, 41)+12*field(8, 42)) > 0
BIOCH = (newSWB != SWB) & box(2180, 4060, 2420, 4600) & ~SEA
out['C'] = dict(이름='남·동 띠 둔덕·갯벌·바이옴 경계 굽힘', 둔덕수=len(centers), 둔덕높인열=int((HUMM > 0).sum()), 둔덕최고=int(HUMM.max()),
                갯벌열=int(TID.sum()), 갯골열=int(GOL.sum()), 갯벌_평균낮춤=float(np.mean((HG-62)[TID])) if TID.any() else 0,
                바이옴바꿀열=int(BIOCH.sum()), 남쪽띠_밋밋타일=sum(1 for t in json.load(open(HERE/'늪_지금값.json', encoding='utf8'))['타일64']['밋밋타일_자리'] if t[0] >= 1856 and t[1] >= 4800))
log('C 끝')
# =============== 안 D: 볼거리 2곳 + 다듬기 ===============
V = json.load(open(HERE/'늪_지금값.json', encoding='utf8'))
VB = dist(VIL) <= 12
segs = [s for s in V['곧은물가_16칸이상'] if not VB[(s['z'][0] if s['방향'] == '남북' else s['z'])-Z0, (s['x'] if s['방향'] == '남북' else s['x'][0])-X0]]
cws = [c for c in V['좁은둑_60칸이상'] if not VB[(c['z'][0]+c['z'][1])//2-Z0, (c['x'][0]+c['x'][1])//2-X0]]
RUINS = [dict(이름='D1 잠긴 옛 수문 탑(서·가운데 큰 물 북쪽 넓은 곳)', x=1622, z=4212, 크기='바닥 11×9 네모 탑, 동쪽으로 무너짐, 물 위 Y67–80(무너진 쪽 Y67–71), 물속 Y63–66, 수문 구멍·잠긴 날개벽', 보는곳='동쪽 물가 섬 띠(1652,4140)·북쪽 곧은길 서쪽 물가'),
         dict(이름='D2 반쯤 잠긴 별관 터(학원 남동 물)', x=1985, z=4686, 크기='벽 조각 4개 12×10 안, 물 위 2–7칸, 물에 닿은 돌 바닥', 보는곳='석교 동쪽 끝·학원 동쪽 물가')]
for r in RUINS:
    zi, xi = r['z']-Z0, r['x']-X0
    r['그자리'] = dict(물=bool(IW[zi, xi]), 물Y=int(WY[zi, xi]), 바닥Y=int(HG[zi, xi]), 길까지=round(float(dist(PATH)[zi, xi]), 0), 마을까지=round(float(dist(VIL)[zi, xi]), 0))
out['D'] = dict(이름='잠긴 폐허 2곳 + 곧은 물가·좁은 둑 다듬기', 폐허=RUINS, 곧은물가_다듬을곳=len(segs), 곧은물가_목록=segs, 좁은둑_끊을곳=cws)
np.savez_compressed(HERE/'안_개념.npz', NEWW=NEWW, NEWDEP=NEWDEP, HG_A=HG_A, CROWN=CROWN, FOREST=FOREST, LILY=LILY, CORR=CORR,
                    HG_C=HG_C, TID=TID, GOL=GOL, HUMM=HUMM, BIOCH=BIOCH, newSWB=newSWB, PROT_A=PROT_A,
                    trees=np.array([(t[0], t[1], ['맹그로브', '덩굴 참나무', '짙은 참나무', '고사목'].index(t[2]), t[3]) for t in trees], np.float32))
json.dump(out, open(HERE/'안_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ('곧은물가_목록',)} for k, v in out.items()}, ensure_ascii=False, indent=1))
