"""8차 조사: 산맥 서사면 거대 얼음 칼날(4699,882)의 3D 얼음 칸과 그 밑 지반(얼음 아닌 땅)을 대조한다. 월드는 읽기만 한다(백업 원본 우선).
출력: Editing/03-1B_8차칼날.npz (열마다 얼음 최저·최고 Y, 얼음 아래 땅 높이), 화면 요약
실행: python -I Source/03-1B_8차칼날조사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; BK = WS/'백업/03-1'
X0, X1, Z0, Z1 = 4560, 4880, 700, 1000
blades = json.loads((WS/'참고/거대얼음칼날.json').read_text(encoding='utf-8-sig'))
H = Z1-Z0; W = X1-X0
IMIN = np.full((H, W), 999, np.int32); IMAX = np.full((H, W), -999, np.int32); GND = np.full((H, W), -64, np.int32); TOPA = GND.copy()
raws = {}
for cz in range(Z0//16, (Z1+15)//16):
    for cx in range(X0//16, (X1+15)//16):
        nm = f'r.{cx//32}.{cz//32}.mca'
        if nm not in raws: raws[nm] = (BK/nm).read_bytes() if (BK/nm).exists() else (REGION/nm).read_bytes()
        b = payload(raws[nm], 32*(cz % 32)+cx % 32)
        if b is None: continue
        _, root = parse(b); v = chunk_volume(root)
        names = REG.names
        ice = np.array(['ice' in n for n in names])[v]
        solid = np.array([not (n.endswith('air') or n in ('water', 'lava', 'snow', 'short_grass', 'fern', 'tall_grass', 'large_fern') or 'leaves' in n or n.endswith('_log')) for n in names])[v]
        ys = np.arange(384)[:, None, None]-64
        for lz in range(16):
            for lx in range(16):
                gz_, gx_ = cz*16+lz-Z0, cx*16+lx-X0
                if not (0 <= gz_ < H and 0 <= gx_ < W): continue
                ic = np.nonzero(ice[:, lz, lx])[0]
                if len(ic):
                    IMIN[gz_, gx_] = ic.min()-64; IMAX[gz_, gx_] = ic.max()-64
                    below = solid[:ic.min(), lz, lx] & ~ice[:ic.min(), lz, lx]
                    nb = np.nonzero(below)[0]
                    GND[gz_, gx_] = (nb.max()-64) if len(nb) else -64
                else:
                    s = np.nonzero(solid[:, lz, lx])[0]
                    GND[gz_, gx_] = (s.max()-64) if len(s) else -64
np.savez_compressed(WS/'Editing/03-1B_8차칼날.npz', imin=IMIN, imax=IMAX, gnd=GND, box=np.array([X0, X1, Z0, Z1]))
m = IMAX > -999
zz, xx = np.nonzero(m)
print('얼음 열', int(m.sum()), 'X', xx.min()+X0, xx.max()+X0, 'Z', zz.min()+Z0, zz.max()+Z0)
h7 = np.load(WS/'Editing/03-1A_설계높이_7차.npy').astype(int)[Z0:Z1, X0:X1]
g0 = np.load(WS/'Editing/03-1A_현황.npz')['ground'].astype(int)[Z0:Z1, X0:X1]
emb = m & (IMIN <= GND+1)
print('얼음 밑동이 땅에 닿는 열', int(emb.sum()))
# 묻힌 깊이: 얼음 최저가 그 열 땅보다 아래인 경우 = 얼음이 땅 속에 들어감. 여기서 GND는 얼음 아래 땅이므로, 땅 위 얼음과 얼음 위 땅을 따로 본다
# 얼음 위에 땅(눈·흙)이 덮인 열: 열 맨 위 비얼음 고체 > 얼음 최고
for (a, b_) in ((4600, 4720), (4720, 4880)):
    mm = m.copy(); mm[:, :a-X0] = False; mm[:, b_-X0:] = False
    if mm.any():
        print(f'X{a}-{b_}', '열', int(mm.sum()), '얼음 Y', int(IMIN[mm].min()), int(IMAX[mm].max()), '밑 땅 Y 중앙', int(np.median(GND[mm])), 'h7 중앙', int(np.median(h7[mm])), 'g0 중앙', int(np.median(g0[mm])))
# 칼날 축 근처 단면
for zc in (820, 850, 882, 910, 930):
    r = zc-Z0
    xs = np.nonzero(m[r])[0]
    if len(xs): print(zc, 'X', xs.min()+X0, xs.max()+X0, '얼음최저', list(IMIN[r, xs[::4]]), '밑땅', list(GND[r, xs[::4]]), 'h7', list(h7[r, xs[::4]]))
for bl in blades:
    print(bl)
