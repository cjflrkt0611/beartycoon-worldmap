"""04-1D 노선 찾기(월드 쓰기 없음). 지형 = Editing/04-1D_지형.npz (옛 두 C 다리 없는 상태).
1) 축 노선: 동서(Z 고정)·남북(X 고정) 직선마다 고원①(지면 216–220) 가장자리 ↔ 중앙 고원(지면 ≥239) 가장자리 사이 길이·끝 높이, 폭 7 띠 기준
   + 그 길이로 처진 곡선(b41d_profile 규칙) 이 되는지
2) 비스듬한 직선: 두 고원 가장자리 칸 쌍(2칸 간격) 중 길이 78–105, 폭 7 통로가 골짜기 위로 뜨는(가운데 지면 ≤ 상판−2) 것.
   끝 다듬기 칸(양 끝 4칸 안에서 지면이 상판보다 높은 칸 수·깊이), 끝 매달림(시작 줄이 허공), 다른 다리와 간격, 정상 부지 거리
출력: QA/04-1D_노선.json, Editing/04-1D_노선후보.json
실행: python -I Source/04-1D_노선.py"""
import sys, json, math, time
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41d_profile import make_profile, quantize, smooth, metrics, ok, design, jumps
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
D = np.load(ED/'04-1D_지형.npz'); G = D['G'].astype(int); art = D['art']; BX0, BZ0, BX1, BZ1 = map(int, D['box'][:4])
SITES = {'사원': (5039, 1749), '광장': (5039, 1864), '서쪽 주거 부지': (4919, 1784), '동쪽 주거 부지': (5154, 1809), 'W 위성 부지': (4489, 1944), 'SE 위성 부지': (5429, 2129)}
def g(x, z):
    i, j = int(math.floor(z))-BZ0, int(math.floor(x))-BX0
    if 0 <= i < G.shape[0] and 0 <= j < G.shape[1]: return G[i, j]
    return 999
def gv(X, Z):
    i = np.floor(Z).astype(int)-BZ0; j = np.floor(X).astype(int)-BX0
    okm = (i >= 0) & (i < G.shape[0]) & (j >= 0) & (j < G.shape[1])
    return np.where(okm, G[np.clip(i, 0, G.shape[0]-1), np.clip(j, 0, G.shape[1]-1)], 999)
lab, _ = nd.label((G >= 214) & (G <= 221)); P1 = lab == lab[1900-BZ0, 4640-BX0]
lab2, _ = nd.label(G >= 239); CEN = lab2 == lab2[1900-BZ0, 4800-BX0]
# 다른 다리(인공 블록) 칸
ay, ax = np.nonzero(art); ART = np.stack([ax+BX0+.5, ay+BZ0+.5], 1)
OUT = {}
# ---------------------------------------------------------------- 1) 축 노선
axis = []
for z in range(BZ0+3, BZ1-3):
    band = range(z-3, z+4)
    we = []; ee = []
    for zz in band:
        r = P1[zz-BZ0]; c = CEN[zz-BZ0]
        xs = np.nonzero(r)[0]; xc = np.nonzero(c)[0]
        if not len(xs) or not len(xc): we = None; break
        w = xs.max(); e_ = xc[xc > w]
        if not len(e_): we = None; break
        we.append(w+BX0); ee.append(e_.min()+BX0)
    if not we: continue
    L = min(ee)-max(we)-1
    axis.append(dict(축='동서', 고정=z, 서끝x=max(we), 동끝x=min(ee), 길이=int(L), 서끝지면=int(g(max(we), z)), 동끝지면=int(g(min(ee), z)),
                     끝다듬기=int((max(we)-min(we))+(max(ee)-min(ee)))))
for x in range(BX0+3, BX1-3):
    ok_ = False
    for zz in range(BZ0, BZ1):
        pass
    # 남북: 같은 X 띠에 고원①과 중앙 고원이 둘 다 있는가
    p = P1[:, x-3-BX0:x+4-BX0].any(1); c = CEN[:, x-3-BX0:x+4-BX0].any(1)
    if p.any() and c.any():
        zp = np.nonzero(p)[0]+BZ0; zc = np.nonzero(c)[0]+BZ0
        L = min(abs(a-b) for a in (zp.min(), zp.max()) for b in (zc.min(), zc.max()))
        axis.append(dict(축='남북', 고정=x, 길이=int(L), 비고='고원①·중앙 고원이 같은 X 띠에 있음'))
ns = [a for a in axis if a['축'] == '남북']
ew = [a for a in axis if a['축'] == '동서']
# 곡선 가능 여부: 길이별로 한 번씩
feas = {}
for a in ew:
    key = (a['길이'], a['서끝지면']+1, a['동끝지면']+1)
    if key not in feas:
        r = design(*key); feas[key] = len(r)
    a['곡선가능안수'] = feas[key]
OUT['축노선'] = dict(동서=ew, 남북개수=len(ns), 남북=ns[:5], 동서최대길이=max(a['길이'] for a in ew))
print('동서 최대', OUT['축노선']['동서최대길이'], '남북', len(ns), '곡선가능 동서', sum(1 for a in ew if a['곡선가능안수']))
# 축 노선 최소 필요 길이(직선 1차원, 끝 높이 218→244 / 220→243)
need = {}
for Tw, Te in ((218, 244), (220, 243)):
    for N in range(66, 131, 2):
        if design(N, Tw, Te): need[f'{Tw}-{Te}'] = N; break
OUT['축노선_곡선최소길이'] = need
print('축 직선 곡선 최소 길이', need)
# ---------------------------------------------------------------- 2) 비스듬한 직선
def edge_cells(M):
    e = M & ~nd.binary_erosion(M)
    zz, xx = np.nonzero(e); return [(x+BX0, z+BZ0) for z, x in zip(zz, xx) if (x+z) % 2 == 0]
EA = [c for c in edge_cells(P1) if 4650 <= c[0] and 1860 <= c[1] <= 1990]
EB = [c for c in edge_cells(CEN) if c[0] <= 4800 and 1860 <= c[1] <= 2000]
print('가장자리 칸', len(EA), len(EB))
cands = []
dl = np.arange(-3.5, 3.51, 0.5)
for (ax_, az) in EA:
    A = np.array([ax_+.5, az+.5])
    for (bx, bz) in EB:
        B = np.array([bx+.5, bz+.5]); v = B-A; N = float(np.hypot(*v))
        if not (78 <= N <= 106): continue
        u = v/N; nrm = np.array([-u[1], u[0]])
        Tw = g(*A)+1; Te = g(*B)+1
        if not (217 <= Tw <= 221 and 241 <= Te <= 245): continue
        h, s0, Hm = make_profile(N, Tw, Te, 0.35, 4.0, 2.0, 2.0)
        ss = np.arange(0, N+0.01, 0.5)
        P_ = A[None, None, :]+ss[:, None, None]*u+dl[None, :, None]*nrm
        GG = gv(P_[..., 0], P_[..., 1])
        hh = h(ss)[:, None]
        over = GG > (np.floor(hh)-2)
        mid = (ss > 4) & (ss < N-4)
        if over[mid].any(): continue
        # 끝 다듬기: 양 끝 4칸 안에서 지면이 상판 밑면보다 높은 칸(반 칸 표본 → 칸)
        trim = set(); tdep = 0
        for i in np.nonzero(~mid)[0]:
            for j in range(len(dl)):
                yb = math.floor(hh[i, 0])-1
                if GG[i, j] >= yb and ss[i] > 0.6 and ss[i] < N-0.6:
                    trim.add((int(math.floor(P_[i, j, 0])), int(math.floor(P_[i, j, 1])))); tdep = max(tdep, GG[i, j]-yb+1)
        # 끝 매달림: s=-0.5 줄(땅 위)이 허공인 칸
        hang = 0
        for sx, T in ((-1.0, Tw), (N+1.0, Te)):
            for d in dl:
                p = A+sx*u+d*nrm
                if g(*p) < T-3: hang += 1
        # 다른 다리와 간격
        segp = A[None, :]+np.linspace(0, N, 60)[:, None]*u
        gap = float(np.min(np.hypot(ART[:, None, 0]-segp[None, :, 0], ART[:, None, 1]-segp[None, :, 1]))) if len(ART) else 999
        ang = math.degrees(math.atan2(u[1], u[0]))
        cands.append(dict(A=[ax_, az], B=[bx, bz], 길이=round(N, 1), 방위=round(ang, 1), 서끝윗면=int(Tw), 동끝윗면=int(Te), 다듬기칸=len(trim), 다듬기깊이=int(tdep),
                          매달림=hang, 다른다리간격=round(gap, 1), 축에서벗어남=round(min(abs(ang) % 90, 90-abs(ang) % 90), 1)))
print('비스듬 후보', len(cands))
cands.sort(key=lambda c: (c['매달림'] > 2, c['다듬기깊이'] > 2, c['다듬기칸'], c['매달림'], -c['축에서벗어남'] * 0))
(ED/'04-1D_노선후보.json').write_text(json.dumps(cands, ensure_ascii=False, default=int), encoding='utf8')
OUT['비스듬후보수'] = len(cands); OUT['비스듬상위'] = cands[:30]
(QA/'04-1D_노선.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
for c in cands[:25]: print(c)
for a in ew:
    if a['길이'] >= 60: print(a)
