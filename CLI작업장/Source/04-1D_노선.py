"""04-1D 노선 찾기(월드 쓰기 없음). 지형 = Editing/04-1D_지형.npz (옛 두 C 다리를 되돌린 상태).
모든 방향(축 0°·90° 포함, 1° 간격)·모든 위치(0.5칸 간격)의 직선을 그어, 중심선이 고원①(지면 216–220 덩어리)을 떠나는 점 → 중앙 고원(지면 ≥240 덩어리)에
닿는 점까지를 다리로 본다. 폭 7 통로(옆 ±3.5)에서:
- 길이 N, 서끝 윗면 Tw(고원① 지면+1), 동끝 윗면 Te
- 통로 줄마다 떠나는 점·닿는 점 차(끝 비뚤어짐), 가운데(양 끝 4칸 안 제외) 지면이 상판 밑보다 높은 칸(있으면 탈락)
- 끝 다듬기: 양 끝 4칸 안에서 지면이 상판 밑면 이상인 칸 수·깊이, 끝 매달림: 땅 위 첫 줄(s=-1, N+1)이 허공(지면 < 끝-3)인 칸
- 다른 다리(인공 블록)까지 거리, 정상 부지 거리
축 노선(0°, 90°)은 따로 표로, 곡선 가능 여부는 1차원 옆모습 설계(b41d_profile.design)로.
출력: QA/04-1D_노선.json, Editing/04-1D_노선후보.json
실행: python -I Source/04-1D_노선.py"""
import sys, json, math, time
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from b41d_profile import make_profile, design
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
D = np.load(ED/'04-1D_지형.npz'); G = D['G'].astype(int); art = D['art']; BX0, BZ0, BX1, BZ1 = map(int, D['box'][:4])
SITES = {'사원': (5039, 1749), '광장': (5039, 1864), '서쪽 주거 부지': (4919, 1784), '동쪽 주거 부지': (5154, 1809), 'W 위성 부지': (4489, 1944), 'SE 위성 부지': (5429, 2129)}
t0 = time.time()
def gv(X, Z):
    i = np.floor(Z).astype(int)-BZ0; j = np.floor(X).astype(int)-BX0
    okm = (i >= 0) & (i < G.shape[0]) & (j >= 0) & (j < G.shape[1])
    return np.where(okm, G[np.clip(i, 0, G.shape[0]-1), np.clip(j, 0, G.shape[1]-1)], -999)
def mv(M, X, Z):
    i = np.floor(Z).astype(int)-BZ0; j = np.floor(X).astype(int)-BX0
    okm = (i >= 0) & (i < G.shape[0]) & (j >= 0) & (j < G.shape[1])
    return okm & M[np.clip(i, 0, G.shape[0]-1), np.clip(j, 0, G.shape[1]-1)]
lab, _ = nd.label((G >= 216) & (G <= 220)); P1 = lab == lab[1900-BZ0, 4640-BX0]
lab2, _ = nd.label(G >= 240); CEN = lab2 == lab2[1900-BZ0, 4800-BX0]
ay, ax = np.nonzero(art); ART = np.stack([ax+BX0+.5, ay+BZ0+.5], 1)
# 지금 C 다리 두 개(없앨 것)는 art 에 없음(지형 파일이 되돌린 상태). 다른 다리만 남음.
DL = np.arange(-3.5, 3.51, 0.5)
SS = np.arange(-20, 160, 0.5)

def eval_line(Q, u):
    """Q: 기준점, u: 단위 방향(고원① → 중앙). 반환 dict 또는 None"""
    nrm = np.array([-u[1], u[0]])
    px = Q[0]+SS*u[0]; pz = Q[1]+SS*u[1]
    inP = mv(P1, px, pz); inC = mv(CEN, px, pz)
    if not inP.any() or not inC.any(): return None
    # 중심선: 고원①을 마지막으로 떠나는 점(그 뒤 첫 중앙 고원 점 앞)
    ic = np.nonzero(inC)[0]; ip = np.nonzero(inP)[0]
    for k in ic:
        before = ip[ip < k]
        if len(before): break
    else: return None
    ia = before.max(); ib = k
    if inC[ia:ib].any(): return None
    sa = SS[ia]+0.5; sb = SS[ib]          # 다리 s=0 → 고원① 마지막 칸 다음, s=N → 중앙 고원 첫 칸
    N = sb-sa
    if not (55 <= N <= 110): return None
    A = Q+sa*u; B = Q+sb*u
    Tw = int(gv(np.array([A[0]-0.5*u[0]]), np.array([A[1]-0.5*u[1]]))[0])+1
    Te = int(gv(np.array([B[0]+0.25*u[0]]), np.array([B[1]+0.25*u[1]]))[0])+1
    if not (217 <= Tw <= 221 and 241 <= Te <= 245): return None
    return dict(A=A, B=B, N=N, Tw=Tw, Te=Te, u=u, nrm=nrm)

def footprint(L):
    A, B, N, u, nrm, Tw, Te = L['A'], L['B'], L['N'], L['u'], L['nrm'], L['Tw'], L['Te']
    h, s0, Hm = make_profile(N, Tw, Te, 0.35, 4.0, 2.0, 2.0)
    ss = np.arange(0.25, N, 0.5)
    X = A[0]+ss[:, None]*u[0]+DL[None, :]*nrm[0]; Z = A[1]+ss[:, None]*u[1]+DL[None, :]*nrm[1]
    GG = gv(X, Z); hh = h(ss)[:, None]; yb = np.floor(hh)-1      # 상판 블록 Y(대략)
    over = GG >= yb
    mid = (ss > 4) & (ss < N-4)
    if over[mid].any(): return None
    end = ~mid[:, None] & over
    cells = {}
    for i, j in zip(*np.nonzero(end)):
        c = (int(math.floor(X[i, j])), int(math.floor(Z[i, j])))
        cells[c] = max(cells.get(c, 0), int(GG[i, j]-yb[i, 0]+1))
    # 줄마다 고원①을 떠나는 s · 중앙 고원에 닿는 s
    sl = np.arange(-6, N+6, 0.5)
    Xl = A[0]+sl[:, None]*u[0]+DL[None, :]*nrm[0]; Zl = A[1]+sl[:, None]*u[1]+DL[None, :]*nrm[1]
    pa = mv(P1, Xl, Zl); cb = mv(CEN, Xl, Zl)
    leave = []; reach = []
    for j in range(len(DL)):
        ii = np.nonzero(pa[:, j] & (sl[:, None][:, 0] < N/2))[0]; jj = np.nonzero(cb[:, j] & (sl > N/2))[0]
        leave.append(sl[ii.max()]+0.5 if len(ii) else -99); reach.append(sl[jj.min()] if len(jj) else 999)
    leave = np.array(leave); reach = np.array(reach)
    hang = int((leave < -0.5-1e-9).sum()+(reach > N+0.5+1e-9).sum())   # 끝 줄이 땅에 못 닿는 줄(줄 단위)
    segp = A[None, :]+np.linspace(-2, N+2, 80)[:, None]*u
    gap = float(np.min(np.hypot(ART[:, None, 0]-segp[None, :, 0], ART[:, None, 1]-segp[None, :, 1]))) if len(ART) else 999.0
    site = {k: round(float(np.min(np.hypot(segp[:, 0]-v[0], segp[:, 1]-v[1]))), 1) for k, v in SITES.items()}
    ang = math.degrees(math.atan2(u[1], u[0]))
    return dict(서착지=[round(float(A[0]), 1), round(float(A[1]), 1)], 동착지=[round(float(B[0]), 1), round(float(B[1]), 1)], 길이=round(float(N), 1),
                방위=round(ang, 1), 축에서벗어남=round(min(abs(ang) % 90, 90-abs(ang) % 90), 1), 서끝윗면=L['Tw'], 동끝윗면=L['Te'], 높이차=L['Te']-L['Tw'],
                끝비뚤어짐_서=round(float(leave.max()-leave.min()), 1), 끝비뚤어짐_동=round(float(reach.max()-reach.min()), 1),
                다듬기칸=len(cells), 다듬기깊이=max(cells.values()) if cells else 0, 다듬기목록=[[c[0], c[1], d] for c, d in cells.items()], 매달린줄=hang,
                다른다리간격=round(gap, 1), 정상부지최소=min(site.values()), 정상부지=site)

res = []
for deg in range(-75, 76, 1):
    th = math.radians(deg); u = np.array([math.cos(th), math.sin(th)]); nrm = np.array([-u[1], u[0]])
    O = np.array([4700.0, 1930.0])
    for off in np.arange(-110, 110.01, 0.5):
        Q = O+off*nrm-60*u
        L = eval_line(Q, u)
        if L is None: continue
        f = footprint(L)
        if f is None: continue
        res.append(f)
print(f'[{time.time()-t0:.0f}s] 통과 직선', len(res))
# 축 노선 표(방위 0 = 동서, ±90 = 남북)
axis = [r for r in res if r['축에서벗어남'] == 0]
OUT = dict(통과직선수=len(res))
# 축 노선 곡선 가능 여부(1차원)
for r in axis:
    r['곡선가능안수'] = len(design(int(round(r['길이'])), r['서끝윗면'], r['동끝윗면']))
OUT['축노선'] = [{k: v for k, v in r.items() if k != '다듬기목록'} for r in axis]
OUT['축노선_요약'] = dict(개수=len(axis), 남북=sum(1 for r in axis if abs(r['방위']) == 90), 최장=max([r['길이'] for r in axis] or [0]),
                         곡선가능=sum(1 for r in axis if r['곡선가능안수']))
# 1차원 곡선이 되는 최소 길이(참고)
need = {}
for Tw, Te in ((218, 244), (220, 243)):
    for N in range(64, 141, 2):
        if design(N, Tw, Te): need[f'{Tw}→{Te}'] = N; break
    else: need[f'{Tw}→{Te}'] = '140칸 안에서 없음'
OUT['축직선_곡선최소길이_1차원'] = need
print('축 노선', OUT['축노선_요약'], need)
# 비스듬 후보: 길이 80–105, 다듬기 깊이 ≤ 2 우선
def key(r):
    return (r['다듬기깊이'] > 2, r['매달린줄'] > 0, r['다듬기깊이'], r['다듬기칸'] + 3*r['매달린줄'], -min(r['길이'], 95))
obl = sorted([r for r in res if 80 <= r['길이'] <= 105], key=key)
(ED/'04-1D_노선후보.json').write_text(json.dumps(obl[:400], ensure_ascii=False, default=float), encoding='utf8')
OUT['비스듬_80_105_개수'] = len(obl)
OUT['비스듬_다듬기깊이2이하_개수'] = sum(1 for r in obl if r['다듬기깊이'] <= 2)
OUT['비스듬상위'] = [{k: v for k, v in r.items() if k != '다듬기목록'} for r in obl[:40]]
(QA/'04-1D_노선.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float), encoding='utf8')
print('축 노선 길이 분포', sorted({(r['방위'], r['길이']) for r in axis})[-10:])
for r in OUT['비스듬상위'][:25]: print({k: v for k, v in r.items() if k not in ('정상부지',)})
