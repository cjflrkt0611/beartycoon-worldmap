# (나) 멜레멜레·아칼라를 엘프 서쪽으로: 안별 자리 찾기(읽기만, 계산만).
# 안1 맵 밖(경계 넓힘, 해안 그대로) / 안2 맵 안(경계 그대로, 해안 깎기) / 안3 반쯤(경계 256칸 넓힘 + 해안 조금 깎기) / 안4 참고: 맵 안·깎기 없이 들어가는 가장 북쪽 자리
import sys, json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import importlib; P = importlib.import_module('p0_공통')
D = P.data(); X0, Z0 = D['X0'], D['Z0']; G = D['ground'].astype(np.int16)
IS = P.isl_masks()
GAP = 64          # 섬 몸통(Y46 받침)과 본토 받침 사이 최소 거리
GAP_MA = 110      # 멜레멜레 몸통과 아칼라 몸통 사이(지금 섬 사이 135–142)
S = 4             # 계산 축척(4칸 = 1점)
# 계산 상자: x −512..2000, z 1900..5100
BX0, BZ0, BX1, BZ1 = -512, 1900, 2000, 5100
g = G[BZ0-Z0:BZ1-Z0, BX0-X0:BX1-X0]
MB = g >= 46; MB[:, :512] = False          # 맵 밖(x<0) 옛 바닐라 조각은 장애물로 안 봄(갈아엎을 곳)
LAND = (g >= 63); LAND[:, :512] = False
def down(m): h, w = m.shape; return m[:h//S*S, :w//S*S].reshape(h//S, S, w//S, S).any((1, 3))
MBs = down(MB); LANDs = down(LAND)
dist_MB = nd.distance_transform_edt(~MBs)*S         # 본토 받침까지 거리(칸)
# 보호: 설치 기록 상자(서쪽) + 엘프 고리(지반 ≥ 95, x 500–1500, z 2400–3300)
PROT = np.zeros_like(g, bool)
ring = (g >= 95); ring[:, :500-BX0] = False; ring[:, 1500-BX0:] = False; ring[:2400-BZ0] = False; ring[3300-BZ0:] = False
PROT |= ring
recs = [l.split() for l in open(HERE.parents[1]/'15-1'/'설치기록_목록.txt', encoding='utf8')]
protnames = []
for r in recs:
    x1, z1, x2, z2 = [int(v) for v in r[-6:-2]]
    if x2 < BX1 and x1 > BX0 and z1 > BZ0 and z2 < BZ1 and x1 < 1200:
        PROT[max(0, z1-BZ0):z2-BZ0+1, max(0, x1-BX0):x2-BX0+1] = True; protnames.append((' '.join(r[1:-7]), x1, z1, x2, z2))
PROTs = down(PROT)
def place_small(name, k, cx2, cz2):
    """섬 중심을 (cx2,cz2)에 두는 마스크(축척 S, 상자 좌표)"""
    isl = IS[name]; cx, cz = P.center(isl)
    tx, tz = P.solve_t(k, cx, cz, cx2-cx, cz2-cz)
    m, x0, z0 = P.placed_mask(isl, k, tx, tz)
    return m, x0, z0, tx, tz
def evaluate(name, k, cx2, cz2, gap=GAP, quick=False):
    m, x0, z0, tx, tz = place_small(name, k, cx2, cz2)
    ys, xs = np.nonzero(m); X = (xs+x0-BX0)//S; Z = (ys+z0-BZ0)//S
    ok = (X >= 0) & (X < MBs.shape[1]) & (Z >= 0) & (Z < MBs.shape[0])
    sm = np.zeros(MBs.shape, bool); sm[Z[ok], X[ok]] = True
    dmin = float(dist_MB[sm].min()) if sm.any() else 1e9
    if quick: return dict(본토까지=dmin, cx=cx2), None, None
    dF = nd.distance_transform_edt(~sm)*S
    carve = MBs & (dF < gap)
    return dict(k=k, cx=cx2, cz=cz2, tx=tx, tz=tz, x범위=[int(x0), int(x0+m.shape[1]-1)], z범위=[int(z0), int(z0+m.shape[0]-1)],
                본토까지=round(dmin), 깎을받침칸=int(carve.sum())*S*S, 깎을땅칸=int((carve & LANDs).sum())*S*S, 보호침범칸=int((carve & PROTs).sum())*S*S,
                맵밖칸=int((xs+x0 < 0).sum()), 최소x=int(x0)), sm, carve
def best_x_nocarve(name, k, cz2, gap=GAP):
    """깎지 않고 본토와 gap 이상 떨어지는 가장 동쪽 중심 x"""
    best = None
    for cx2 in range(-600, 1200, 8):
        r, _, _ = evaluate(name, k, cx2, cz2, gap, quick=True)
        if r['본토까지'] >= gap: best = cx2
        else: break
    return evaluate(name, k, best, cz2, gap)[0] if best is not None else None
def best_inside(name, k, cz2, xmin, gap=GAP):
    """섬 몸통 최소 x 가 xmin 이 되게 서쪽 끝에 붙여 두고 깎을 양을 잰다"""
    isl = IS[name]; cx, cz = P.center(isl)
    r0, _, _ = evaluate(name, k, 0, cz2, gap)
    cx2 = xmin-r0['최소x']
    r, _, _ = evaluate(name, k, cx2, cz2, gap)
    return r
out = dict(GAP=GAP, GAP_MA=GAP_MA, 보호목록=protnames, 안={})
# 멜레멜레: 엘프마을(1020,2870) 서쪽, 중심 z 2780–2960
for plan, xmin in (('안1_맵밖', None), ('안2_맵안깎기', 24), ('안3_반쯤', -232)):
    cands = []
    for k in range(4):
        for cz2 in range(2780, 2961, 30):
            r = best_x_nocarve('멜레멜레', k, cz2) if xmin is None else best_inside('멜레멜레', k, cz2, xmin)
            if r: cands.append(r)
    key = (lambda r: (r['맵밖칸'], -r['cx'])) if xmin is None else (lambda r: (r['보호침범칸'], r['깎을땅칸']))
    M = sorted(cands, key=key)[0]
    # 아칼라: 멜레멜레 남쪽, 중심 z ≤ 3780, 몸통 사이 ≥ GAP_MA
    candsA = []
    for k in range(4):
        for cz2 in range(M['z범위'][1]+GAP_MA+200, 3781, 20):
            r = best_x_nocarve('아칼라', k, cz2) if xmin is None else best_inside('아칼라', k, cz2, xmin)
            if not r: continue
            if r['z범위'][0]-M['z범위'][1] < GAP_MA: continue
            candsA.append(r)
    keyA = (lambda r: (r['맵밖칸'], r['cz'])) if xmin is None else (lambda r: (r['보호침범칸'], r['깎을땅칸'], r['cz']))
    A = sorted(candsA, key=keyA)[0] if candsA else None
    out['안'][plan] = dict(멜레멜레=M, 아칼라=A)
    print(plan, '멜레멜레', M); print(plan, '아칼라', A)
# 안4 참고: 경계 그대로·깎기 없이 맵 안(x ≥ 24)에 들어가는 가장 북쪽 자리
for name in ('멜레멜레', '아칼라'):
    found = None
    for cz2 in range(2800, 5000, 20):
        for k in range(4):
            r = best_inside(name, k, cz2, 24)
            if r['깎을받침칸'] == 0:
                found = r; break
        if found: break
    out['안'].setdefault('안4_참고_깎기없는최북단', {})[name] = found; print('안4', name, found)
json.dump(out, open(HERE/'서쪽배치_계산.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
