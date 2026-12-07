"""K7 툰드라 얼음 칼날 개수(읽기만): 상자 x3600–3780 z300–400, 땅 위로 솟은 얼음 덩어리(26방)를 세고 높이·자리를 적는다."""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
from scipy import ndimage as nd
V, (X0, Z0) = L.read_box(3590, 290, 3790, 410); nm = io.REG.names
ice = np.array([n in ('ice', 'packed_ice', 'blue_ice') for n in nm])[V]
lab, n = nd.label(ice, np.ones((3, 3, 3)))
out = []
for i, sl in enumerate(nd.find_objects(lab), 1):
    m = lab[sl] == i; k = int(m.sum())
    if k < 30: continue
    ys, zs, xs = sl
    h = ys.stop - ys.start
    if h < 8: continue
    out.append(dict(칸=k, 높이=h, 꼭대기y=ys.stop-1-64, 밑y=ys.start-64, x=(xs.start+X0, xs.stop-1+X0), z=(zs.start+Z0, zs.stop-1+Z0)))
out.sort(key=lambda d: d['x'][0])
print(len(out)); [print(d) for d in out]
json.dump(dict(개수=len(out), 기준='얼음류 26방 덩어리, 30칸↑, 세로 8칸↑', 칼날=out), open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-1\K7_얼음칼날.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
# 붙은 칼날을 가르기: 얼음 윗면 높이 지도의 봉우리(둘레 9칸 안 최고, 둘레 최저보다 15칸↑)
top = np.where(ice.any(0), 383 - np.argmax(ice[::-1], 0), 0).astype(int)
mx = nd.maximum_filter(top, size=9); mn = nd.minimum_filter(np.where(top > 0, top, 999), size=25)
pk = (top == mx) & (top > 0) & (top - mn >= 15)
lp, n2 = nd.label(pk, np.ones((3, 3)))
peaks = []
for j in range(1, n2+1):
    zz, xx = np.nonzero(lp == j); k = np.argmax(top[zz, xx])
    peaks.append(dict(x=int(xx[k]+X0), y=int(top[zz[k], xx[k]]-64), z=int(zz[k]+Z0), 돌출=int(top[zz[k], xx[k]]-mn[zz[k], xx[k]])))
print('봉우리', len(peaks)); [print(p) for p in peaks]
d = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-1\K7_얼음칼날.json', encoding='utf8'))
d['봉우리수'] = len(peaks); d['봉우리'] = peaks; d['봉우리기준'] = '얼음 윗면 9칸 안 최고, 25칸 둘레 최저보다 15칸↑'
json.dump(d, open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-1\K7_얼음칼날.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
