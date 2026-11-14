"""03-2B3 남은 옛 바이옴 섬 조사(읽기만): 검수의 '남은옛바이옴섬' 좌표가 왜 메워지지 않았는지(잠금 종류).
실행: python -I Source/03-2B3_섬조사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; sys.path.insert(0, str(WS/'Source'))
import numpy as np
R = json.loads((QA/'03-2B3_검수.json').read_text(encoding='utf8'))
Z = np.load(ED/'03-2B3_설계.npz')
M = np.load(ED/'03-2A_측정.npz'); own = M['own']; Dg = np.load(ED/'03-2A_진단.npz')
sea = np.load(ED/'03-2A_바다.npy')
for bv, n, x, z in R['남은옛바이옴섬_48칸미만_바뀐칸에둘러싸임']['예']:
    x0, z0 = (x//4)*4, (z//4)*4; s = np.s_[z0:z0+4, x0:x0+4]
    print(bv, n, x, z, dict(b12=bool(Z['b12'][s].any()), entry=bool(Z['entry16'][s].any()), own=int(own[s].max()), core=bool(Dg['core31'][s].any()), chg9=bool(Dg['chg9'][s].any()),
                            sea=bool(sea[s].any()), typemap=int(Z['typemap'][z0+2, x0+2]), locked=bool(Z['locked'][s].all())))
