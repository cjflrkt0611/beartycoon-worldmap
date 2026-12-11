"""③ 사막 북서 돌길(엔드 돌 벽돌 바탕) 전/후: 위에서 + 눈높이 2장(계획 칸을 얹어 그림, 세계 쓰기 없음)."""
import sys, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plancore as C
Q = np.load(HERE/'바뀐칸_사막북서.npz')
V, o = C.read(4050, 2600, 4600, 3045); V0 = V.copy()
for x, y, z, a, b in zip(Q['x'], Q['y'], Q['z'], Q['after'], Q['before']):
    assert C.key(V[y+64, z-o[1], x-o[0]]) == b; V[y+64, z-o[1], x-o[0]] = C.kid(a)
a = C.top_pair(V0, V, o, 4050, 2600, 4600, 3045, 1.0, f'③ 사막 북서 흙길 → 엔드 돌 벽돌 바탕 + 매끄러운 사암 무리 (바뀐 블록 {len(Q["x"])})')
b = C.eye_pair(V0, V, o, 4250, 2689, -45, '③ 눈높이 (4250,2689) 길 위에서 북동쪽', far=140, pitch=-0.08, eh=2.5)

C.stack([a, b], C.PREV/'길정리_큰무리_사막북서.png'); print('끝')
