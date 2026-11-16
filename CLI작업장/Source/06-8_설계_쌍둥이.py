"""06-8 설계 ①: 쌍둥이산 보스 공간 딜각 차단 벽.
방법(시선 요구량 → 암벽 높이):
 1) 지금 지형(06-5 결과, 백업/06-8)에서 바닥 점 ↔ 바깥 높은 칸 시선 쌍을 구한다(b68).
 2) 쌍마다 바닥 점에서 출발한 평면 선이 처음 만나는 '세울 수 있는 칸'(해자·물+2~5 노이즈 밖, 협곡 흙길 띠·등산로·정상 둘레 밖, 반지름 120 안)에
    그 자리 시선 높이 + 1 을 요구 높이로 준다(가장 안쪽 칸 = 해자 바깥 가장자리 → 안쪽 면은 해자에서 솟는 암벽).
 3) 요구 높이를 넓히고(3칸) 굽은 노이즈로 높낮이를 준 뒤, 뒤로는 1.1–1.9 기울기로 내려가 원래 사면에 붙게 채운다.
 4) 다시 시선 검사 → 남은 쌍으로 2) 반복(4회).
 5) 벽 꼭대기 안쪽 처마(1–2칸 돌출), 지면(바위 면/완만한 곳 잔디), 묻히는 나무 걷기, 떠 있는 덩어리(≤200칸) 걷기.
통로: 북·남 협곡 흙길 띠(+3칸)는 세우지 않음 → 위가 열린 틈이 V자로 이어진다(벽 꼭대기가 협곡을 건너지 않음).
월드 쓰기 없음 → Editing/06-8_편집_쌍둥이.npz, QA/06-8_쌍둥이산_설계.json
실행: python -I Source/06-8_설계_쌍둥이.py"""
import sys, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b68 import C, FLOOR, FEET, X0, Z0, X1, Z1, Y0, Y1, HIGH, occ_from_V, stand_from_V, floor_points, outside_points, visibility
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
ED = WS/'Editing'; QA = WS/'QA'
PEAKS = [(1748, 3792, 248), (1841, 3789, 235)]
b = Box('쌍둥이', X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-8')
P = props()
OUT = dict(바닥중심=C, 바닥높이=FLOOR)
X2, Z2 = np.meshgrid(b.X+0.5, b.Z+0.5)
r = np.hypot(X2-C[0], Z2-C[1])
Yc = b.Y[:, None, None]
nm = np.array(REG.names)
# ---------------------------------------------------------------- 잠금·세울 수 있는 칸
water3 = P['water'][b.V]
water2 = water3.any(0)
path3 = np.isin(b.V, [REG.get('dirt_path')])
road2 = path3[:FLOOR+3-Y0].any(0)            # 협곡 바닥 흙길(Y66)만 — 산 위 등산로 흙길은 잠금(art)으로 따로 지킴
art3 = P['art'][b.V] | np.isin(nm[b.V], ['dirt_path', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'chiseled_stone_bricks', 'smooth_stone'])
art2 = art3.any(0)
dpk = np.min([np.hypot(X2-px, Z2-pz) for px, pz, _ in PEAKS], axis=0)
dW = nd.distance_transform_edt(~water2)
n01 = (noise2(b.X, b.Z, 11, 6801)+1)/2
roadband = nd.binary_dilation(road2, iterations=3)
# 흙길 띠를 협곡 축 방향으로 이어 반지름 120까지 뻗은 통로 띠(흙길이 끊긴 곳도 틈으로)
corr = np.zeros_like(roadband)
for zi in range(b.nz):
    xs = np.nonzero(road2[zi])[0]
    if len(xs): corr[zi, max(0, xs.min()-3):xs.max()+4] = True
corr &= (np.abs(Z2-C[1]) > 30)
gap = roadband | corr
allowed = (dW >= 1+1.5*n01) & ~gap & ~nd.binary_dilation(art2, iterations=2) & (dpk > 5) & (r >= 52) & (r <= 120)   # 보스 바닥·해자 안쪽 석조 띠(반지름 52 안)와 석조 칸+2는 세우지 않음
# 봉우리 위쪽 보존: 정상 20칸 안은 정상 높이 −10 위로 채우지 않음
# 두 산을 가르는 V자: 협곡 쪽(바닥 중심 남북 30칸 밖)은 흙길 띠에서 1칸 멀어질 때마다 3칸씩만 높게(노이즈 ±0.4)
dG = nd.distance_transform_edt(~gap)
VK = float(__import__('os').environ.get('B68_VK', '1000.0'))+0.5*noise2(b.X, b.Z, 13, 6809)
VCAP = np.where(np.abs(Z2-C[1]) > 30, FLOOR+4+VK*np.maximum(dG-1, 0), 9999.0)
if VK.mean() > 900: VCAP[:] = 9999.0          # 기본: V자 상한 없음(시험 결과 딜각이 4배로 늘어 쓰지 않음, 보고서 참고)
PKCAP = VCAP.copy()
pkn = noise2(b.X, b.Z, 7, 6811)
for px, pz, ph in PEAKS:
    dd_ = np.hypot(X2-px, Z2-pz)
    cap_ = ph-10-1.3*np.maximum(0, 14-dd_)+5*pkn       # 정상 쪽으로 갈수록 낮게 + 굽은 노이즈 → 평평한 판이 생기지 않게
    PKCAP = np.where(dd_ <= 22, np.minimum(PKCAP, cap_), PKCAP)
OUT['세울수있는열'] = int(allowed.sum())
# 지형 맨 위(풀·잎 제외)
terr = P['solid'][b.V] & ~P['plant'][b.V]
def topH(V):
    t = P['solid'][V] & ~P['plant'][V]
    return np.where(t.any(0), b.ny-1-np.argmax(t[::-1], 0), -1)+b.y0
H0 = topH(b.V0)
Hcur = H0.copy()
# ---------------------------------------------------------------- 반복: 시선 → 요구 높이 → 채움
fm, F2 = floor_points(b.V0, 4)
FH = [FEET+1.5, FEET+3.0]
R = np.full(H0.shape, -999.0)
tmp = ED/'_b68_tmp_d.npz'
filled = np.zeros(b.V.shape, bool)
N1 = noise3(b.X, b.Y, b.Z, 7, 6802); N2 = noise3(b.X, b.Y, b.Z, 3, 6803)
ROCK = dict(stone=S('stone'), andesite=S('andesite'), tuff=S('tuff'), diorite=S('diorite'), cobble=S('cobblestone'), gravel=S('gravel'))
def rock_at(iy, iz, ix):
    v = N1[iy, iz, ix]; w = N2[iy, iz, ix]
    m = np.full(len(iy), ROCK['stone'])
    m[v > 0.42] = ROCK['andesite']; m[v < -0.5] = ROCK['tuff']; m[(w > 0.8) & (v <= 0.42)] = ROCK['andesite']
    return m
crestN = noise2(b.X, b.Z, 17, 6804); crestN2 = noise2(b.X, b.Z, 6, 6805); kbN = noise2(b.X, b.Z, 23, 6806)
hist = []
for it in range(5):
    occ = occ_from_V(b.V); st = stand_from_V(b.V)
    Pq, feet, rr = outside_points(st)
    high = feet > HIGH
    # 채운 블록 위에 선 칸(벽 꼭대기) — 요구에서 뺌
    qy = (feet-1-Y0).astype(int); qz = (Pq[:, 2]-Z0).astype(int); qx = (Pq[:, 0]-X0).astype(int)
    onfill = filled[qy, qz, qx]
    sel = high & ~onfill
    Q = Pq[sel]
    allv = {}
    tot = 0
    for hh in FH:
        Fx = np.stack([F2[:, 0], np.full(len(F2), hh), F2[:, 1]], 1)
        vis = visibility(occ, Fx, Q, tmp)
        allv[hh] = vis
        tot += int(vis.sum())
    # 전체(채운 칸 포함) 수
    vis_crest = 0
    if onfill.any():
        Qc = Pq[high & onfill]
        Fx = np.stack([F2[:, 0], np.full(len(F2), FH[1]), F2[:, 1]], 1)
        vis_crest = int(visibility(occ, Fx, Qc, tmp).sum())
    hist.append(dict(회=it, 높은바깥_원지형_보이는쌍=tot, 벽꼭대기_보이는쌍_3=vis_crest, 높은칸=int(sel.sum())))
    log('회', it, hist[-1])
    if it == 4 or tot == 0: break
    # 요구 높이
    for hh, vis in allv.items():
        fi, qi = np.nonzero(vis)
        for s0 in range(0, len(fi), 20000):
            f_ = fi[s0:s0+20000]; q_ = qi[s0:s0+20000]
            A = np.stack([F2[f_, 0], F2[f_, 1]], 1); B = Q[q_][:, [0, 2]]
            L = np.linalg.norm(B-A, axis=1); hq = Q[q_, 1]
            ns = int(np.ceil(L.max()/0.5))+1
            tt = np.linspace(0, 1, ns)[None, :]
            px = A[:, :1]+(B[:, :1]-A[:, :1])*tt; pz = A[:, 1:]+(B[:, 1:]-A[:, 1:])*tt
            ix = np.clip(np.floor(px-X0).astype(int), 0, b.nx-1); iz = np.clip(np.floor(pz-Z0).astype(int), 0, b.nz-1)
            ok = allowed[iz, ix] & (tt < 0.999)
            has = ok.any(1)
            k = np.argmax(ok, 1)
            rows = np.nonzero(has)[0]
            kk = k[rows]
            tk = tt[0, kk]
            need = np.floor(hh+(hq[rows]-hh)*tk)+1
            cz = iz[rows, kk]; cx = ix[rows, kk]
            np.maximum.at(R, (cz, cx), need)
    # 넓히기 + 노이즈 + 뒤 기울기
    Rw = nd.grey_dilation(R, size=(3, 3))
    Rw = np.where(Rw > -900, Rw+np.maximum(0, 2.5+2.5*crestN+1.5*crestN2), -999)
    Rw[~allowed] = -999
    B_ = Rw.copy()
    kb = 1.5+0.4*kbN
    for _ in range(60):
        g = nd.grey_dilation(B_, size=(3, 3))-kb
        B_ = np.where(allowed, np.maximum(B_, g), -999)
    # 얇은 고리와 뒤 벽 사이 골 메우기(닫힘 연산): 해자 쪽 암벽과 뒤 사면이 한 덩어리로 이어지게
    Bc = np.where(allowed, np.maximum(B_, Hcur), -999.0)
    Bcl = nd.grey_closing(Bc, size=(13, 13))
    B_ = np.where(allowed & (B_ > -900), np.maximum(B_, np.minimum(Bcl, nd.grey_dilation(B_, size=(13, 13))-2)), B_)
    T = np.maximum(Hcur, np.floor(B_)).astype(int)
    T = np.minimum(T, Y1-8)
    T = np.where(T > Hcur, np.minimum(T, np.maximum(Hcur, PKCAP)), T).astype(int)
    # 채우기: 지금 맨 위 + 1 .. T (공기·풀만)
    add = (Yc > Hcur[None]) & (Yc <= T[None]) & allowed[None]
    soft = P['air'][b.V] | (P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V])
    # 나무: 채움 열(+2)의 나무는 통째로 걷음
    zone = nd.binary_dilation(add.any(0), iterations=2)
    LG = P['log'][b.V] & zone[None]
    if LG.any():
        lab3, nt = nd.label(P['log'][b.V], structure=np.ones((3, 3, 3), bool))
        ids = np.unique(lab3[LG]); ids = ids[ids > 0]
        comp = np.isin(lab3, ids)
        dd = nd.distance_transform_edt(~comp)
        lf = P['leaf'][b.V] & (dd <= 6)
        b.V[comp | lf] = AIR
        OUT.setdefault('걷은나무', []).append(dict(회=it, 나무=int(len(ids)), 통나무=int(comp.sum()), 잎=int(lf.sum())))
        soft = P['air'][b.V] | (P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V])
    add &= soft
    iy, iz, ix = np.nonzero(add)
    b.V[iy, iz, ix] = rock_at(iy, iz, ix)
    b.tag[iy, iz, ix] = 1
    filled |= add
    Hcur = topH(b.V)
    log('채움', int(add.sum()), '열', int(add.any(0).sum()), '최고', int(T[add.any(0)].max()) if add.any() else None)
OUT['반복'] = hist
OUT['요구높이_최고'] = float(R.max())
# ---------------------------------------------------------------- 처마: 벽 안쪽 면 꼭대기 2–5칸을 1–2칸 안쪽으로
raised = (Hcur > H0) & allowed
inner_nb = nd.binary_dilation(raised, iterations=1) & ~allowed & ~gap & (r >= 50) & (dpk > 12) & ~art2
inner_nb2 = nd.binary_dilation(raised, iterations=2) & ~allowed & ~gap & (r >= 50) & (dpk > 12) & ~inner_nb & ~art2
Hsrc = nd.grey_dilation(np.where(raised, Hcur, -999), size=(3, 3))
Hsrc2 = nd.grey_dilation(np.where(raised, Hcur, -999), size=(5, 5))
lipL = (3+1.8*noise2(b.X, b.Z, 9, 6807)).round()
lip = np.zeros(b.V.shape, bool)
for msk, hs, red in ((inner_nb, Hsrc, 0), (inner_nb2 & (noise2(b.X, b.Z, 8, 6808) > -0.1), Hsrc2, 1)):
    top = hs-red
    lo = top-np.maximum(lipL-red, 1)
    m = msk[None] & (Yc <= top[None]) & (Yc > lo[None]) & (lo[None] > FLOOR+20) & P['air'][b.V]
    lip |= m
iy, iz, ix = np.nonzero(lip)
b.V[iy, iz, ix] = rock_at(iy, iz, ix); b.tag[lip] = 2
filled |= lip
OUT['처마칸'] = int(lip.sum())
log('처마', OUT['처마칸'])
# ---------------------------------------------------------------- 지면 칠하기: 채운 열의 새 맨 위
Hn = topH(b.V)
Hs = nd.gaussian_filter(Hn.astype(float), 2)
gz_, gx_ = np.gradient(Hs); slope = np.hypot(gx_, gz_)
ST_ = dict(stone=S('stone'), andesite=S('andesite'), tuff=S('tuff'), gravel=S('gravel'), grass=S('grass_block', snowy='false'), dirt=S('dirt'), sg=S('short_grass'))
paint = dict(바위=0, 잔디=0)
cols = filled.any(0)
zz, xx = np.nonzero(cols)
for z, x in zip(zz, xx):
    y = int(Hn[z, x])-b.y0
    if y < 0 or not filled[y, z, x]: continue
    if slope[z, x] >= 0.9:
        v = N1[y, z, x]
        b.V[y, z, x] = ST_['andesite'] if v > 0.35 else (ST_['tuff'] if v < -0.45 else (ST_['gravel'] if N2[y, z, x] > 0.7 else ST_['stone']))
        paint['바위'] += 1
    else:
        b.V[y, z, x] = ST_['grass']
        for k_ in (1, 2, 3):
            if y-k_ >= 0 and filled[y-k_, z, x]: b.V[y-k_, z, x] = ST_['dirt']
        if y+1 < b.ny and P['air'][b.V[y+1, z, x]] and ((x*73856093 ^ z*19349663) % 100) < 30: b.V[y+1, z, x] = ST_['sg']
        paint['잔디'] += 1
OUT['지면칠'] = paint
# ---------------------------------------------------------------- 떠 있는 덩어리(땅과 이어지지 않은 고체 ≤200칸) — 상자 안 전부
def floating(V):
    sol = P['solid'][V] & ~P['plant'][V] & ~P['water'][V] & ~np.isin(V, [REG.get('lily_pad')])     # 수련잎은 물 위가 정상
    lab, n = nd.label(sol)
    keep = np.zeros(n+1, bool); keep[0] = True
    for sl in (lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    sz = np.bincount(lab.ravel(), minlength=n+1)
    fl = ~keep & (np.arange(n+1) > 0)
    return lab, fl, sz
nm = np.array(REG.names)
lab, fl, sz = floating(b.V)
ids = np.nonzero(fl)[0]
fl_list = []
rmv = np.zeros(b.V.shape, bool)
for k_ in ids:
    m = lab == k_
    yy, zz_, xx_ = np.nonzero(m)
    names_ = sorted(set(nm[b.V[m]].tolist()))
    artish = any(any(t in n_ for t in ('brick', 'planks', 'slab', 'stairs', 'fence', 'lantern', 'glass', 'wool', 'smooth_stone')) for n_ in names_)
    ent = dict(칸=int(sz[k_]), 중심=[int(xx_.mean()+X0), int(yy.mean()+Y0), int(zz_.mean()+Z0)], 블록=names_[:6], 인공=artish)
    if sz[k_] <= 200 and not artish:
        rmv |= m; ent['걷음'] = True
    else: ent['걷음'] = False
    fl_list.append(ent)
b.V[rmv] = AIR
OUT['떠있는덩어리'] = dict(찾음=len(fl_list), 걷음=int(sum(e['걷음'] for e in fl_list)), 걷은칸=int(rmv.sum()), 목록=fl_list)
log('떠 있는 덩어리', len(fl_list), int(rmv.sum()))
# 뜬 풀·꽃(밑이 고체 아님)
pl = P['plant'][b.V] & ~P['log'][b.V] & ~P['leaf'][b.V]
ua = np.zeros_like(pl); ua[1:] = ~(P['solid'][b.V[:-1]] & ~P['plant'][b.V[:-1]])
fp = pl & ua & ~P['climb'][b.V] & ~P['water'][b.V]
fp0 = P['plant'][b.V0] & ~P['log'][b.V0] & ~P['leaf'][b.V0]
fp &= (b.V != b.V0) | ~fp0 | rmv.any(0)[None] | nd.binary_dilation(rmv, iterations=1)
b.V[fp] = AIR
OUT['뜬풀걷음'] = int(fp.sum())
# ---------------------------------------------------------------- 검사 수치
d = b.V != b.V0
OUT['편집칸'] = int(d.sum()); OUT['바뀐열'] = int(d.any(0).sum())
OUT['물칸변경'] = int((d & (P['water'][b.V0] | P['water'][b.V])).sum())
OUT['인공·길칸변경'] = int((d & art3).sum())
OUT['정상둘레12_변경칸'] = int((d & (dpk <= 12)[None]).sum())
OUT['바닥반지름46안_변경칸'] = int((d & (r < 46)[None]).sum())
OUT['바닥반지름46안_Y87아래_변경칸'] = int((d & (r < 46)[None] & (Yc < FLOOR+20)).sum())
OUT['흙길띠변경'] = int((d & gap[None]).sum())
OUT['정상높이'] = {f'{px},{pz}': dict(전=int(H0[pz-Z0, px-X0]), 후=int(Hn[pz-Z0, px-X0])) for px, pz, _ in PEAKS}
OUT['새맨위최고'] = int(Hn[cols].max()) if cols.any() else None
def minimax(G):
    p1, p2 = PEAKS[0], PEAKS[1]
    for thr in range(min(p1[2], p2[2]), 60, -1):
        l2, _ = nd.label(G >= thr)
        a_ = l2[p1[1]-Z0, p1[0]-X0]
        if a_ and a_ == l2[p2[1]-Z0, p2[0]-X0]: return thr
    return None
OUT['안부높이_minimax'] = dict(전=minimax(H0), 후=minimax(topH(b.V)))
OUT['편집칸_저장'] = save_edits(b, ED/'06-8_편집_쌍둥이.npz', extra=dict(H0=H0.astype(np.int16), H1=topH(b.V).astype(np.int16), allowed=allowed, gap=gap))
(QA/'06-8_쌍둥이산_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
log({k: v for k, v in OUT.items() if k not in ('떠있는덩어리',)})
tmp.unlink(missing_ok=True)
