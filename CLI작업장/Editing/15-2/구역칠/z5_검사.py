"""구역 칠 시안 검사(읽기만): 구역 모양(원형도·곧은 경계·물 따라 도는 경계), 흙 덩어리 크기·비율·반점,
바뀐 칸이 길·나무·인공·물 옆인지, 자갈 밑 받침, 바이옴 비(B3). python -I -X utf8 z5_검사.py [판] → 검사_<판>.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent; VER = sys.argv[1] if len(sys.argv) > 1 else '1'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\검토2\5판')
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{VER}.npz')
OX, OZ = [int(v) for v in D['origin']]
keys = [str(k) for k in D['keys']]; nm = np.array([k.split('[')[0].split(':')[-1] for k in keys])
g, gid, up, wet, tree3, art = D['g'], D['gid'], D['up'], D['wet'], D['tree3'], D['art']
NG, NU, zp = E['NG'], E['NU'], E['zone_px']
H, W = g.shape
M = {}
gy, gx = np.gradient(g.astype(np.float32)); slope = np.hypot(gx, gy)
def runs(edge):
    """경계 칸 마스크에서 x·z 방향 곧은 줄 최대 길이"""
    best = 0
    for A in (edge, edge.T):
        for row in A:
            if not row.any(): continue
            d = np.diff(np.r_[0, row.astype(np.int8), 0]); s = np.nonzero(d == 1)[0]; e = np.nonzero(d == -1)[0]
            best = max(best, int((e - s).max()))
    return best
wd = nd.distance_transform_edt(~wet)
for z in ('가', '나', '다'):
    m = zp == z
    if not m.any(): continue
    A = m.sum(); edge = m & ~nd.binary_erosion(m); P = edge.sum()
    lab, n = nd.label(m)
    # 4×4 계단을 걷은 모양으로 원형도(경계를 8칸 흐려 잼)
    sm = nd.gaussian_filter(m.astype(np.float32), 6) > 0.5
    e2 = sm & ~nd.binary_erosion(sm)
    circ = 4 * np.pi * sm.sum() / max(1, e2.sum() * 1.12) ** 2
    nearw = edge & (wd <= 2)
    labw, nw = nd.label(nearw, structure=np.ones((3, 3))); szw = np.bincount(labw.ravel())[1:] if nw else np.array([0])
    M[z] = dict(넓이=int(A), 덩어리=int(n), 원형도_흐린모양=round(float(circ), 3), 경계곧은줄_최대=runs(edge),
               경계곧은줄_흐린모양_최대=runs(e2), 물2칸안경계_칸=int(nearw.sum()), 물따라도는경계_가장긴무리=int(szw.max()))
    md = (E['zone_dec'] == z) if 'zone_dec' in E.files else m
    okg = md & (nm[gid] == 'grass_block') & ~wet
    dm = (NG != '') & md
    ed = md & ~nd.binary_erosion(md); M[z]['장식경계곧은줄_최대'] = runs(ed)
    M[z]['흙(거친흙·자갈)비율_잔디중'] = round(float(dm[okg].mean()), 3)
    labd, nd_ = nd.label(dm, structure=np.ones((3, 3))); szd = np.bincount(labd.ravel())[1:] if nd_ else np.array([0])
    flat_big = 0
    for i in np.nonzero(szd >= 600)[0]:
        if slope[labd == i + 1].mean() < 0.3: flat_big += 1
    M[z]['흙덩어리_수'] = int(nd_); M[z]['흙덩어리_최대'] = int(szd.max()); M[z]['평지_600칸이상_덩어리'] = flat_big
    M[z]['흙반점_8칸미만'] = int((szd < 8).sum())
# 바뀐 칸 안전
chg = (NG != '') | ((NU != '') & (NU != nm[up]))
rd = nd.distance_transform_edt(nm[gid] != 'dirt_path')
M['바뀐칸'] = int(chg.sum())
M['길3칸안_바뀐칸'] = int((chg & (rd <= 3)).sum()); M['나무칸_바뀐칸'] = int((chg & tree3).sum()); M['인공칸_바뀐칸'] = int((chg & art).sum()); M['물칸_바뀐칸'] = int((chg & wet).sum())
# 자갈 밑 받침: 정본에서 직접 읽음
import h_read as HR
zs, xs = np.nonzero(NG == 'gravel'); bad = []
if len(zs):
    for tz in range(int(zs.min()), int(zs.max()) + 1, 256):
        sel = (zs >= tz) & (zs < tz + 256)
        if not sel.any(): continue
        x0, x1 = int(xs[sel].min()) + OX, int(xs[sel].max()) + OX
        ylo = int(g[zs[sel], xs[sel]].min()) - 1; yhi = int(g[zs[sel], xs[sel]].max())
        A = HR.read_crop(x0, tz + OZ, x1, min(tz + 255, H - 1) + OZ, ylo, yhi); K = HR.keys()
        for z_, x_ in zip(zs[sel], xs[sel]):
            b = K[A[g[z_, x_] - 1 - ylo, z_ - tz, x_ + OX - x0]].split('[')[0].split(':')[-1]
            if b in ('air', 'cave_air', 'water', 'lava') or b.endswith('leaves'): bad.append([int(x_ + OX), int(g[z_, x_]), int(z_ + OZ), b])
M['자갈밑_빈칸'] = len(bad); M['자갈밑_예'] = bad[:10]
# 바이옴(B3): 쓰는 바이옴 셋 모두 비 옴·기온 0.7(pale_garden 0.7, old_lakebed·copper 데이터팩 0.7)
M['쓰는바이옴_기온'] = {'old_lakebed': 0.7, 'pale_garden': 0.7, 'copper': 0.7}
cur, aft = E['cur'], E['after']
M['바이옴_전후'] = [[a, b, c] for (a, b), c in collections.Counter(zip(cur[cur != aft].tolist(), aft[cur != aft].tolist())).most_common()]
json.dump(M, open(OUT / f'검사_{VER}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(M, ensure_ascii=False))
