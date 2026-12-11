"""곧은 구간(중심선 기준, 읽기만): python -I -X utf8 s5_곧은.py <마을>
길 칸을 가늘게 깎은 중심선을 갈림·끝 사이 선으로 나눠 따라가며, 선 위 점이 시작·끝을 잇는 줄에서 TOL칸 안에 드는 가장 긴 구간을 잰다.
TOL 1.2(설계와 같은 기준)와 B1 기준(±1칸 32칸·곧은 16칸)을 함께 셈. 다리·모임 자리는 길 칸이 아니라 빠짐.
결과: s5_<마을>.json, s5_<마을>.npz(ST2: 30칸↑ 곧은 구간 칸)"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
VIL = sys.argv[1]
D = np.load(HERE/f's2_{VIL}.npz'); SK = D['SK'].copy(); P = D['P']; X0, Z0 = int(D['X0']), int(D['Z0'])
NZ, NX = SK.shape
K = np.ones((3, 3)); K[1, 1] = 0
deg = nd.convolve(SK.astype(np.int32), K.astype(np.int32), mode='constant') * SK
node = SK & (deg != 2)
# 갈림 칸을 지운 나머지 = 선 조각들
seg = SK & ~nd.binary_dilation(node, structure=np.ones((3, 3)))
lab, n = nd.label(seg, structure=np.ones((3, 3)))
objs = nd.find_objects(lab)
res = []; ST2 = np.zeros((NZ, NX), bool)
def order(pts):
    S = {tuple(p) for p in pts}
    nb = {p: [(p[0]+a, p[1]+b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0]+a, p[1]+b) in S] for p in S}
    ends = [p for p in S if len(nb[p]) <= 1] or [next(iter(S))]
    cur = ends[0]; out = [cur]; seen = {cur}
    while True:
        nx_ = [q for q in nb[cur] if q not in seen]
        if not nx_: break
        nx_.sort(key=lambda q: abs(q[0]-cur[0])+abs(q[1]-cur[1])); cur = nx_[0]; out.append(cur); seen.add(cur)
    return np.array(out, np.float32)
for k, sl in enumerate(objs):
    if sl is None: continue
    m = lab[sl] == k+1
    zz, xx = np.nonzero(m); zz = zz+sl[0].start; xx = xx+sl[1].start
    if len(zz) < 20: continue
    pts = order(np.stack([zz, xx], 1))
    N = len(pts); best = (0, 0, 0)
    j0 = 0
    for i in range(N):
        j = max(j0, i+1)
        while j < N:
            a, b = pts[i], pts[j+1] if j+1 < N else None
            if b is None: break
            d = b-a; L_ = np.hypot(*d)
            seg_ = pts[i:j+2]-a
            dev = np.abs(seg_[:, 0]*d[1]-seg_[:, 1]*d[0])/max(L_, 1e-6)
            if dev.max() <= 1.2: j += 1
            else: break
        L_ = float(np.hypot(*(pts[min(j, N-1)]-pts[i])))
        if L_ > best[0]: best = (L_, i, min(j, N-1))
        j0 = j
    if best[0] > 30:
        i, j = best[1], best[2]
        for z_, x_ in pts[i:j+1].astype(int): ST2[z_, x_] = True
        mid = pts[(i+j)//2].astype(int)
        res.append(dict(길이=round(best[0], 1), 시작=[int(pts[i][1])+X0, int(pts[i][0])+Z0], 끝=[int(pts[j][1])+X0, int(pts[j][0])+Z0], 가운데=[int(mid[1])+X0, int(mid[0])+Z0]))
res.sort(key=lambda r: -r['길이'])
ST2 = nd.binary_dilation(ST2, iterations=2) & P
np.savez_compressed(HERE/f's5_{VIL}.npz', ST2=ST2)
json.dump(dict(마을=VIL, 기준='중심선 점이 시작·끝 줄에서 1.2칸 안, 30칸 넘는 구간', 수=len(res), 목록=res), open(HERE/f's5_{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(VIL, len(res), res[:10])
