"""07-0A 읽기만: 마술학원 세이브 부분(본관+바위, 수도교, 북쪽 마을, 길)별 발자국·높이·바위 받침 판독.
바위 받침(crag) = 본관 상자 안에서 자연 재질 지반이 둘레 평지(링 중앙값)+6 보다 높은 열.
출력: QA/07-0A_판독_마술학원_부분.json, Editing/07-0A_마술학원_부분.npz (열 단위 부분 번호)
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy import ndimage as ndi
from b70_save import cat, short
WS = Path(__file__).resolve().parents[1]
d = np.load(WS/'Editing/07-0A_마술학원_본체_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
lab = np.load(WS/'Editing/07-0A_마술학원_lab.npz')['lab']
cats = np.array([cat(k) for k in keys], np.int8); C = cats[vol]
c = np.load(WS/'Editing/07-0A_마술학원_열.npz'); cX0, cZ0 = int(c['X0']), int(c['Z0'])
def colarr(a): return a[Z0-cZ0:Z0-cZ0+vol.shape[1], X0-cX0:X0-cX0+vol.shape[2]]
gtop = colarr(c['gtop']).astype(np.int32)
PARTS = {'A_본관바위': (596, 752, 1088, 1292), 'B_수도교': (434, 600, 1228, 1290), 'C_북쪽마을': (630, 760, 920, 1062), 'D_연결길': (676, 712, 1055, 1092)}
main = lab == 1
part = np.zeros(vol.shape[1:], np.int8); out = {}
for pi, (nm, (a, b, e, f)) in enumerate(PARTS.items(), 1):
    sl = (slice(e-Z0, f-Z0+1), slice(a-X0, b-X0+1))
    pm = np.zeros(vol.shape[1:], bool); pm[sl] = True; pm &= part == 0
    m3 = main & pm[None]
    fp = m3.any(0)
    ys = np.nonzero(m3.any((1, 2)))[0]+Y0
    # 둘레 링(상자 바깥 12–30칸) 자연 지반 중앙값 = 평지
    big = np.zeros_like(pm); big[max(0, e-Z0-30):f-Z0+31, max(0, a-X0-30):b-X0+31] = True
    small = np.zeros_like(pm); small[max(0, e-Z0-12):f-Z0+13, max(0, a-X0-12):b-X0+13] = True
    ring = big & ~small & (gtop > -999)
    plain = float(np.median(gtop[ring])) if ring.any() else None
    # 인공 블록 열별 최저 Y(기초) — 자연 지반 위로 얼마나 떠 있나
    lowest = np.where(fp, np.argmax(m3, 0)+Y0, 9999)
    g_in = gtop[fp]; lo_in = lowest[fp]
    r = dict(box=[a, b, e, f], 인공칸=int(m3.sum()), 발자국열=int(fp.sum()), Y=[int(ys.min()), int(ys.max())],
             둘레평지_Y=plain, 상자안_지반Y_백분위=[int(v) for v in np.percentile(gtop[pm & (gtop > -999)], [5, 25, 50, 75, 95])],
             인공최저Y_백분위=[int(v) for v in np.percentile(lo_in, [5, 25, 50, 75, 95])], 인공최저가지반아래인열=int((lo_in <= g_in).sum()))
    if nm.startswith('A'):
        # 평지 높이부터 위로 이어진 자연 재질(돌·흙·풀) 기둥의 꼭대기 = 바위 윗면
        p0 = int(plain)-Y0
        N = (C[p0:] == 1) | (C[p0:] == 3) & False
        brk = ~N; brk[-1] = True
        ctop = np.argmax(brk, 0)+p0+Y0-1      # 첫 끊김 바로 아래
        ctop = np.where(N[0], ctop, int(plain))
        gtop = np.where(pm, ctop, gtop)
        crag = pm & (ctop > plain+6)
        lab2, n = ndi.label(crag); sizes = np.bincount(lab2.ravel()); sizes[0] = 0
        crag = lab2 == np.argmax(sizes)
        crag = ndi.binary_fill_holes(crag)
        zz, xx = np.nonzero(crag)
        r['바위받침'] = dict(열=int(crag.sum()), X=[int(xx.min()+X0), int(xx.max()+X0)], Z=[int(zz.min()+Z0), int(zz.max()+Z0)],
                         윗면Y_백분위=[int(v) for v in np.percentile(gtop[crag], [5, 50, 95, 100])],
                         자연재질칸_평지위=int(sum(((C[int(plain)-Y0+1:, z, x] == 1).sum()) for z, x in zip(zz, xx))))
        part[crag] = 9
    # 블록 구성
    bc = np.bincount(vol[m3].ravel(), minlength=len(keys)); agg = {}
    for i, n_ in enumerate(bc):
        if n_: agg[short(keys[i])] = agg.get(short(keys[i]), 0)+int(n_)
    r['주재료'] = sorted(agg.items(), key=lambda t: -t[1])[:15]
    part[fp & (part == 0)] = pi
    out[nm] = r
    print(nm, json.dumps({k: v for k, v in r.items() if k != '주재료'}, ensure_ascii=False)); print('   ', r['주재료'][:8])
# 덩어리 1 중 부분 밖 칸
rest = main & (part == 0)[None]; print('부분 밖 덩어리1 칸', int(rest.sum()))
zz, xx = np.nonzero(rest.any(0))
if len(zz): print('  X', xx.min()+X0, xx.max()+X0, 'Z', zz.min()+Z0, zz.max()+Z0)
out['부분밖_덩어리1칸'] = int(rest.sum())
np.savez_compressed(WS/'Editing/07-0A_마술학원_부분.npz', part=part, X0=X0, Z0=Z0)
(WS/'QA/07-0A_판독_마술학원_부분.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
