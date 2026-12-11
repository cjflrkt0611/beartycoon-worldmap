"""큰 무리 돌길 전/후 그림(계획 칸을 읽은 상자에 얹어 그림, 세계 쓰기 없음)."""
import sys, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
QS = [np.load(HERE/f'바뀐칸_{p}.npz') for p in ('큰무리10', '바람아래', '사막북서')]
QX, QY, QZ, QA, QB = [np.concatenate([q[k] for q in QS]) for k in ('x', 'y', 'z', 'after', 'before')]
def load(x0, z0, x1, z1):
    V, o = C.read(x0, z0, x1, z1); V0 = V.copy()
    m = (QX >= o[0]) & (QX < o[0]+V.shape[2]) & (QZ >= o[1]) & (QZ < o[1]+V.shape[1])
    for x, y, z, a, b in zip(QX[m], QY[m], QZ[m], QA[m], QB[m]):
        assert C.key(V[y+64, z-o[1], x-o[0]]) == b; V[y+64, z-o[1], x-o[0]] = C.kid(a)
    return V0, V, o, int(m.sum())
EX = int(sys.argv[1]) if len(sys.argv) > 1 else 4285
V0, V, o, n = load(4140, 1800, 4400, 2570)
a = C.top_pair(V0, V, o, 4140, 1800, 4400, 2570, 1.0, f'② 바람 고원 아래: 잔디 아닌 땅 위 흙길만 → 자갈·안산암·조약돌 길(잔디 위 흙길 그대로) (바뀐 블록 {n})')
b = C.eye_pair(V0, V, o, EX, 2330, 270, f'② 눈높이 ({EX},2330) 길 위에서 북쪽', far=160, pitch=-0.06, eh=2.5)
C.stack([a, b], C.PREV/'길정리_큰무리_바람아래.png')
V0, V, o, n = load(4050, 2600, 4600, 3045)
a = C.top_pair(V0, V, o, 4050, 2600, 4600, 3045, 1.0, f'③ 사막 북서 흙길 → 매끄러운·깎은 사암 길 (바뀐 블록 {n})')
C.stack([a], C.PREV/'길정리_큰무리_사막북서.png')
figs = []
for t, cx, cz, R in (('① 쌍둥이산 동쪽 안산암 (1805,3718)', 1805, 3725, 60), ('① 황혼 북쪽 물가 (2774,1455)', 2774, 1455, 40), ('① 진입로 서쪽 어깨 갈래 (2560,3350)', 2560, 3350, 40), ('① 강가 거친 흙 (2588,1974)', 2595, 1965, 45)):
    V0, V, o, n = load(cx-R, cz-R, cx+R, cz+R)
    figs.append(C.top_pair(V0, V, o, cx-R, cz-R, cx+R, cz+R, 3 if R <= 45 else 2.5, f'{t}: 바뀐 블록 {n}'))
C.stack(figs, C.PREV/'길정리_큰무리_돌지대.png'); print('끝')
