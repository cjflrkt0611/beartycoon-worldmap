# 그림용 겉면 지도: 열마다 맨 위 '보이는 단단한' 칸(풀·꽃 빼고, 잎·건물·물·용암 넣음) 높이 HT, 블록 열쇠 번호 CT (읽기만)
import sys, json, time
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, CAT
X0, Z0, X1, Z1 = hc.BX0, hc.BZ0, hc.BX1, hc.BZ1
HT = np.full((Z1-Z0, X1-X0), -999, np.int16); CT = np.full((Z1-Z0, X1-X0), -1, np.int32)
t0 = time.time()
for X, Z, vol, _, _ in hc.iter_chunks(X0, Z0, X1, Z1):
    CAT.refresh()
    vis = ~(CAT.air[vol] | CAT.plant[vol])
    t = hc.top_index(vis)
    zz, xx = np.mgrid[0:16, 0:16]
    HT[Z-Z0:Z-Z0+16, X-X0:X-X0+16] = np.where(t >= 0, t-64, -999)
    CT[Z-Z0:Z-Z0+16, X-X0:X-X0+16] = np.where(t >= 0, vol[np.maximum(t, 0), zz, xx], -1)
CAT.refresh()
np.savez_compressed(hc.HERE/'판독_겉.npz', HT=HT, CT=CT, origin=np.array([X0, Z0]))
json.dump(list(io.REG.keys), open(hc.HERE/'판독_겉_열쇠.json', 'w', encoding='utf8'))
print('끝', round(time.time()-t0, 1))
