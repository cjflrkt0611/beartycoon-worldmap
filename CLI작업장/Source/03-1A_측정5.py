"""03-1A 5차 점검용: NW 지그재그 시작부 높이(설계 높이장만 읽음)."""
import numpy as np
from pathlib import Path
ED = Path(__file__).resolve().parents[1]/'Editing'
h = np.load(ED/'03-1A_설계높이.npy').astype(int); ax = np.load(ED/'03-1A_설계5_보조.npz'); R = ax['ramp']
np.set_printoptions(linewidth=250)
print(h[1468:1492, 4800:4840])
print(R[1468:1492, 4800:4840].astype(int))
