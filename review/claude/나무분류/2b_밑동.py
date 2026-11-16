"""전시판 바로 위(Y11·12)에 닿은 줄기 칸을 모아 밑동.npz로 남긴다. 3_나무자르기.py가 붙은 나무를 가를 때 쓴다. 읽기만 한다."""
import os, sys, numpy as np
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source"); import b31_io as io
W = B + r"\input\나무디자인_worldsave_20261115\dimensions\minecraft\overworld\region"
OUT = os.path.dirname(os.path.abspath(__file__))
xa, xb, za, zb = -1320, -650, 330, 945
base = np.zeros((zb - za, xb - xa), bool)
for cz in range(za >> 4, (zb >> 4) + 1):
    for cx in range(xa >> 4, (xb >> 4) + 1):
        raw = open(os.path.join(W, f"r.{cx >> 5}.{cz >> 5}.mca"), 'rb').read(); p = io.payload(raw, (cz & 31) * 32 + (cx & 31))
        if not p: continue
        v = io.chunk_volume(io.parse(p)[1]); N = io.REG.names
        K = np.array([(n.endswith('_log') or n.endswith('_wood') or n.endswith('_stem')) for n in N])
        b = K[v[75]] | K[v[76]]   # Y11, Y12
        gz, gx = cz * 16, cx * 16; a1, a2 = max(za, gz), min(zb, gz + 16); c1, c2 = max(xa, gx), min(xb, gx + 16)
        if a1 < a2 and c1 < c2: base[a1 - za:a2 - za, c1 - xa:c2 - xa] = b[a1 - gz:a2 - gz, c1 - gx:c2 - gx]
np.savez_compressed(os.path.join(OUT, '밑동.npz'), base=base, xa=xa, za=za)
print(int(base.sum()))
