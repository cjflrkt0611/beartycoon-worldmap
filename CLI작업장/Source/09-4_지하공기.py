"""09-4: 로비 고원(x 2560–3839, z 2560–3839, y 60–230)의 지하 빈 공간(지표 4칸 아래 공기)을 지금 세계와 작업장 세계에서 각각 구해
덩어리로 묶고, 지금 세계에만 있는 덩어리(사용자가 판 동굴·통로)를 찾는다. 결과 Editing/09-4/지하공기.json, 지하공기_지금.npz
실행: python -I Source/09-4_지하공기.py"""
import sys, os, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
OR = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
E = WS/'Editing/09-4'
X0, Z0, SX, SZ, Y0, SY = 2560, 2560, 1280, 1280, 60, 170
t0 = time.time()
def load_air(base):
    A = np.zeros((SY, SZ, SX), bool); W = np.zeros((SY, SZ, SX), bool); cache = {}
    names = None
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16; f = base/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if not p: continue
            v = io.chunk_volume(io.parse(p)[1])[Y0+64:Y0+64+SY]
            nm = np.array([n in ('air', 'cave_air') for n in io.REG.names]); wt = np.array([n == 'water' for n in io.REG.names])
            A[:, cz*16:cz*16+16, cx*16:cx*16+16] = nm[v]; W[:, cz*16:cz*16+16, cx*16:cx*16+16] = wt[v]
    return A, W
H = np.load(E/'높이_지금.npy')[:SZ, :SX]
A1, W1 = load_air(AR); print(f'[{time.time()-t0:.0f}s] 지금 읽음', flush=True)
A0, _ = load_air(OR); print(f'[{time.time()-t0:.0f}s] 작업장 읽음', flush=True)
yy = (np.arange(SY)+Y0)[:, None, None]
UG = yy <= (H[None]-4)
new = A1 & ~A0 & UG                       # 지금 세계에서 새로 생긴 지하 공기
lab, n = nd.label(A1 & UG, np.ones((3, 3, 3)))
cnt_new = nd.sum(new, lab, range(1, n+1)); cnt_all = nd.sum(A1 & UG, lab, range(1, n+1))
objs = nd.find_objects(lab)
res = []
for i in np.argsort(-cnt_new):
    if cnt_new[i] < 150: break
    sl = objs[i]
    res.append(dict(id=int(i+1), 새공기=int(cnt_new[i]), 전체공기=int(cnt_all[i]), x=[sl[2].start+X0, sl[2].stop-1+X0], y=[sl[0].start+Y0, sl[0].stop-1+Y0], z=[sl[1].start+Z0, sl[1].stop-1+Z0]))
for r in res: print(r)
json.dump(res, open(E/'지하공기.json', 'w'), indent=1)
np.savez_compressed(E/'지하공기_지금.npz', lab=lab.astype(np.int32), new=new, water=W1, origin=np.array([X0, Y0, Z0]))
print('끝', f'{time.time()-t0:.0f}s')
