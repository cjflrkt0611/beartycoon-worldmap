"""06-1 T1 조사(읽기만): 언덕 동굴 4곳 둘레 ±140 을 3D로 읽어 동굴(지면 아래 공기) 열, 꼭대기, 원뿔 지표, 03-1 변경 열 비율.
출력: Editing/06-1_T1동굴.npz (CAVE 열 마스크, 창 전체 크기), QA/06-1_T1조사.json
실행: python -I Source/06-1_T1조사.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, payload, parse, chunk_volume
from b61 import cone_metrics
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-1'
A = np.load(ED/'06-1_전판독.npz'); g = A['g'].astype(np.int32)
H, W = g.shape
cur = np.load(ED/'03-1A_현황.npz')['ground']; d9 = np.load(ED/'03-1A_설계높이_9차.npy')
ch31 = np.zeros((H, W), bool); ch31[:2048] = (d9.astype(np.int32) != cur.astype(np.int32))[:, :W]
T1 = dict(T1a=(781, 438), T1b=(476, 1120), T1c=(1737, 1287), T1d=(1348, 1729))
CAVE = np.zeros((H, W), bool); CAVETOP = np.full((H, W), -64, np.int16); CAVEBOT = np.full((H, W), 999, np.int16)
_raw = {}
def vol(cx, cz):
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in _raw: _raw[rn] = (BK/rn).read_bytes()
    pl = payload(_raw[rn], 32*(cz % 32)+cx % 32)
    return None if pl is None else chunk_volume(parse(pl)[1])
out = {}
for nm, (x, z) in T1.items():
    R = 140
    x0, x1, z0, z1 = x-R, x+R, z-R, z+R
    airn = np.array([a.endswith('air') for a in REG.names])
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            v = vol(cx, cz)
            if v is None: continue
            airn = np.array([a.endswith('air') for a in REG.names])
            for lz in range(16):
                for lx in range(16):
                    X, Z = cx*16+lx, cz*16+lz
                    gy = g[Z, X]
                    col = v[:, lz, lx]
                    lo = max(0, gy-60+64); hi = gy+64          # 지면 아래 60칸
                    a = airn[col[lo:hi]]
                    if a.any():
                        ys = np.nonzero(a)[0]+lo-64
                        # 지면 바로 아래 1–2칸 공기(나무 뿌리 자리 등) 하나짜리는 빼고 2칸 이상
                        if len(ys) >= 2:
                            CAVE[Z, X] = True; CAVETOP[Z, X] = ys.max(); CAVEBOT[Z, X] = ys.min()
    sl = (slice(z0, z1), slice(x0, x1))
    cm = cone_metrics(g, x, z, R=110)
    px, pz, _ = cm['꼭대기']
    cv = CAVE[sl]
    lab, n = nd.label(cv)
    comps = sorted([(int((lab == i).sum()), i) for i in range(1, n+1)], reverse=True)[:5]
    big = [dict(칸=s, 중심=[int(np.nonzero(lab == i)[1].mean()+x0), int(np.nonzero(lab == i)[0].mean()+z0)]) for s, i in comps]
    rr = np.hypot(*np.meshgrid(np.arange(x0, x1)-px, np.arange(z0, z1)-pz))
    out[nm] = dict(원뿔=cm, 동굴열=int(cv.sum()), 동굴덩어리=big, 변경03_1_반지름60=round(float(ch31[sl][rr <= 60].mean()), 3),
                   변경03_1_반지름110=round(float(ch31[sl][rr <= 110].mean()), 3))
    print(nm, out[nm], flush=True)
np.savez_compressed(ED/'06-1_T1동굴.npz', CAVE=CAVE, CAVETOP=CAVETOP, CAVEBOT=CAVEBOT)
(QA/'06-1_T1조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
