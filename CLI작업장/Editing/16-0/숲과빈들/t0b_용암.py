"""판독 상자 안 겉 용암 열(땅 맨 위-3 위쪽에 용암이 있는 열) → 용암_<이름>.npy (읽기만). t1_빈설계.py가 지킬 곳에 넣는다."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
nm = sys.argv[1]; d = np.load(HERE/f'판독_{nm}.npz'); X0, Z0 = [int(v) for v in d['origin']]; G = d['G'].astype(int); SZ, SX = G.shape
V, (VX, VZ) = L.read_box(X0, Z0, X0+SX-1, Z0+SZ-1)
V = V[:, Z0-VZ:Z0-VZ+SZ, X0-VX:X0-VX+SX]
lv = np.array([n == 'lava' for n in io.REG.names])[V]
yy = np.arange(V.shape[0])[:, None, None]-64
LAVA = (lv & (yy >= G[None]-3)).any(0)
np.save(HERE/f'용암_{nm}.npy', LAVA); print(nm, '겉 용암 열', int(LAVA.sum()), '전체 용암 칸', int(lv.sum()))
