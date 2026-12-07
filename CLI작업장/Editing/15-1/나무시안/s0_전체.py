"""정본 전체를 청크 4개 중 1개(가로세로 2칸 걸음)로 표본해 청크별 원목·잎 칸 수 지도를 만든다(읽기만)."""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
OUT = Path(__file__).resolve().parent
LOGC = np.zeros((375, 375), np.int32); LFC = np.zeros((375, 375), np.int32); KIND = {}
for f in sorted(Path(L.AR).glob('r.*.mca')):
    rx, rz = map(int, f.name.split('.')[1:3])
    if not (0 <= rx < 12 and 0 <= rz < 12): continue
    raw = f.read_bytes()
    for i in range(1024):
        cz, cx = divmod(i, 32)
        if cz % 2 or cx % 2: continue
        p = io.payload(raw, i)
        if not p: continue
        v = io.chunk_volume(io.parse(p)[1])
        N = io.REG.names
        u, c = np.unique(v, return_counts=True)
        gx, gz = rx*32+cx, rz*32+cz
        if gx >= 375 or gz >= 375: continue
        for a, b in zip(u, c):
            n = N[a]
            if n.endswith('_leaves'): LFC[gz, gx] += b; KIND[n] = KIND.get(n, 0)+int(b)
            elif (n.endswith('_log') or n.endswith('_wood')) and 'stripped' not in n: LOGC[gz, gx] += b; KIND[n] = KIND.get(n, 0)+int(b)
    print(f.name, flush=True)
np.savez_compressed(OUT/'전체표본.npz', LOG=LOGC, LF=LFC)
print(sorted(KIND.items(), key=lambda t: -t[1]))
