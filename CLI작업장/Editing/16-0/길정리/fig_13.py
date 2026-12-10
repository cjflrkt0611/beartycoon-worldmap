"""16-0 길정리 13번 전/후 그림: 큰 무리 몇 곳을 위에서·눈높이로(계획 칸을 읽은 상자에 얹어 그림, 세계 쓰기 없음)."""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
Q = np.load(HERE/'바뀐칸_흙길재질.npz'); QX, QY, QZ = Q['x'], Q['y'], Q['z']; QA = Q['after']; QB = Q['before']
SITES = [('쌍둥이산 동쪽 돌 비탈 길', 1993, 3795, 70), ('북동 안산암 비탈 길', 4110, 1735, 60), ('늪 남쪽 진흙 길', 1870, 4285, 45), ('황혼 북쪽 점토·자갈 길', 2768, 1468, 45)]
figs = []; eyes = []
for t, cx, cz, R in SITES:
    x0, z0, x1, z1 = cx-R, cz-R, cx+R, cz+R
    V, o = C.read(x0-60, z0-60, x1+60, z1+60); V0 = V.copy()
    m = (QX >= o[0]) & (QX < o[0]+V.shape[2]) & (QZ >= o[1]) & (QZ < o[1]+V.shape[1])
    for x, y, z, a, b in zip(QX[m], QY[m], QZ[m], QA[m], QB[m]):
        assert C.key(V[y+64, z-o[1], x-o[0]]) == b
        V[y+64, z-o[1], x-o[0]] = C.kid(a)
    n = int(m.sum())
    figs.append(C.top_pair(V0, V, o, x0, z0, x1, z1, 3 if R < 60 else 2.4, f'13번 {t} ({cx},{cz}): 바뀐 블록 {n}  위에서 본 전/후(주황=흙길)'))
    # 눈: 무리 칸 주축의 한 끝에서 12칸 뒤, 축을 따라 봄
    mm = m & (np.abs(QX-cx) <= R) & (np.abs(QZ-cz) <= R)
    P = np.stack([QX[mm], QZ[mm]], 1).astype(float); c = P.mean(0); _, _, vt = np.linalg.svd(P-c, full_matrices=False); ax = vt[0]
    tt = (P-c)@ax; e = P[np.argmin(np.abs(tt-(tt.min()+8)))]; yaw = float(np.degrees(np.arctan2(ax[1], ax[0])))
    figs.append(C.eye_pair(V0, V, o, float(e[0]), float(e[1]), yaw, f'눈높이 ({e[0]:.0f},{e[1]:.0f})에서 {yaw:.0f}°(0=동,90=남) 길 따라', far=110, fov=75, W=640, Hs=300, pitch=-0.12, eh=4.0))
    eyes.append([t, round(float(e[0])), round(float(e[1])), round(yaw)])
C.stack(figs[:4], C.PREV/'길정리_13_전후_1.png'); C.stack(figs[4:], C.PREV/'길정리_13_전후_2.png')
json.dump(eyes, open(HERE/'fig_13_눈.json', 'w', encoding='utf8'), ensure_ascii=False); print(eyes)
